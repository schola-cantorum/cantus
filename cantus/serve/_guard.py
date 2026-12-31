"""cantus.serve._guard — the checks every guarded request meets before routing.

A request is *remote* when its connection address (``scope["server"]``, the local address the
ASGI server accepted it on) is present and not a loopback address, or when it carries a
forwarding header; otherwise it is *local*.

- A remote request is refused with 403 unless authentication is on or the operator opted out
  (as decided when ``serve()`` built the app).
- A local request must name the server in its ``Host`` header by ``localhost``, a loopback IP
  literal or an ``allowed_hosts`` entry, else it is refused with 400. This is what stops DNS
  rebinding. A remote request meets the same check unless it arrived on a remote IP address:
  a rebinding page can add a forwarding header itself, and an odd connection address (a
  name, a Unix-socket path, ``0.0.0.0``) proves nothing. It is exempt only on an app
  built with authentication on, when it presents a valid credential or, for an HTTP
  request, its route lists ``require_auth`` (not overridden) as a dependency.
- A request that carries an ``Origin`` header must come from one of the server's own origins
  (``http://`` plus a loopback name plus the connection's port) or an ``allowed_origins``
  entry, else it is refused with 403. This is what stops a page on another site from calling
  the server. Every request meets it except one that arrived on a remote IP address; a
  credential does not exempt a request. No CORS header is added.
- A ``POST`` under a Tool prefix (a Tool call, an unknown Tool name or any other route
  registered there), local or remote, must send ``Content-Type: application/json``, else it
  is refused with 415: a page cannot send that type cross-site without a preflight.

The checks run in that order and the first that fails answers; authentication runs later, in
the route. A request is exempt from all of them when its path is under ``/channels/`` and the
route that serves it is itself declared there: a channel verifies its own requests. Any other
route that also answers there (``/{agent}/run``, a catch-all, a mount at the root) is checked as
on every other path, and so is a path no route serves. Files of ``app.frontend`` count as the
latter: FastAPI keeps them outside the application's routes. The refusal record's grammar
(:func:`log_refusal`) is shared by every check of epic 0002. Not a public symbol.
"""

from __future__ import annotations

import ipaddress
import json
import logging
import re
import unicodedata
from collections.abc import Awaitable, Callable, Iterable, Iterator, MutableMapping
from typing import Any

import fastapi.routing
from starlette.datastructures import Headers
from starlette.routing import Match

from cantus.config import AuthMode, _Origin, _parse_origin
from cantus.serve.security import _credential_accepted, require_auth

Scope = MutableMapping[str, Any]
Message = MutableMapping[str, Any]
Receive = Callable[[], Awaitable[Message]]
Send = Callable[[Message], Awaitable[None]]
ASGIApp = Callable[[Scope, Receive, Send], Awaitable[None]]

REMOTE_DETAIL = "Remote access requires authentication"
HOST_DETAIL = "Host not allowed"
ORIGIN_DETAIL = "Origin not allowed"
MEDIA_TYPE_DETAIL = "Content-Type must be application/json"
UNGUARDED_PREFIX = "/channels/"
# A POST under these prefixes is a Tool call; the second is the v0.6 alias of the first.
JSON_ONLY_PREFIXES = ("/tools/", "/skills/")  # legacy-alias

_logger = logging.getLogger("cantus.serve")
_METHOD = re.compile(r"[A-Z]{1,20}")
_PORT = re.compile(r"[0-9]{1,5}")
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
    if unicodedata.category(char) in _ESCAPED_CATEGORIES or (char != " " and char.isspace()):
        return f"\\u{code:04x}" if code <= 0xFFFF else f"\\U{code:08x}"
    return char


class _Escaped(str):
    """Text that is already escaped and cut for a refusal record."""


def log_value(value: str, *, placeholder: str = "", header: bool = False) -> str:
    """Escape ``value`` and cut it to 200 characters without splitting an escape.

    Backslash, double quote, C0, DEL and C1 characters, line and paragraph separators, format
    characters and white space other than the ASCII space become visible text. A cut value
    ends in an ellipsis and is at most 200 characters long. ``placeholder`` is written
    unescaped in front of the value. For a ``header`` value a leading ``<`` becomes
    ``\\x3c``, so a request cannot imitate the ``<missing>`` and ``<duplicate:N>``
    placeholders.
    """
    # Each character becomes at least one, so the first 201 decide the whole result.
    units = [_escape_char(char) for char in value[: _MAX_VALUE + 1]]
    if header and value.startswith("<"):
        units[0] = "\\x3c"
    if placeholder:
        units.insert(0, placeholder)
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


def _header_values(scope: Scope, name: bytes) -> list[str]:
    """Every value of the request header ``name`` (lower case), decoded as Latin-1."""
    return [
        value.decode("latin-1")
        for key, value in scope.get("headers", [])
        if key.lower() == name
    ]


def header_log_value(scope: Scope, name: bytes) -> str:
    """A request header as a refusal record names it, escaped and cut.

    ``<missing>`` when the header is absent; ``<duplicate:N>`` followed by the first value
    when it appears N times; otherwise its value. A value that itself begins with ``<`` is
    written with ``\\x3c``. The name is matched in any case and header bytes are decoded as
    Latin-1.
    """
    values = _header_values(scope, name.lower())
    if not values:
        return _Escaped("<missing>")
    placeholder = f"<duplicate:{len(values)}>" if len(values) > 1 else ""
    return _Escaped(log_value(values[0], placeholder=placeholder, header=True))


def log_refusal(check: str, scope: Scope, fields: list[tuple[str, str]]) -> None:
    """Write the one WARNING record a refusal produces (shared grammar for every check)."""
    parts = [f'refused {check}: {log_method(scope)} "{log_value(str(scope.get("path", "")))}"']
    parts += [
        f'{name}="{value if isinstance(value, _Escaped) else log_value(value)}"'
        for name, value in fields
    ]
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


def _forwarding_text(scope: Scope) -> str:
    """The forwarding-header names as a refusal record writes them, or ``none``."""
    return ",".join(forwarding_header_names(scope)) or "none"


def remote_by_address(scope: Scope) -> bool:
    """True when the connection address is present and not a loopback address."""
    address = _connection_address(scope)
    return address is not None and not is_loopback_host(address[0])


def arrived_on_remote_ip(scope: Scope) -> bool:
    """True when the connection address is an IP literal that is neither loopback nor unspecified.

    Such a request skips the ``Host`` check outright, with or without a forwarding header.
    Every other remote request (remote only by a forwarding header, or with an address that
    is a name, a Unix-socket path, ``0.0.0.0`` or malformed) keeps it unless exempt: for the
    remote gate "not loopback" is the safe reading of an odd address, for the ``Host`` check
    it is not.
    """
    address = _connection_address(scope)
    if address is None or not isinstance(address[0], str):
        return False
    try:
        ip = ipaddress.ip_address(address[0].removeprefix("[").removesuffix("]"))
    except ValueError:
        return False
    # An IPv4-mapped literal is judged by its IPv4 address, whatever the Python version does.
    ip = getattr(ip, "ipv4_mapped", None) or ip
    return not ip.is_unspecified and not ip.is_loopback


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


def _first_match(routes: Iterable[Any], scope: Scope) -> Any:
    """The route of ``routes`` that routing would pick, or ``None``.

    As Starlette and FastAPI choose it: the first full match, else the first partial one (the
    path matches, the method does not). From 0.170 FastAPI prefers another partial match for a
    ``HEAD``: the first of its own routes that takes ``GET``. That one is picked here with every
    FastAPI. Before 0.170 the first partial match answers 405, unless its class has a ``handle()``
    of its own that does not look at the method.

    Routing asks the same matchers again afterwards, so a matcher must not have side effects.
    ``scope`` is a shallow copy they may write into.
    """
    partial = []
    for route in routes:
        match, _ = route.matches(scope)
        if match is Match.FULL:
            return route
        if match is Match.PARTIAL:
            partial.append(route)
    if scope["type"] == "http" and scope.get("method") == "HEAD":
        as_get = {**scope, "method": "GET"}
        for route in partial:
            if _can_answer_head_as_get(route) and route.matches(as_get)[0] is Match.FULL:
                return route
    return partial[0] if partial else None


def _can_answer_head_as_get(route: Any) -> bool:
    """Whether FastAPI may give ``route`` a ``HEAD`` that it does not take by itself.

    Only its own class of route and an included router, which has no ``path``. A listed route of
    an included router says as ``original_route`` what it was made from.
    """
    own = getattr(route, "original_route", route)
    return isinstance(own, fastapi.routing.APIRoute) or not hasattr(route, "path")


def _routes_of_included_router(route: Any) -> Iterator[Any]:
    """The routes behind an entry that has no ``path`` of its own, with their full paths.

    Newer FastAPI versions keep an included router as one such entry and list its routes with
    ``iter_route_contexts``; older ones copy the routes, so nothing needs listing. FastAPI
    0.137.0 to 0.143.0 cannot list all of them; the ones without a path end up checked.
    """
    listing = getattr(fastapi.routing, "iter_route_contexts", None)
    if listing is not None:
        yield from listing([route])


def _declared_under_channels(routes: Iterable[Any], scope: Scope) -> bool:
    """Whether the route that would serve the request is declared under ``/channels/``.

    The top-level routes are asked through their own ``matches``, as routing asks them; an
    included router that wins is opened to read the declared path. False when that path is
    unknown or no route matches. "No route" must stay False: files of ``app.frontend`` are
    served exactly then, whatever their path.

    What this cannot see: inside an included router the listing does not ask a ``matches`` that a
    route class, or a router nested in it, overrides. If such a matcher declines the request, it
    can be exempt although a wider route of the same router serves it. And for a ``HEAD``, a
    class whose ``matches`` hides from FastAPI that its route takes ``GET`` can be exempt although
    a later ``GET`` route serves it.
    """
    route = _first_match(routes, scope)
    if route is not None and not hasattr(route, "path"):
        route = _first_match(_routes_of_included_router(route), scope)
    path = getattr(route, "path", None)
    # A mount at /channels has the path "/channels" and serves everything below it.
    return isinstance(path, str) and f"{path}/".startswith(UNGUARDED_PREFIX)


# --- the Host check ---------------------------------------------------------------


def host_is_allowed(value: str, allowed: list[str]) -> bool:
    """True when a ``Host`` header value names ``localhost``, a loopback IP or an allowed host.

    The value is ``name``, ``name:port``, ``[v6]`` or ``[v6]:port``; a port is 1 to 5 digits
    and is otherwise ignored, and a zone identifier (``%eth0``) is refused. Names compare
    case-insensitively and IPv6 literals by address. Nothing is resolved through DNS.
    ``allowed`` holds lower-case ``allowed_hosts`` entries.
    """
    if value.startswith("["):
        literal, bracket, rest = value[1:].partition("]")
        if not bracket or "%" in literal:
            return False
        if rest and not (rest[0] == ":" and _PORT.fullmatch(rest[1:])):
            return False
        try:
            address = ipaddress.IPv6Address(literal)
        except ValueError:
            return False
        return is_loopback_host(literal) or address in _ipv6_entries(allowed)
    name, colon, port = value.partition(":")
    if colon and not _PORT.fullmatch(port):
        return False
    name = name.lower()
    if name == "localhost" or (_is_ipv4(name) and is_loopback_host(name)):
        return True
    return name in allowed


def _is_ipv4(name: str) -> bool:
    """True for a dotted-quad IPv4 literal."""
    try:
        ipaddress.IPv4Address(name)
    except ValueError:
        return False
    return True


def _ipv6_entries(allowed: list[str]) -> set[ipaddress.IPv6Address]:
    """The IPv6 addresses among ``allowed_hosts`` entries, written with or without brackets."""
    addresses = set()
    for entry in allowed:
        try:
            addresses.add(ipaddress.IPv6Address(entry.removeprefix("[").removesuffix("]")))
        except ValueError:
            continue
    return addresses


# --- the Origin check -------------------------------------------------------------


def is_own_origin(origin: _Origin, scope: Scope) -> bool:
    """True for ``http://<h>:<p>``: ``<h>`` a loopback name, ``<p>`` the connection's port.

    ``<h>`` is ``localhost`` or a loopback IP literal as the ``Host`` check reads one. There
    is no own origin when the connection address is absent or its port is not an integer.
    """
    address = _connection_address(scope)
    if address is None or not isinstance(address[1], int):
        return False
    if origin.scheme != "http" or origin.port != address[1]:
        return False
    # A parsed host is a name without ":" or an IPv6 address, so this reads it as
    # host_is_allowed reads the name in a Host header.
    return is_loopback_host(str(origin.host))


PAGE_ADVICE = (
    "a web page at this origin sent the request; if the page is yours, add its origin to "
    "allowed_origins (a page on another origin also needs CORS middleware of your own); "
    "otherwise nothing needs changing"
)
NO_ORIGIN_ADVICE = (
    "the page has no origin that allowed_origins can name; if it is yours, serve it over http "
    "and add that origin; otherwise nothing needs changing"
)
NOT_A_BROWSER_ADVICE = (
    "this is not an Origin a browser sends; a client of your own should send none"
)
_OTHER_SCHEME = re.compile(r"(?!https?://)[a-z][a-z0-9+.-]*://", re.IGNORECASE | re.ASCII)


def _origin_advice(scope: Scope) -> str:
    """The advice an ``origin`` record gives, by the kind of value that was refused."""
    values = _header_values(scope, b"origin")
    if len(values) == 1:
        if _parse_origin(values[0]) is not None:
            return PAGE_ADVICE
        if values[0].lower() == "null" or _OTHER_SCHEME.match(values[0]):
            return NO_ORIGIN_ADVICE
    return NOT_A_BROWSER_ADVICE


# --- JSON-only Tool calls ---------------------------------------------------------

MEDIA_TYPE_ADVICE = "send the header Content-Type: application/json; with curl, add it with -H"


def is_tool_call(scope: Scope) -> bool:
    """True for an HTTP ``POST`` whose path, ``root_path`` removed, is under a Tool prefix.

    That covers a call to a Tool, to a name no Tool has, and to any other ``POST`` route
    registered under the prefix.
    """
    return (
        scope["type"] == "http"
        and scope.get("method") == "POST"
        and app_path(scope).startswith(JSON_ONLY_PREFIXES)
    )


def sends_json(scope: Scope) -> bool:
    """True when the request has exactly one ``Content-Type`` and it is ``application/json``.

    The media type is the text before the first ``;``, with surrounding spaces and tabs
    removed, in any case; parameters are ignored. A browser page cannot send this type
    cross-site without a preflight.
    """
    values = _header_values(scope, b"content-type")
    if len(values) != 1:
        return False
    return values[0].partition(";")[0].strip(" \t").lower() == "application/json"


RELAY_ADVICE = (
    "this request came through a relay: send a credential, turning authentication on first "
    "if it is off; add the relay's host name to allowed_hosts only with authentication on"
)


def _local_advice(scope: Scope) -> str:
    """The advice a ``host`` record gives when no forwarding header is present.

    For a local request, and for a remote one whose connection address is not a remote IP.
    The URLs carry the connection's port when the address has one.
    """
    address = _connection_address(scope)
    port = "" if address is None or address[1] is None else f":{address[1]}"
    return (
        f"open http://localhost{port} or http://127.0.0.1{port}; "
        "a name of your own for this machine can go in allowed_hosts"
    )


# --- the guard ----------------------------------------------------------------------


class RemoteGateAtBuild:
    """What ``serve()`` decided at build time.

    Whether auth was attached, whether the opt-out was set, and the allowed host names and
    origins.
    """

    def __init__(
        self,
        *,
        auth_attached: bool,
        opt_out: bool,
        allowed_hosts: tuple[str, ...] = (),
        allowed_origins: tuple[str, ...] = (),
    ) -> None:
        """Record the build-time facts the remote gate and the Host and Origin checks depend on."""
        self.auth_attached = auth_attached
        self.opt_out = opt_out
        self.allowed_hosts = allowed_hosts
        self.allowed_origins = allowed_origins


_CLOSED_GATE = RemoteGateAtBuild(auth_attached=False, opt_out=False)


class RequestGuard:
    """ASGI layer inside the app ``serve()`` returns; runs before routing."""

    def __init__(self, app: ASGIApp, owner: Any) -> None:
        """Wrap ``app``, the middleware stack of ``owner`` (the application ``serve()`` returns).

        ``owner.state`` holds the settings and the build facts; ``owner.router`` and
        ``owner.dependency_overrides`` say which route serves a request and whether it demands a
        credential.
        """
        self._app = app
        self._owner = owner
        self._state = owner.state

    async def __call__(self, scope: Scope, receive: Receive, send: Send) -> None:
        """Apply the remote gate and the ``Host``, ``Origin`` and media-type checks, in that order.

        A remote request the gate does not let through gets 403. A local request must name
        an allowed host or gets 400; so must a remote request that did not arrive on a remote
        IP address (:func:`arrived_on_remote_ip`) and is not exempt. A request that did not
        arrive on a remote IP address and carries an ``Origin`` that is not allowed gets 403.
        A ``POST`` under a Tool prefix that is not ``application/json`` gets 415. The first check
        that fails writes one record and answers; what none refuses is passed on. A request
        that a route declared under ``/channels/`` serves (:meth:`_exempt`) meets none of them.
        """
        if scope["type"] not in ("http", "websocket") or self._exempt(scope):
            await self._app(scope, receive, send)
            return
        if is_remote(scope):
            if not self._remote_allowed():
                log_refusal(
                    "remote",
                    scope,
                    [("address", _address_text(scope)), ("forwarding", _forwarding_text(scope))],
                )
                await refuse(scope, receive, send, 403, REMOTE_DETAIL)
                return
            on_remote_ip = arrived_on_remote_ip(scope)
            origin_checked = not on_remote_ip
            host_checked = not on_remote_ip and not self._relayed_exempt(scope)
            advice = RELAY_ADVICE if remote_by_header(scope) else _local_advice(scope)
        else:
            host_checked = origin_checked = True
            advice = _local_advice(scope)
        if host_checked and not self._host_allowed(scope):
            log_refusal(
                "host",
                scope,
                [
                    ("host", header_log_value(scope, b"host")),
                    ("forwarding", _forwarding_text(scope)),
                    ("advice", advice),
                ],
            )
            await refuse(scope, receive, send, 400, HOST_DETAIL)
            return
        if origin_checked and not self._origin_allowed(scope):
            log_refusal(
                "origin",
                scope,
                [("origin", header_log_value(scope, b"origin")), ("advice", _origin_advice(scope))],
            )
            await refuse(scope, receive, send, 403, ORIGIN_DETAIL)
            return
        if is_tool_call(scope) and not sends_json(scope):
            log_refusal(
                "media-type",
                scope,
                [
                    ("content-type", header_log_value(scope, b"content-type")),
                    ("advice", MEDIA_TYPE_ADVICE),
                ],
            )
            await refuse(scope, receive, send, 415, MEDIA_TYPE_DETAIL)
            return
        await self._app(scope, receive, send)

    def _exempt(self, scope: Scope) -> bool:
        """Whether the request is served by a route declared under ``/channels/``.

        The path alone does not say so: ``/{agent}/run`` answers at ``/channels/run`` too. When
        a route's matcher raises, the request is checked. The lookup runs on a copy of the
        scope, for the reason :meth:`_route_demands_credential` gives.
        """
        if not app_path(scope).startswith(UNGUARDED_PREFIX):
            return False
        try:
            return _declared_under_channels(self._owner.router.routes, dict(scope))
        except Exception as error:
            # The checks may now refuse the request before routing would show this error. Only
            # the type is logged: the message can hold text from the request.
            _logger.debug("route lookup for a /channels/ path failed: %s", type(error).__name__)
            return False

    def _built(self) -> RemoteGateAtBuild:
        """The facts ``serve()`` recorded at build; a closed gate if it recorded none."""
        built: RemoteGateAtBuild = getattr(self._state, "remote_gate_at_build", _CLOSED_GATE)
        return built

    def _relayed_exempt(self, scope: Scope) -> bool:
        """Whether a remote request not arriving on a remote IP is exempt from the Host check.

        It is when it presents the credential ``require_auth`` would accept now, or when the
        route it reaches lists ``require_auth`` in its own dependencies. Never when the app
        was built without the auth dependencies: no route demands a credential then, even if
        ``auth_mode`` was switched on afterwards.
        """
        if not self._built().auth_attached:
            return False
        if _credential_accepted(self._state.settings, Headers(scope=scope)):
            return True
        return self._route_demands_credential(scope)

    def _route_demands_credential(self, scope: Scope) -> bool:
        """Whether the first route that fully matches lists ``require_auth`` as a dependency.

        Only for HTTP requests: ``require_auth`` cannot serve a WebSocket route. False for an
        unmatched path, a method mismatch, a mount and a route whose ``require_auth`` this
        lookup cannot see (declared as a parameter, or, on current FastAPI, on an included
        router), whenever ``require_auth`` is overridden, and when a route's matcher raises
        (this runs outside Starlette's error handling; the request is then ``Host``-checked).
        The lookup runs on a copy of the scope, because a route's matcher may write into the
        scope it is given (FastAPI's included router does) and the alias notice reads
        ``scope["route"]`` when the response starts.
        """
        if scope["type"] != "http" or require_auth in self._owner.dependency_overrides:
            return False
        probe = dict(scope)
        try:
            for route in self._owner.router.routes:
                match, _ = route.matches(probe)
                if match is Match.FULL:
                    dependencies = getattr(route, "dependencies", None) or []
                    return any(
                        getattr(dep, "dependency", None) is require_auth for dep in dependencies
                    )
        except Exception:
            # Not logged here: if the request passes the Host check, routing calls the same
            # matcher and the error surfaces there, inside Starlette's error handling.
            return False
        return False

    def _host_allowed(self, scope: Scope) -> bool:
        """Whether the request carries exactly one ``Host`` header naming an allowed host.

        An ``allowed_hosts`` entry counts only if it was there when ``serve()`` built the app
        and still is, so settings changed after build can only tighten the check.
        """
        values = _header_values(scope, b"host")
        if len(values) != 1:
            return False
        current = self._state.settings.allowed_hosts
        still_listed = (
            {entry.lower() for entry in current if isinstance(entry, str)}
            if isinstance(current, (list, tuple))
            else set()
        )
        allowed = [entry for entry in self._built().allowed_hosts if entry in still_listed]
        return host_is_allowed(values[0], allowed)

    def _origin_allowed(self, scope: Scope) -> bool:
        """Whether the request carries no ``Origin`` header, or exactly one that is allowed.

        Allowed are the server's own origins (:func:`is_own_origin`) and ``allowed_origins``
        entries. An entry counts only if it was there when ``serve()`` built the app and
        still is, so settings changed after build can only tighten the check. Origins are
        compared, not spellings, and a current value that is not a list, or a current entry
        that is not a valid origin, counts as absent.
        """
        values = _header_values(scope, b"origin")
        if not values:
            return True
        if len(values) != 1:
            return False
        origin = _parse_origin(values[0])
        if origin is None:
            return False
        if is_own_origin(origin, scope):
            return True
        built = {_parse_origin(entry) for entry in self._built().allowed_origins}
        current = getattr(self._state.settings, "allowed_origins", None)
        if not isinstance(current, (list, tuple)):
            return False
        # An entry that is no origin parses to None, which no request's origin equals.
        return origin in built and origin in {_parse_origin(entry) for entry in current}

    def _remote_allowed(self) -> bool:
        """Whether the remote gate lets a remote request on to routing.

        With the auth dependencies attached at build, it does while ``auth_mode`` is still
        on. Without them, it does only when the opt-out was in force at build and still is.
        Settings changed after build can therefore only make the gate stricter.
        """
        settings = self._state.settings
        built = self._built()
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
