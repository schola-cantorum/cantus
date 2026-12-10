"""cantus.serve._guard — sorts guarded requests into local and remote before routing.

A request is *remote* when its connection address (``scope["server"]``, the local address the
ASGI server accepted it on) is present and not a loopback address, or when it carries a
forwarding header; otherwise it is *local*. A remote request is refused with 403 unless
authentication is on or the operator opted out (as decided when ``serve()`` built the app). Paths under ``/channels/`` are not guarded.
The refusal record's grammar (:func:`log_refusal`) is shared by every check of epic 0002.
Not a public symbol.
"""

from __future__ import annotations

import ipaddress
import json
import logging
import re
import unicodedata
from collections.abc import Awaitable, Callable, MutableMapping
from typing import Any

from cantus.config import AuthMode

Scope = MutableMapping[str, Any]
Message = MutableMapping[str, Any]
Receive = Callable[[], Awaitable[Message]]
Send = Callable[[Message], Awaitable[None]]
ASGIApp = Callable[[Scope, Receive, Send], Awaitable[None]]

REMOTE_DETAIL = "Remote access requires authentication"
UNGUARDED_PREFIX = "/channels/"

_logger = logging.getLogger("cantus.serve")
_METHOD = re.compile(r"[A-Z]{1,20}")
_MAX_VALUE = 200
_ELLIPSIS = "…"
# Line and paragraph separators and format characters (bidi controls, U+FEFF, zero-width
# characters): they could fake a record boundary or reorder what a log viewer shows.
_ESCAPED_CATEGORIES = frozenset({"Zl", "Zp", "Cf"})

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


# --- refusal record ---------------------------------------------------------------


def _escape_char(char: str) -> str:
    """One character as it appears in a refusal record."""
    code = ord(char)
    if char == "\\":
        return "\\\\"
    if char == '"':
        return '\\"'
    if code < 0x20 or 0x7F <= code <= 0x9F:
        return f"\\x{code:02x}"
    if unicodedata.category(char) in _ESCAPED_CATEGORIES:
        return f"\\u{code:04x}" if code <= 0xFFFF else f"\\U{code:08x}"
    return char


def log_value(value: str) -> str:
    """Escape ``value`` and cut it to 200 characters without splitting an escape.

    Backslash, double quote, C0, DEL and C1 characters, line and paragraph separators and
    format characters become visible text. A cut value ends in an ellipsis and is at most
    200 characters long.
    """
    units = [_escape_char(char) for char in value]
    if sum(len(unit) for unit in units) <= _MAX_VALUE:
        return "".join(units)
    kept: list[str] = []
    length = 0
    for unit in units:
        if length + len(unit) > _MAX_VALUE - 1:
            break
        kept.append(unit)
        length += len(unit)
    return "".join(kept) + _ELLIPSIS


def log_method(scope: Scope) -> str:
    """The method as a refusal record names it: ``WEBSOCKET``, the method, or ``<invalid>``."""
    if scope["type"] == "websocket":
        return "WEBSOCKET"
    method = str(scope.get("method", ""))
    return method if _METHOD.fullmatch(method) else "<invalid>"


def header_log_value(scope: Scope, name: bytes) -> str:
    """A request header as a refusal record names it, before escaping.

    ``<missing>`` when the header is absent; ``<duplicate:N>`` followed by the first value
    when it appears N times; otherwise its value. The name is matched in any case and header
    bytes are decoded as Latin-1.
    """
    wanted = name.lower()
    values = [value for key, value in scope.get("headers", []) if key.lower() == wanted]
    if not values:
        return "<missing>"
    first: str = values[0].decode("latin-1")
    if len(values) > 1:
        return f"<duplicate:{len(values)}>{first}"
    return first


def log_refusal(check: str, scope: Scope, fields: list[tuple[str, str]]) -> None:
    """Write the one WARNING record a refusal produces (shared grammar for every check)."""
    parts = [f'refused {check}: {log_method(scope)} "{log_value(str(scope.get("path", "")))}"']
    parts += [f'{name}="{log_value(value)}"' for name, value in fields]
    _logger.warning(" ".join(parts))


# --- classification ---------------------------------------------------------------


def is_loopback_host(host: Any) -> bool:
    """True for ``localhost`` (any case) and loopback IP literals, brackets allowed.

    IPv4-mapped IPv6 literals (``::ffff:127.0.0.1``) are checked through their mapped
    address explicitly rather than left to the ``ipaddress`` version in use. Nothing is
    resolved through DNS; any other name (``testserver``, a Unix-socket path) is not loopback.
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


def _connection_address(scope: Scope) -> tuple[Any, Any] | None:
    """``(host, port)`` of the connection address; ``None`` when the server reports none.

    A value that is present but too short or not indexable is returned as ``(None, None)``,
    which is not loopback.
    """
    server = scope.get("server")
    if server is None:
        return None
    try:
        return server[0], server[1]
    except (IndexError, KeyError, TypeError):
        return None, None


def _address_text(scope: Scope) -> str:
    """The connection address as the ``remote`` record names it."""
    address = _connection_address(scope)
    if address is None:
        return "none"
    host, port = address
    if host is None:
        return "invalid"
    text = str(host)
    if ":" in text and not text.startswith("/"):
        text = f"[{text}]"
    return f"{text}:{'-' if port is None else port}"


def forwarding_header_names(scope: Scope) -> list[str]:
    """Names of the forwarding headers present, lower-case and sorted."""
    present = {name.lower() for name, _ in scope.get("headers", [])} & FORWARDING_HEADERS
    return sorted(name.decode("latin-1") for name in present)


def remote_by_address(scope: Scope) -> bool:
    """True when the connection address is present and not a loopback address."""
    address = _connection_address(scope)
    return address is not None and not is_loopback_host(address[0])


def remote_by_header(scope: Scope) -> bool:
    """True when the request carries a forwarding header."""
    return bool(forwarding_header_names(scope))


def is_remote(scope: Scope) -> bool:
    """True when the request is remote by connection address or by a forwarding header."""
    return remote_by_address(scope) or remote_by_header(scope)


def app_path(scope: Scope) -> str:
    """The request path with the app's ``root_path`` removed, cut as Starlette's routing cuts it.

    The prefix is removed only at a ``/`` boundary: with ``root_path`` ``/api``, the path
    ``/api/tools`` becomes ``/tools`` and ``/apix/tools`` stays as it is.
    """
    path = str(scope.get("path", ""))
    root_path = str(scope.get("root_path", ""))
    if not root_path or not path.startswith(root_path):
        return path
    if path == root_path:
        return ""
    if path[len(root_path)] == "/":
        return path[len(root_path) :]
    return path


def is_guarded(scope: Scope) -> bool:
    """True for HTTP and WebSocket requests whose path is not under ``/channels/``."""
    return scope["type"] in ("http", "websocket") and not app_path(scope).startswith(
        UNGUARDED_PREFIX
    )


# --- the guard ----------------------------------------------------------------------


class RemoteGateAtBuild:
    """What ``serve()`` decided at build time: auth dependencies attached, opt-out set."""

    def __init__(self, *, auth_attached: bool, opt_out: bool) -> None:
        """Record the two build-time facts the remote gate depends on."""
        self.auth_attached = auth_attached
        self.opt_out = opt_out


_CLOSED_GATE = RemoteGateAtBuild(auth_attached=False, opt_out=False)


class RequestGuard:
    """ASGI layer inside the app ``serve()`` returns; runs before routing."""

    def __init__(self, app: ASGIApp, state: Any) -> None:
        """Wrap ``app``; ``state`` is the application's ``state`` (settings and build facts)."""
        self._app = app
        self._state = state

    async def __call__(self, scope: Scope, receive: Receive, send: Send) -> None:
        """Refuse a guarded remote request the gate does not let through; else pass it on."""
        if is_guarded(scope) and is_remote(scope) and not self._remote_allowed():
            forwarding = ",".join(forwarding_header_names(scope)) or "none"
            log_refusal(
                "remote", scope, [("address", _address_text(scope)), ("forwarding", forwarding)]
            )
            await refuse(scope, receive, send, 403, REMOTE_DETAIL)
            return
        await self._app(scope, receive, send)

    def _remote_allowed(self) -> bool:
        """Whether the remote gate lets a remote request on to routing.

        With the auth dependencies attached at build, it does while ``auth_mode`` is still
        on. Without them, it does only when the opt-out was in force at build and still is.
        Settings changed after build can therefore only make the gate stricter.
        """
        settings = self._state.settings
        built: RemoteGateAtBuild = getattr(self._state, "remote_gate_at_build", _CLOSED_GATE)
        if built.auth_attached:
            return bool(settings.auth_mode != AuthMode.NONE)
        return built.opt_out and bool(settings.allow_unauthenticated_remote)


async def refuse(scope: Scope, receive: Receive, send: Send, status: int, detail: str) -> None:
    """Answer a refused request with ``{"detail": detail}``.

    A WebSocket handshake gets the same response through the ``websocket.http.response``
    extension when the server offers it, else a close with code 1008.
    """
    if scope["type"] == "websocket":
        await receive()  # the websocket.connect message
        if "websocket.http.response" not in (scope.get("extensions") or {}):
            await send({"type": "websocket.close", "code": 1008, "reason": ""})
            return
        await _send_json(send, status, detail, prefix="websocket.http.response")
        return
    await _send_json(send, status, detail)


async def _send_json(send: Send, status: int, detail: str, prefix: str = "http.response") -> None:
    """Send a JSON ``{"detail": detail}`` response as ``<prefix>.start`` and ``<prefix>.body``."""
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
