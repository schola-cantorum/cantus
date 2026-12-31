"""A token goes over ``http://`` to another computer only when the caller allows it (T-0087). This enforces ADR-0020.

The numbers are the rows of ``.proj.specs/0006-token-recipient/reports/T-0087/test-plan.md``. Where nothing may
be sent, everybody who must not get the token has a listener here, every connect call is seen, and the resolver notes
who asks it. The replaced connect call and the listeners are those of ``test_which_server.py``.
"""

from __future__ import annotations

import contextlib
import hashlib
import os
import re
import shutil
import socket
import sys
from collections.abc import AsyncIterator
from pathlib import Path
from typing import Any
from urllib.request import getproxies_environment

import httpx
import pytest

pytest.importorskip("textual")

from cantus.cli import main
from cantus.tui import client as module
from cantus.tui import run_tui
from cantus.tui.app import CantusTUI
from cantus.tui.client import FetchResult, IntrospectionClient
from tests.tui import loopback
from tests.tui.held import HeldClient, limited
from tests.tui.loopback import _der
from tests.tui import test_which_server as which
from tests.tui.test_crash import IN_PYTHON, REASONS
from tests.tui.test_which_server import A, B, LONG, OK, Calls, Place, two_places

calls, token = which.calls, which.token  # its fixtures

HERE = f"http://{A}:9"

# The texts, as the command prints them; those of ``url`` without the dashes of the option.
MODE, BOOL = IN_PYTHON["mode"], IN_PYTHON["bool"]
PLAIN, SCHEME, LOGIN = (REASONS[what][2].removeprefix("--") for what in ("plain", "scheme", "login"))
NO_TOKEN, NO_CERTIFICATES = REASONS["bearer token"][2], REASONS["certificates"][2]
NO_URL = REASONS["url"][2].removeprefix("--")


def reason(url: str, mode: Any, **more: Any) -> str:
    """Why no client can be made; nothing when one is made."""
    try:
        IntrospectionClient(url, auth_mode=mode, **more)
    except ValueError as exc:
        assert type(exc) is ValueError and str(exc) in module._REASONS
        return str(exc)
    return ""


class Asked:
    """Who was asked before a connection: the resolver for a name, and the settings for a proxy."""

    def __init__(self) -> None:
        self.names: list[str] = []
        self.leads: dict[str, str] = {}  # what a name resolves to; any other is unknown
        self.settings = 0


@pytest.fixture
def asked(monkeypatch: pytest.MonkeyPatch) -> Asked:
    made, look_up = Asked(), socket.getaddrinfo

    def getaddrinfo(host: Any, *more: Any, **named: Any) -> Any:
        host = host.decode() if isinstance(host, bytes) else host  # anyio gives it so
        if host in (A, B):
            return look_up(host, *more, **named)
        made.names.append(host)
        if host not in made.leads:
            raise socket.gaierror(8, "no such name")
        return look_up(made.leads[host], *more, **named)

    def getproxies() -> dict[str, str]:
        made.settings += 1
        return getproxies_environment()  # and never those of this machine

    monkeypatch.setattr(socket, "getaddrinfo", getaddrinfo)
    monkeypatch.setattr("httpx._utils.getproxies", getproxies)
    return made


async def outcome(url: str, mode: str, **more: Any) -> str | FetchResult:
    """Why no client can be made, or what a request gives: a check that is missing shows who gets the token."""
    if refused := reason(url, mode, **more):
        return refused
    client = IntrospectionClient(url, auth_mode=mode, timeout=LONG, **more)
    try:
        return await client.health()
    finally:
        await client.aclose()


@contextlib.asynccontextmanager
async def proxies(monkeypatch: pytest.MonkeyPatch, kind: str = "http") -> AsyncIterator[loopback.Server]:
    """One listener that every setting for a proxy leads to."""
    async with loopback.serve(loopback.answers) as proxy:
        for name in ("HTTP_PROXY", "HTTPS_PROXY", "ALL_PROXY"):
            monkeypatch.setenv(name, f"{kind}://{A}:{proxy.port}")
        yield proxy


MODES = pytest.mark.parametrize("mode", ["bearer", "api-key"])
FLAG = pytest.mark.parametrize("allowed", [False, True], ids=["", "allowed"])


# --- the arguments -----------------------------------------------------------------------------


@pytest.mark.parametrize("mode", ["Bearer", "", None, b"bearer", ["bearer"], 1, "api_key", "None"], ids=repr)
@pytest.mark.parametrize("with_token", [True, False])
def test_an_unknown_mode_is_refused(mode: Any, with_token: bool, request: pytest.FixtureRequest) -> None:
    """Row 10: 0.7.2 sent no token then, without a word."""
    if with_token:
        request.getfixturevalue("token")
    assert reason(HERE, mode) == MODE


@pytest.mark.parametrize("value", ["False", "", 1, 0, None], ids=repr)
@pytest.mark.parametrize("mode", ["none", "bearer", "api-key"])
@pytest.mark.parametrize("with_token", [True, False])
def test_the_permission_is_true_or_false(value: Any, mode: str, with_token: bool, request: pytest.FixtureRequest) -> None:
    """Row 10: a text would count as a yes."""
    if with_token:
        request.getfixturevalue("token")
    assert reason(HERE, mode, allow_token_over_http=value) == BOOL
    assert [reason(HERE, mode, allow_token_over_http=good) for good in (True, False)] == ["", ""]


# --- the URL -----------------------------------------------------------------------------------

OTHER_SCHEMES = [
    "ws://server.invalid", "WSS://server.invalid", "ftp://x", "192.168.1.20:8765", "localhost:8765", "//server.invalid",
    "server.invalid", "", " http://127.0.0.1:9", "http\uff1a//127.0.0.1:9",
]  # fmt: skip


@pytest.mark.parametrize("kind", ["http", "socks5"])
@pytest.mark.parametrize("url", OTHER_SCHEMES, ids=ascii)
@MODES
@FLAG
@limited
async def test_a_token_needs_http_or_https(
    url: str, mode: str, allowed: bool, kind: str, token: str, calls: Calls, asked: Asked, monkeypatch: pytest.MonkeyPatch
) -> None:
    """Row 5: the proxies would get it in clear."""
    async with proxies(monkeypatch, kind) as proxy:
        assert await outcome(url, mode, allow_token_over_http=allowed) == SCHEME
    assert (proxy.peers, calls.asked, asked.names, asked.settings) == ([], [], [], 0)


@pytest.mark.parametrize("scheme", ["ws", "wss", "WS"])
@MODES
@FLAG
@limited
async def test_nor_does_it_go_to_this_computer_over_another_scheme(
    scheme: str, mode: str, allowed: bool, token: str, calls: Calls, asked: Asked
) -> None:
    """Row 5: ``ws://localhost`` could reach whoever waits at [::1]."""
    async with two_places() as (a, b):
        await a.listen()
        await b.listen()
        for host in ("localhost", A, "[::1]"):
            assert await outcome(f"{scheme}://{host}:{a.port}", mode, allow_token_over_http=allowed) == SCHEME
    assert (a.accepted, b.accepted, calls.asked, asked.names) == (0, 0, [], [])


@pytest.mark.parametrize("url", OTHER_SCHEMES, ids=ascii)
@pytest.mark.parametrize("mode", ["none", "bearer", "api-key"])
@limited
async def test_without_a_token_any_scheme_makes_a_client(url: str, mode: str, asked: Asked, monkeypatch: pytest.MonkeyPatch) -> None:
    """Row 6: the request says what is wrong, as in 0.7.2; ``ws`` is taken for ``http`` there."""
    for variable in ("CANTUS_SERVE_BEARER_TOKEN", "CANTUS_SERVE_API_KEY"):
        monkeypatch.setenv(variable, "")
    result = await outcome(url, mode)
    assert isinstance(result, FetchResult), result
    kind = "ConnectError: " if url.lower().startswith("ws") else "UnsupportedProtocol: the URL has to begin with http"
    assert str(result.error).startswith(kind)


def headers(head: str) -> dict[str, str]:
    """Those of a request that can hold a token or a login."""
    lines = (line.split(": ", 1) for line in head.splitlines()[1:] if ": " in line)
    return {name: value for name, value in lines if name in ("Authorization", "X-API-Key", "Proxy-Authorization")}


@pytest.mark.parametrize("login", ["u:p@", "u@", ":p@"])
@pytest.mark.parametrize("scheme", ["http", "https"])
@pytest.mark.parametrize("host", [A, "localhost", "server.invalid"])
@FLAG
@limited
async def test_a_login_beside_a_bearer_token_is_refused(
    host: str, scheme: str, login: str, allowed: bool, token: str, calls: Calls, asked: Asked, monkeypatch: pytest.MonkeyPatch
) -> None:
    """Row 8: it would take the place of the token, without a word."""
    server = Place(A)
    await server.listen()
    async with proxies(monkeypatch) as proxy:
        url = f"{scheme}://{login}{host}:{server.port}"
        assert await outcome(url, "bearer", allow_token_over_http=allowed) == LOGIN
    await server.refuse()
    assert (server.heads, proxy.peers, calls.asked, asked.names, asked.settings) == ([], [], [], [], 0)


@FLAG
def test_what_stands_before_an_at_is_a_login_for_the_parser_too(allowed: bool, token: str) -> None:
    """Row 8: this is the host ``evil.test``, whatever it looks like."""
    assert reason("http://127.0.0.1\\@evil.test", "bearer", allow_token_over_http=allowed) == LOGIN


@pytest.mark.parametrize(
    ("mode", "with_token", "login", "sent"),
    [
        ("api-key", True, "u:p@", ["Authorization", "X-API-Key"]),
        ("api-key", False, "u:p@", ["Authorization"]),
        ("bearer", False, "u:p@", ["Authorization"]),
        ("none", True, "u:p@", ["Authorization"]),
        ("bearer", True, "@", ["Authorization"]),
        ("bearer", True, ":@", ["Authorization"]),
    ],
)
@limited
async def test_what_is_sent_of_a_login(
    mode: str, with_token: bool, login: str, sent: list[str], monkeypatch: pytest.MonkeyPatch, request: pytest.FixtureRequest
) -> None:
    """Row 9: as in 0.7.2."""
    for variable in ("CANTUS_SERVE_BEARER_TOKEN", "CANTUS_SERVE_API_KEY"):
        monkeypatch.setenv(variable, "")
    secret = request.getfixturevalue("token") if with_token else ""
    server = Place(A)
    await server.listen()
    assert await outcome(f"http://{login}{A}:{server.port}", mode) == OK
    await server.refuse()
    [got] = map(headers, server.heads)
    assert sorted(got) == sent
    assert got["Authorization"] == ("Basic dTpw" if login == "u:p@" else f"Bearer {secret}")
    assert got.get("X-API-Key", secret) == secret


OTHERS = [
    "server.invalid", "192.0.2.1", "[2001:db8::1]", "10.0.0.1:8765", "localhost.", "x.localhost", "localhost.evil.test",
    "127.0.0.1.evil.test", "0.0.0.0", "[::]", "127.1", "0x7f.0.0.1", "[::1%lo0]", "[::1%25lo0]", "127.0.0.1 ", "127.0.0.1;",
    "%6cocalhost", "stu:12345", "stu:12345/word@127.0.0.1",
]  # fmt: skip


@pytest.mark.parametrize("url", [*(f"http://{host}" for host in OTHERS), "HTTP://server.invalid"])
@pytest.mark.parametrize("setting", ["", "a proxy", "one that cannot be used"])
@MODES
@limited
async def test_a_token_does_not_go_over_http_to_another_computer(
    url: str, setting: str, mode: str, token: str, calls: Calls, asked: Asked, monkeypatch: pytest.MonkeyPatch
) -> None:
    """Row 1."""
    async with proxies(monkeypatch) as proxy:
        calls.port = proxy.port  # a client without the check would really ask some of these addresses
        if setting != "a proxy":
            for name in ("HTTP_PROXY", "HTTPS_PROXY", "ALL_PROXY"):
                monkeypatch.setenv(name, f"http://{A}:abc" if setting else "")
        assert await outcome(url, mode) == PLAIN
    assert (proxy.peers, calls.asked, asked.names, asked.settings) == ([], [], [], 0)


@pytest.mark.parametrize("decoded", [A, "localhost", B])
@MODES
@limited
async def test_a_host_is_judged_as_it_is_looked_up(
    decoded: str, mode: str, token: str, calls: Calls, asked: Asked, monkeypatch: pytest.MonkeyPatch
) -> None:
    """T-0088, the check of #153: with the package idna 2.8 ``xn--127-.0.0.1`` reads as 127.0.0.1 in ``URL.host``, and
    the name that is looked up is another one. Later versions refuse it, so this stands in for the old one."""
    monkeypatch.setattr("httpx._urls.idna.decode", lambda host: decoded)
    url = "http://xn--127-.0.0.1:9"
    assert httpx.URL(url).host == decoded
    async with proxies(monkeypatch) as proxy:
        calls.port = proxy.port
        assert await outcome(url, mode) == PLAIN
    assert (proxy.peers, calls.asked, asked.names, asked.settings) == ([], [], [], 0)


@pytest.mark.parametrize("decoded", [A, "localhost"])
@pytest.mark.parametrize("scheme", ["http", "https"])
@pytest.mark.parametrize("proxied", [False, True], ids=["", "a proxy"])
@MODES
@limited
async def test_the_name_that_is_looked_up_decides_where_a_request_goes(
    decoded: str, scheme: str, proxied: bool, mode: str, token: str, calls: Calls, asked: Asked, tls: Any,
    monkeypatch: pytest.MonkeyPatch,
) -> None:  # fmt: skip
    """T-0089, row 18f: the same old idna, where nothing is refused. The program on 127.0.0.1 gets no connection."""
    monkeypatch.setattr("httpx._urls.idna.decode", lambda host: decoded)
    here = Place(A)
    await here.listen(tls=tls if scheme == "https" else None)

    async def refuses(peer: loopback.Peer) -> None:
        await peer.request()
        await peer.send(b"HTTP/1.1 502 No\r\nContent-Length: 0\r\n\r\n")

    async with loopback.serve(refuses) as proxy:
        if proxied:
            monkeypatch.setenv(f"{scheme.upper()}_PROXY", f"http://{A}:{proxy.port}")
        result = await outcome(f"{scheme}://xn--127-.0.0.1:{here.port}", mode, allow_token_over_http=scheme == "http")
        asks = [line for line in proxy.requests if "xn--127-.0.0.1" in line]
    await here.refuse()
    assert isinstance(result, FetchResult) and (here.accepted, here.heads) == (0, [])
    assert (len(proxy.peers), len(asks), asked.names) == ((1, 1, []) if proxied else (0, 0, ["xn--127-.0.0.1"]))


def test_what_stands_before_an_at_is_no_host(token: str) -> None:
    """Row 1: the host is ``evil.test``."""
    assert reason("http://127.0.0.1\\@evil.test", "api-key") == PLAIN


@pytest.mark.parametrize("way", ["a name", "an address", "a proxy"])
@MODES
@limited
async def test_with_the_permission_it_is_sent(
    way: str, mode: str, token: str, calls: Calls, asked: Asked, monkeypatch: pytest.MonkeyPatch
) -> None:
    """Row 2: and only then."""
    server, host = Place(A), "192.0.2.1" if way == "an address" else "server.invalid"
    await server.listen()
    calls.port = server.port  # so 192.0.2.1 is never really asked
    if way == "a proxy":
        monkeypatch.setenv("HTTP_PROXY", f"http://{A}:{server.port}")
    else:
        asked.leads["server.invalid"] = A
    url = f"http://{host}:{server.port}"
    assert (await outcome(url, mode), await outcome(url, mode, allow_token_over_http=False), server.heads) == (PLAIN, PLAIN, [])
    assert await outcome(url, mode, allow_token_over_http=True) == OK
    await server.refuse()
    assert (server.heads[0].startswith("GET http://server.invalid"), asked.names) == (
        (True, []) if way == "a proxy" else (False, ["server.invalid"] if way == "a name" else [])
    )
    assert [headers(head) for head in server.heads] == [
        {"Authorization": f"Bearer {token}"} if mode == "bearer" else {"X-API-Key": token}
    ]


@pytest.mark.parametrize(
    ("mode", "bearer", "api_key"),
    [("none", "x", "x"), ("bearer", None, "x"), ("bearer", "", "x"), ("api-key", "x", None), ("api-key", "x", "")],
)
@FLAG
@limited
async def test_without_a_token_nothing_is_refused(
    mode: str, bearer: str | None, api_key: str | None, allowed: bool, asked: Asked, monkeypatch: pytest.MonkeyPatch
) -> None:
    """Row 3."""
    for variable, value in (("CANTUS_SERVE_BEARER_TOKEN", bearer), ("CANTUS_SERVE_API_KEY", api_key)):
        monkeypatch.delenv(variable, raising=False)
        if value is not None:
            monkeypatch.setenv(variable, value)
    server = Place(A)
    await server.listen()
    asked.leads["server.invalid"] = A
    assert await outcome(f"http://server.invalid:{server.port}", mode, allow_token_over_http=allowed) == OK
    await server.refuse()
    assert [headers(head) for head in server.heads] == [{}]


@pytest.mark.parametrize("host", [A, "localhost", "[::1]", "127\u30020\u30020\u30021"], ids=ascii)
@MODES
@FLAG
@limited
async def test_this_computer_needs_no_permission(
    host: str, mode: str, allowed: bool, token: str, calls: Calls, asked: Asked, monkeypatch: pytest.MonkeyPatch
) -> None:
    """Row 4: nor does it change the way there."""
    server = Place(B if ":" in host else A)
    await server.listen()
    async with proxies(monkeypatch) as proxy:
        assert await outcome(f"http://{host}:{server.port}", mode, allow_token_over_http=allowed) == OK
    await server.refuse()
    assert (len(server.heads), proxy.peers, asked.names, asked.settings) == (1, [], [], 0)
    assert token in server.heads[0] and calls.asked == [(server.host, server.port)]


def trusted_by_folder(folder: Path, certificate: Path) -> None:
    """OpenSSL looks for a file with the hash of the name in a small form, as ``openssl x509 -hash`` prints it.

    The name is the one that ``loopback.certificate`` gives.
    """
    name = _der(0x31, _der(0x30, _der(6, b"\x55\x04\x03") + _der(0x0C, b"a test of cantus")))
    number = int.from_bytes(hashlib.sha1(name).digest()[:4], "little")
    folder.mkdir()
    shutil.copy(certificate, folder / f"{number:08x}.0")


@MODES
@FLAG
@limited
async def test_https_needs_no_permission_and_the_proxy_does_not_see_the_token(
    mode: str, allowed: bool, token: str, tls: Any, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """Row 4: with the certificate trusted by ``SSL_CERT_DIR`` alone."""
    trusted_by_folder(tmp_path / "trusted", Path(os.environ["SSL_CERT_FILE"]))
    monkeypatch.delenv("SSL_CERT_FILE")
    monkeypatch.setenv("SSL_CERT_DIR", str(tmp_path / "trusted"))
    server, seen = Place(A), list[str]()
    await server.listen(tls=tls)

    async def tunnel(peer: loopback.Peer) -> None:
        seen.append((await peer.reader.readuntil(b"\r\n\r\n")).decode("latin-1"))
        await peer.send(b"HTTP/1.1 200 Connection established\r\n\r\n")
        await loopback.relay(server.port)(peer)

    async with loopback.serve(tunnel) as proxy:
        monkeypatch.setenv("HTTPS_PROXY", f"http://{A}:{proxy.port}")
        assert await outcome("https://server.invalid", mode, allow_token_over_http=allowed) == OK
    await server.refuse()
    assert len(seen) == len(server.heads) == 1
    assert seen[0].startswith("CONNECT server.invalid:443 ") and token not in seen[0] and headers(seen[0]) == {}
    assert token in server.heads[0]


@pytest.mark.parametrize("url", ["http://", "http://:8765", "https://", "http:/127.0.0.1:8765", "http:server.invalid"])
@MODES
@FLAG
@limited
async def test_a_url_without_a_host_leads_nowhere(
    url: str, mode: str, allowed: bool, token: str, calls: Calls, asked: Asked, monkeypatch: pytest.MonkeyPatch
) -> None:
    """Row 7: it is no other computer either, so the reason is the one of 0.7.2."""
    async with proxies(monkeypatch) as proxy:
        result = await outcome(url, mode, allow_token_over_http=allowed)
    assert isinstance(result, FetchResult) and str(result.error).startswith("ConnectError: ")
    assert (proxy.peers, calls.asked, asked.names, asked.settings) == ([], [], [], 0)


@MODES
@limited
async def test_a_redirect_does_not_take_the_token_from_https_to_http(mode: str, token: str, tls: Any, asked: Asked) -> None:
    """Row 15: the check is made once, so nothing may lead elsewhere later."""
    other, server = Place(A), Place(A)
    asked.leads["server.invalid"] = A
    await other.listen()

    async def leads_away(peer: loopback.Peer) -> None:
        server.heads.append((await peer.reader.readuntil(b"\r\n\r\n")).decode("latin-1"))
        there = f"Location: http://server.invalid:{other.port}/\r\nContent-Length: 0\r\n\r\n"
        await peer.send(f"HTTP/1.1 302 Found\r\n{there}".encode())

    await server.listen(leads_away, tls)
    assert await outcome(f"https://{A}:{server.port}", mode) == FetchResult(ok=False, error="HTTP 302", status=302)
    await server.refuse()
    await other.refuse()
    assert len(server.heads) == 1 and token in server.heads[0]
    assert (other.accepted, asked.names) == (0, [])


def test_a_folder_of_certificates_that_is_missing_stops_nothing(
    token: str, asked: Asked, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """Row 17: as in 0.7.2."""
    monkeypatch.delenv("SSL_CERT_FILE", raising=False)
    monkeypatch.setenv("SSL_CERT_DIR", str(tmp_path / "missing"))
    assert [reason(url, "bearer") for url in (HERE, "https://server.invalid")] == ["", ""]


TIMEOUT = "timeout has to be a finite number of seconds above 0"
NO_INTERVAL = "poll_interval has to be a finite number of seconds, at least 0.01"
BAD_TOKEN = {"CANTUS_SERVE_BEARER_TOKEN": "\u5929"}
BAD_FILE = {"SSL_CERT_FILE": __file__}
BAD_PROXY = {"HTTP_PROXY": f"http://{A}:abc"}


@pytest.mark.parametrize(
    ("told", "url", "arguments", "settings"),
    [
        (MODE, HERE, {"auth_mode": "?", "allow_token_over_http": "?"}, {}),
        (BOOL, HERE, {"allow_token_over_http": "?", "timeout": 0}, {}),
        (TIMEOUT, HERE, {"timeout": 0}, BAD_TOKEN),
        (NO_TOKEN, HERE, {}, {**BAD_TOKEN, **BAD_FILE}),
        (NO_CERTIFICATES, "http://h:abc", {}, BAD_FILE),
        (NO_URL, "ws://h:abc", {}, {}),
        (NO_URL, "http://u:p@h:abc", {}, {}),
        (SCHEME, "ws://u:p@h", {}, {}),
        (LOGIN, "http://u:p@h", {}, {}),
        (PLAIN, "http://h", {}, BAD_PROXY),
    ],
)
def test_the_first_of_two_mistakes_is_told(
    told: str, url: str, arguments: dict[str, Any], settings: dict[str, str], token: str, monkeypatch: pytest.MonkeyPatch
) -> None:
    """Row 11: each with the next one in the order of the matrix, section 2.2."""
    for name, value in settings.items():
        monkeypatch.setenv(name, value)
    with pytest.raises((ValueError, OSError, httpx.InvalidURL)) as caught:
        IntrospectionClient(url, **{"auth_mode": "bearer", **arguments})
    assert str(caught.value) == told


@pytest.mark.parametrize(("url", "mode", "told"), [(HERE, "?", MODE), ("http://h", "bearer", PLAIN), ("ws://h", "bearer", "--" + SCHEME)])
def test_the_interval_keeps_its_place(url: str, mode: str, told: str, token: str, capsys: Any) -> None:
    """Row 11: first for an app, last for ``run_tui``."""
    with pytest.raises(ValueError, match=f"^{re.escape(NO_INTERVAL)}$"):
        CantusTUI(url=url, auth_mode=mode, poll_interval=0)
    with pytest.raises(SystemExit) as caught:
        run_tui(url, auth_mode=mode, poll_interval=0)
    assert (caught.value.code, capsys.readouterr().err) == (1, f"cantus tui: error: {told}\n")


# --- the entry points --------------------------------------------------------------------------


@pytest.mark.parametrize("how", ["CantusTUI", "run_tui", "the command"])
@pytest.mark.parametrize("allowed", [True, False])
@MODES
@limited
async def test_each_entry_point_hands_the_permission_on(
    how: str, allowed: bool, mode: str, token: str, asked: Asked, monkeypatch: pytest.MonkeyPatch, capsys: Any
) -> None:
    """Row 13: the token arrives with it, and without it the app does not begin."""
    server, apps = Place(A), list[Any]()
    await server.listen()
    asked.leads["server.invalid"] = A
    url = f"http://server.invalid:{server.port}"
    monkeypatch.setattr(CantusTUI, "run", lambda app: apps.append(app))
    if how == "CantusTUI":
        apps.append(CantusTUI(url=url, auth_mode=mode, allow_token_over_http=allowed))
    elif how == "run_tui":
        with contextlib.suppress(SystemExit):
            run_tui(url, auth_mode=mode, allow_token_over_http=allowed)
    else:
        main(["tui", "--url", url, "--auth-mode", mode, *(["--allow-token-over-http"] if allowed else [])])
    if allowed:
        async with apps[0].run_test() as pilot:
            while not server.heads and not pilot.app.return_code:  # a crash is raised after this
                await pilot.pause(0.01)
    elif how == "CantusTUI":
        with pytest.raises(ValueError) as caught:
            async with apps[0].run_test():
                pass
        assert str(caught.value) == PLAIN
    else:
        assert (apps, capsys.readouterr().err) == ([], f"cantus tui: error: {PLAIN}\n")
    await server.refuse()
    assert bool(server.heads) is allowed and all(token in head for head in server.heads)


# What somebody could take for a switch, from the names of the option, the argument and the two variables of the token.
SWITCHES = ["CANTUS_TUI_ALLOW_TOKEN_OVER_HTTP", "CANTUS_ALLOW_TOKEN_OVER_HTTP", "ALLOW_TOKEN_OVER_HTTP", "CANTUS_SERVE_ALLOW_TOKEN_OVER_HTTP"]


@pytest.mark.parametrize("switched_on", [False, True], ids=["", "variables"])
@pytest.mark.parametrize("how", ["IntrospectionClient", "CantusTUI", "run_tui"])
@MODES
@limited
async def test_without_the_argument_python_code_is_refused(
    how: str, switched_on: bool, mode: str, token: str, calls: Calls, asked: Asked, monkeypatch: pytest.MonkeyPatch, capsys: Any
) -> None:
    """T-0088, the check of #153: the argument is left out, and no variable of the environment stands in for it."""
    for name in SWITCHES if switched_on else ():
        monkeypatch.setenv(name, "1")
    read, real = set(), type(os.environ).__getitem__

    def getitem(self: Any, name: str) -> str:
        """``os.environ.get()`` and ``os.getenv()`` come here too. Which names our own code asks for, set or not."""
        frame = sys._getframe(1)
        while frame.f_back is not None and frame.f_globals["__name__"] in ("os", "collections.abc", "_collections_abc"):
            frame = frame.f_back
        if str(frame.f_globals["__name__"]).startswith("cantus"):
            read.add(name)
        return real(self, name)

    monkeypatch.setattr(type(os.environ), "__getitem__", getitem)
    server = Place(A)
    await server.listen()
    calls.port, asked.leads["server.invalid"] = server.port, A
    url, ran = f"http://server.invalid:{server.port}", list[Any]()
    monkeypatch.setattr(CantusTUI, "run", lambda app: ran.append(app))
    if how == "run_tui":
        with pytest.raises(SystemExit) as left:
            run_tui(url, auth_mode=mode)
        assert left.value.code == 1 and capsys.readouterr().err == f"cantus tui: error: {PLAIN}\n"
    else:
        with pytest.raises(ValueError) as caught:
            if how == "CantusTUI":
                async with CantusTUI(url=url, auth_mode=mode).run_test():
                    pass
            else:
                IntrospectionClient(url, auth_mode=mode)
        assert str(caught.value) == PLAIN
    await server.refuse()
    assert (server.heads, ran, calls.asked, asked.names) == ([], [], [], [])
    assert read == {"CANTUS_SERVE_BEARER_TOKEN" if mode == "bearer" else "CANTUS_SERVE_API_KEY"}


@limited
async def test_beside_a_client_nothing_of_it_is_looked_at(token: str) -> None:
    """Row 13: as ``url`` and ``auth_mode`` in 0.7.2."""
    odd: Any = "?"
    async with CantusTUI(client=HeldClient(), url="ws://x", auth_mode=odd, allow_token_over_http=odd).run_test() as pilot:
        await pilot.pause()
        assert not pilot.app.return_code
