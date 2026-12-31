"""One deadline per request, and what is left behind when a request ends early (T-0052).

The rows are those of ``reports/T-0052/test-plan.md`` in the epic's folder.
"""

from __future__ import annotations

import asyncio
import gc
import itertools
import socket
import ssl
import time
from collections.abc import Awaitable
from contextlib import suppress
from pathlib import Path
from typing import Any

import httpx
import pytest
import respx

from cantus.tui.client import FetchResult, IntrospectionClient
from tests.tui import loopback
from tests.tui.loopback import OK, Server, serve

pytestmark = [
    pytest.mark.anyio("asyncio"),
    pytest.mark.filterwarnings("error::cantus.CantusDeprecationWarning"),
]

T = 2.0
LATE = FetchResult(ok=False, error="timed out")
CALLS = ["snapshot", "health", "workflow"]


def call(client: IntrospectionClient, name: str = "snapshot") -> Awaitable[FetchResult]:
    return client.workflow("r1") if name == "workflow" else getattr(client, name)()


async def timed(request: Awaitable[FetchResult], limit: float = 6.0) -> tuple[Any, float]:
    """The result and the seconds it took; the test's own limit when the client has none."""
    start = time.monotonic()
    try:
        result: Any = await asyncio.wait_for(request, limit)
    except asyncio.TimeoutError:
        result = f"no result after {limit} s"
    return result, time.monotonic() - start


async def one(url: str, name: str = "snapshot", timeout: float = T) -> tuple[Any, float]:
    client = IntrospectionClient(url, timeout=timeout)
    try:
        return await timed(call(client, name))
    finally:
        await client.aclose()


def head(status: str = "200 OK", length: int = 9999) -> bytes:
    return f"HTTP/1.1 {status}\r\ncontent-length: {length}\r\n\r\n".encode()


# Rows 1 and 2: the deadline covers the whole request.


async def test_a_connected_server_that_is_too_slow_is_timed_out() -> None:
    scripts = {
        "silent": loopback.takes_a_request,
        "headers": loopback.drips(b"HTTP/1.1 200 OK\r\nx: ", b"y", T / 4),
        "body": loopback.drips(head(), b" ", T / 4),
    }

    async def slow(script: str, name: str) -> tuple[Any, float]:
        async with serve(scripts[script]) as server:
            return await one(f"http://127.0.0.1:{server.port}", name)

    cases = [(script, name) for script in scripts for name in CALLS]
    results = await asyncio.gather(*(slow(*case) for case in cases))

    assert {case: r for case, (r, _) in zip(cases, results, strict=True)} == dict.fromkeys(cases, LATE)
    assert all(T <= took < T + 1 for _, took in results), results


async def test_the_time_to_connect_counts(tls: ssl.SSLContext, monkeypatch: pytest.MonkeyPatch) -> None:
    async def slow(peer: loopback.Peer) -> None:
        await peer.request()
        await asyncio.sleep(0.75 * T)
        await peer.send(OK)

    async with serve(slow, tls) as server:
        async with serve(loopback.tunnel(server.port, before=0.75 * T)) as proxy:
            monkeypatch.setenv("HTTPS_PROXY", f"http://127.0.0.1:{proxy.port}")
            result, took = await one(f"https://server.invalid:{server.port}")
            assert len(proxy.requests) == 1

    assert result == LATE
    assert T <= took < T + 1


# Rows 3, 4 and 5: around the deadline.


async def test_a_late_answer_is_timed_out_whatever_its_status_is() -> None:
    async def slow(status: str) -> tuple[Any, float]:
        async with serve(loopback.drips(head(status), b" ", T / 4)) as server:
            return await one(f"http://127.0.0.1:{server.port}", "workflow")

    statuses = ["200 OK", "401 Unauthorized", "404 Not Found", "500 Internal Server Error"]
    results = await asyncio.gather(*map(slow, statuses))

    assert [result for result, _ in results] == [LATE] * len(statuses)


async def test_an_answer_that_is_whole_in_time_is_a_result_although_it_was_slow() -> None:
    async def pauses(peer: loopback.Peer) -> None:
        await peer.request()
        for piece in (OK[:20], OK[20:-1], OK[-1:]):
            await asyncio.sleep(T / 4)
            await peer.send(piece)

    async with serve(pauses) as server:
        result, took = await one(f"http://127.0.0.1:{server.port}")

    assert result == FetchResult(ok=True, data={}, status=200)
    assert took > 0.7 * T


async def test_the_deadline_is_five_seconds_unless_it_is_given() -> None:
    async with serve(loopback.takes_a_request) as server:
        url = f"http://127.0.0.1:{server.port}"
        clients = [IntrospectionClient(url), IntrospectionClient(url, timeout=6)]
        (five, took_five), (six, took_six) = await asyncio.gather(
            *(timed(client.snapshot(), 8) for client in clients)
        )

    assert (five, six) == (LATE, LATE)
    assert 5 <= took_five < 5.9 < 6 <= took_six < 7


# Row 6: what a deadline can be.


@pytest.mark.parametrize(
    "timeout",
    [None, 0, -1, float("inf"), float("nan"), httpx.Timeout(5), True, "5", 10**400],
    ids=["none", "zero", "negative", "infinite", "nan", "httpx", "bool", "text", "too large"],
)
async def test_a_timeout_that_is_no_number_of_seconds_is_refused(timeout: Any) -> None:
    with pytest.raises(ValueError, match="timeout"):
        IntrospectionClient("http://127.0.0.1:9", timeout=timeout)


async def test_a_timeout_is_blamed_before_the_token(monkeypatch: pytest.MonkeyPatch) -> None:
    """T-0085, row 7."""
    monkeypatch.setenv("CANTUS_SERVE_BEARER_TOKEN", "\u5929")
    with pytest.raises(ValueError, match="^timeout"):
        IntrospectionClient("http://127.0.0.1:9", auth_mode="bearer", timeout=0)


@pytest.mark.parametrize("timeout", [1, 0.5])
async def test_whole_and_fractional_seconds_are_accepted(timeout: float) -> None:
    await IntrospectionClient("http://127.0.0.1:9", timeout=timeout).aclose()


# Rows 7 and 8: not connected by the deadline.


def assert_not_connected(result: Any, took: float) -> None:
    assert isinstance(result, FetchResult), result
    assert (result.ok, result.data, result.status) == (False, None, None)
    assert str(result.error).startswith("ConnectTimeout: "), result
    assert took < T + 1


async def test_a_proxy_that_never_answers_is_not_a_slow_server(monkeypatch: pytest.MonkeyPatch) -> None:
    async with serve(loopback.takes_a_request) as proxy:
        monkeypatch.setenv("HTTPS_PROXY", f"http://127.0.0.1:{proxy.port}")
        assert_not_connected(*await one("https://server.invalid:9"))
        assert proxy.requests == ["CONNECT server.invalid:9 HTTP/1.1"]


async def test_a_handshake_that_is_never_answered_is_not_a_slow_server(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    async with serve(loopback.silent) as server:
        assert_not_connected(*await one(f"https://127.0.0.1:{server.port}"))
        async with serve(loopback.tunnel(server.port)) as proxy:
            monkeypatch.setenv("HTTPS_PROXY", f"http://127.0.0.1:{proxy.port}")
            assert_not_connected(*await one(f"https://server.invalid:{server.port}"))
            assert proxy.requests == [f"CONNECT server.invalid:{server.port} HTTP/1.1"]


async def test_a_name_lookup_that_hangs_is_not_a_slow_server(monkeypatch: pytest.MonkeyPatch) -> None:
    release = asyncio.Event()

    async def hangs(*args: Any, **kwargs: Any) -> Any:
        await release.wait()

    monkeypatch.setattr(asyncio.get_running_loop(), "getaddrinfo", hangs)
    assert_not_connected(*await one("http://slow.example"))


async def test_the_connect_timeout_of_the_library_reads_the_same() -> None:
    with respx.mock(base_url="http://tui-test.local") as rmock:
        rmock.get("/introspection").mock(side_effect=httpx.ConnectTimeout("late"))
        assert_not_connected(*await one("http://tui-test.local"))


# Rows 9 and 10: results that are neither.


async def test_a_server_that_is_not_there_or_breaks_off_is_no_timeout(monkeypatch: pytest.MonkeyPatch) -> None:
    async def breaks(peer: loopback.Peer) -> None:
        await peer.request()
        await peer.send(head() + b"{")
        peer.writer.close()

    async def unknown(host: Any, port: Any, **kwargs: Any) -> Any:
        if host == "unknown.example":
            raise socket.gaierror(socket.EAI_NONAME, "not known")
        return await resolve(host, port, **kwargs)

    loop = asyncio.get_running_loop()
    resolve = loop.getaddrinfo
    monkeypatch.setattr(loop, "getaddrinfo", unknown)
    with socket.socket() as used:
        used.bind(("127.0.0.1", 0))
        port = used.getsockname()[1]
    refused, _ = await one(f"http://127.0.0.1:{port}")
    nameless, _ = await one("http://unknown.example")
    async with serve(breaks) as server:
        broken, _ = await one(f"http://127.0.0.1:{server.port}")

    for result, error in ((refused, "ConnectError"), (nameless, "ConnectError"), (broken, "RemoteProtocolError")):
        assert (result.ok, result.data, result.status) == (False, None, None)
        assert result.error.startswith(f"{error}: ")


async def test_a_server_that_goes_silent_later_is_timed_out() -> None:
    async def once(peer: loopback.Peer) -> None:
        await peer.request()
        if len(server.requests) == 1:
            await peer.send(OK)

    async with serve(once) as server:
        client = IntrospectionClient(f"http://127.0.0.1:{server.port}", timeout=T)
        (first, _), (second, _) = await timed(client.snapshot()), await timed(client.snapshot())
        await client.aclose()

    assert (first.ok, second) == (True, LATE)


# Row 11: unfinished requests behind a proxy leave nothing behind.


@pytest.mark.parametrize(
    "way", ["cancelled", "timed out", "cancelled in CONNECT", "timed out in CONNECT", "no TLS"]
)
async def test_unfinished_requests_do_not_use_up_the_client(
    way: str, tls: ssl.SSLContext, monkeypatch: pytest.MonkeyPatch, no_garbage_collection: None
) -> None:
    count, unanswered = 120, way.endswith("in CONNECT")
    async with serve(loopback.not_tls if way == "no TLS" else loopback.silent) as broken:
        async with serve(loopback.answers, tls) as good, serve(
            _switching(loopback.takes_a_request if unanswered else loopback.tunnel(broken.port), good, count)
        ) as proxy:
            monkeypatch.setenv("HTTPS_PROXY", f"http://127.0.0.1:{proxy.port}")
            # Those that are to be cancelled must not meet their deadline first on a slow machine.
            limit = 10 if way.startswith("cancelled") else T
            client = IntrospectionClient(f"https://server.invalid:{good.port}", timeout=limit)
            requests = [asyncio.ensure_future(client.snapshot()) for _ in range(count)]
            if way.startswith("cancelled"):
                with suppress(asyncio.TimeoutError):  # one pool would let only 100 through
                    await proxy.reached(requests=count)
                await asyncio.sleep(0.2)
                for request in requests:
                    request.cancel()
            await asyncio.wait(requests, timeout=T + 3)
            ended_early = sum(request.cancelled() for request in requests)
            in_the_way = len(proxy.requests) if unanswered else sum(p.answered for p in proxy.peers)
            closed = await proxy.all_closed()

            result, _ = await timed(client.snapshot())
            await client.aclose()

    assert in_the_way > 100, "no more than one pool holds got through"
    assert ended_early == (count if way.startswith("cancelled") else 0)
    assert result == FetchResult(ok=True, data={}, status=200)
    assert closed, "a connection was still open a second later"


def _switching(first: loopback.Script, good: Server, count: int) -> loopback.Script:
    """A proxy that runs ``first`` for ``count`` connections and leads the later ones to ``good``."""
    seen = itertools.count()

    async def script(peer: loopback.Peer) -> None:
        await (first if next(seen) < count else loopback.tunnel(good.port))(peer)

    return script


# Row 12: requests at the same time.


async def test_two_requests_at_once_each_get_their_own_result(tls: ssl.SSLContext) -> None:
    gate = asyncio.Event()

    async def second_is_held(peer: loopback.Peer) -> None:
        # The first connection reaches the server; the handshake of the second is never answered.
        await loopback.relay(server.port, None if len(front.peers) == 1 else gate)(peer)

    async with serve(loopback.takes_a_request, tls) as server, serve(second_is_held) as front:
        client = IntrospectionClient(f"https://localhost:{front.port}", timeout=T)
        connected = asyncio.ensure_future(timed(client.snapshot()))
        await front.reached(1)
        await asyncio.sleep(0.2)
        held = asyncio.ensure_future(timed(client.health()))
        (late, _), not_connected = await connected, await held
        await client.aclose()

    assert late == LATE
    assert_not_connected(*not_connected)


async def test_cancelling_one_request_leaves_the_other_alone() -> None:
    async def slow(peer: loopback.Peer) -> None:
        await peer.request()
        await asyncio.sleep(0.4)
        await peer.send(OK)

    async with serve(slow) as server:
        client = IntrospectionClient(f"http://127.0.0.1:{server.port}", timeout=T)
        first = asyncio.ensure_future(client.snapshot())
        second = asyncio.ensure_future(client.health())
        await server.reached(2)
        first.cancel()
        result, _ = await timed(second)
        await client.aclose()

    assert first.cancelled()
    assert result == FetchResult(ok=True, data={}, status=200)


# Row 13: a cancelled request closes its connection, whatever stage it was in.


async def _cancelled(client: IntrospectionClient, server: Server, requests: int) -> tuple[bool, bool]:
    """Cancels a request once ``requests`` have arrived; whether that raised, and the connection closed."""
    request = asyncio.ensure_future(client.snapshot())
    await server.reached(requests=requests)
    await asyncio.sleep(0.15)  # into the handshake, or the wait for more bytes
    until = time.monotonic() + 1  # for both
    request.cancel()
    done, _ = await asyncio.wait({request}, timeout=1)
    return bool(done) and request.cancelled(), await server.all_closed(max(0, until - time.monotonic()))


@pytest.mark.parametrize("stage", ["handshake", "handshake behind a proxy", "headers", "body"])
async def test_cancelling_closes_the_connection(
    stage: str, monkeypatch: pytest.MonkeyPatch, no_garbage_collection: None
) -> None:
    script = {"headers": loopback.takes_a_request, "body": loopback.drips(head(), b" ", 0.05)}.get(
        stage, loopback.silent
    )
    async with serve(script) as server:
        scheme = "http" if stage in ("headers", "body") else "https"
        if stage == "handshake behind a proxy":
            async with serve(loopback.tunnel(server.port)) as proxy:
                monkeypatch.setenv("HTTPS_PROXY", f"http://127.0.0.1:{proxy.port}")
                client = IntrospectionClient(f"https://server.invalid:{server.port}", timeout=5)
                outcome = await _cancelled(client, proxy, requests=1)
        else:
            client = IntrospectionClient(f"{scheme}://127.0.0.1:{server.port}", timeout=5)
            outcome = await _cancelled(client, server, requests=0 if scheme == "https" else 1)
        await client.aclose()

    assert outcome == (True, True), "(raised CancelledError, connection closed)"


# Row 14: cancelled at the instant of the deadline.


@pytest.mark.parametrize("turns", [0, 1, 2, 3])
async def test_a_cancellation_at_the_deadline_is_still_one(turns: int) -> None:
    async with serve(loopback.takes_a_request) as server:
        client = IntrospectionClient(f"http://127.0.0.1:{server.port}", timeout=0.2)
        cancelled = 0
        for _ in range(5):
            request = asyncio.ensure_future(client.snapshot())
            await asyncio.sleep(0.1)
            time.sleep(0.12)  # the deadline passes while the loop stands still
            for _ in range(turns):
                await asyncio.sleep(0)
            was_running = request.cancel()
            await asyncio.wait({request}, timeout=1)
            assert request.cancelled() == was_running
            cancelled += was_running
        await client.aclose()
    assert cancelled, "no request was still running at its deadline"


# Row 15: closing the client ends what is under way.


@pytest.mark.parametrize("stage", ["handshake", "handshake behind a proxy", "headers", "body"])
async def test_closing_the_client_ends_a_request_and_sends_nothing_more(
    stage: str, tls: ssl.SSLContext, monkeypatch: pytest.MonkeyPatch, no_garbage_collection: None
) -> None:
    gate = asyncio.Event()
    script = {"headers": loopback.takes_a_request, "body": loopback.drips(head(), b" ", 0.05)}.get(
        stage, loopback.answers
    )
    if stage in ("headers", "body"):
        gate.set()
    async with serve(script, tls) as server:
        proxied = stage == "handshake behind a proxy"
        way = loopback.tunnel(server.port, gate=gate) if proxied else loopback.relay(server.port, gate)
        async with serve(way) as front:
            if proxied:
                monkeypatch.setenv("HTTPS_PROXY", f"http://127.0.0.1:{front.port}")
            client = IntrospectionClient(f"https://{'server.invalid' if proxied else 'localhost'}:{front.port}", timeout=5)
            request = asyncio.ensure_future(client.snapshot())
            await front.reached()
            await server.reached(connections=0, requests=1 if gate.is_set() else 0)
            await asyncio.sleep(0.2)
            before = len(server.requests)

            start = time.monotonic()
            await asyncio.wait_for(client.aclose(), 3)
            took = time.monotonic() - start
            gate.set()  # the handshake could go on now
            done, _ = await asyncio.wait({request}, timeout=1)
            outcome = request.exception() or request.result() if done else "still running"
            closed = await front.all_closed()
            later, _ = await timed(client.health())
            await asyncio.sleep(0.1)

            assert took < 1
            assert isinstance(outcome, FetchResult) and not outcome.ok, outcome
            assert closed, "a connection was still open a second later"
            assert isinstance(later, FetchResult) and not later.ok, later
            assert len(server.requests) == before
            assert len(front.peers) == 1
            assert len(front.requests) == proxied, "CONNECT"


# Found by the reviews of this ticket.


@pytest.mark.parametrize("proxy", ["socks4://127.0.0.1:9", "127.0.0.1:x"])
async def test_a_proxy_setting_that_becomes_unusable_is_a_failed_request(
    proxy: str, monkeypatch: pytest.MonkeyPatch
) -> None:
    """The settings are read at every request; on Windows and macOS they can change under the TUI."""
    client = IntrospectionClient("https://server.invalid:9", timeout=T)
    monkeypatch.setenv("ALL_PROXY", proxy)

    for name in CALLS:
        result, _ = await timed(call(client, name))
        assert isinstance(result, FetchResult)
        assert (result.ok, result.status) == (False, None)
        assert result.error == "ConnectError: the proxy settings cannot be used"
    await client.aclose()


@pytest.mark.parametrize("mode", ["bearer", "api-key"])
async def test_the_client_keeps_no_token_that_a_dump_of_it_would_show(
    mode: str, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.setenv("CANTUS_SERVE_BEARER_TOKEN", "PROBETOKEN")
    monkeypatch.setenv("CANTUS_SERVE_API_KEY", "PROBETOKEN")

    assert "PROBETOKEN" not in repr(vars(IntrospectionClient("http://127.0.0.1:9", auth_mode=mode)))


@pytest.mark.parametrize("error", [RecursionError, NotImplementedError, MemoryError])
async def test_a_defect_while_a_request_is_set_up_is_not_taken_for_a_proxy(
    error: type[Exception], monkeypatch: pytest.MonkeyPatch
) -> None:
    client = IntrospectionClient("http://127.0.0.1:9", timeout=T)

    def fails(*args: Any, **kwargs: Any) -> None:
        raise error

    monkeypatch.setattr(httpx, "AsyncClient", fails)
    with pytest.raises(error):
        await client.snapshot()


async def test_a_second_cancellation_still_waits_until_the_connection_is_closed() -> None:
    async with serve(loopback.takes_a_request) as server:
        client = IntrospectionClient(f"http://127.0.0.1:{server.port}", timeout=5)
        others = asyncio.all_tasks()
        request = asyncio.ensure_future(client.snapshot())
        await server.reached(requests=1)
        others |= {task for task in asyncio.all_tasks() if "accept" in repr(task.get_coro())}
        request.cancel()
        await asyncio.sleep(0)
        request.cancel()
        await asyncio.wait({request}, timeout=1)

        assert request.cancelled()
        assert asyncio.all_tasks() - others == set(), "a request goes on after its caller was told"
        assert await server.all_closed()


# Found by the independent verification of pull request 100.


async def test_a_server_whose_certificate_is_not_trusted_gets_no_request(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    _, context = loopback.certificate(tmp_path)  # unlike the fixture ``tls``: not made known
    monkeypatch.setenv("CANTUS_SERVE_BEARER_TOKEN", "PROBETOKEN")

    async with serve(loopback.answers, context) as server:
        client = IntrospectionClient(f"https://localhost:{server.port}", auth_mode="bearer", timeout=T)
        results = [(await timed(call(client, name)))[0] for name in CALLS]
        await client.aclose()

    for result in results:
        assert (result.ok, result.data, result.status) == (False, None, None)
        assert str(result.error).startswith("ConnectError: ") and "CERTIFICATE_VERIFY_FAILED" in result.error
    assert server.requests == []


@pytest.mark.parametrize("stage", ["answered", "headers", "body"])
async def test_a_request_that_ended_by_itself_leaves_nothing_behind(
    stage: str, no_garbage_collection: None
) -> None:
    """An answered one, and those whose deadline came after they had been sent."""
    script = {
        "answered": loopback.answers,
        "headers": loopback.takes_a_request,
        "body": loopback.drips(head(), b" ", 0.05),
    }[stage]
    async with serve(script) as server:
        client = IntrospectionClient(f"http://127.0.0.1:{server.port}", timeout=T)
        result, _ = await timed(client.snapshot())
        closed = await server.all_closed()
        kept = repr(vars(client))
        await client.aclose()

    assert result == (FetchResult(ok=True, data={}, status=200) if stage == "answered" else LATE)
    assert closed, "a connection was still open a second later"
    assert "Task" not in kept


async def test_closing_the_client_ends_every_request_under_way(no_garbage_collection: None) -> None:
    async with serve(loopback.takes_a_request) as server:
        client = IntrospectionClient(f"http://127.0.0.1:{server.port}", timeout=5)
        requests = [asyncio.ensure_future(call(client, name)) for name in CALLS]
        await server.reached(len(CALLS), len(CALLS))
        await client.aclose()
        await asyncio.sleep(0)  # the callers hear of it one turn after their requests have ended
        at_once = [request.done() for request in requests]
        closed = await server.all_closed()
        later, _ = await timed(client.snapshot())

    assert at_once == [True] * len(CALLS), "aclose returned while a request was still under way"
    ended = FetchResult(ok=False, error="client closed")
    assert [request.result() for request in requests] == [ended] * len(CALLS)
    assert later == ended
    assert closed, "a connection was still open a second later"


async def test_closing_the_client_waits_half_a_second_at_most(monkeypatch: pytest.MonkeyPatch) -> None:
    release, asked = asyncio.Event(), asyncio.Event()

    async def deaf(*args: Any, **kwargs: Any) -> Any:
        asked.set()
        while not release.is_set():
            with suppress(asyncio.CancelledError):
                await release.wait()
        raise socket.gaierror(socket.EAI_NONAME, "not known")

    monkeypatch.setattr(asyncio.get_running_loop(), "getaddrinfo", deaf)
    client = IntrospectionClient("http://deaf.example", timeout=5)
    request = asyncio.ensure_future(client.snapshot())
    await asyncio.wait_for(asked.wait(), 3)
    _, took = await timed(client.aclose(), 3)
    release.set()
    await asyncio.wait({request}, timeout=3)

    assert 0.4 < took < 1


@pytest.mark.anyio("asyncio")
async def test_a_failure_during_the_cancellation_is_not_reported_by_asyncio(monkeypatch: pytest.MonkeyPatch) -> None:
    """As when a broken proxy answers in the moment in which the caller gives up."""

    async def fails(self: Any, path: str, scope: Any) -> Any:
        with scope:
            await asyncio.sleep(60)
        raise RuntimeError("while it is cancelled")

    monkeypatch.setattr(IntrospectionClient, "_fetch", fails)
    reported: list[dict[str, Any]] = []
    asyncio.get_running_loop().set_exception_handler(lambda _, context: reported.append(context))
    call_ = asyncio.ensure_future(IntrospectionClient("http://127.0.0.1:9").health())
    await asyncio.sleep(0)
    await asyncio.sleep(0)
    call_.cancel()
    with pytest.raises(asyncio.CancelledError):
        await call_
    del call_
    gc.collect()
    await asyncio.sleep(0)
    assert reported == []
