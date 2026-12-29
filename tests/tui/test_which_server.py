"""Which server a client of the TUI connects to: one on this computer past every proxy, and ``localhost`` (T-0086).

The numbers are the rows of ``.proj.specs/0006-token-recipient/reports/T-0086/test-plan.md``. Everybody who must not
get the token has a listener here. "A" is 127.0.0.1 and "B" is [::1], on one port; a test fails where there is no
[::1]. This file runs on Windows too, without the ``serve`` extra.
"""

from __future__ import annotations

import asyncio
import contextlib
import functools
import ipaddress
import secrets
import socket
import struct
import sys
import time
from collections.abc import AsyncIterator, Awaitable, Callable
from typing import Any

import anyio._backends._asyncio as backend
import pytest

pytest.importorskip("textual")

from cantus.tui.client import FetchResult, IntrospectionClient
from tests.tui import loopback
from tests.tui.held import limited

A, B = "127.0.0.1", "::1"
OK = FetchResult(ok=True, data={}, status=200)
TOKENS = {"none": None, "bearer": "CANTUS_SERVE_BEARER_TOKEN", "api-key": "CANTUS_SERVE_API_KEY"}
LONG = 10.0  # Windows takes 2 s to refuse a connection, and a request can ask twice
Connect = Callable[[], Awaitable[Any]]
Step = Callable[[Connect], Awaitable[Any]]


# --- what a test arranges ---------------------------------------------------------------------


class Calls:
    """The connect calls that go to an address: whom they asked, and what becomes of the next ones to it."""

    def __init__(self) -> None:
        self.asked: list[tuple[str, int]] = []
        self.steps: dict[str, list[Step]] = {A: [], B: []}
        self.port: int | None = None  # where every call really goes

    @property
    def hosts(self) -> list[str]:
        return [host for host, _ in self.asked]

    async def until(self, host: str, times: int = 1) -> None:
        while self.hosts.count(host) < times:
            await asyncio.sleep(0.005)


@pytest.fixture
def calls(monkeypatch: pytest.MonkeyPatch) -> Calls:
    """Below httpx, httpcore and anyio's own choice of an address, so it sees the same with every client."""
    made, real = Calls(), backend.AsyncIOBackend.connect_tcp.__func__  # type: ignore[attr-defined]

    async def connect_tcp(cls: Any, host: str, port: int, local: Any = None) -> Any:
        made.asked.append((host, port))

        async def connect() -> Any:
            return await real(cls, *((A, made.port) if made.port else (host, port)), local)

        steps = made.steps.get(host)
        return await (steps.pop(0)(connect) if steps else connect())

    monkeypatch.setattr(backend.AsyncIOBackend, "connect_tcp", classmethod(connect_tcp))
    return made


def waits(gate: asyncio.Event) -> Step:
    async def step(connect: Connect) -> Any:
        await gate.wait()
        return await connect()

    return step


def connects_and_waits(gate: asyncio.Event) -> Step:
    """The connection is there, and the client does not know it yet."""

    async def step(connect: Connect) -> Any:
        stream = await connect()
        try:
            await gate.wait()
        except BaseException:
            await stream.aclose()
            raise
        return stream

    return step


def fails(error: BaseException, after: float = 0.0) -> Step:
    async def step(connect: Connect) -> Any:
        await asyncio.sleep(after)
        raise error

    return step


def refused() -> ConnectionRefusedError:
    """What a real one is, without the 2 s that it takes on Windows."""
    return ConnectionRefusedError("nobody listens")


def a_port(*hosts: str) -> int:
    """One that is free at each of these addresses. Nobody holds it: on macOS a port that is held does not refuse."""
    for _ in range(50):
        with contextlib.ExitStack() as held:
            port = 0
            try:
                for host in hosts:
                    port = held.enter_context(bound(host, port)).getsockname()[1]
            except OSError as exc:
                failed = exc
                continue
            return port
    raise failed


def bound(host: str, port: int) -> socket.socket:
    made = socket.socket(socket.AF_INET6 if ":" in host else socket.AF_INET)
    try:
        if sys.platform != "win32":  # there it would let two programs have one port
            made.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        made.bind((host, port))
    except OSError:
        made.close()
        raise
    return made


class Place:
    """An address with a port. It refuses until it listens."""

    def __init__(self, host: str, port: int | None = None) -> None:
        self.host, self.port = host, port or a_port(host)
        self.heads, self.accepted = list[str](), 0
        self._server: asyncio.Server | None = None
        self._tasks: set[Any] = set()

    async def listen(self, script: loopback.Script | None = None, tls: Any = None) -> None:
        async def answers(peer: loopback.Peer) -> None:
            while True:
                self.heads.append((await peer.reader.readuntil(b"\r\n\r\n")).decode("latin-1"))
                await peer.send(loopback.OK)

        async def accept(reader: asyncio.StreamReader, writer: asyncio.StreamWriter) -> None:
            self.accepted += 1
            self._tasks.add(asyncio.current_task())
            try:
                with contextlib.suppress(ConnectionError, asyncio.IncompleteReadError):
                    await (script or answers)(loopback.Peer(reader, writer))
            finally:
                writer.close()

        self._server = await asyncio.start_server(accept, sock=bound(self.host, self.port), ssl=tls)

    async def refuse(self) -> None:
        """Stop listening. Those who are connected are cut off."""
        if self._server is not None:
            self._server.close()
            self._server = None
        for task in self._tasks:
            task.cancel()
        await asyncio.gather(*self._tasks, return_exceptions=True)
        self._tasks.clear()


@contextlib.asynccontextmanager
async def two_places() -> AsyncIterator[tuple[Place, Place]]:
    """A and B with the same port."""
    port = a_port(A, B)
    a, b = Place(A, port), Place(B, port)
    try:
        yield a, b
    finally:
        await a.refuse()
        await b.refuse()


@contextlib.asynccontextmanager
async def client_for(url: str, mode: str = "none", timeout: float = LONG) -> AsyncIterator[IntrospectionClient]:
    client = IntrospectionClient(url, auth_mode=mode, timeout=timeout)
    try:
        yield client
    finally:
        await client.aclose()


async def refuses_the_proxy_way(peer: loopback.Peer) -> None:
    await peer.request()
    await peer.send(b"HTTP/1.1 502 Bad Gateway\r\ncontent-length: 0\r\n\r\n")


def address(host: str) -> str:
    return f"[{host}]" if ":" in host else host


@pytest.fixture
def token(monkeypatch: pytest.MonkeyPatch) -> str:
    """The same for both modes; a client in mode ``none`` does not send it."""
    made = secrets.token_hex(12)
    for name in filter(None, TOKENS.values()):
        monkeypatch.setenv(name, made)
    return made


# --- a server on this computer, and proxies ----------------------------------------------------


@pytest.mark.parametrize(
    ("name", "scheme", "host", "mode"),
    [
        ("HTTP_PROXY", "http", A, "bearer"),
        ("http_proxy", "http", "localhost", "api-key"),
        ("ALL_PROXY", "http", B, "bearer"),
        ("all_proxy", "http", A, "none"),
        ("HTTPS_PROXY", "https", "localhost", "bearer"),
        ("https_proxy", "https", A, "api-key"),
        ("ALL_PROXY", "https", "localhost", "none"),
    ],
)
@limited
async def test_a_server_on_this_computer_is_asked_past_the_proxy(
    name: str, scheme: str, host: str, mode: str, tls: Any, token: str, monkeypatch: pytest.MonkeyPatch
) -> None:
    """Row 1."""
    server = Place(B if host == B else A)
    await server.listen(tls=tls if scheme == "https" else None)
    async with loopback.serve(refuses_the_proxy_way) as proxy:
        monkeypatch.setenv(name, f"http://{A}:{proxy.port}")
        async with client_for(f"{scheme}://{address(host)}:{server.port}", mode) as client:
            results = [await client.snapshot(), await client.health()]
    await server.refuse()
    assert (results, len(proxy.peers)) == ([OK, OK], 0)
    assert [token in head for head in server.heads] == [mode != "none"] * 2


@limited
async def test_the_system_is_not_asked_for_its_proxies(token: str, monkeypatch: pytest.MonkeyPatch) -> None:
    """Row 2: neither at the start nor when it names a proxy later. For another computer it is."""
    asked, settings = [0], dict[str, str]()

    def getproxies() -> dict[str, str]:
        asked[0] += 1
        return dict(settings)

    monkeypatch.setattr("httpx._utils.getproxies", getproxies)
    server = Place(A)
    await server.listen()
    async with loopback.serve(refuses_the_proxy_way) as proxy:
        for early in (True, False):
            settings.clear()
            if early:
                settings["http"] = f"{A}:{proxy.port}"
            async with client_for(f"http://{A}:{server.port}", "bearer") as client:
                settings["http"] = f"{A}:{proxy.port}"
                assert await client.health() == OK
        assert (asked[0], len(proxy.peers)) == (0, 0)

        async with client_for("http://server.invalid:8765") as client:
            await client.health()
        assert asked[0] and len(proxy.peers) == 1, "the control"
    await server.refuse()


BAD = {
    "a port": ("HTTP_PROXY", f"http://{A}:abc"),
    "socks4": ("ALL_PROXY", f"socks4://{A}:9"),
    "socks5": ("ALL_PROXY", f"socks5://{A}:9"),
    "a network": ("NO_PROXY", "fe80::/10"),
}


@pytest.mark.parametrize("later", [False, True], ids=["before", "later"])
@pytest.mark.parametrize("which", list(BAD))
@limited
async def test_a_proxy_setting_that_cannot_be_used_does_not_matter(
    which: str, later: bool, monkeypatch: pytest.MonkeyPatch
) -> None:
    """Row 3."""
    server = Place(A)
    await server.listen()
    if not later:
        monkeypatch.setenv(*BAD[which])
    async with client_for(f"http://{A}:{server.port}") as client:
        monkeypatch.setenv(*BAD[which])
        assert await client.health() == OK
    await server.refuse()


@pytest.mark.parametrize("url", ["http://", "https://", "http://:8765"])
@limited
async def test_a_token_and_no_host_go_nowhere(url: str, token: str, calls: Calls, monkeypatch: pytest.MonkeyPatch) -> None:
    """Row 21: not to a proxy either, and its setting is not read."""
    async with loopback.serve(refuses_the_proxy_way) as proxy:
        for name in ("HTTP_PROXY", "HTTPS_PROXY"):
            monkeypatch.setenv(name, f"http://user:word@{A}:{proxy.port}")
        async with client_for(url, "bearer") as client:
            result = await client.health()
            monkeypatch.setenv("ALL_PROXY", f"http://{A}:abc")
            again = await client.health()
    assert not result.ok and str(result.error).startswith("ConnectError: ") and again == result
    assert (calls.asked, proxy.peers) == ([], [])


@limited
async def test_no_token_and_no_host_go_the_way_of_0_7_2(calls: Calls, monkeypatch: pytest.MonkeyPatch) -> None:
    """Row 21, the other half: the proxy is asked."""
    async with loopback.serve(refuses_the_proxy_way) as proxy:
        monkeypatch.setenv("HTTPS_PROXY", f"http://{A}:{proxy.port}")
        async with client_for("https://") as client:
            assert not (await client.health()).ok
    assert (calls.asked, len(proxy.requests)) == ([(A, proxy.port)], 1)


@pytest.mark.parametrize("url", ["ws://localhost:8765", "127.0.0.1:8765", "localhost:8765"])
def test_another_scheme_reads_the_proxy_settings_as_0_7_2(url: str, monkeypatch: pytest.MonkeyPatch) -> None:
    """Row 21: the rule for this computer is for ``http`` and ``https``."""
    monkeypatch.setenv(*BAD["socks4"])
    with pytest.raises(ValueError, match="the proxy settings cannot be used"):
        IntrospectionClient(url)


# --- localhost ----------------------------------------------------------------------------------


@pytest.mark.parametrize(("scheme", "mode"), [("http", "bearer"), ("http", "api-key"), ("https", "bearer")])
@pytest.mark.parametrize("b_listens", ["never", "from the start", "later"])
@limited
async def test_with_localhost_only_127_0_0_1_is_connected_to(
    b_listens: str, scheme: str, mode: str, tls: Any, token: str, calls: Calls
) -> None:
    """Row 5."""
    context = tls if scheme == "https" else None
    async with two_places() as (a, b):
        await a.listen(tls=context)
        if b_listens == "from the start":
            await b.listen(tls=context)
        async with client_for(f"{scheme}://localhost:{a.port}", mode) as client:
            results = [await client.health() for _ in range(5)]
            if b_listens == "later":
                await b.listen(tls=context)
            results += [await client.health() for _ in range(5)]
    assert results == [OK] * 10
    assert (calls.hosts, b.accepted) == ([A] * 10, 0)
    assert [token in head for head in a.heads] == [True] * 10


@functools.partial(limited, seconds=60)
async def test_after_a_refusal_the_other_address_is_asked_and_the_first_one_first_again(token: str, calls: Calls) -> None:
    """Row 6. The times are read in the log of Windows (AC-16)."""
    loop, took = asyncio.get_running_loop(), []
    async with two_places() as (a, b):
        await b.listen()
        async with client_for(f"http://localhost:{b.port}", "bearer") as client:
            for _ in range(10):
                started = loop.time()
                assert await client.health() == OK
                took.append(loop.time() - started)
            assert calls.hosts == [A, B] * len(took) and [token in head for head in b.heads] == [True] * len(took)
            print(f"TR-06 on {sys.platform}: the slowest of {len(took)} took {max(took):.3f} s")

            await a.listen()
            assert await client.health() == OK
    assert (len(a.heads), len(b.heads)) == (1, len(took))
    assert max(took) < 4


LINGER = "hh" if sys.platform == "win32" else "ii"


async def resets(peer: loopback.Peer) -> None:
    peer.writer.get_extra_info("socket").setsockopt(socket.SOL_SOCKET, socket.SO_LINGER, struct.pack(LINGER, 1, 0))
    peer.writer.transport.abort()


async def closes(peer: loopback.Peer) -> None:
    return


async def speaks_no_http(peer: loopback.Peer) -> None:
    await peer.request()
    await peer.send(b"what?\r\n\r\n")


async def says_nothing(peer: loopback.Peer) -> None:
    await peer.until_closed()


# How a listener fails, and how the error of the request begins.
LISTENERS: dict[str, tuple[loopback.Script | None, tuple[str, ...]]] = {
    "answers": (None, ()),
    "resets": (resets, ("ReadError", "RemoteProtocolError")),
    "closes": (closes, ("RemoteProtocolError", "ReadError")),
    "no TLS": (loopback.not_tls, ("ConnectError: [SSL",)),
    "no HTTP": (speaks_no_http, ("RemoteProtocolError",)),
    "silent": (says_nothing, ("timed out",)),
}


def no_socket() -> OSError:
    return OSError(24, "no socket left")


@pytest.mark.parametrize("way", [*LISTENERS, "no socket", "an odd error"])
@limited
async def test_after_anything_but_a_refusal_the_other_address_is_never_asked(way: str, tls: Any, token: str, calls: Calls) -> None:
    """Rows 7 and 8: and what came of the first request is its result."""
    scheme, context = ("https", tls) if way == "no TLS" else ("http", None)
    async with two_places() as (a, b):
        await b.listen(tls=context)
        async with client_for(f"{scheme}://localhost:{a.port}", "bearer", 3.0 if way == "silent" else LONG) as client:
            if way == "an odd error":  # what nobody foresaw leaves the client
                calls.steps[A] = [fails(RuntimeError("odd"))]
                with pytest.raises(Exception, match="RuntimeError at "):
                    await client.health()
            elif way == "no socket":
                calls.steps[A] = [fails(no_socket())]
                assert (await client.health()).error == "ConnectError: All connection attempts failed"
            else:
                script, errors = LISTENERS[way]
                await a.listen(script)
                first = await client.health()
                assert first == OK if way == "answers" else str(first.error).startswith(errors), first
                await a.refuse()
            calls.steps[A] = [fails(refused())]
            second = await client.health()
            await a.listen(tls=context)
            third = await client.health()
    assert second.error == "ConnectError: All connection attempts failed" and third == OK
    assert (calls.hosts, b.accepted) == ([A] * 3, 0)


@limited
async def test_a_refusal_that_the_caller_is_handling_is_not_the_one_of_this_request(token: str, calls: Calls) -> None:
    """Row 7, from the reviews: Python hangs that exception on every new one."""
    async with two_places() as (a, b):
        await b.listen()
        calls.steps[A] = [handles_a_refusal_and_fails]
        async with client_for(f"http://localhost:{a.port}", "bearer") as client:
            assert (await client.health()).error == "ConnectError: All connection attempts failed"
    assert (calls.hosts, b.accepted) == ([A], 0)


async def handles_a_refusal_and_fails(connect: Connect) -> Any:
    try:
        raise refused()
    except ConnectionRefusedError:
        raise no_socket()  # noqa: B904 - not ``from``: this is the point


@limited
async def test_a_deadline_at_the_first_address_ends_the_way_to_the_other(token: str, calls: Calls) -> None:
    """Row 9, reading 1."""
    async with two_places() as (a, b):
        await b.listen()
        calls.steps[A] = [waits(asyncio.Event()), fails(refused())]
        async with client_for(f"http://localhost:{b.port}", "bearer", 2.0) as client:
            first, second = await client.health(), await client.health()
    assert first.error == "ConnectTimeout: not connected within 2 s"
    assert str(second.error).startswith("ConnectError: ")
    assert (calls.hosts, b.accepted) == ([A, A], 0)


@limited
async def test_a_deadline_at_the_other_address_decides_nothing(token: str, calls: Calls) -> None:
    """Row 9: both attempts have one deadline, counted from the call."""
    loop, limit = asyncio.get_running_loop(), 2.0
    async with two_places() as (a, b):
        await b.listen()
        calls.steps[A] = [fails(refused(), after=0.7 * limit), fails(refused())]
        gate = asyncio.Event()
        calls.steps[B] = [waits(gate)]
        async with client_for(f"http://localhost:{b.port}", "bearer", limit) as client:
            loop.call_later(1.4 * limit, gate.set)
            started = loop.time()
            first = await client.health()
            took, heads = loop.time() - started, len(b.heads)
            second = await client.health()
    assert first.error == "ConnectTimeout: not connected within 2 s"
    assert took >= limit - 0.05 and heads == 0
    assert second == OK and calls.hosts == [A, B, A, B]


@pytest.mark.parametrize("when", ["while connecting", "after the deadline", "just connected"])
@limited
async def test_a_request_that_is_cancelled_decides_nothing(when: str, token: str, calls: Calls) -> None:
    """Row 10. In the last case the client does not know that it was connected: accepted (TR-19)."""
    async with two_places() as (a, b):
        await b.listen()
        await a.listen()
        gate = asyncio.Event()
        calls.steps[A] = [connects_and_waits(gate) if when == "just connected" else waits(gate), fails(refused())]
        limit = 1.0 if when == "after the deadline" else LONG
        async with client_for(f"http://localhost:{b.port}", "bearer", limit) as client:
            request = asyncio.ensure_future(client.health())
            await calls.until(A)
            if when == "just connected":
                while not a.accepted:
                    await asyncio.sleep(0.005)
            request.cancel()
            if when == "after the deadline":
                time.sleep(1.1)  # the loop stands still
            await asyncio.wait({request})
            assert request.cancelled()
            assert await client.health() == OK
    assert (calls.hosts, len(a.heads), len(b.heads)) == ([A, A, B], 0, 1)


@limited
async def test_a_deadline_counts_although_the_caller_cancels_just_then(token: str, calls: Calls) -> None:
    """Rows 9 and 10, stage 7: the deadline has ended the attempt, and nobody has been told yet."""
    async with two_places() as (_, b), client_for(f"http://localhost:{b.port}", "bearer", 3.0) as client:
        await b.listen()

        async def meets_the_deadline(connect: Connect) -> Any:
            try:
                await asyncio.Event().wait()
            except asyncio.CancelledError:
                request.cancel()
                for _ in range(3):  # until that has arrived at the client
                    with contextlib.suppress(asyncio.CancelledError):
                        await asyncio.sleep(0)
                raise

        calls.steps[A] = [meets_the_deadline, fails(refused())]
        request = asyncio.ensure_future(client.health())
        await asyncio.wait({request})
        assert request.cancelled()
        assert (await client.health()).error == "ConnectError: All connection attempts failed"
    assert (calls.hosts, b.accepted) == ([A, A], 0)


@limited
async def test_what_one_client_reached_does_not_matter_to_another(token: str, calls: Calls) -> None:
    """Row 12."""
    async with two_places() as (a, b):
        await b.listen()
        await a.listen()
        url = f"http://localhost:{a.port}"
        async with client_for(url, "bearer") as one, client_for(url, "bearer") as two:
            assert await one.health() == OK
            calls.steps[A] = [fails(refused()), fails(refused())]
            assert await two.health() == OK and not (await one.health()).ok
    assert calls.hosts == [A, A, B, A]


@pytest.mark.parametrize("way", ["resets", "no HTTP", "no socket"])
@limited
async def test_a_failure_at_the_other_address_is_the_result_and_decides_nothing(way: str, token: str, calls: Calls) -> None:
    """Row 13."""
    async with two_places() as (a, b):
        calls.steps[A] = [fails(refused()), fails(refused())]
        async with client_for(f"http://localhost:{b.port}", "bearer") as client:
            if way == "no socket":
                calls.steps[B] = [fails(no_socket())]
                assert (await client.health()).error == "ConnectError: All connection attempts failed"
            else:
                script, errors = LISTENERS[way]
                await b.listen(script)
                assert str((await client.health()).error).startswith(errors)
                await b.refuse()
            await b.listen()
            assert await client.health() == OK
    assert calls.hosts == [A, B, A, B]


@limited
async def test_neither_address_listens(calls: Calls) -> None:
    """Row 14, as 0.7.2."""
    loop = asyncio.get_running_loop()
    async with two_places() as (a, _), client_for(f"http://localhost:{a.port}") as client:
        started = loop.time()
        result = await client.health()
        print(f"TR-07 on {sys.platform}: {loop.time() - started:.3f} s")
    assert result == FetchResult(ok=False, error="ConnectError: All connection attempts failed")
    assert set(calls.hosts) == {A, B}


@pytest.mark.parametrize("place", [A, B])
@pytest.mark.parametrize("good", [True, False], ids=["for localhost", "for the address"])
@limited
async def test_the_certificate_has_to_be_for_localhost(
    good: bool, place: str, tmp_path: Any, token: str, calls: Calls, monkeypatch: pytest.MonkeyPatch
) -> None:
    """Row 15: at both addresses, and the server is greeted with that name."""
    public, context = loopback.certificate(tmp_path, host="localhost" if good else None, address=None if good else place)
    monkeypatch.setenv("SSL_CERT_FILE", str(public))
    names: list[str | None] = []
    context.sni_callback = lambda _socket, name, _context: names.append(name)
    async with two_places() as (a, b):
        await (a if place == A else b).listen(tls=context)
        async with client_for(f"https://localhost:{a.port}", "bearer") as client:
            result = await client.health()
    assert names == ["localhost"]
    assert (result.ok, len(a.heads + b.heads)) == ((True, 1) if good else (False, 0))
    assert good or "certificate" in str(result.error)


@pytest.mark.parametrize("place", [A, B])
@pytest.mark.parametrize(
    ("before", "after", "line", "login"),
    [
        ("", "", "GET /health HTTP/1.1", None),
        ("", "/base", "GET /base/health HTTP/1.1", None),
        ("", "/base?x=1", "GET /base?x=1/health HTTP/1.1", None),
        ("", "/base#part", "GET /base/health HTTP/1.1", None),
        ("stu:dent@", "", "GET /health HTTP/1.1", "Basic c3R1OmRlbnQ="),
    ],
)
@limited
async def test_the_request_is_the_one_of_0_7_2(
    before: str, after: str, line: str, login: str | None, place: str, calls: Calls
) -> None:
    """Row 16."""
    async with two_places() as (a, b):
        await (a if place == A else b).listen()
        async with client_for(f"http://{before}localhost:{a.port}{after}") as client:
            assert await client.health() == OK
        first, *rest = (a.heads + b.heads)[0].split("\r\n")
    fields = {name.lower(): value for name, _, value in (field.partition(": ") for field in rest)}
    assert (first, fields["host"], fields.get("authorization")) == (line, f"localhost:{a.port}", login)


@pytest.mark.parametrize("place", [A, B])
@pytest.mark.parametrize(("scheme", "port"), [("http", 80), ("https", 443)])
@limited
async def test_the_usual_port_is_not_in_the_host_header(scheme: str, port: int, place: str, tls: Any, calls: Calls) -> None:
    """Row 16."""
    server = Place(A)
    await server.listen(tls=tls if scheme == "https" else None)
    calls.port = server.port
    calls.steps[A] = [fails(refused())] if place == B else []
    async with client_for(f"{scheme}://localhost") as client:
        assert await client.health() == OK
    await server.refuse()
    assert "\r\nHost: localhost\r\n" in server.heads[0] and calls.asked[-1] == (place, port)


@pytest.mark.parametrize("answer", ["another address", "a failure"])
@limited
async def test_the_resolver_is_not_asked_for_localhost(answer: str, token: str, calls: Calls, monkeypatch: pytest.MonkeyPatch) -> None:
    """Row 17."""
    real, asked = socket.getaddrinfo, list[Any]()

    def getaddrinfo(host: Any, port: Any, *more: Any, **named: Any) -> Any:
        if host in (A, B):
            return real(host, port, *more, **named)
        asked.append(host)
        if answer == "a failure":
            raise socket.gaierror(8, "no such name")
        return real(B, port, *more, **named)

    async with two_places() as (a, b):
        await a.listen()
        await b.listen()
        monkeypatch.setattr(socket, "getaddrinfo", getaddrinfo)
        async with client_for(f"http://localhost:{a.port}", "bearer") as client:
            result = await client.health()
    assert (result, asked, calls.hosts, b.accepted) == (OK, [], [A], 0)


@pytest.mark.parametrize(
    ("host", "asked"),
    [
        ("LOCALHOST", [A, B]),
        ("u@localhost", [A, B]),
        ("localhost:8765#@evil.test", [A, B]),
        ("0.0.0.0", None),
        ("[::1]", [B]),
        ("127.8.9.10", ["127.8.9.10"]),
        ("[::ffff:127.0.0.1]", ["::ffff:127.0.0.1"]),
        ("127.0.0.1\\@evil.test", None),
        ("localhost.", None),
        ("0x7f.0.0.1", None),
        ("127.1", None),
        ("[::1%lo0]", None),
    ],
)
@limited
async def test_a_host_that_is_written_oddly(host: str, asked: list[str] | None, calls: Calls, monkeypatch: pytest.MonkeyPatch) -> None:
    """Rows 14 and 18: the address that is connected to; None: another computer, so the proxy is asked."""
    calls.steps = {place: [fails(refused())] for place in (A, B, "127.8.9.10", "::ffff:127.0.0.1", "::ffff:7f00:1")}
    monkeypatch.setenv("HTTP_PROXY", f"http://{A}:9")
    async with client_for(f"http://{host}" if ":8765" in host else f"http://{host}:8765") as client:
        assert str((await client.health()).error).startswith("ConnectError: ")
    # Python 3.10 writes a mapped address in another way.
    seen = [(str(ipaddress.ip_address(place)), port) for place, port in calls.asked]
    assert seen == ([(str(ipaddress.ip_address(place)), 8765) for place in asked] if asked else [(A, 9)])


@pytest.mark.skipif(sys.platform == "darwin", reason="macOS has 127.0.0.1 only")
@limited
async def test_another_address_of_this_computer(token: str, calls: Calls) -> None:
    """Row 18."""
    server = Place("127.8.9.10")
    await server.listen()
    async with client_for(f"http://127.8.9.10:{server.port}", "bearer") as client:
        assert await client.health() == OK
    await server.refuse()
    assert calls.hosts == ["127.8.9.10"] and token in server.heads[0]


# --- requests at the same time ------------------------------------------------------------------


def not_sent(result: FetchResult) -> bool:
    return result.error == "ConnectError: 127.0.0.1 did not refuse another request, so [::1] gets nothing more"


@pytest.mark.parametrize("other", ["succeeds", "is only connected", "ends at its deadline", "fails"])
@limited
async def test_nothing_more_is_sent_when_another_request_was_not_refused(other: str, token: str, calls: Calls) -> None:
    """Row 11: the connect call to [::1] waits."""
    gate, limit = asyncio.Event(), 3.0 if other == "ends at its deadline" else LONG
    has_the_head = asyncio.Event()

    async def never_answers(peer: loopback.Peer) -> None:
        await peer.request()
        has_the_head.set()
        await asyncio.Event().wait()

    async with two_places() as (a, b), client_for(f"http://localhost:{b.port}", "bearer", limit) as client:
        await b.listen()
        calls.steps[B] = [waits(gate)]
        if other == "ends at its deadline":
            calls.steps[A] = [waits(asyncio.Event()), fails(refused())]
            second = asyncio.ensure_future(client.snapshot())
            await asyncio.sleep(0.5 * limit)
            first = asyncio.ensure_future(client.health())
            assert str((await second).error).startswith("ConnectTimeout: ")
        else:
            calls.steps[A] = [fails(refused())] + ([fails(no_socket())] if other == "fails" else [])
            first = asyncio.ensure_future(client.health())
            await calls.until(B)
            await a.listen(never_answers if other == "is only connected" else None)
            second = asyncio.ensure_future(client.snapshot())
            if other == "is only connected":
                await has_the_head.wait()
            else:
                assert (await second).ok is (other == "succeeds")
        gate.set()
        assert not_sent(await first) and b.heads == []
        await client.aclose()
        await second


@pytest.mark.parametrize("at", ["the handshake", "before the head is encrypted", "after it is"])
@limited
async def test_nor_with_tls(at: str, tls: Any, token: str, calls: Calls) -> None:
    """Row 11: the head has one more way to go, through a thread."""
    gate, there = asyncio.Event(), asyncio.Event()
    behind = Place(A)  # where the TLS of [::1] ends in the first case
    await behind.listen(tls=tls)
    async with two_places() as (a, b), client_for(f"https://localhost:{b.port}", "bearer") as client:
        await (b.listen(loopback.relay(behind.port, gate)) if at == "the handshake" else b.listen(tls=tls))
        run, threads = client._threads.run, client._threads

        async def held(func: Any, *args: Any) -> Any:
            if at == "the handshake" or func.__name__ != "write" or there.is_set():
                return await run(func, *args)
            if at == "before the head is encrypted":
                there.set()
                await gate.wait()
                return await run(func, *args)
            outcome = await run(func, *args)
            there.set()
            await gate.wait()
            return outcome

        threads.run = held  # type: ignore[method-assign]
        calls.steps[A] = [fails(refused())]
        first = asyncio.ensure_future(client.health())
        if at == "the handshake":
            while not b.accepted:
                await asyncio.sleep(0.005)
        else:
            await there.wait()
        await a.listen(tls=tls)
        assert await client.snapshot() == OK
        gate.set()
        assert not_sent(await first)
    await behind.refuse()
    assert (len(a.heads), b.heads, behind.heads) == (1, [], [])


@limited
async def test_a_request_that_was_sent_gets_its_answer(token: str, calls: Calls) -> None:
    """Row 11: 127.0.0.1 is reached only after the head has gone to [::1]."""
    gate, has_the_head = asyncio.Event(), asyncio.Event()

    async def late(peer: loopback.Peer) -> None:
        await peer.request()
        has_the_head.set()
        await gate.wait()
        await peer.send(loopback.OK)

    async with two_places() as (a, b), client_for(f"http://localhost:{b.port}", "bearer") as client:
        await b.listen(late)
        calls.steps[A] = [fails(refused())]
        first = asyncio.ensure_future(client.health())
        await has_the_head.wait()
        await a.listen()
        assert await client.snapshot() == OK
        gate.set()
        assert await first == OK
