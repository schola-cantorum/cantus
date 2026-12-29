"""No exception that leaves the client shows the token, or the login of the URL or of a proxy (T-0054).

The numbers are the rows of ``reports/T-0054/test-plan.md``.
"""

from __future__ import annotations

import asyncio
import base64
import os
import re
import ssl
import sys
from collections.abc import Callable
from pathlib import Path
from types import SimpleNamespace
from typing import Any

import httpx
import pytest

pytest.importorskip("textual")

from httpcore._async import http11, http_proxy
from httpcore._backends.anyio import AnyIOStream
from httpcore._backends.auto import AutoBackend

from cantus.tui import client as module
from cantus.tui.app import CantusTUI
from cantus.tui.client import IntrospectionClient
from tests.tui import loopback
from tests.tui.held import EVERY, HeldClient
from tests.tui.leaks import ALL_MODES, MODES, VARIABLES, Secrets, linked, shown

NOT_DESCRIBED = "a failure that could not be described"


def raises(error: BaseException) -> Callable[..., Any]:
    def fails(*args: Any, **kwargs: Any) -> None:
        raise error

    return fails


def plain(secrets: Secrets) -> Exception:
    return MemoryError("made by the test")


def carrying(secrets: Secrets) -> Exception:
    return secrets.carried_by(LookupError(secrets.token, secrets.user, secrets.password))


def left(make: Callable[[], Any]) -> BaseException:
    """The exception that leaves ``make``."""
    with pytest.raises(BaseException) as caught:
        make()
    return caught.value


# The controls: without the replacement the same helpers find what they look for.


def test_every_form_of_a_secret_is_found() -> None:
    s = Secrets()
    assert s.found(f"{s.token[:4]}│\n│ {s.token[4:]}") == {"token"}, "over two lines of a box"
    assert s.found(s.login) == {"user", "password"}, "encoded, as in a URL"
    assert s.found(s.halves[0]) == s.found(s.halves[1]) == {"password"}
    for login in (f"{s.user}:{s.password}", f"{s.user}:"):
        assert s.found(base64.b64encode(login.encode()).decode()) == {"login"}
    assert s.found(repr(Secrets())) == set()


def switched_off(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(module, "_without_values", lambda exc, reason: exc)


@pytest.mark.parametrize("mode", MODES)
@pytest.mark.parametrize("place", ["constructor", "request"])
def test_without_the_replacement_the_frames_show_the_secrets(
    place: str, mode: str, monkeypatch: pytest.MonkeyPatch
) -> None:
    """The exception itself has none, so this is what the library's frames hold."""
    switched_off(monkeypatch)
    secrets = Secrets().set(monkeypatch)
    wanted = {"token", "user", "password"}
    if place == "request":
        login = mode != "bearer"  # beside a bearer token it is refused (T-0087)
        wanted = wanted if login else {"token"}
        client = built(secrets, mode, login)
        break_point(monkeypatch, "the HTTP client", plain(secrets))
        raised = left(lambda: asyncio.run(client.snapshot()))
    else:
        break_http(monkeypatch, plain(secrets))
        raised = left(lambda: built(secrets, mode))
    assert secrets.found(shown(raised)) >= wanted


@pytest.mark.parametrize("place", ["constructor", "request"])
def test_without_the_replacement_an_exception_shows_what_it_carries(
    place: str, monkeypatch: pytest.MonkeyPatch
) -> None:
    switched_off(monkeypatch)
    secrets = Secrets()
    for error in (carrying(secrets), secrets.carried_by(MemoryError()), group("", [MemoryError(secrets.token)])):
        assert "token" in secrets.found(shown(PLACES[place](monkeypatch, error)))


# Rows 1, 3 to 4c: what fails while the client is built.


def break_token(monkeypatch: pytest.MonkeyPatch, error: BaseException) -> None:
    monkeypatch.setattr(module, "os", SimpleNamespace(environ=SimpleNamespace(get=raises(error))))


def break_certificates(monkeypatch: pytest.MonkeyPatch, error: BaseException) -> None:
    monkeypatch.setattr(httpx, "create_ssl_context", raises(error))


def break_http(monkeypatch: pytest.MonkeyPatch, error: BaseException) -> None:
    monkeypatch.setattr(httpx.AsyncClient, "_init_transport", raises(error))


def break_proxy(monkeypatch: pytest.MonkeyPatch, error: BaseException) -> None:
    """The URL is tried without the environment; this breaks only the client that is made with it."""
    monkeypatch.setattr(httpx.AsyncClient, "_init_proxy_transport", raises(error))


BUILDING = {"token": break_token, "certificates": break_certificates, "http": break_http, "proxy": break_proxy}


def built(secrets: Secrets, mode: str = "api-key", login: bool = True) -> IntrospectionClient:
    return IntrospectionClient(f"https://{secrets.login if login else ''}@server.invalid:9", auth_mode=mode)


@pytest.mark.parametrize("make", [plain, carrying])
@pytest.mark.parametrize(
    ("step", "mode"), [(s, m) for s in BUILDING for m in ALL_MODES if (s, m) != ("token", "none")]
)
def test_nothing_that_fails_while_the_client_is_built_shows_a_secret(
    step: str, make: Callable[[Secrets], Exception], mode: str, monkeypatch: pytest.MonkeyPatch
) -> None:
    secrets = Secrets().set(monkeypatch)
    monkeypatch.setenv("HTTP_PROXY", f"http://{secrets.login}@127.0.0.1:9")
    error = make(secrets)
    BUILDING[step](monkeypatch, error)

    # A login beside a bearer token is refused before the step of the proxy; the steps before that have both (T-0087).
    raised = left(lambda: built(secrets, mode, login=(step, mode) != ("proxy", "bearer")))
    assert secrets.found(shown(raised)) == set()
    assert type(raised) is type(error)
    assert str(raised).startswith(f"{type(error).__name__} at cantus.tui.client:")
    assert str(raised).split(" > ")[-1].startswith(f"{__name__}:"), "where it was raised"


def at_the_constructor(monkeypatch: pytest.MonkeyPatch, error: BaseException) -> BaseException:
    """What leaves when the library raises ``error``."""
    secrets = Secrets()
    break_http(monkeypatch, error)
    return left(lambda: built(secrets))


def at_a_request(monkeypatch: pytest.MonkeyPatch, error: BaseException) -> BaseException:
    client = built(Secrets())

    async def fails(*args: Any) -> None:
        raise error

    monkeypatch.setattr(httpx.AsyncHTTPTransport, "handle_async_request", fails)
    return left(lambda: asyncio.run(client.snapshot()))


PLACES = {"constructor": at_the_constructor, "request": at_a_request}
everywhere = pytest.mark.parametrize("fail", list(PLACES.values()), ids=list(PLACES))
Place = Callable[[pytest.MonkeyPatch, BaseException], BaseException]


@everywhere
def test_nothing_hangs_on_the_new_exception(fail: Place, monkeypatch: pytest.MonkeyPatch) -> None:
    secrets = Secrets()
    error = secrets.carried_by(httpx.InvalidURL(secrets.token))
    error.request = secrets.token  # type: ignore[attr-defined]
    raised = fail(monkeypatch, error)

    assert raised is not error and type(raised) is httpx.InvalidURL
    assert (raised.__cause__, raised.__context__, vars(raised)) == (None, None, {})
    assert len(raised.args) == 1 and secrets.found(shown(raised)) == set()
    files, trace = [], raised.__traceback__
    while trace is not None:
        files.append(trace.tb_frame.f_globals["__name__"])
        trace = trace.tb_next
    assert set(files[files.index(module.__name__) :]) == {module.__name__}, "no frame of a library"


@everywhere
def test_a_caller_that_handles_an_exception_finds_only_its_own(fail: Place, monkeypatch: pytest.MonkeyPatch) -> None:
    own = KeyError("the caller's")
    try:
        raise own
    except KeyError:
        raised = fail(monkeypatch, MemoryError("made by the test"))
    assert linked(raised) == [raised, own]


class OwnArguments(ValueError):
    def __new__(cls, first: str, second: str) -> OwnArguments:
        return super().__new__(cls)

    def __init__(self, first: str, second: str) -> None:
        super().__init__(first, second)


class NoText(OSError):
    def __str__(self) -> str:
        raise ZeroDivisionError


class NoArguments(LookupError):
    @property
    def args(self) -> Any:  # type: ignore[override]
        raise ZeroDivisionError


class NoHash(str):
    def __hash__(self) -> int:
        raise ZeroDivisionError


class NoNumber(OSError):
    @property
    def errno(self) -> Any:  # type: ignore[override]
        raise ZeroDivisionError


class Number(int):
    pass


def numbered(number: int) -> OSError:
    error = OSError()
    error.errno = number
    return error


# Row 4: the type that leaves; None is the type itself. Row 4b: the nearest base type, when it cannot be
# made again. Row 3d: exceptions with odd parts.
TYPES: dict[str, tuple[Callable[[Secrets], Exception], type[Exception] | None, str]] = {
    "memory": (lambda s: MemoryError(s.token), None, "MemoryError"),
    "recursion": (lambda s: RecursionError(s.token), None, "RecursionError"),
    "not implemented": (lambda s: NotImplementedError(s.token), None, "NotImplementedError"),
    "key": (lambda s: KeyError(s.token), None, "KeyError"),
    "file": (lambda s: FileNotFoundError(2, s.token, s.token), None, "FileNotFoundError 2"),
    "own arguments": (lambda s: OwnArguments(s.token, s.user), ValueError, "OwnArguments"),
    "UnicodeEncodeError": (lambda s: UnicodeEncodeError("ascii", s.token, 0, 1, s.user), UnicodeError, "UnicodeEncodeError"),
    "str raises": (lambda s: NoText(5, s.token), OSError, "NoText 5"),
    "args raises": (lambda s: NoArguments(s.token), LookupError, "NoArguments"),
    "text without a hash": (lambda s: ValueError(NoHash(s.token)), None, "ValueError"),
    "number of a type of its own": (lambda s: numbered(Number(5)), None, "OSError"),
}


@pytest.mark.parametrize("place", list(PLACES))
@pytest.mark.parametrize(("make", "cls", "name"), list(TYPES.values()), ids=list(TYPES))
def test_the_type_stays_or_becomes_its_nearest_base(
    make: Callable[[Secrets], Exception], cls: type[Exception] | None, name: str, place: str, monkeypatch: pytest.MonkeyPatch
) -> None:
    secrets = Secrets()
    error = make(secrets)
    raised = PLACES[place](monkeypatch, error)
    assert type(raised) is (cls or type(error))
    if place == "constructor" and isinstance(error, ValueError):
        assert str(raised) == NO_URL, "in the step that tries the URL"
    else:
        assert raised.args[0].startswith(f"{name} at cantus.tui.client:")
    assert secrets.found(shown(raised)) == set()


def test_an_error_of_tls_reads_as_its_text(monkeypatch: pytest.MonkeyPatch) -> None:
    """``str`` of an ``SSLError`` is a tuple when it is made from its arguments alone."""
    raised = at_the_constructor(monkeypatch, ssl.SSLError(1, "made by the test"))
    assert type(raised) is ssl.SSLError and str(raised).startswith("SSLError 1 at cantus.tui.client:")


def test_an_id_that_is_far_too_long_is_still_an_invalid_one() -> None:
    result = asyncio.run(IntrospectionClient("http://127.0.0.1:9").workflow("r" * 70_000))
    assert result.error == module.INVALID_RUN_ID


# Row 3b and 3c: the replacement fails.


@everywhere
@pytest.mark.parametrize("step", ["_without_values", "_of_type", "_described", "walk_tb", "errno", "members"])
def test_a_replacement_that_fails_shows_nothing(step: str, fail: Place, monkeypatch: pytest.MonkeyPatch) -> None:
    secrets = Secrets()
    error = plain(secrets)
    if step == "errno":
        error = NoNumber(secrets.token)
    elif step == "members":
        error = group(secrets.token, [NoNumber(secrets.token)])
    else:
        monkeypatch.setattr(module, step, raises(ZeroDivisionError()))
    raised = fail(monkeypatch, secrets.carried_by(error))

    assert type(raised) is RuntimeError and str(raised) == NOT_DESCRIBED
    assert linked(raised) == [raised]
    assert secrets.found(shown(raised)) == set()


@everywhere
def test_a_replacement_that_fails_twice_shows_nothing(fail: Place, monkeypatch: pytest.MonkeyPatch) -> None:
    secrets, second = Secrets(), MemoryError("the second one")
    monkeypatch.setattr(module, "_of_type", raises(ZeroDivisionError()))
    monkeypatch.setattr(module, "RuntimeError", raises(second), raising=False)
    raised = fail(monkeypatch, secrets.carried_by(MemoryError(secrets.token)))

    assert linked(raised) == [second]
    assert secrets.found(shown(raised)) == set()


@everywhere
@pytest.mark.parametrize("step", ["_without_values", "_of_type", "_described", "walk_tb", "errno", "members"])
def test_an_interrupted_replacement_is_not_chained_to_the_first_one(
    step: str, fail: Place, monkeypatch: pytest.MonkeyPatch
) -> None:
    """Python prints the messages of a chain; its own traceback shows no variables."""
    interrupt = KeyboardInterrupt()
    error: Exception = MemoryError("made by the test")
    if step in ("errno", "members"):
        monkeypatch.setattr(NoNumber, "errno", property(raises(interrupt)))
        error = NoNumber() if step == "errno" else group("", [NoNumber()])
    else:
        monkeypatch.setattr(module, step, raises(interrupt))
    raised = fail(monkeypatch, error)
    assert linked(raised) == [interrupt]


# Row 4c: groups.


def group(text: str, members: list[Exception]) -> Exception:
    try:
        cls = ExceptionGroup
    except NameError:  # Python 3.10
        from exceptiongroup import ExceptionGroup as cls
    made: Exception = cls(text, members)
    return made


def the_places_left_out(error: BaseException) -> str:
    return re.sub(r" at [\w.]+:\d+(?: > [\w.]+:\d+)*", "", str(error))


@everywhere
def test_a_group_stays_a_group(fail: Place, monkeypatch: pytest.MonkeyPatch) -> None:
    secrets = Secrets()
    try:
        raise OverflowError(secrets.token)
    except OverflowError as exc:
        member = exc
    inner = group(secrets.user, [OSError(5, secrets.token)])
    raised: Any = fail(monkeypatch, group(secrets.token, [secrets.carried_by(member), inner]))

    assert type(raised) is type(inner)
    assert the_places_left_out(raised).startswith("ExceptionGroup [OverflowError; ExceptionGroup [OSError 5]]")
    assert f"[OverflowError at {__name__}:" in str(raised)
    assert [type(one) for one in raised.exceptions] == [OverflowError, type(inner)]
    assert type(raised.exceptions[1].exceptions[0]) is OSError
    assert secrets.found(shown(raised)) == set()


class LooksLikeAGroup(LookupError):
    exceptions = (KeyError(),)


@everywhere
def test_what_only_looks_like_a_group_keeps_its_type(fail: Place, monkeypatch: pytest.MonkeyPatch) -> None:
    raised = fail(monkeypatch, LooksLikeAGroup())
    assert type(raised) is LooksLikeAGroup and len(raised.args) == 1
    assert the_places_left_out(raised) == "LooksLikeAGroup [KeyError]"


@everywhere
def test_the_text_of_a_group_tells_how_many_members_are_left_out(fail: Place, monkeypatch: pytest.MonkeyPatch) -> None:
    raised: Any = fail(monkeypatch, group("", [KeyError(n) for n in range(12)]))
    assert the_places_left_out(raised).startswith("ExceptionGroup [" + "KeyError; " * 5 + "7 not shown]")
    assert len(raised.exceptions) == 5


@everywhere
def test_a_group_at_the_depth_limit_says_that_it_had_members(fail: Place, monkeypatch: pytest.MonkeyPatch) -> None:
    error = group("", [OverflowError(), KeyError()])
    for _ in range(3):
        error = group("", [error])
    raised: Any = fail(monkeypatch, error)

    nested = "ExceptionGroup [ExceptionGroup [ExceptionGroup [ExceptionGroup [2 not shown]]]]"
    assert the_places_left_out(raised).startswith(nested)
    innermost = raised.exceptions[0].exceptions[0].exceptions[0]
    assert (type(innermost), str(innermost)) == (Exception, "ExceptionGroup [2 not shown]")


# Rows 6 and 6b: the login in the URL.


@pytest.mark.parametrize(
    ("url", "masked"),
    [
        ("http://{user}:{first}@127.0.0.1:1/x", "http://***@127.0.0.1:1/x"),
        ("http://{user}@127.0.0.1", "http://***@127.0.0.1"),
        ("http://{user}:{first}@{second}@h", "http://***@h"),
        ("http://{user}:{first}/{second}@h:1", "http://***@h:1"),
        ("HTTPS://{user}:{first}@[::1]:1", "HTTPS://***@[::1]:1"),
        ("{user}:{first}@127.0.0.1:1", "***@127.0.0.1:1"),
        ("//{user}:{first}@h", "***@h"),
        ("http:/{user}:{first}@h", "***@h"),
        ("{user}://{first}@h", "***@h"),  # a password that begins with "//" (T-0068)
        ("htp://{user}:{first}@h", "***@h"),
        ("http\u017f://{first}@h", "***@h"),  # this letter is an "s" to a search that ignores the case
        ("http://{user}:\n{first}@h", "http://***@h"),
        ("http://h/~a@b/c", "http://***@b/c"),  # a password with a "/" cannot be told from it
        ("http://127.0.0.1:1/x", "http://127.0.0.1:1/x"),
        ("127.0.0.1:1", "127.0.0.1:1"),
    ],
)
def test_the_client_shows_its_url_without_the_login(url: str, masked: str, monkeypatch: pytest.MonkeyPatch) -> None:
    secrets = Secrets()
    usable = SimpleNamespace(build_request=lambda *request: SimpleNamespace(url=httpx.URL("http://h")))
    monkeypatch.setattr(httpx, "AsyncClient", lambda **options: usable)  # some of these cannot be used
    client = IntrospectionClient(url.format(user=secrets.user, first=secrets.halves[0], second=secrets.halves[1]))
    assert repr(client) == f"IntrospectionClient(url={masked!r}, auth_mode='none')"


def test_a_refused_timeout_does_not_show_the_login_of_the_url() -> None:
    secrets = Secrets()
    raised = left(lambda: IntrospectionClient(f"http://{secrets.login}@h", timeout=0))
    assert str(raised) == "timeout has to be a finite number of seconds above 0"
    assert secrets.found(shown(raised)) == set()


def test_a_url_that_is_no_text_is_not_shown() -> None:
    secrets = Secrets()
    raised = left(lambda: IntrospectionClient(f"http://{secrets.login}@h".encode()))  # type: ignore[arg-type]
    assert type(raised) is TypeError
    assert secrets.found(shown(raised)) == set()


# Row 2: what fails during a request, and where.

POINTS: dict[str, tuple[Any, str]] = {
    "the HTTP client": (httpx.AsyncClient, "_init_transport"),
    "connecting": (AutoBackend, "connect_tcp"),
    "CONNECT": (http_proxy.AsyncTunnelHTTPConnection, "handle_async_request"),
    "sending": (http11.AsyncHTTP11Connection, "_send_event"),
    "the head": (http11.AsyncHTTP11Connection, "_receive_response_headers"),
    "the body": (http11.AsyncHTTP11Connection, "_receive_response_body"),
    "the JSON": (module, "json"),
    "closing": (AnyIOStream, "aclose"),
}
ROUTES = ["direct", "through a proxy", "https through a proxy"]


def break_point(monkeypatch: pytest.MonkeyPatch, point: str, error: Exception) -> None:
    owner, name = POINTS[point]

    async def fails(*args: Any, **kwargs: Any) -> None:
        raise error

    new: Any = fails
    if point == "the JSON":
        new = SimpleNamespace(loads=raises(error))
    elif point in ("the HTTP client", "the body"):  # these are called, not awaited
        new = raises(error)
    monkeypatch.setattr(owner, name, new)


@pytest.mark.anyio("asyncio")
@pytest.mark.parametrize("mode", ALL_MODES)
@pytest.mark.parametrize("make", [plain, carrying])
@pytest.mark.parametrize(
    ("point", "route"), [(p, r) for r in ROUTES for p in POINTS if p != "CONNECT" or r == "https through a proxy"]
)
async def test_nothing_that_fails_during_a_request_shows_a_secret(
    point: str, route: str, make: Callable[[Secrets], Exception], mode: str, tls: ssl.SSLContext, monkeypatch: pytest.MonkeyPatch
) -> None:
    secrets = Secrets().set(monkeypatch)
    error = make(secrets)
    encrypted = route.startswith("https")
    async with loopback.serve(loopback.answers, tls if encrypted else None) as server:
        async with loopback.serve(loopback.tunnel(server.port) if encrypted else loopback.answers) as proxy:
            url = f"http://{secrets.login if mode != 'bearer' else ''}@127.0.0.1:{server.port}"  # beside a bearer token it is refused
            if route != "direct":
                monkeypatch.setenv("HTTPS_PROXY", f"http://{secrets.login}@127.0.0.1:{proxy.port}")
                monkeypatch.setenv("HTTP_PROXY", f"http://{secrets.login}@127.0.0.1:{proxy.port}")
                url = f"https://server.invalid:{server.port}" if encrypted else "http://server.invalid"
            client = IntrospectionClient(url, auth_mode=mode, allow_token_over_http=route != "direct")
            assert (await client.health()).ok, "it works until the library is broken"
            break_point(monkeypatch, point, error)
            with pytest.raises(type(error)) as caught:
                await client.health()
            monkeypatch.undo()  # the servers use some of it to close
            assert bool(proxy.peers) is (route != "direct")

    raised = caught.value
    assert secrets.found(shown(raised)) == set()
    assert str(raised).startswith(f"{type(error).__name__} at cantus.tui.client:")
    assert linked(raised) == [raised]


@pytest.mark.anyio("asyncio")
@pytest.mark.parametrize("mode", ALL_MODES)
@pytest.mark.parametrize("make", [plain, carrying])
@pytest.mark.parametrize("method", ["do_handshake", "write", "read"])
async def test_nothing_that_fails_in_the_thread_of_the_tls_shows_a_secret(
    method: str, make: Callable[[Secrets], Exception], mode: str, tls: ssl.SSLContext, monkeypatch: pytest.MonkeyPatch
) -> None:
    """T-0069. What ``write`` is given holds the token."""
    secrets = Secrets().set(monkeypatch)
    error, real = make(secrets), getattr(ssl.SSLObject, method)

    def fails(self: ssl.SSLObject, *args: Any) -> Any:
        if self.server_side:
            return real(self, *args)
        raise error

    async with loopback.serve(loopback.answers, tls) as server:
        client = IntrospectionClient(f"https://localhost:{server.port}", auth_mode=mode)
        assert (await client.health()).ok, "it works until the library is broken"
        monkeypatch.setattr(ssl.SSLObject, method, fails)
        with pytest.raises(type(error)) as caught:
            await client.health()

    raised = caught.value
    assert secrets.found(shown(raised)) == set()
    assert "cantus.tui._tls:" in str(raised) and str(raised).startswith(f"{type(error).__name__} at cantus.tui.client:")
    assert linked(raised) == [raised]


@pytest.mark.anyio("asyncio")
async def test_a_port_that_no_proxy_can_have_is_named_by_its_type(monkeypatch: pytest.MonkeyPatch) -> None:
    """Row 4c: a crash that nobody has to make. The proxy settings are read, but the port is not looked at."""
    secrets = Secrets().set(monkeypatch)
    monkeypatch.setenv("HTTP_PROXY", f"http://{secrets.login}@127.0.0.1:99999")
    client = IntrospectionClient("http://server.invalid", auth_mode="api-key", allow_token_over_http=True)
    with pytest.raises(Exception, match=r"^ExceptionGroup at [^\[]*\[OverflowError at ") as caught:
        await client.snapshot()
    assert secrets.found(shown(caught.value)) == set()
    assert [type(one) for one in caught.value.exceptions] == [OverflowError]  # type: ignore[attr-defined]


# Rows 7 and 7d, and row 3b with a reason: a token that cannot be sent.


def no_token(mode: str) -> str:
    return f"{VARIABLES[mode]} holds a character that cannot be sent in an HTTP header"


UNUSABLE = {
    "not ASCII": "{0}\u5929{1}",
    "a line break inside": "{0}\n{1}",
    "a line break at the end": "{0}{1}\n",
    "a tab": "{0}\t{1}",
    "a control character": "{0}\x01{1}",
    "DEL": "{0}\x7f{1}",
    "a BOM": "\ufeff{0}{1}",
    "a space at the end": "{0}{1} ",
    "only a space": " ",
}


def with_a_bad_token(monkeypatch: pytest.MonkeyPatch, mode: str, form: str) -> Secrets:
    """The halves of the password stand in for the parts of the token that can be read."""
    secrets = Secrets()
    monkeypatch.setenv(VARIABLES[mode], form.format(*secrets.halves))
    return secrets


@pytest.mark.anyio("asyncio")
@pytest.mark.parametrize("mode", MODES)
@pytest.mark.parametrize("form", list(UNUSABLE.values()), ids=list(UNUSABLE))
async def test_a_token_that_cannot_be_sent_is_refused(form: str, mode: str, monkeypatch: pytest.MonkeyPatch) -> None:
    secrets = with_a_bad_token(monkeypatch, mode, form)
    async with loopback.serve(loopback.answers) as server:
        with pytest.raises(ValueError) as caught:
            await IntrospectionClient(f"http://127.0.0.1:{server.port}", auth_mode=mode).snapshot()
        assert (type(caught.value), str(caught.value)) == (ValueError, no_token(mode))
        assert secrets.found(shown(caught.value)) == set()
        assert server.peers == []


def test_a_space_before_the_token_is_at_the_end_of_the_header_with_api_key(monkeypatch: pytest.MonkeyPatch) -> None:
    with_a_bad_token(monkeypatch, "api-key", " {0}")
    raised = left(lambda: IntrospectionClient("http://h", auth_mode="api-key"))
    assert (type(raised), str(raised)) == (ValueError, no_token("api-key"))


def test_a_reason_that_cannot_be_put_into_words_shows_nothing(monkeypatch: pytest.MonkeyPatch) -> None:
    secrets = with_a_bad_token(monkeypatch, "bearer", UNUSABLE["not ASCII"])
    monkeypatch.setattr(module, "_of_type", raises(ZeroDivisionError()))
    raised = left(lambda: IntrospectionClient("http://h", auth_mode="bearer"))
    assert (type(raised), str(raised)) == (RuntimeError, NOT_DESCRIBED)
    assert linked(raised) == [raised] and secrets.found(shown(raised)) == set()


# Row 10: certificates that cannot be loaded.

NO_CERTIFICATES = "the certificates cannot be loaded; check SSL_CERT_FILE and SSL_CERT_DIR"


@pytest.mark.parametrize("kind", ["missing", "no certificate", "a directory", "unreadable"])
def test_certificates_that_cannot_be_loaded(kind: str, tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    path = tmp_path / "certificates"
    if kind == "a directory":
        path.mkdir()
    elif kind != "missing":
        path.write_text("no certificate")
    if kind == "unreadable":
        path.chmod(0)
        if os.access(path, os.R_OK):
            pytest.skip("this user may read it all the same")
    monkeypatch.setenv("SSL_CERT_FILE", str(path))
    try:
        httpx.create_ssl_context()
    except OSError as exc:
        own = exc
    else:  # httpx 0.27 ignores what is no file
        assert kind in ("missing", "a directory")
        IntrospectionClient("http://h")
        return
    raised = left(lambda: IntrospectionClient("http://h"))
    assert (type(raised), str(raised)) == (type(own), NO_CERTIFICATES)


# Row 8: a URL that cannot be used.

NO_URL = "url is not an address that can be used; check the host and the port"


def with_login(url: str, secrets: Secrets) -> str:
    return url.replace("://", f"://{secrets.login}@")


@pytest.mark.parametrize("mode", ALL_MODES)
@pytest.mark.parametrize("login", [False, True])
@pytest.mark.parametrize(
    ("url", "base"),
    [
        ("http://192.168.1.500:8765", httpx.InvalidURL),
        ("http://localhost:abc", httpx.InvalidURL),
        ("http://127.0.0.1:-1", httpx.InvalidURL),
        ("http://127.0.0.1:65536", httpx.InvalidURL),
        ("http://127.0.0.1:99999", httpx.InvalidURL),
        ("http://\udce5", httpx.InvalidURL),
        ("http://xn--a:1", ValueError),
        ("http://h/\udce5", ValueError),
        ("http://h?\udce5", ValueError),
    ],
    ids=["address", "abc", "-1", "65536", "99999", "surrogate host", "xn--a", "surrogate path", "surrogate query"],
)
def test_a_url_that_cannot_be_used(
    url: str, base: type[Exception], login: bool, mode: str, monkeypatch: pytest.MonkeyPatch
) -> None:
    secrets = Secrets().set(monkeypatch)
    raised = left(lambda: IntrospectionClient(with_login(url, secrets) if login else url, auth_mode=mode))
    assert isinstance(raised, base) and str(raised) == NO_URL
    assert secrets.found(shown(raised)) == set()


@pytest.mark.parametrize("mode", ALL_MODES)
@pytest.mark.parametrize(("end", "base"), [("/{0}", httpx.InvalidURL), ("\udce5", ValueError)], ids=["slash", "surrogate"])
def test_a_login_that_makes_the_url_unusable(
    end: str, base: type[Exception], mode: str, monkeypatch: pytest.MonkeyPatch
) -> None:
    secrets = Secrets().set(monkeypatch)
    login = f"{secrets.user}:{secrets.halves[0]}{end.format(secrets.halves[1])}"
    raised = left(lambda: IntrospectionClient(f"http://{login}@127.0.0.1:9", auth_mode=mode))
    assert isinstance(raised, base) and str(raised) == NO_URL
    assert secrets.found(shown(raised)) == set()


@pytest.mark.anyio("asyncio")
async def test_nothing_is_sent_while_the_client_is_made() -> None:
    async with loopback.serve(loopback.answers) as server:
        IntrospectionClient(f"http://127.0.0.1:{server.port}")
        with pytest.raises(ValueError):
            IntrospectionClient(f"http://127.0.0.1:{server.port}/\udce5")
        await asyncio.sleep(0.05)
        assert server.peers == []


@pytest.mark.parametrize("url", ["http://h", "http://h:0", "http://h:65535", "http://xn--fiqs8s.example:1", "h:1"])
def test_a_url_that_can_be_used(url: str) -> None:
    IntrospectionClient(url)


# Row 1: in every step also what only another step claims. "http" is the step of the URL.


@pytest.mark.parametrize(
    ("step", "cls"),
    [
        ("token", OSError), ("token", ImportError), ("token", httpx.InvalidURL),
        ("certificates", ValueError), ("certificates", ImportError), ("certificates", httpx.InvalidURL),
        ("http", OSError), ("http", ImportError),
        ("proxy", OSError),
    ],
)  # fmt: skip
def test_a_step_gives_its_reason_only_for_what_means_that(
    step: str, cls: type[Exception], monkeypatch: pytest.MonkeyPatch
) -> None:
    secrets = Secrets()
    monkeypatch.setenv("HTTP_PROXY", f"http://{secrets.login}@127.0.0.1:9")
    BUILDING[step](monkeypatch, secrets.carried_by(cls(secrets.token)))
    raised = left(lambda: built(secrets))
    assert type(raised) is cls and str(raised).startswith(f"{cls.__name__} at cantus.tui.client:")
    assert secrets.found(shown(raised)) == set()


# T-0087, row 20: what a token is refused for, with a login in the URL.


@pytest.mark.parametrize(
    ("url", "mode", "begins"),
    [
        ("ws://{login}@server.invalid", "bearer", "url has to begin"),
        ("ws://{login}@server.invalid", "api-key", "url has to begin"),
        ("http://{login}@server.invalid", "bearer", "url holds"),
        ("https://{login}@server.invalid", "bearer", "url holds"),
        ("http://{login}@server.invalid", "api-key", "a token is not sent"),
        ("http://{user}:{first}/{second}@server.invalid", "api-key", "url is not"),  # the password as a port
    ],
)
def test_a_refusal_shows_no_secret(url: str, mode: str, begins: str, monkeypatch: pytest.MonkeyPatch) -> None:
    secrets = Secrets().set(monkeypatch)
    first, second = secrets.halves
    raised = left(lambda: IntrospectionClient(url.format(login=secrets.login, user=secrets.user, first=first, second=second), auth_mode=mode))
    assert isinstance(raised, (ValueError, httpx.InvalidURL)) and str(raised).startswith(begins)
    assert linked(raised) == [raised] and secrets.found(shown(raised)) == set()


def test_a_client_that_may_send_its_token_does_not_show_it(monkeypatch: pytest.MonkeyPatch) -> None:
    secrets = Secrets().set(monkeypatch)
    client = IntrospectionClient(f"http://{secrets.login}@server.invalid", auth_mode="api-key", allow_token_over_http=True)
    assert secrets.found(repr(client)) == set() and "token" not in secrets.found(repr(vars(client)))


# Rows 9 and 9b: proxy settings that cannot be used.

NO_PROXY = (
    "the proxy settings cannot be used; check HTTP_PROXY, HTTPS_PROXY, ALL_PROXY and NO_PROXY, "
    "also in lower case, and the proxy settings of the system"
)
BAD_PROXIES = {
    "port abc": ("http://{login}@127.0.0.1:abc", httpx.InvalidURL),
    "socks4": ("socks4://{login}@127.0.0.1:9", ValueError),
    "socks5": ("socks5://{login}@127.0.0.1:9", ImportError),
    "a raw slash": ("http://{raw}@127.0.0.1:9", httpx.InvalidURL),
    "only a user name": ("http://{user}@127.0.0.1:abc", httpx.InvalidURL),
    "only a user name, socks4": ("socks4://{user}@127.0.0.1:9", ValueError),
    "only a user name, socks5": ("socks5://{user}@127.0.0.1:9", ImportError),
}


@pytest.mark.parametrize("mode", ALL_MODES)
@pytest.mark.parametrize(("proxy", "cls"), list(BAD_PROXIES.values()), ids=list(BAD_PROXIES))
@pytest.mark.parametrize("name", ["HTTP_PROXY", "HTTPS_PROXY", "ALL_PROXY", "http_proxy", "https_proxy", "all_proxy"])
def test_a_proxy_that_cannot_be_used(
    name: str, proxy: str, cls: type[Exception], mode: str, monkeypatch: pytest.MonkeyPatch
) -> None:
    secrets = Secrets().set(monkeypatch)
    monkeypatch.setitem(sys.modules, "socksio", None)  # as if it was not installed
    raw = f"{secrets.user}:{secrets.password}"
    monkeypatch.setenv(name, proxy.format(login=secrets.login, raw=raw, user=secrets.user))
    raised = left(lambda: IntrospectionClient("https://server.invalid:9", auth_mode=mode))
    assert (type(raised), str(raised)) == (cls, NO_PROXY)
    assert secrets.found(shown(raised)) == set()


@pytest.mark.parametrize("mode", ALL_MODES)
@pytest.mark.parametrize("name", ["NO_PROXY", "no_proxy"])
@pytest.mark.parametrize("value", ["localhost,fe80::/10", "[::1]"])
def test_an_exception_from_the_proxy_that_cannot_be_used(
    value: str, name: str, mode: str, monkeypatch: pytest.MonkeyPatch
) -> None:
    secrets = Secrets().set(monkeypatch)
    monkeypatch.setenv(name, value)
    raised = left(lambda: IntrospectionClient("https://server.invalid:9", auth_mode=mode))
    assert (type(raised), str(raised)) == (httpx.InvalidURL, NO_PROXY)
    assert secrets.found(shown(raised)) == set()


def test_the_url_is_blamed_before_the_proxy(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("HTTP_PROXY", "http://127.0.0.1:abc")
    assert str(left(lambda: IntrospectionClient("http://h:abc"))) == NO_URL
    assert str(left(lambda: IntrospectionClient("http://h"))) == NO_PROXY


# Row 11: a scheme that is none.


@pytest.mark.anyio("asyncio")
@pytest.mark.parametrize("url", ["{login}@127.0.0.1:9", "//{login}@127.0.0.1:9", "htp://{login}@127.0.0.1:9"])
async def test_a_url_without_a_scheme_that_can_be_used_is_not_repeated(url: str) -> None:
    secrets = Secrets()
    result = await IntrospectionClient(url.format(login=secrets.login)).snapshot()
    assert result == module.FetchResult(
        ok=False, error="UnsupportedProtocol: the URL has to begin with http:// or https://"
    )


# Rows 7b, 7c, 9c and 11b: guards.


@pytest.mark.anyio("asyncio")
@pytest.mark.parametrize("mode", MODES)
async def test_every_printable_character_can_be_in_a_token(mode: str, monkeypatch: pytest.MonkeyPatch) -> None:
    """And a space at its start with ``bearer``, where it is inside of the header."""
    token = "a" + "".join(map(chr, range(0x20, 0x7F))) + "z"
    received: list[str] = []

    async def keeps(peer: loopback.Peer) -> None:
        received.append((await peer.reader.readuntil(b"\r\n\r\n")).decode("latin-1"))
        await peer.send(loopback.OK)

    async with loopback.serve(keeps) as server:
        for value in [token, f" {token}"][: 2 if mode == "bearer" else 1]:
            monkeypatch.setenv(VARIABLES[mode], value)
            assert (await IntrospectionClient(f"http://127.0.0.1:{server.port}", auth_mode=mode).health()).ok
            header = {"bearer": "Authorization: Bearer ", "api-key": "X-API-Key: "}[mode]
            assert f"{header}{value}\r\n" in received.pop()


@pytest.mark.anyio("asyncio")
@pytest.mark.parametrize(("mode", "bad"), [("none", MODES), ("bearer", ["api-key"]), ("api-key", ["bearer"])])
@pytest.mark.parametrize("own", [None, ""])
async def test_only_the_token_of_the_mode_counts(
    mode: str, bad: list[str], own: str | None, monkeypatch: pytest.MonkeyPatch
) -> None:
    for variable in VARIABLES.values():
        monkeypatch.delenv(variable, raising=False)
    if own is not None and mode in VARIABLES:
        monkeypatch.setenv(VARIABLES[mode], own)
    for other in bad:
        monkeypatch.setenv(VARIABLES[other], "\u5929")
    async with loopback.serve(loopback.answers) as server:
        assert (await IntrospectionClient(f"http://127.0.0.1:{server.port}", auth_mode=mode).health()).ok


@pytest.mark.anyio("asyncio")
async def test_the_app_does_not_look_at_the_token_when_it_is_given_a_client(monkeypatch: pytest.MonkeyPatch) -> None:
    for variable in VARIABLES.values():
        monkeypatch.setenv(variable, "\u5929")
    app = CantusTUI(auth_mode="bearer", client=HeldClient(), poll_interval=EVERY)
    async with app.run_test() as pilot:
        await pilot.pause()
    assert not app.return_code


@pytest.mark.anyio("asyncio")
@pytest.mark.parametrize("mode", MODES)
async def test_no_result_shows_a_secret(mode: str, monkeypatch: pytest.MonkeyPatch) -> None:
    secrets = Secrets().set(monkeypatch)

    async def redirects(peer: loopback.Peer) -> None:
        await peer.request()
        await peer.send(b"HTTP/1.1 302 Found\r\nLocation: //xn--a/\r\nContent-Length: 0\r\n\r\n")

    login = secrets.login if mode != "bearer" else ""  # beside a bearer token it is refused (T-0087)
    results = []
    for script in (redirects, loopback.takes_a_request):
        async with loopback.serve(script) as server:
            url = f"http://{login}@127.0.0.1:{server.port}"
            # Long enough that the request is sent also when a busy machine stands still for a moment.
            results.append(await IntrospectionClient(url, auth_mode=mode, timeout=1).snapshot())
    results.append(await IntrospectionClient(url, auth_mode=mode).snapshot())  # nobody listens any more
    async with loopback.serve(loopback.takes_a_request) as proxy:  # and never lets anybody through
        monkeypatch.setenv("HTTPS_PROXY", f"http://{secrets.login}@127.0.0.1:{proxy.port}")
        url = f"https://{login}@server.invalid"
        results.append(await IntrospectionClient(url, auth_mode=mode, timeout=0.3).snapshot())
        assert proxy.requests
    client = IntrospectionClient("http://server.invalid", auth_mode=mode, allow_token_over_http=True)
    monkeypatch.setenv("HTTP_PROXY", f"http://{secrets.login}@127.0.0.1:abc")
    results.append(await client.snapshot())

    kinds = ["HTTP 302", module.TIMED_OUT, "ConnectError", "ConnectTimeout", "ConnectError"]
    assert [str(r.error).split(":")[0] for r in results] == kinds
    assert secrets.found(repr(results)) == set()
