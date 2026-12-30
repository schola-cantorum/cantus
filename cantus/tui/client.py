"""cantus.tui.client — the read-only HTTP data layer for the TUI.

``IntrospectionClient`` polls a running ``cantus serve`` over HTTP using
only GET requests against the ``/introspection`` roll-up, ``/health``, and
per-run ``/introspection/workflows/{run_id}`` endpoints. Connection failures and
timeouts become a :class:`FetchResult` with an error rather than a raised
exception, so the TUI can degrade gracefully when the server is unreachable. An
answer other than 200 is an error too, with its status and the reason the server
gave; a redirect is one of those, and is never followed. A call raises only what
nobody foresaw, such as what the package ``socksio`` raises when a SOCKS proxy breaks off or answers nonsense.

An ``Exception`` leaves this module without the token, the login of the URL and that of a proxy:
it is a new one of the same type, or of the nearest base type that can be made again, and says why
a setting cannot be used, or only the type, the number of the system if there is one, and the places
in the code. The message, the attributes and the chain of the first one are gone. When even that
cannot be made, a ``RuntimeError`` with a fixed text leaves. Any other ``BaseException`` leaves as
it is.

No more than 1 MiB of an answer's body is taken, and no compressed answer, because a small
one can unpack to hundreds of megabytes.

One deadline covers a whole request, from the call to the last byte. Every request has a
connection of its own, which is closed when the request ends, early or not. TLS is worked on in threads,
so that no server or proxy can hold the event loop with it; one that nobody waits for any more can go on
for a while, also after ``aclose()``.

A server on this computer, ``localhost`` or a loopback address, is asked directly: no proxy setting is read for it.
``localhost`` is 127.0.0.1. Only while every attempt of a client there was refused does it ask [::1], where any
other program could wait; once 127.0.0.1 has accepted a connection, or an attempt there has failed in another way
or met the deadline, that client never does. An attempt whose request the caller cancelled decides nothing.

A token is refused when the client is made, before anything is looked up or sent, when the URL is an ``http`` one of
another computer (unless the caller allows it), has another scheme, or has a login beside a bearer token.

Auth credentials are read from the environment (never from disk or the CLI) when a client is made,
and sent as a header with every request. The client keeps them where nothing that prints it shows them.

A server can send the token back. In ``FetchResult.error`` it is ``***`` then, if it has 8 characters or more and comes
back whole; ``FetchResult.data`` is what the server sent.
"""

from __future__ import annotations

import asyncio
import ipaddress
import json
import math
import os
import re
import ssl
import sys
from collections.abc import Callable
from contextlib import aclosing, suppress
from dataclasses import dataclass
from http.cookiejar import CookieJar, DefaultCookiePolicy
from traceback import walk_tb
from typing import Any
from urllib.parse import quote

import anyio
import httpcore
import httpx

from cantus.tui._framing import Framing, look_at_what_it_reads, refuse_http_2
from cantus.tui._text import MASK, Mask, escape
from cantus.tui._tls import Threads

BEARER_TOKEN_ENV = "CANTUS_SERVE_BEARER_TOKEN"
API_KEY_ENV = "CANTUS_SERVE_API_KEY"

# The ``error`` of a workflow fetch that was not sent, because its id cannot be in a URL.
INVALID_RUN_ID = "invalid run id"

# The ``error`` of a request that had been sent and had no whole answer at its deadline.
TIMED_OUT = "timed out"

# The ``error`` of an answer whose body has more than ``_BODY_LIMIT`` bytes.
TOO_LARGE = "response too large"

# The ``error`` of an answer with a ``Content-Encoding`` other than ``identity``.
COMPRESSED = "compressed response"

# The most bytes of a body that are taken.
_BODY_LIMIT = 1024 * 1024

# The ``error`` of a request that was under way, or asked for, when the client was closed.
_CLOSED = "client closed"
_UNCHECKED = "the answer could not be checked"

# What ``localhost`` means here, in this order.
_FIRST, _OTHER = "127.0.0.1", "::1"

# The variable with the token of each mode that has one.
_TOKENS = {"bearer": BEARER_TOKEN_ENV, "api-key": API_KEY_ENV}

# Why a client cannot be made. Such an exception says one of these lines and nothing else. One that begins with ``url``
# gets the two dashes of the option where it is printed.
_NO_TOKEN = {
    mode: f"{variable} holds a character that cannot be sent in an HTTP header" for mode, variable in _TOKENS.items()
}
_NO_URL = "url is not an address that can be used; check the host and the port"
_NO_PROXY = (
    "the proxy settings cannot be used; check HTTP_PROXY, HTTPS_PROXY, ALL_PROXY and NO_PROXY, "
    "also in lower case, and the proxy settings of the system"
)
_NO_CERTIFICATES = "the certificates cannot be loaded; check SSL_CERT_FILE and SSL_CERT_DIR"
_NO_MODE = 'auth_mode has to be "none", "bearer" or "api-key"'
_NO_BOOL = "allow_token_over_http has to be True or False"
_SCHEME = "url has to begin with http:// or https:// when a token is used"
_LOGIN = (
    "url holds a user name or password, which is sent in the same header as the bearer token and would replace it; "
    "take it out of the address, or use api-key at the server and here"
)
_PLAIN = (
    "a token is not sent over http:// to another computer, because others on the way can read it; for a server on this "
    "computer use http://127.0.0.1 and its port, else https://, or accept that with --allow-token-over-http "
    "(in Python: allow_token_over_http=True)"
)
_REASONS = frozenset({_NO_MODE, _NO_BOOL, _SCHEME, _LOGIN, _PLAIN, *_NO_TOKEN.values(), _NO_URL, _NO_PROXY, _NO_CERTIFICATES})

# What an exception says when its replacement could not be made.
_NOT_DESCRIBED = "a failure that could not be described"

# How much of an exception group is told: levels of groups, and members of each.
_DEPTH, _MEMBERS = 3, 5

# How long ``aclose`` waits for requests to end; ending one takes milliseconds.
_CLOSING_LIMIT = 0.5

# A refusal's ``detail`` is cut to this many characters on screen, so that one refusal does not
# push the rest of the Health pane out of view.
_DETAIL_LIMIT = 120

# The most characters of a library's message in ``error``; it can hold what the server sent.
_MESSAGE_LIMIT = 500


@dataclass(frozen=True)
class FetchResult:
    """Outcome of one introspection fetch.

    - ``ok=True, data=<json>``: the request reached the server and returned 200.
    - ``ok=True, data=None``: workflow fetch reached the server but the run has
      no recorded trace (HTTP 404) — a normal "nothing to show" case.
    - ``ok=False, error=<msg>``, one of:

      - ``<exception>: <message>``: mostly that no connection was made, by the deadline
        (``ConnectTimeout``) or at all (such as ``ConnectError``), or that it broke;
      - :data:`TIMED_OUT`: the request was sent, and the whole answer had not come by the deadline;
      - :data:`TOO_LARGE` and :data:`COMPRESSED`, whatever the status is;
      - ``HTTP <status>``, with the answer's ``detail`` when it has one;
      - ``invalid JSON``, :data:`INVALID_RUN_ID`, or ``client closed`` after ``aclose()``.

    ``status`` is the HTTP status of the answer, also when its body was not taken; None when there
    was no answer, and when the answer was not received whole after a status: the time ran out, the
    connection failed, the rest was not proper HTTP or was refused for its framing, or the client
    was closed. Text from the server in ``error`` has its control and format characters escaped, and ``***`` in place
    of the client's token. ``data`` is as it came, the token included.
    """

    ok: bool
    data: Any | None = None
    error: str | None = None
    status: int | None = None


def _masked(url: str) -> str:
    """``url`` with ``***`` for its user name and password. It need not be a URL that can be used.

    A password can have a ``/``, so everything up to the last ``@`` counts as the login. What stands before
    ``://`` can be the user name, so only the two schemes that can be used are kept.
    """
    return re.sub(r"^(https?://)?.*@", rf"\1{MASK}@", url, flags=re.DOTALL | re.IGNORECASE | re.ASCII)


def _of_type(cls: type[BaseException], text: str, members: list[Exception]) -> Exception:
    """A new exception of this type that holds nothing but ``text``, and ``members`` if it is a group.

    Its type is the nearest base type when this one cannot be made that way or does not show the text.
    """
    for base in cls.__mro__:
        if not issubclass(base, Exception):
            continue
        with suppress(Exception):
            if members:
                group = base.__new__(base, text, members)
                if str(group).startswith(text):  # any other type takes both as arguments
                    return group
            exc = base.__new__(base)
            exc.args = (text,)
            if isinstance(exc, ssl.SSLError):
                exc.strerror = text  # without it ``str`` shows a tuple
            if str(exc) in (text, repr(text)):  # a KeyError shows the ``repr``
                return exc
    return RuntimeError(text)


def _described(exc: BaseException, depth: int) -> tuple[str, list[Exception]]:
    """The type of ``exc``, its number if the system gave one, and the places it was raised through.

    For a group also the same of its members, and the members made again.
    """
    number = exc.errno if isinstance(exc, OSError) else None
    places = [f"{frame.f_globals.get('__name__')}:{line}" for frame, line in walk_tb(exc.__traceback__)]
    text = type(exc).__name__ + (f" {number}" if type(number) is int else "")
    text += f" at {' > '.join(places)}" if places else ""
    inside = getattr(exc, "exceptions", None)
    if not isinstance(inside, tuple) or not inside:
        return text, []
    if depth == 0:  # no group any more, because none can be without members
        return f"{text} [{len(inside)} not shown]", []
    told, members = [], []
    for one in inside[:_MEMBERS]:
        said, its_members = _described(one, depth - 1)
        told.append(said)
        members.append(_of_type(type(one), said, its_members))
    if len(inside) > _MEMBERS:
        told.append(f"{len(inside) - _MEMBERS} not shown")
    return f"{text} [{'; '.join(told)}]", members


def _without_values(exc: Exception, reason: str | None) -> Exception:
    """What leaves this module in place of ``exc``: the same type, with ``reason`` or where it was raised.

    Its message, its attributes, the exceptions chained to it and the variables of its frames can hold
    the token or the password of a proxy. The app's report of a crash has all of that but the attributes and the
    variables, and other tools print those too: Textual by itself, a notebook, a tracker of errors.

    Both callers have to do the same around it: call it outside of ``except``, because what is raised
    there is chained to ``exc``; guarded, so that they are safe whatever goes wrong in here; and delete
    their own ``exc`` before they raise, because such a tool shows that variable too. Those lines are
    written twice on purpose: the frame of a function that raised for them would show ``exc`` again.
    """
    text, members = (reason, []) if reason else _described(exc, _DEPTH)
    return _of_type(type(exc), text, members)


class _Credential:
    """The token of a client, in the header that carries it. What prints a client or its attributes does not show it.

    It is read from the environment once, when this is made: ``ValueError`` when it cannot be sent. It has to be
    printable ASCII without a space at an end; with ``bearer`` a space at its start is accepted, because there it is
    not at an end of the header. In mode ``none``, and when the variable is unset or empty, there is no header, so a
    missing credential surfaces as a server-side 401 rather than a malformed ``Bearer None``.
    """

    __slots__ = ("headers", "mask")

    def __init__(self, auth_mode: str) -> None:
        token = os.environ.get(_TOKENS[auth_mode], "") if auth_mode in _TOKENS else ""
        stripped = token.rstrip() if auth_mode == "bearer" else token.strip()
        if not (token.isascii() and token.isprintable() and token == stripped):
            raise ValueError
        name, value = ("Authorization", f"Bearer {token}") if auth_mode == "bearer" else ("X-API-Key", token)
        self.mask = Mask(token)
        # A function, because its ``repr`` shows nothing of what it returns.
        self.headers: Callable[[], dict[str, str]] = lambda: {name: value} if token else {}


def _raise_if(wrong: bool) -> None:
    if wrong:
        raise ValueError


def _is_this_machine(host: str) -> bool:
    """Whether ``host``, as httpx looks it up, is this computer: ``localhost`` or a loopback address.

    The rule of ``cantus serve``, written again because that module needs the ``serve`` extra. One difference: an
    address with a zone is another computer. No name is looked up, because the answer can change.
    """
    if host == "localhost":
        return True
    try:
        address = ipaddress.ip_address(host)
    except ValueError:
        return False
    return "%" not in host and (getattr(address, "ipv4_mapped", None) or address).is_loopback


def _refused(exc: BaseException | None) -> bool:
    """Whether the system refused the connection. One that was made and cut off looks different.

    ``__context__`` is not looked at: that can be an exception which the caller is handling.
    """
    while exc is not None and not isinstance(exc, ConnectionRefusedError):
        exc = exc.__cause__
    return exc is not None


def _detail(body: bytes, mask: Mask) -> str:
    """``": <detail>"`` from a refusal's JSON body, or nothing when it has no text detail."""
    try:
        data = json.loads(body)
    except (ValueError, RecursionError):
        return ""
    detail = data.get("detail") if isinstance(data, dict) else None
    if not isinstance(detail, str):
        return ""
    return f": {escape(mask.start(detail, _DETAIL_LIMIT), _DETAIL_LIMIT)}"


async def _drop_location(resp: httpx.Response) -> None:
    """Make a redirect an answer like any other.

    httpx builds the next request of a redirect even when it is not to follow it, and there is no
    end to what an odd ``Location`` raises there.
    """
    resp.headers.pop("Location", None)


def _looked_at(stream: Any, threads: Threads) -> Framing:
    """:func:`look_at_what_it_reads`, and TLS on it works in threads; a stream without either is a failed connection."""
    try:
        threads.take_over(stream)
        return look_at_what_it_reads(stream)
    except (AttributeError, TypeError) as exc:  # another httpcore, whose streams have other parts
        raise httpcore.LocalProtocolError(_UNCHECKED) from exc


def _guard_sending(stream: Any, forbidden: Callable[[], bool]) -> None:
    """Ask ``forbidden`` before each write on ``stream``, a new connection of httpcore, those of TLS included.

    When it says yes, the write fails with a ``ConnectError``.
    """
    try:
        send = stream._stream.send

        async def checked(item: bytes) -> None:
            if forbidden():
                raise httpcore.ConnectError("127.0.0.1 did not refuse another request, so [::1] gets nothing more")
            await send(item)

        stream._stream.send = checked
    except AttributeError as exc:  # another httpcore, whose streams have other parts
        raise httpcore.LocalProtocolError(_UNCHECKED) from exc


async def _body(resp: httpx.Response) -> bytes | str:
    """The body, or the reason why it is not taken. The length that the server declares is not used."""
    codings = resp.headers.get_list("Content-Encoding", split_commas=True)
    if any(coding.lower() not in ("", "identity") for coding in codings):
        return COMPRESSED
    body = bytearray()
    async for piece in resp.aiter_raw():
        body += piece
        if len(body) > _BODY_LIMIT:
            return TOO_LARGE
    return bytes(body)


class IntrospectionClient:
    """Async HTTP client for the cantus serve read-only introspection layer.

    Args:
        url: Base URL of the server. ``localhost`` is 127.0.0.1, and [::1] only while every attempt of this
            client there was refused. On Windows a refusal takes 2 s, so write the address that you mean.
        auth_mode: ``"none"``, ``"bearer"`` or ``"api-key"``. The token is read from the
            environment now and kept, "no token" included: for a new token make a new client.
            The proxy settings are read at every request to another computer, and never for this one.
        timeout: Seconds that each request has in all, connecting included.
        allow_token_over_http: With True the token is also sent over ``http`` to another computer. Whoever is on the
            way there, a proxy included, can read it. Not needed for this computer or over ``https``.

    Over ``https``, or through an ``https://`` proxy, a request that was given up can leave a daemon thread
    at work for a moment, also after ``aclose()``. A program that ends just then can in rare cases crash.

    With an ``http`` or ``https`` URL of this computer none of the exceptions below is raised because of a proxy.

    Raises:
        ValueError: ``auth_mode`` is none of the three; ``allow_token_over_http`` is no ``bool``;
            ``timeout`` is not a finite int or float above 0; the token of the mode cannot
            be sent; ``url`` has a host or a character that cannot be encoded; or a proxy setting cannot be
            used. When there is a token, also: ``url`` has another scheme than ``http`` and ``https``, or none; it
            has a user name or password and the mode is ``"bearer"``; or it is an ``http`` URL of another computer and
            ``allow_token_over_http`` is not True. A URL without a host, such as ``http:/127.0.0.1``, is accepted, and
            every request with a token fails.
        httpx.InvalidURL: ``url`` cannot be parsed or its port is out of range, or the URL of a
            proxy cannot be parsed.
        ImportError: A SOCKS proxy is set, and the package httpx needs for it is missing.
        OSError: The certificates that ``SSL_CERT_FILE`` names cannot be loaded. A mistake in
            ``SSL_CERT_DIR`` raises nothing here; a request to an ``https`` server can fail later.
        RuntimeError: Something else failed, and what it was could not be told.
    """

    def __init__(
        self,
        url: str,
        *,
        auth_mode: str = "none",
        timeout: float = 5.0,
        allow_token_over_http: bool = False,
    ) -> None:
        # First of all, because some tools show the variables of this frame.
        self._base_url = url
        del url
        self._base_url = self._base_url.rstrip("/")
        self._auth_mode = auth_mode
        if auth_mode not in ("none", *_TOKENS):
            raise ValueError(_NO_MODE)
        if not isinstance(allow_token_over_http, bool):
            raise ValueError(_NO_BOOL)
        # The upper bound refuses infinity and an int too large for a clock; nan fails both.
        if (
            isinstance(timeout, bool)
            or not isinstance(timeout, (int, float))
            or not 0 < timeout <= sys.float_info.max
        ):
            raise ValueError("timeout has to be a finite number of seconds above 0")
        self._timeout = timeout
        self._running: dict[asyncio.Task[FetchResult], anyio.CancelScope] = {}
        self._closed = False
        # With ``localhost``: an attempt at 127.0.0.1 has ended otherwise than refused, so [::1] is not asked any more.
        # Else a program that waits there would get the token whenever the server restarts. A request that its caller
        # cancelled does not count.
        self._first_only = False
        self._threads = Threads()
        # What is found to be unusable fails here, not at the first request. The step that fails tells why:
        # the text of an exception can hold a secret, and its type does not say what setting it was.
        objections: set[str] = set()  # to sending the token to this URL; the caller can allow the last one
        steps: tuple[tuple[Callable[[], object], tuple[type[Exception], ...], str | None], ...] = (
            (self._read_token, (ValueError,), _NO_TOKEN.get(auth_mode)),
            (self._load_certificates, (OSError,), _NO_CERTIFICATES),
            (lambda: objections.update(self._try_url()), (httpx.InvalidURL, ValueError), _NO_URL),
            (lambda: _raise_if(_SCHEME in objections), (ValueError,), _SCHEME),
            (lambda: _raise_if(_LOGIN in objections), (ValueError,), _LOGIN),
            (lambda: _raise_if(_PLAIN in objections and not allow_token_over_http), (ValueError,), _PLAIN),
            (self._http, (httpx.InvalidURL, ValueError, ImportError), _NO_PROXY),  # the URL was good
        )
        for step, expected, reason in steps:
            failed: Exception | None = None
            try:
                step()
            except Exception as exc:
                failed = exc
            if failed is not None:
                clean: Exception | None = None
                with suppress(Exception):
                    clean = _without_values(failed, reason if isinstance(failed, expected) else None)
                del failed
                raise RuntimeError(_NOT_DESCRIBED) if clean is None else clean

    def _read_token(self) -> None:
        self._credential = _Credential(self._auth_mode)

    def _load_certificates(self) -> None:
        self._ssl = httpx.create_ssl_context()  # shared, because it is slow

    def _try_url(self) -> set[str]:
        """Raise when the URL cannot be used, whatever the environment says. Nothing is sent.

        And note what kind of host it has, which ``_http`` and a request go by later. Returns the objections to sending
        the token to it; none without a token.
        """
        # Building a request also decodes a host that begins with ``xn--``, which the client alone does not.
        url = self._http(trust_env=False).build_request("GET", "/health").url
        if not 0 <= (url.port or 0) <= 65535:
            raise httpx.InvalidURL("")
        web = url.scheme in ("http", "https")
        # Not ``url.host``: there a name that begins with ``xn--`` is decoded, and with an old version of the package
        # idna it can read as 127.0.0.1. The raw one is what is looked up.
        host = url.raw_host.decode("ascii")
        self._nowhere = web and not host and bool(self._credential.headers())
        # No proxy setting is asked for then, so a broken one does not matter, and no proxy gets the token.
        self._direct = self._nowhere or (web and _is_this_machine(host))
        self._localhost = web and host == "localhost"
        if not self._credential.headers():
            return set()
        login = self._auth_mode == "bearer" and bool(url.username or url.password)
        wrong = {_SCHEME: not web, _LOGIN: login, _PLAIN: url.scheme == "http" and not self._direct}
        return {reason for reason, is_so in wrong.items() if is_so}

    def _http(self, *, trust_env: bool = True) -> httpx.AsyncClient:
        """An HTTP client for one request.

        httpcore keeps a place in its pool for a request that ended between a proxy's ``CONNECT``
        and the end of the TLS handshake. With a pool of its own no request can take another's.
        """
        return httpx.AsyncClient(
            base_url=self._base_url,
            headers={"Accept-Encoding": "identity", **self._credential.headers()},
            # Refuses every cookie; without both protocols none is even parsed, which can be slow.
            cookies=CookieJar(DefaultCookiePolicy(netscape=False, rfc2965=False)),
            event_hooks={"response": [_drop_location]},
            timeout=None,
            verify=self._ssl,
            trust_env=trust_env and not self._direct,
        )

    async def _get(self, path: str) -> FetchResult:
        """Run one request and wait until its connection is closed.

        The request has a task of its own, and only ``scope`` cancels it: at the deadline, from
        here, or from :meth:`aclose`. The caller's cancellation arrives here and is raised again.
        In one task Python 3.10 cannot tell it from the deadline's, and would lose it.
        """
        if self._closed:
            return FetchResult(ok=False, error=_CLOSED)
        scope = anyio.CancelScope(deadline=anyio.current_time() + self._timeout)
        task = asyncio.create_task(self._fetch(path, scope))
        self._running[task] = scope
        task.add_done_callback(self._running.pop)
        try:
            await asyncio.wait({task})
        except asyncio.CancelledError:
            if not scope.cancel_called:
                scope.deadline = math.inf  # it is not the deadline that ends it
            scope.cancel()
            # Raised again below. A second one must not end the wait for the connection to close.
            while not task.done():
                with suppress(asyncio.CancelledError):
                    await asyncio.wait({task})
            if not task.cancelled():
                task.exception()  # nobody will ask for it, and asyncio would print that
            raise
        return task.result()

    async def _fetch(self, path: str, scope: anyio.CancelScope) -> FetchResult:
        """:meth:`_exchange`, whose exceptions leave here without their values."""
        try:
            return await self._exchange(path, scope)
        except Exception as exc:
            failed = exc
        clean: Exception | None = None
        with suppress(Exception):
            clean = _without_values(failed, None)
        del failed
        raise RuntimeError(_NOT_DESCRIBED) if clean is None else clean

    async def _exchange(self, path: str, scope: anyio.CancelScope) -> FetchResult:
        connected = False
        stream: Any = None
        framing: Framing | None = None
        tls = False
        asked = ""  # the address for ``localhost`` that this request is at
        refused = False  # by 127.0.0.1

        async def trace(name: str, info: dict[str, Any]) -> None:
            nonlocal connected, stream, framing, tls, refused
            if name.endswith("connect_tcp.complete"):
                stream = info["return_value"]
                self._first_only = self._first_only or asked == _FIRST
                framing = _looked_at(stream, self._threads)
                if asked == _OTHER:
                    _guard_sending(stream, lambda: self._first_only)
            elif name.endswith("connect_tcp.failed") and asked == _FIRST:
                failed = info["exception"]
                if isinstance(failed, Exception):
                    refused = _refused(failed)
                    decided = not refused
                else:  # cancelled, by the deadline or by the caller
                    decided = anyio.current_time() >= scope.deadline
                self._first_only = self._first_only or decided
            elif name.endswith("start_tls.complete"):
                refuse_http_2(info["return_value"])
                framing, tls = _looked_at(info["return_value"], self._threads), True
            elif name.endswith("send_request_headers.started"):
                request = info["request"]
                if framing is None or (request.url.scheme == b"https" and not tls):
                    # This httpcore calls the events above by other names.
                    raise httpcore.LocalProtocolError(_UNCHECKED)
                framing.restart()
                tls = False  # behind a proxy there is another TLS to come
                connected = request.method != b"CONNECT"  # that one is the proxy's

        if self._nowhere:
            return FetchResult(ok=False, error="ConnectError: the URL has no host")
        try:
            http = self._http()
        except (ImportError, ValueError, httpx.InvalidURL):
            # It worked when this object was made, so the proxy settings have changed: on Windows
            # and macOS they can while the TUI runs. The message of the exception is left out,
            # because it can hold a proxy's password.
            return FetchResult(ok=False, error="ConnectError: the proxy settings cannot be used")

        status: int | None = None
        body: bytes | str | None = None
        try:
            with scope:
                async with http:
                    for asked in (_FIRST, _OTHER) if self._localhost else ("",):
                        request = http.build_request("GET", path, extensions={"trace": trace})
                        if asked:
                            # Only the address changes: the ``Host`` header has been made, and TLS asks for this name.
                            request.extensions["sni_hostname"] = "localhost"
                            request.url = request.url.copy_with(host=asked)
                        try:
                            answer = await http.send(request, stream=True)
                            break
                        except httpx.ConnectError:
                            if asked != _FIRST or self._first_only or not refused:
                                raise
                    async with aclosing(answer) as resp:
                        # Only what httpcore read has a stream; a mocked transport's answer has none. The
                        # request is out by now, but an answer past the check is not taken.
                        if "network_stream" in resp.extensions and not (framing and framing.seen):
                            raise httpx.LocalProtocolError(_UNCHECKED)
                        status, body = resp.status_code, await _body(resp)
        except httpx.UnsupportedProtocol:
            # Its message has what stands before the first colon, which can be a user name.
            wrong = "UnsupportedProtocol: the URL has to begin with http:// or https://"
            return FetchResult(ok=False, error=wrong)
        except (httpx.HTTPError, ssl.SSLError) as exc:
            # httpx has an error of its own for TLS that fails in the handshake, but not later.
            said = self._credential.mask.everywhere(str(exc))
            return FetchResult(ok=False, error=escape(f"{type(exc).__name__}: {said}", _MESSAGE_LIMIT))
        finally:
            if stream is not None:  # httpcore forgets the one of a cancelled TLS handshake
                await stream.aclose()
        if body is None and self._closed:
            return FetchResult(ok=False, error=_CLOSED)
        if body is None and connected:
            return FetchResult(ok=False, error=TIMED_OUT)
        if body is None:
            late = f"ConnectTimeout: not connected within {self._timeout:g} s"
            return FetchResult(ok=False, error=late)
        if isinstance(body, str):
            return FetchResult(ok=False, error=body, status=status)
        if status != 200:
            return FetchResult(ok=False, error=f"HTTP {status}{_detail(body, self._credential.mask)}", status=status)
        try:
            return FetchResult(ok=True, data=json.loads(body), status=status)
        except (ValueError, RecursionError):  # not JSON, or nested too deeply to read
            return FetchResult(ok=False, error="invalid JSON", status=status)

    async def snapshot(self) -> FetchResult:
        """GET ``/introspection`` — the roll-up of sessions/queues/permissions."""
        return await self._get("/introspection")

    async def health(self) -> FetchResult:
        """GET ``/health`` — liveness plus the reported cantus version."""
        return await self._get("/health")

    async def workflow(self, run_id: str) -> FetchResult:
        """GET ``/introspection/workflows/{run_id}``; 404 maps to ok/data=None.

        A 404 that is too large or compressed is an error like any other such answer.

        The id is percent-encoded into one path segment. For an id that cannot be one, nothing
        is sent and ``error`` is :data:`INVALID_RUN_ID`.
        """
        if not run_id:  # the path of the collection, not of a run
            return FetchResult(ok=False, error=INVALID_RUN_ID)
        try:
            # One path segment whatever the server called the run. quote() leaves dots alone,
            # and ".." would climb out of the segment.
            segment = quote(run_id, safe="").replace(".", "%2E")
        except UnicodeEncodeError:  # a lone surrogate
            return FetchResult(ok=False, error=INVALID_RUN_ID)
        try:
            result = await self._get(f"/introspection/workflows/{segment}")
        except httpx.InvalidURL:  # far too long
            return FetchResult(ok=False, error=INVALID_RUN_ID)
        if result.status == 404 and result.error not in (TOO_LARGE, COMPRESSED):
            return FetchResult(ok=True, data=None, status=404)
        return result

    async def aclose(self) -> None:
        """End every request under way and close its connection; refuse later ones.

        Waits half a second at most.
        """
        self._closed = True
        for scope in self._running.values():
            scope.cancel()
        if self._running:
            await asyncio.wait(set(self._running), timeout=_CLOSING_LIMIT)

    def __repr__(self) -> str:
        # Without the token and the login of the URL: some tools show this text in a traceback.
        return (
            f"IntrospectionClient(url={_masked(self._base_url)!r}, "
            f"auth_mode={self._auth_mode!r})"
        )


__all__ = [
    "IntrospectionClient",
    "FetchResult",
    "BEARER_TOKEN_ENV",
    "API_KEY_ENV",
    "INVALID_RUN_ID",
    "TIMED_OUT",
    "TOO_LARGE",
    "COMPRESSED",
]
