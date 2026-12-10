"""Request guard: sorts guarded requests into local and remote before routing (epic 0002).

A request is *remote* when its connection address (``scope["server"]``, the local address the
ASGI server accepted it on) is present and not a loopback address, or when it carries a
forwarding header; otherwise it is *local*. A remote request is refused with 403 unless
authentication is on or the operator opted out. Paths under ``/channels/`` are not guarded.
Not a public symbol.
"""

from __future__ import annotations

import ipaddress
import json
import logging
import re
from collections.abc import MutableMapping
from typing import Any

from cantus.config import AuthMode

Scope = MutableMapping[str, Any]
ASGIApp = Any

REMOTE_DETAIL = "Remote access requires authentication"

_logger = logging.getLogger("cantus.serve")
_METHOD = re.compile(r"[A-Z]{1,20}")
_MAX_VALUE = 200


def _escape(value: str) -> str:
    """Escape for a refusal record: backslash, double quote, C0, DEL and C1 as visible text."""
    out = []
    for char in value:
        code = ord(char)
        if char == "\\":
            out.append("\\\\")
        elif char == '"':
            out.append('\\"')
        elif code < 0x20 or 0x7F <= code <= 0x9F:
            out.append(f"\\x{code:02x}")
        else:
            out.append(char)
    return "".join(out)


def log_value(value: str) -> str:
    """Escape ``value`` and cut it to 200 characters, a cut value ending in an ellipsis."""
    escaped = _escape(value)
    if len(escaped) > _MAX_VALUE:
        return escaped[: _MAX_VALUE - 1] + "\u2026"
    return escaped


def log_method(scope: Scope) -> str:
    if scope["type"] == "websocket":
        return "WEBSOCKET"
    method = str(scope.get("method", ""))
    return method if _METHOD.fullmatch(method) else "<invalid>"


def log_refusal(check: str, scope: Scope, fields: list[tuple[str, str]]) -> None:
    """Write the one WARNING record a refusal produces (shared grammar for every check)."""
    parts = [f'refused {check}: {log_method(scope)} "{log_value(scope.get("path", ""))}"']
    parts += [f'{name}="{log_value(value)}"' for name, value in fields]
    _logger.warning(" ".join(parts))


def _address_text(scope: Scope) -> str:
    server = scope.get("server")
    if not server:
        return "none"
    host, port = str(server[0]), server[1]
    if ":" in host and not host.startswith("/"):
        host = f"[{host}]"
    return f"{host}:{'-' if port is None else port}"


def is_loopback_host(host: Any) -> bool:
    """True for ``localhost`` (any case) and loopback IP literals, brackets allowed.

    IPv4-mapped IPv6 literals (``::ffff:127.0.0.1``) are checked through their mapped
    address explicitly, because older Python patch releases do not. Nothing is resolved
    through DNS; any other name (``testserver``, a Unix-socket path) is not loopback.
    """
    if not isinstance(host, str):
        return False
    if host.lower() == "localhost":
        return True
    try:
        address = ipaddress.ip_address(host.removeprefix("[").removesuffix("]"))
    except ValueError:
        return False
    mapped = getattr(address, "ipv4_mapped", None)
    if mapped is not None:
        return bool(mapped.is_loopback)
    return bool(address.is_loopback)


# Headers a relay (tunnel, reverse proxy, port proxy) adds; any one marks a request remote.
# The spec's four plus Via (the Colab port proxy's only marker), X-Forwarded-Host and
# X-Forwarded-Proto: T-0037's relay probe, reports/relay-probe/results.md.
FORWARDING_HEADERS = frozenset(
    {
        b"forwarded",
        b"x-forwarded-for",
        b"x-real-ip",
        b"cf-connecting-ip",
        b"via",
        b"x-forwarded-host",
        b"x-forwarded-proto",
    }
)


def forwarding_header_names(scope: Scope) -> list[str]:
    """Names of the forwarding headers present, lower-case and sorted."""
    present = {name.lower() for name, _ in scope.get("headers", [])} & FORWARDING_HEADERS
    return sorted(name.decode("latin-1") for name in present)


def remote_by_address(scope: Scope) -> bool:
    """True when the connection address is present and not a loopback address."""
    server = scope.get("server")
    if not server:
        return False
    return not is_loopback_host(server[0])


def is_remote(scope: Scope) -> bool:
    """True when the request is remote by connection address or by a forwarding header."""
    return remote_by_address(scope) or bool(forwarding_header_names(scope))


UNGUARDED_PREFIX = "/channels/"


def app_path(scope: Scope) -> str:
    """The request path with the app's ``root_path`` removed from its front."""
    path: str = scope.get("path", "")
    root_path: str = scope.get("root_path", "")
    if root_path and path.startswith(root_path):
        return path[len(root_path) :] or "/"
    return path


def is_guarded(scope: Scope) -> bool:
    """True for HTTP and WebSocket requests whose path is not under ``/channels/``."""
    return scope["type"] in ("http", "websocket") and not app_path(scope).startswith(
        UNGUARDED_PREFIX
    )


class RemoteGateAtBuild:
    """What ``serve()`` decided at build time: auth dependencies attached, opt-out set."""

    def __init__(self, *, auth_attached: bool, opt_out: bool) -> None:
        self.auth_attached = auth_attached
        self.opt_out = opt_out


_CLOSED_GATE = RemoteGateAtBuild(auth_attached=False, opt_out=False)


class RequestGuard:
    """ASGI layer inside the app ``serve()`` returns; runs before routing."""

    def __init__(self, app: ASGIApp, state: Any) -> None:
        self._app = app
        self._state = state

    async def __call__(self, scope: Scope, receive: Any, send: Any) -> None:
        if is_guarded(scope) and is_remote(scope) and not self._remote_allowed():
            forwarding = ",".join(forwarding_header_names(scope)) or "none"
            log_refusal("remote", scope, [("address", _address_text(scope)), ("forwarding", forwarding)])
            await refuse(scope, receive, send, 403, REMOTE_DETAIL)
            return
        await self._app(scope, receive, send)

    def _remote_allowed(self) -> bool:
        """Remote requests pass when auth was attached at build and is still on, or when the
        opt-out was set at build and still is. Settings changed after build can only make
        the gate stricter: the routes' auth dependencies were attached at build time."""
        settings = self._state.settings
        built: RemoteGateAtBuild = getattr(self._state, "remote_gate_at_build", _CLOSED_GATE)
        if built.auth_attached and settings.auth_mode != AuthMode.NONE:
            return True
        return built.opt_out and bool(settings.allow_unauthenticated_remote)


async def refuse(scope: Scope, receive: Any, send: Any, status: int, detail: str) -> None:
    """Answer a refused request: a JSON response, or for a WebSocket handshake the same
    response through the ``websocket.http.response`` extension when the server offers it,
    else a close with code 1008."""
    if scope["type"] == "websocket":
        await receive()  # the websocket.connect message
        if "websocket.http.response" not in scope.get("extensions", {}):
            await send({"type": "websocket.close", "code": 1008, "reason": ""})
            return
        await _send_json(send, status, detail, prefix="websocket.http.response")
        return
    await _send_json(send, status, detail)


async def _send_json(send: Any, status: int, detail: str, prefix: str = "http.response") -> None:
    body = json.dumps({"detail": detail}, separators=(",", ":")).encode()
    await send(
        {
            "type": f"{prefix}.start",
            "status": status,
            "headers": [
                (b"content-type", b"application/json"),
                (b"content-length", str(len(body)).encode()),
            ],
        }
    )
    await send({"type": f"{prefix}.body", "body": body})
