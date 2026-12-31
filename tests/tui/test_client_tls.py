"""TLS of the client is worked on in threads, so that no server or proxy can hold the event loop with it (T-0069).

The rows are those of ``reports/T-0069/test-plan.md`` in the epic's folder. A held call stands for OpenSSL at work for long:
it waits for something that only the event loop does, so that a call on the event loop waits in vain.
"""

from __future__ import annotations

import asyncio
import socket
import ssl
import struct
import threading
from collections.abc import Callable
from pathlib import Path
from typing import Any

import httpx
import pytest
from httpcore._ssl import default_ssl_context

from cantus.tui import _tls
from cantus.tui.client import FetchResult, IntrospectionClient
from tests.tui import loopback
from tests.tui.loopback import Peer, serve

pytestmark = [
    pytest.mark.anyio("asyncio"),
    pytest.mark.filterwarnings("error::cantus.CantusDeprecationWarning"),
]

OK = FetchResult(ok=True, data={}, status=200)
BUSY = FetchResult(ok=False, error="ConnectError: the last TLS connection is still being worked on")
IN_VAIN = 5.0


async def ask(url: str, timeout: float = 10.0) -> FetchResult:
    client = IntrospectionClient(url, timeout=timeout)
    result = await client.snapshot()
    await client.aclose()
    return result


def at_work() -> list[threading.Thread]:
    return [thread for thread in threading.enumerate() if thread.name == "cantus-tui-tls"]


class Held:
    """The client's calls of one method of ``ssl.SSLObject`` begin, and go on only when they are let go.

    Those of one connection, counted from 1, or with ``connection`` 0 those of every connection.
    """

    def __init__(self, monkeypatch: pytest.MonkeyPatch, method: str, connection: int = 1) -> None:
        self.begun, self.let_go = threading.Event(), threading.Event()
        self.in_vain = False
        real, seen = getattr(ssl.SSLObject, method), []

        def held(tls: ssl.SSLObject, *args: Any) -> Any:
            if tls.server_side:
                return real(tls, *args)
            if tls not in seen:
                seen.append(tls)
            if connection in (0, len(seen)):
                self.begun.set()
                self.in_vain |= not self.let_go.wait(IN_VAIN)
            return real(tls, *args)

        monkeypatch.setattr(ssl.SSLObject, method, held)

    async def has_begun(self) -> None:
        while not self.begun.is_set():
            await asyncio.sleep(0.005)


# --- rows 1 and 2 ---------------------------------------------------------------------------


@pytest.mark.parametrize(
    ("method", "route", "connection"),
    [
        ("do_handshake", "server", 1),
        ("do_handshake", "proxy", 1),
        ("do_handshake", "server behind a proxy", 2),  # the first handshake is the proxy's
        ("read", "server", 1),
        ("write", "server", 1),
    ],
)
async def test_the_event_loop_runs_on_while_openssl_works(
    method: str, route: str, connection: int, tls: ssl.SSLContext, monkeypatch: pytest.MonkeyPatch
) -> None:
    async with serve(loopback.answers, tls) as server, serve(loopback.tunnel(server.port), tls) as tunnel:
        url = f"https://localhost:{server.port}"
        if route == "proxy":
            monkeypatch.setenv("HTTP_PROXY", url)
            url = "http://example.invalid"
        elif route == "server behind a proxy":
            monkeypatch.setenv("HTTPS_PROXY", f"https://localhost:{tunnel.port}")
            url = f"https://server.invalid:{server.port}"
        held = Held(monkeypatch, method, connection)
        asking = asyncio.create_task(ask(url))
        await asyncio.wait_for(held.has_begun(), 10)
        held.let_go.set()
        result = await asking

    assert not held.in_vain, "the event loop was held"
    assert result == OK
    assert len(tunnel.requests) == (route == "server behind a proxy")


@pytest.mark.parametrize("route", ["server", "proxy"])
async def test_a_server_with_the_costly_key_exchange_is_shown_and_worked_on_elsewhere(
    route: str, monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    public, context = loopback.only_dhe(tmp_path)
    monkeypatch.setenv("SSL_CERT_FILE", str(public))
    called: dict[str, set[bool]] = {}
    here = threading.get_ident()
    for method in ("do_handshake", "read", "write"):

        def noted(tls: ssl.SSLObject, *args: Any, real: Any = getattr(ssl.SSLObject, method), name: str = method) -> Any:
            if not tls.server_side:
                called.setdefault(name, set()).add(threading.get_ident() == here)
            return real(tls, *args)

        monkeypatch.setattr(ssl.SSLObject, method, noted)

    async with serve(loopback.answers, context) as server:
        url = f"https://localhost:{server.port}"
        if route == "proxy":
            monkeypatch.setenv("HTTP_PROXY", url)
            url = "http://example.invalid"
        result = await ask(url)

    assert result == OK
    assert called == {"do_handshake": {False}, "read": {False}, "write": {False}}


# --- rows 3 to 6 ----------------------------------------------------------------------------


@pytest.mark.parametrize("way", ["deadline", "cancelled"])
async def test_after_a_call_that_was_given_up_requests_fail_and_then_work_again(
    way: str, tls: ssl.SSLContext, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.setattr(_tls, "_PATIENCE", 0.1)
    async with serve(loopback.answers, tls) as server:
        client = IntrospectionClient(f"https://localhost:{server.port}", timeout=1)
        held = Held(monkeypatch, "do_handshake")
        asking = asyncio.create_task(client.snapshot())
        if way == "cancelled":
            await asyncio.wait_for(held.has_begun(), 10)
            asking.cancel()
            with pytest.raises(asyncio.CancelledError):
                await asking
        else:
            assert await asking == FetchResult(ok=False, error="ConnectTimeout: not connected within 1 s")
        assert not held.in_vain, "the caller was told only after the call had ended"

        both = await asyncio.gather(client.snapshot(), client.health())
        assert [*both, await client.snapshot()] == [BUSY, BUSY, BUSY]
        (thread,) = at_work()
        held.let_go.set()
        thread.join(10)
        assert await client.snapshot() == OK
        await client.aclose()


async def test_of_several_requests_at_once_only_one_call_is_left(tls: ssl.SSLContext, monkeypatch: pytest.MonkeyPatch) -> None:
    """However many requests are given up together, OpenSSL is at work for one of them; the others were waiting for their turn."""
    async with serve(loopback.answers, tls) as server:
        client = IntrospectionClient(f"https://localhost:{server.port}", timeout=1)
        held = Held(monkeypatch, "do_handshake", connection=0)
        results = await asyncio.gather(*(client.snapshot() for _ in range(4)))
        left = at_work()
        held.let_go.set()
        for thread in left:
            thread.join(10)

        assert results == [FetchResult(ok=False, error="ConnectTimeout: not connected within 1 s")] * 4
        assert len(left) == 1
        assert await client.snapshot() == OK
        await client.aclose()


async def test_one_client_does_not_wait_for_another(tls: ssl.SSLContext, monkeypatch: pytest.MonkeyPatch) -> None:
    async with serve(loopback.answers, tls) as server:
        url = f"https://localhost:{server.port}"
        held = Held(monkeypatch, "do_handshake")
        first = asyncio.create_task(ask(url))
        await asyncio.wait_for(held.has_begun(), 10)
        assert await ask(url) == OK
        assert not held.let_go.is_set() and not held.in_vain, "the first one was still held"
        held.let_go.set()
        assert await first == OK


def test_a_call_that_ends_after_its_event_loop_says_nothing(tls: ssl.SSLContext, monkeypatch: pytest.MonkeyPatch) -> None:
    said: list[Any] = []
    monkeypatch.setattr(threading, "excepthook", said.append)
    held = Held(monkeypatch, "do_handshake")

    async def leaves() -> None:
        async with serve(loopback.answers, tls) as server:
            client = IntrospectionClient(f"https://localhost:{server.port}")
            asking = asyncio.create_task(client.snapshot())
            await asyncio.wait_for(held.has_begun(), 10)
            await client.aclose()
            await asking

    asyncio.run(leaves())
    (thread,) = at_work()
    held.let_go.set()
    thread.join(10)

    assert not thread.is_alive()
    assert said == []


async def test_later_requests_fail_at_once(tls: ssl.SSLContext, monkeypatch: pytest.MonkeyPatch) -> None:
    """The moment of waiting counts from the time the call was given up, not from each request."""
    monkeypatch.setattr(_tls, "_PATIENCE", 1.0)
    async with serve(loopback.answers, tls) as server:
        client = IntrospectionClient(f"https://localhost:{server.port}")
        held = Held(monkeypatch, "do_handshake")
        asking = asyncio.create_task(client.snapshot())
        await asyncio.wait_for(held.has_begun(), 10)
        asking.cancel()
        await asyncio.wait({asking})
        await asyncio.sleep(1.1)

        sleeps: list[float] = []
        real = asyncio.sleep

        async def sleep(delay: float, *args: Any) -> Any:
            sleeps.append(delay)
            return await real(delay, *args)

        monkeypatch.setattr(_tls.asyncio, "sleep", sleep)
        assert await client.snapshot() == BUSY
        assert [delay for delay in sleeps if delay] == [], "it waited"
        held.let_go.set()
        await client.aclose()


async def test_the_client_closes_while_openssl_works(tls: ssl.SSLContext, monkeypatch: pytest.MonkeyPatch) -> None:
    async with serve(loopback.answers, tls) as server:
        client = IntrospectionClient(f"https://localhost:{server.port}", timeout=30)
        held = Held(monkeypatch, "do_handshake")
        asking = asyncio.create_task(client.snapshot())
        await asyncio.wait_for(held.has_begun(), 10)
        await client.aclose()
        assert await asking == FetchResult(ok=False, error="client closed")
        assert await server.all_closed()
        assert not held.in_vain, "closing waited for the call"
        held.let_go.set()


async def test_a_cancellation_between_the_work_and_its_waiter_leaves_nothing_stuck(
    tls: ssl.SSLContext, monkeypatch: pytest.MonkeyPatch
) -> None:
    async with serve(loopback.answers, tls) as server:
        client = IntrospectionClient(f"https://localhost:{server.port}")
        loop = asyncio.get_running_loop()
        real = loop.call_soon_threadsafe

        def late(call: Callable[..., Any], *args: Any, **named: Any) -> Any:
            if threading.current_thread() not in at_work():
                return real(call, *args, **named)
            return real(lambda: (call(*args), [task.cancel() for task in client._running]))

        with monkeypatch.context() as patched:
            patched.setattr(loop, "call_soon_threadsafe", late)
            with pytest.raises(asyncio.CancelledError):
                await client.snapshot()
        for thread in at_work():
            thread.join(10)

        assert await client.snapshot() == OK
        await client.aclose()


async def test_a_request_is_not_failed_by_another_one_that_is_cancelled(
    tls: ssl.SSLContext, monkeypatch: pytest.MonkeyPatch
) -> None:
    """As when the cursor moves on in the list of sessions during a refresh."""
    async with serve(loopback.answers, tls) as server:
        client = IntrospectionClient(f"https://localhost:{server.port}")
        held = Held(monkeypatch, "do_handshake")
        trace = asyncio.create_task(client.workflow("r0"))
        await asyncio.wait_for(held.has_begun(), 10)
        refresh = asyncio.create_task(client.snapshot())
        trace.cancel()
        await asyncio.wait({trace})
        await asyncio.sleep(0.05)
        held.let_go.set()

        assert await refresh == OK
        await client.aclose()


def test_one_client_works_in_one_event_loop_after_the_other(tls: ssl.SSLContext, monkeypatch: pytest.MonkeyPatch) -> None:
    """Each time with two requests that meet, because only then a lock belongs to its loop."""
    asked, met, in_vain = [], threading.Event(), []
    real, real_run = ssl.SSLObject.do_handshake, _tls.Threads.run

    async def run(self: _tls.Threads, *args: Any) -> Any:
        asked.append(args)
        if len(asked) == 2:
            met.set()
        return await real_run(self, *args)

    def do_handshake(self: ssl.SSLObject) -> None:
        if not self.server_side and not met.wait(IN_VAIN):  # the first one goes on when the second one is waiting
            in_vain.append(self)
        real(self)

    monkeypatch.setattr(_tls.Threads, "run", run)
    monkeypatch.setattr(ssl.SSLObject, "do_handshake", do_handshake)
    client = None

    async def both() -> list[FetchResult]:
        nonlocal client
        asked.clear()
        met.clear()
        async with serve(loopback.answers, tls) as server:
            client = client or IntrospectionClient(f"https://localhost:{server.port}")
            client._base_url = f"https://localhost:{server.port}"
            return list(await asyncio.gather(client.snapshot(), client.health()))

    assert [asyncio.run(both()) for _ in range(2)] == [[OK, OK], [OK, OK]]
    assert in_vain == []


# --- rows 7 and 8 ---------------------------------------------------------------------------


async def _hangs_up(peer: Peer) -> None:
    await peer.reader.read(65536)
    peer.writer.close()


async def _resets(peer: Peer) -> None:
    """Closes so that the client gets a reset and not an end of the stream."""
    await peer.reader.read(65536)
    peer.writer.get_extra_info("socket").setsockopt(socket.SOL_SOCKET, socket.SO_LINGER, struct.pack("ii", 1, 0))
    peer.writer.transport.abort()


FAILURES = ["not trusted", "another host", "no common suite", "no TLS", "hangs up", "resets"]


@pytest.mark.parametrize("route", ["server", "proxy"])
@pytest.mark.parametrize("failure", FAILURES)
async def test_an_error_is_the_one_of_httpcore(
    failure: str, route: str, monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    public, context = loopback.certificate(tmp_path, host="other.invalid" if failure == "another host" else "localhost")
    if failure != "not trusted":
        monkeypatch.setenv("SSL_CERT_FILE", str(public))
    if failure == "no common suite":  # these need another kind of key
        context.maximum_version = ssl.TLSVersion.TLSv1_2
        context.set_ciphers("DHE-RSA-AES128-GCM-SHA256")
    scripts = {"no TLS": loopback.not_tls, "hangs up": _hangs_up, "resets": _resets}

    async with serve(scripts.get(failure, loopback.answers), None if failure in scripts else context) as server:
        url = f"https://localhost:{server.port}"
        if route == "proxy":
            monkeypatch.setenv("HTTP_PROXY", url)
            url = "http://example.invalid"
        ours = await ask(url)
        monkeypatch.setattr(_tls.Threads, "take_over", lambda self, stream: None)
        theirs = await ask(url)

    assert ours == theirs
    assert str(ours.error).startswith("ConnectError: "), ours
    assert server.requests == []


async def test_the_context_that_was_given_is_used_as_it_is(tls: ssl.SSLContext, monkeypatch: pytest.MonkeyPatch) -> None:
    """One request to a server behind an https proxy: httpcore makes the context for the proxy, the client that for the server."""

    def settings(context: ssl.SSLContext) -> dict[str, Any]:
        names = ("verify_mode", "check_hostname", "verify_flags", "minimum_version", "maximum_version", "options", "security_level")
        kept = {name: getattr(context, name) for name in names}
        return {**kept, "suites": context.get_ciphers(), "authorities": sorted(map(str, context.get_ca_certs()))}

    used: list[tuple[ssl.SSLContext, dict[str, Any], Any]] = []
    real = ssl.SSLContext.wrap_bio

    def wrap_bio(self: ssl.SSLContext, *args: Any, **named: Any) -> ssl.SSLObject:
        if not named.get("server_side"):
            used.append((self, settings(self), named.get("server_hostname")))
        return real(self, *args, **named)

    monkeypatch.setattr(ssl.SSLContext, "wrap_bio", wrap_bio)
    async with serve(loopback.answers, tls) as server, serve(loopback.tunnel(server.port), tls) as between:
        monkeypatch.setenv("HTTPS_PROXY", f"https://localhost:{between.port}")
        client = IntrospectionClient(f"https://server.invalid:{server.port}")
        assert await client.snapshot() == OK
        await client.aclose()

    assert [settings for _, settings, _ in used] == [settings(default_ssl_context()), settings(httpx.create_ssl_context())]
    assert used[1][0] is client._ssl
    assert [name for *_, name in used] == [b"localhost", b"server.invalid"]


async def test_no_thread_to_be_had_is_a_failed_connection(tls: ssl.SSLContext, monkeypatch: pytest.MonkeyPatch) -> None:
    real = threading.Thread.start

    def start(self: threading.Thread) -> None:
        if self.name == "cantus-tui-tls":
            raise RuntimeError("can't start new thread")
        real(self)

    async with serve(loopback.answers, tls) as server:
        monkeypatch.setattr(threading.Thread, "start", start)
        result = await ask(f"https://localhost:{server.port}")
        assert await server.all_closed()

    assert result == FetchResult(ok=False, error="ConnectError: can't start new thread")


async def test_a_stream_without_the_parts_that_are_needed_is_refused(tls: ssl.SSLContext, monkeypatch: pytest.MonkeyPatch) -> None:
    def take_over(self: _tls.Threads, stream: Any) -> None:
        raise AttributeError("_stream")

    monkeypatch.setattr(_tls.Threads, "take_over", take_over)
    async with serve(loopback.answers, tls) as server:
        result = await ask(f"https://localhost:{server.port}")

    assert result == FetchResult(ok=False, error="LocalProtocolError: the answer could not be checked")
    assert server.requests == []
