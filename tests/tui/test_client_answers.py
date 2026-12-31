"""What the client takes from a server: no more than 1 MiB, nothing compressed, and no answer that ends the app (T-0053).

The rows are those of ``reports/T-0053/test-plan.md`` in the epic's folder.
"""

from __future__ import annotations

import asyncio
import gc
import gzip
import http.cookiejar
import os
import ssl
import subprocess
import sys
import time
from pathlib import Path
from typing import Any

import httpcore
import httpx
import pytest

import cantus.tui.client as module
from cantus.tui._framing import Framing, look_at_what_it_reads
from cantus.tui.client import FetchResult, IntrospectionClient
from tests.tui import loopback
from tests.tui.loopback import Peer, serve
from tests.tui.test_client_deadline import CALLS, LATE, call, timed

pytestmark = [
    pytest.mark.anyio("asyncio"),
    pytest.mark.filterwarnings("error::cantus.CantusDeprecationWarning"),
]

T = 2.0
MIB = 1024 * 1024
TOO_LARGE, COMPRESSED = "response too large", "compressed response"


def failed(error: str, status: int | None) -> FetchResult:
    return FetchResult(ok=False, error=error, status=status)


def head(status: str = "200 OK", *headers: str, length: int | None = 0) -> bytes:
    lines = [f"HTTP/1.1 {status}", *headers, *([] if length is None else [f"content-length: {length}"])]
    return ("\r\n".join(lines) + "\r\n\r\n").encode()


def json_of(size: int) -> bytes:
    return b"{}".ljust(size)


def sends(*pieces: bytes, close: bool = False) -> loopback.Script:
    """Takes one request, sends the pieces, and stays silent or closes."""

    async def script(peer: Peer) -> None:
        await peer.request()
        for piece in pieces:
            await peer.send(piece)
        if close:
            peer.writer.close()

    return script


async def ask(script: loopback.Script, name: str = "snapshot", timeout: float = T, **options: Any) -> tuple[Any, float]:
    """The result of one request and the seconds it took; an exception instead of a result when it raised."""
    async with serve(script) as server:
        client = IntrospectionClient(f"http://127.0.0.1:{server.port}", timeout=timeout, **options)
        try:
            return await timed(call(client, name), 9)
        except Exception as error:
            return error, 0.0
        finally:
            await client.aclose()


# Rows 1 to 4: the size.


def chunked(body: bytes) -> bytes:
    pieces = [body[i : i + 50_000] for i in range(0, len(body), 50_000)]
    framed = b"".join(b"%x\r\n%b\r\n" % (len(piece), piece) for piece in pieces)
    return head("200 OK", "transfer-encoding: chunked", length=None) + framed + b"0\r\n\r\n"


@pytest.mark.parametrize("name", CALLS)
@pytest.mark.parametrize("framing", ["length", "chunks"])
async def test_a_body_has_one_mebibyte_at_most(name: str, framing: str) -> None:
    def answer(size: int) -> bytes:
        return chunked(json_of(size)) if framing == "chunks" else head(length=size) + json_of(size)

    fits, _ = await ask(sends(answer(MIB)), name)
    over, _ = await ask(sends(answer(MIB + 1)), name)

    assert fits == FetchResult(ok=True, data={}, status=200)
    assert over == failed(TOO_LARGE, 200)


async def test_the_client_stops_reading_at_the_limit() -> None:
    result, took = await ask(sends(head(length=10 * MIB) + json_of(MIB + 1)), timeout=4)

    assert result == failed(TOO_LARGE, 200)
    assert took < 2


async def test_a_server_cannot_send_much_more_than_the_limit(no_garbage_collection: None) -> None:
    sent = 0

    async def offers(peer: Peer) -> None:
        nonlocal sent
        await peer.request()
        await peer.send(head(length=100_000_000))
        for _ in range(100_000_000 // 65536):
            await peer.send(b" " * 65536)
            sent += 65536

    async with serve(offers) as server:
        client = IntrospectionClient(f"http://127.0.0.1:{server.port}", timeout=4)
        before = asyncio.all_tasks()
        result, _ = await timed(client.snapshot())
        # Python closes a generator that was left early in a task of its own, some turns later.
        for _ in range(100):
            left = {t for t in asyncio.all_tasks() - before if "accept" not in repr(t.get_coro())}
            if not left:
                break
            await asyncio.sleep(0.01)
        closed = await server.all_closed()

    assert result == failed(TOO_LARGE, 200)
    assert sent < 20_000_000
    assert closed, "the connection was still open a second later"
    assert left == set()


async def test_a_declared_length_is_not_believed() -> None:
    result, _ = await ask(loopback.drips(head(length=10 * MIB), b" ", T / 4))

    assert result == LATE


@pytest.mark.parametrize(("status", "code"), [("401 U", 401), ("404 N", 404), ("500 E", 500)])
async def test_an_error_answer_has_the_same_limit(status: str, code: int) -> None:
    result, _ = await ask(sends(head(status, length=MIB + 1) + json_of(MIB + 1)), "workflow")

    assert result == failed(TOO_LARGE, code)


# Rows 5 to 7: compression.


async def test_every_request_asks_for_an_answer_that_is_not_compressed() -> None:
    asked: list[list[bytes]] = []

    async def reads(peer: Peer) -> None:
        lines = (await peer.reader.readuntil(b"\r\n\r\n")).lower().splitlines()
        asked.append([line for line in lines if line.startswith(b"accept-encoding")])
        await peer.send(loopback.OK)

    for name in CALLS:
        assert (await ask(reads, name))[0].ok
    assert asked == [[b"accept-encoding: identity"]] * len(CALLS)


@pytest.mark.parametrize(
    "headers",
    [[], [""], ["identity"], ["Identity"], ["identity, identity"], ["identity", "identity"]],
    ids=["none", "empty", "identity", "capital", "list", "twice"],
)
async def test_an_answer_that_is_not_encoded_is_a_normal_one(headers: list[str]) -> None:
    lines = [f"Content-Encoding: {value}" for value in headers]
    result, _ = await ask(sends(head("200 OK", *lines, length=2) + b"{}"))

    assert result == FetchResult(ok=True, data={}, status=200)


@pytest.mark.parametrize("coding", ["gzip", "br", "deflate", "zstd", "nonsense", "identity, gzip"])
async def test_an_encoded_answer_is_refused_whatever_its_status_is(coding: str) -> None:
    for status, code in (("200 OK", 200), ("401 U", 401), ("404 N", 404), ("500 E", 500)):
        body = gzip.compress(b"{}")
        answer = head(status, f"Content-Encoding: {coding}", length=len(body)) + body
        for name in CALLS:
            assert (await ask(sends(answer), name))[0] == failed(COMPRESSED, code)


async def test_an_encoded_answer_is_refused_before_its_body() -> None:
    result, took = await ask(loopback.drips(head("200 OK", "content-encoding: gzip", length=999), b" ", 0.2), timeout=4)

    assert result == failed(COMPRESSED, 200)
    assert took < 2


# Rows 8 to 10: answers that are no good.

ODD = ["about:blank", "mailto:x", "http://xn--a/", "//xn--a/", "/" + "x" * 65_530, "http://h:abc/"]
USUAL = ["", "/天", "/login"]


@pytest.mark.parametrize("name", CALLS)
@pytest.mark.parametrize("location", ODD + USUAL, ids=lambda value: value[:14] or "empty")
async def test_a_redirect_is_a_failed_answer(location: str, name: str) -> None:
    result, _ = await ask(sends(head("302 Found", f"Location: {location}")), name)

    assert result == failed("HTTP 302", 302)


@pytest.mark.parametrize("status", [301, 303, 307, 308])
async def test_every_kind_of_redirect_is_a_failed_answer(status: int) -> None:
    result, _ = await ask(sends(head(f"{status} Moved", "Location: //xn--a/")))

    assert result == failed(f"HTTP {status}", status)


@pytest.mark.parametrize("mode", ["bearer", "api-key"])
async def test_a_redirect_leaves_the_credential_out_of_the_result(mode: str, monkeypatch: pytest.MonkeyPatch) -> None:
    """Before, `//xn--a/` raised through frames that hold the headers, and httpx does not mask an API key."""
    monkeypatch.setenv("CANTUS_SERVE_BEARER_TOKEN", "PROBETOKEN")
    monkeypatch.setenv("CANTUS_SERVE_API_KEY", "PROBETOKEN")
    result, _ = await ask(sends(head("302 Found", "Location: //xn--a/")), auth_mode=mode)

    assert isinstance(result, FetchResult) and "PROBETOKEN" not in repr(result)


async def test_the_target_of_a_redirect_is_never_asked() -> None:
    async with serve(loopback.answers) as target:
        there = f"Location: http://127.0.0.1:{target.port}/"
        result, _ = await ask(sends(head("302 Found", there)))
        assert target.peers == []

    assert result == failed("HTTP 302", 302)


@pytest.mark.parametrize("begun", [False, True], ids=["before the headers", "in the body"])
async def test_a_damaged_tls_record_is_a_failed_connection(begun: bool, tls: ssl.SSLContext) -> None:
    async def breaks(peer: Peer) -> None:
        await peer.request()
        if begun:
            await peer.send(head(length=100) + b"{")
            await asyncio.sleep(0.1)
        raw = peer.writer.get_extra_info("socket")
        os.write(raw.fileno(), b"\x17\x03\x03\x00\x20" + b"A" * 32)

    async with serve(breaks, tls) as server:
        client = IntrospectionClient(f"https://localhost:{server.port}", timeout=T)
        result, _ = await timed(client.snapshot())
        await client.aclose()

    assert isinstance(result, FetchResult)
    assert (result.ok, result.data, result.status) == (False, None, None)
    assert str(result.error).startswith("SSLError: ")


@pytest.mark.parametrize(
    "pieces",
    [[b"hello\r\n\r\n"], [b"HTTP/1.1 200 OK\r\nx: " + b"y" * 300_000], []],
    ids=["no HTTP", "headers without end", "closed"],
)
async def test_an_answer_that_breaks_the_protocol_is_a_failed_connection(pieces: list[bytes]) -> None:
    result, _ = await ask(sends(*pieces, close=True))

    assert isinstance(result, FetchResult)
    assert (result.ok, result.status) == (False, None)
    assert result.error != LATE.error


@pytest.mark.parametrize("status", ["407 Proxy Authentication Required", "502 Bad Gateway"])
async def test_a_proxy_that_refuses_is_a_failed_connection(status: str, monkeypatch: pytest.MonkeyPatch) -> None:
    async with serve(sends(head(status))) as proxy:
        monkeypatch.setenv("HTTPS_PROXY", f"http://127.0.0.1:{proxy.port}")
        client = IntrospectionClient("https://server.invalid:9", timeout=T)
        result, _ = await timed(client.snapshot())
        await client.aclose()

    assert (result.ok, result.status) == (False, None)
    assert str(result.error).startswith("ProxyError: ")


async def test_continue_without_end_is_timed_out() -> None:
    async def goes_on(peer: Peer) -> None:
        await peer.request()
        while True:
            await peer.send(b"HTTP/1.1 100 \r\n\r\n" * 4096)

    result, took = await ask(goes_on)

    assert result == LATE
    assert took < T + 1


# Rows 21 to 23: found by the reviews.


SLOW = "RemoteProtocolError: an answer that would cost too much to read"
CHUNKED = b"HTTP/1.1 200 OK\r\ntransfer-encoding: chunked\r\n\r\n"
UNCHECKED = FetchResult(ok=False, error="LocalProtocolError: the answer could not be checked")
RUN = 20_000


def _spaces(where: str, number: int, end: bytes) -> bytes:
    """An answer with a run of spaces in its framing; ``end`` comes right after it."""
    run = b"a:" + b" " * number + end + b"\r\n"
    if where == "folded":
        run = b"a:\n" + b" \n" * number + b" " + end + b"\r\n"
    if where == "trailer":
        return CHUNKED + b"2\r\n{}\r\n0\r\n" + run + b"\r\n"
    if where == "chunk":
        return CHUNKED + b"2;x" + b" " * number + end + b"\r\n{}\r\n0\r\n\r\n"
    if where == "second chunk":
        return CHUNKED + b"1\r\n{\r\n1; x" + b"\t" * number + end + b"\r\n}\r\n0\r\n\r\n"
    start = b"HTTP/1.1 100 Continue\r\n\r\n" if where == "after a 100" else b""
    return start + b"HTTP/1.1 200 OK\r\n" + run + b"content-length: 2\r\n\r\n{}"


def _runs(where: str) -> bytes:
    """Many runs, each too short to be refused for itself."""
    run = b" " * 99 + b"x"
    if where == "chunk":
        return CHUNKED + b"5;" + run * 1500 + b"\n\r\n"
    return b"HTTP/1.1 200 OK\r\na:" + run * 1000 + b"\0\r\n\r\n"


@pytest.mark.parametrize("where", ["header", "chunk"])
async def test_many_short_runs_do_not_hold_the_loop(where: str) -> None:
    start = time.thread_time()
    result, _ = await ask(sends(_runs(where)))

    assert (result.ok, result.status) == (False, None)
    assert result.error == SLOW
    assert time.thread_time() - start < 0.5


@pytest.mark.parametrize(
    ("start", "most"),
    [
        (b"HTTP/1.1 200 OK\r\na:", b" " * 99),
        (CHUNKED + b"2;", b" " * 99),
        (CHUNKED + b"2\r\n{}\r\n0\r\na:", b" " * 99),
        (CHUNKED, b"2;".ljust(4094, b"x")),  # 4096 with its line end
        (b"", b"HTTP/1.1 200 ".ljust(4094, b"x")),
        (b"HTTP/1.1 103 Early Hints\r\n\r\n", b"HTTP/1.1 200 ".ljust(4094, b"x")),
    ],
    ids=["head", "chunk", "trailer", "length of a chunk's line", "of the status line", "of a second one"],
)
def test_the_limits_of_the_framing(start: bytes, most: bytes) -> None:
    Framing().look_at(start + most + b"\r\n" if len(most) > 99 else start + most + b"x")
    with pytest.raises(httpcore.RemoteProtocolError):
        Framing().look_at(start + most + most[-1:] + (b"\r\n" if len(most) > 99 else b"x"))


@pytest.mark.parametrize("piece", [70_000, 3000], ids=["at once", "in pieces"])
async def test_a_long_status_line_is_refused(piece: int) -> None:
    """h11's patterns for such lines make the process keep hundreds of MB, and none of it is body."""
    answer = b"HTTP/1.1 200 " + b"R" * 60_000 + b"\r\ncontent-length: 2\r\n\r\n{}"
    result, _ = await ask(sends(*(answer[at : at + piece] for at in range(0, len(answer), piece))))

    assert result == FetchResult(ok=False, error=SLOW)


@pytest.mark.parametrize("piece", [70_000, 5], ids=["at once", "in pieces"])
@pytest.mark.parametrize("line", [b"\ty", b" y", b"\ty\r\n", b" y\n"], ids=["tabs", "spaces", "continued", "with line feeds"])
@pytest.mark.parametrize("start", [b"HTTP/1.1 200 OK\r\nb: 1\r\nabc:x", CHUNKED + b"0\r\nabc:x"], ids=["header", "trailer"])
def test_a_header_has_a_limited_number_of_spaces(start: bytes, line: bytes, piece: int) -> None:
    def look(spaces: int) -> None:
        framing, answer = Framing(), start + (b"\r\n" if line.endswith(b"\n") else b"") + line * spaces + b"\r\nb: 1\r\n\r\n"
        for at in range(0, len(answer), piece):
            framing.look_at(answer[at : at + piece])

    look(4096)
    with pytest.raises(httpcore.RemoteProtocolError):
        look(4097)


def test_a_header_that_comes_alone_is_not_part_of_the_status_line() -> None:
    framing = Framing()
    framing.look_at(b"HTTP/1.1 302 Found\r\n")
    framing.look_at(b"location: /" + b"x" * 65_530)


@pytest.mark.parametrize("piece", [70_000, 5], ids=["at once", "in pieces"])
@pytest.mark.parametrize("start", [b"HTTP/1.1 200 OK\r\n", CHUNKED + b"0\r\n"], ids=["head", "trailer"])
def test_a_head_has_a_limited_number_of_lines(start: bytes, piece: int) -> None:
    """33,000 headers of one letter make the process keep 150 MB."""

    def look(lines: int) -> None:
        framing, answer = Framing(), start + b"a:\n" * lines
        for at in range(0, len(answer), piece):
            framing.look_at(answer[at : at + piece])

    most = 4095 if start.endswith(b"OK\r\n") else 4096  # the status line is one of them
    look(most)
    with pytest.raises(httpcore.RemoteProtocolError):
        look(most + 1)


def test_the_lines_of_several_heads_do_not_add_up() -> None:
    lines = b"a:\r\n" * 3000 + b"\r\n"
    Framing().look_at((b"HTTP/1.1 103 Early Hints\r\n" + lines) * 2 + b"HTTP/1.1 200 OK\r\n" + lines)


async def test_many_headers_are_normal() -> None:
    result, _ = await ask(sends(head("200 OK", *["x: " + "y z" * 2000] * 15, length=2) + b"{}"))

    assert result == FetchResult(ok=True, data={}, status=200)


@pytest.mark.parametrize("name", ["Transfer-Encoding", "TRANSFER-ENCODING", "transfer-Encoding"])
def test_chunks_are_announced_in_any_spelling(name: str) -> None:
    announced = b"HTTP/1.1 200 OK\r\n" + name.encode() + b": chunked\r\n\r\n"
    with pytest.raises(httpcore.RemoteProtocolError):
        Framing().look_at(announced + b"2;" + b" " * 100)


def test_a_head_can_end_with_line_feeds_alone() -> None:
    Framing().look_at(b"HTTP/1.1 200 OK\ncontent-length: 5002\n\n[" + b" " * 5000 + b"1]")


def test_the_line_of_a_chunk_ends_only_with_both_characters() -> None:
    with pytest.raises(httpcore.RemoteProtocolError):
        Framing().look_at(CHUNKED + b"4e20;x\n" + b" " * 100)


def test_a_line_feed_does_not_make_the_line_of_a_chunk_shorter() -> None:
    with pytest.raises(httpcore.RemoteProtocolError):
        Framing().look_at(CHUNKED + b"2;x\n" + b"y" * 4096)


MEMORY = """
import resource, sys, h11, httpcore
from cantus.tui._framing import Framing
OK, REST = b"HTTP/1.1 200 OK\\r\\n", b"\\r\\ncontent-length: 2\\r\\n\\r\\n{}"
CHUNKED = OK + b"transfer-encoding: chunked\\r\\n\\r\\n"
SHAPES = {
    "status line": lambda n: b"HTTP/1.1 200 " + b"R" * n + REST,
    "tabs": lambda n: OK + b"a:x" + b"\\ty" * n + REST,
    "words": lambda n: OK + b"a:x" + b" yyy" * n + REST,
    "headers of words": lambda n: OK + (b"a:x" + b" y" * n + b"\\r\\n") * min(11, 90_000 // (2 * n + 5)) + REST[2:],
    "lines": lambda n: OK + b"a:\\n" * n + REST[2:],
    "chunk line": lambda n: CHUNKED + b"2;" + b"x" * n + b"\\r\\n{}\\r\\n0\\r\\n\\r\\n",
}
shape, size = SHAPES[sys.argv[1]], int(sys.argv[2])
def taken(answer):
    try:
        Framing().look_at(answer)
    except httpcore.RemoteProtocolError:
        return False
    return True
def most():
    return resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 2**20
low, high = (size, size) if size else (1, 24_000)  # the most that is taken; httpcore gives up at 100 KiB
while low < high:
    middle = (low + high + 1) // 2
    low, high = (middle, high) if taken(shape(middle)) else (low, middle - 1)
answer, before = shape(low), most()
for _ in range(100):
    connection = h11.Connection(h11.CLIENT)
    connection.send(h11.Request(method="GET", target="/", headers=[("host", "x")]))
    connection.send(h11.EndOfMessage())
    connection.receive_data(answer)
    while not isinstance(connection.next_event(), h11.EndOfMessage):
        pass
print(low, round(most() - before))
"""


def _kept(shape: str, size: int = 0) -> int:
    """What h11 keeps in a process of its own, in MB; without a size for the most of the shape that is taken."""
    root = Path(__file__).resolve().parents[2]
    line = [sys.executable, "-c", MEMORY, shape, str(size)]
    done = subprocess.run(line, cwd=root, capture_output=True, text=True, timeout=60)
    assert done.returncode == 0, done.stderr
    return int(done.stdout.split()[1])


# On Linux the control below keeps little too, so there these tests would pass and show nothing.
macos = pytest.mark.skipif(sys.platform != "darwin", reason="the effect was found on macOS only")


@macos
@pytest.mark.parametrize("shape", ["status line", "tabs", "words", "headers of words", "lines", "chunk line"])
def test_what_the_limits_let_through_keeps_little_memory(shape: str) -> None:
    """Needs a Mac, and Python 3.10 as well: the `memory` job of test.yml runs it on both 3.10 and 3.13.

    With uv's builds. With python.org's 3.10.11 both controls failed on GitHub's macOS (45 and 25 MB): there this shows nothing.
    """
    assert _kept(shape) < 40


@macos
@pytest.mark.parametrize("shape", ["status line", "tabs"])
def test_that_memory_can_be_measured(shape: str) -> None:
    """The control: what is refused does keep much. When this fails, the test above shows nothing."""
    assert _kept(shape, 40_000) > 100


@pytest.mark.parametrize("before", [b"HTTP/1.1 200 OK\r\n" + b"a:\n" * 4000, b"HTTP/1.1 200 " + b"x" * 4000, CHUNKED + b"64\r\nxx"])
def test_a_new_answer_begins_with_nothing_of_the_old(before: bytes) -> None:
    def after(answer: bytes) -> None:
        framing = Framing()
        framing.look_at(before)
        framing.restart()
        assert not framing.seen
        framing.look_at(answer)

    after(b"HTTP/1.1 200 OK\r\n" + b"a:\n" * 4000 + b"b:" + b" x" * 4096 + b"\n\n")
    for refused in (b"HTTP/1.1 200 ".ljust(4097, b"x"), b"HTTP/1.1 200 OK\r\na:" + b" " * 100):
        with pytest.raises(httpcore.RemoteProtocolError):
            after(refused)


async def _nothing(self: Any, name: str, info: dict[str, Any]) -> None:
    """An httpcore that reports nothing."""


async def test_an_answer_that_nobody_looked_at_is_not_taken(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(httpcore._trace.Trace, "atrace", _nothing)
    result, _ = await ask(sends(head(length=2) + b"{}"))
    assert result == UNCHECKED


async def test_nor_one_that_is_read_in_another_way(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(module, "look_at_what_it_reads", lambda stream: Framing())
    result, _ = await ask(sends(head(length=2) + b"{}"))
    assert result == UNCHECKED


async def test_a_connection_that_cannot_be_looked_at_does_not_end_the_app(monkeypatch: pytest.MonkeyPatch) -> None:
    def cannot(stream: Any) -> Framing:
        raise AttributeError("'Stream' object attribute 'read' is read-only")

    monkeypatch.setattr(module, "look_at_what_it_reads", cannot)
    result, _ = await ask(sends(head(length=2) + b"{}"))
    assert result == UNCHECKED


async def test_a_connection_that_nobody_looks_at_is_not_used(monkeypatch: pytest.MonkeyPatch) -> None:
    """As with an httpcore that reports a new connection under another name."""
    monkeypatch.setattr(module, "look_at_what_it_reads", lambda stream: None)
    async with serve(loopback.answers) as server:
        client = IntrospectionClient(f"http://127.0.0.1:{server.port}", timeout=T)
        result, _ = await timed(client.snapshot())
        await client.aclose()
        await server.all_closed()

    assert result == UNCHECKED
    assert server.requests == []


@pytest.mark.parametrize(
    ("renames", "proxy", "seen"),
    [
        (["connection"], None, []),
        (["connection", "proxy"], "https", []),
        (["proxy"], "https", ["CONNECT"]),
        (["proxy"], "http", ["CONNECT"]),
    ],
)
async def test_nor_one_whose_tls_nobody_looks_at(
    renames: list[str], proxy: str | None, seen: list[str], tls: ssl.SSLContext, monkeypatch: pytest.MonkeyPatch
) -> None:
    """The same for the TLS on it, to the proxy or through it."""
    trace = httpcore._trace.Trace.atrace

    async def renamed(self: Any, name: str, info: dict[str, Any]) -> None:
        await trace(self, name.replace("start_tls", "wrap_tls") if self.prefix in renames else name, info)

    monkeypatch.setattr(httpcore._trace.Trace, "atrace", renamed)
    async with serve(loopback.answers, tls) as server:
        async with serve(loopback.tunnel(server.port), tls if proxy == "https" else None) as between:
            if proxy:
                monkeypatch.setenv("HTTPS_PROXY", f"{proxy}://localhost:{between.port}")
            host = "server.invalid" if proxy else "localhost"
            client = IntrospectionClient(f"https://{host}:{server.port}", timeout=T)
            result, _ = await timed(client.snapshot())
            await client.aclose()
            await server.all_closed()
            await between.all_closed()

    assert result == UNCHECKED
    assert server.requests == []
    assert [request.split()[0] for request in between.requests] == seen
    assert bool(between.peers) is bool(proxy)


async def test_a_proxy_that_speaks_tls_itself_works(tls: ssl.SSLContext, monkeypatch: pytest.MonkeyPatch) -> None:
    async with serve(loopback.answers, tls) as server, serve(loopback.answers, tls) as forwards:
        async with serve(loopback.tunnel(server.port), tls) as between:
            monkeypatch.setenv("HTTPS_PROXY", f"https://localhost:{between.port}")
            monkeypatch.setenv("HTTP_PROXY", f"https://localhost:{forwards.port}")
            for url in (f"https://server.invalid:{server.port}", "http://example.invalid"):
                client = IntrospectionClient(url, timeout=T)
                result, _ = await timed(client.snapshot())
                await client.aclose()
                assert result.ok, (url, result.error)
        assert between.requests == [f"CONNECT server.invalid:{server.port} HTTP/1.1"] and len(forwards.peers) == 1


FRAMING = ["header", "folded", "after a 100", "chunk", "second chunk", "trailer"]


@pytest.mark.parametrize("piece", [0, 700, 7], ids=["at once", "in pieces", "in crumbs"])
@pytest.mark.parametrize("where", FRAMING)
async def test_spaces_in_the_framing_do_not_hold_the_loop(where: str, piece: int) -> None:
    """h11 reads them with patterns that take time by the square of their number: 90,000 hold it for up to a minute."""
    answer = _spaces(where, RUN if piece != 7 else 2000, b"\n" if "chunk" in where else b"\0")

    async def slowly(peer: Peer) -> None:
        await peer.request()
        for start in range(0, len(answer), piece or len(answer)):
            await peer.send(answer[start : start + (piece or len(answer))])
            await asyncio.sleep(0)  # lets the client read, so that the pieces stay pieces
            await asyncio.sleep(0)

    start = time.thread_time()
    result, _ = await ask(slowly)

    assert result == FetchResult(ok=False, error=SLOW)
    assert time.thread_time() - start < (0.5 if piece != 7 else 1)


@pytest.mark.parametrize("where", [w for w in FRAMING if w != "folded"])
async def test_some_spaces_in_the_framing_are_normal(where: str) -> None:
    result, _ = await ask(sends(_spaces(where, 90, b"x")))

    assert result == FetchResult(ok=True, data={}, status=200)


@pytest.mark.parametrize("framing", ["length", "chunks", "small chunks", "until closed"])
async def test_no_number_of_spaces_in_a_body_matters(framing: str) -> None:
    """Whoever calls a Tool chooses the names of its arguments, and so what a run's trace holds."""
    body = b'{"a": "b:' + b" " * 50_000 + b'\\n;", "c":' + b"\n" * 5000 + b"1}"
    if framing == "length":
        answer = head(length=len(body)) + body
    elif framing == "until closed":
        answer = head(length=None) + body
    else:
        size = 50_000 if framing == "chunks" else 333
        pieces = [body[i : i + size] for i in range(0, len(body), size)]
        answer = CHUNKED + b"".join(b"%x;e=1\r\n%b\r\n" % (len(p), p) for p in pieces) + b"0\r\nt: 1\r\n\r\n"
    result, _ = await ask(sends(answer, close=framing == "until closed"), "workflow")

    assert result.ok and result.data["c"] == 1 and len(result.data["a"]) == 50_004


@pytest.mark.parametrize("name", ["Transfer-Encoding-Original", "X-Transfer-Encoding"])
async def test_a_header_with_a_similar_name_does_not_announce_chunks(name: str) -> None:
    body = b"[" + b" " * 50_000 + b"1]"
    result, _ = await ask(sends(head("200 OK", f"{name}: chunked", length=len(body)) + body))

    assert result == FetchResult(ok=True, data=[1], status=200)


async def test_what_a_socks_proxy_says_first_is_no_part_of_the_answer(monkeypatch: pytest.MonkeyPatch) -> None:
    """It goes over the same connection, and ends in two line feeds here."""
    pytest.importorskip("socksio")

    async def socks(peer: Peer) -> None:
        await peer.reader.readexactly(3)
        await peer.send(b"\x05\x00")
        await peer.reader.readexactly(10)
        await peer.send(b"\x05\x00\x00\x01\x7f\x00\x00\x01\x0a\x0a")
        await peer.request()
        await peer.send(_spaces("after a 100", RUN, b"\0"))

    async with serve(socks) as proxy:
        monkeypatch.setenv("ALL_PROXY", f"socks5://127.0.0.1:{proxy.port}")
        client = IntrospectionClient("http://10.0.0.1:1", timeout=T)
        start = time.thread_time()
        result, _ = await timed(client.snapshot())
        await client.aclose()

    assert result.error == SLOW
    assert time.thread_time() - start < 0.5


def test_the_framing_begins_with_the_request() -> None:
    """The part of the test above that needs no package for SOCKS."""
    framing = Framing()
    framing.look_at(b"\x05\x00\x05\x00\x00\x01\x7f\x00\x00\x01\x0a\x0a")
    framing.restart()
    with pytest.raises(httpcore.RemoteProtocolError):
        framing.look_at(_spaces("after a 100", RUN, b"\0"))


async def test_the_client_begins_the_framing_with_its_request(monkeypatch: pytest.MonkeyPatch) -> None:
    """The other part: a connection on which a SOCKS proxy has spoken before the request."""

    def greeted(stream: Any) -> Framing:
        framing = look_at_what_it_reads(stream)
        framing.look_at(b"\x05\x00\x05\x00\x00\x01\x7f\x00\x00\x01\x0a\x0a")
        return framing

    monkeypatch.setattr(module, "look_at_what_it_reads", greeted)
    start = time.thread_time()
    result, _ = await ask(sends(_spaces("after a 100", RUN, b"\0")))

    assert result == FetchResult(ok=False, error=SLOW)
    assert time.thread_time() - start < 0.5


async def test_the_same_over_tls_and_behind_a_proxy(tls: ssl.SSLContext, monkeypatch: pytest.MonkeyPatch) -> None:
    bad = sends(_spaces("chunk", RUN, b"\n"))
    async with serve(bad, tls) as server, serve(sends(_spaces("header", RUN, b"\0"))) as answers_itself:
        async with serve(loopback.tunnel(server.port)) as proxy:
            for way, port in (("direct", 0), ("through", proxy.port), ("the proxy itself", answers_itself.port)):
                if port:
                    monkeypatch.setenv("HTTPS_PROXY", f"http://127.0.0.1:{port}")
                host = "server.invalid" if port else "localhost"
                client = IntrospectionClient(f"https://{host}:{server.port}", timeout=T)
                start = time.thread_time()
                result, _ = await timed(client.snapshot())
                await client.aclose()
                assert result.error == SLOW, way
                assert time.thread_time() - start < 0.5, way
            assert (len(proxy.peers), len(answers_itself.peers)) == (1, 1)


async def test_a_server_that_picks_http_2_is_a_failed_connection(
    tls: ssl.SSLContext, monkeypatch: pytest.MonkeyPatch
) -> None:
    """Nobody offered it. httpcore would read it with the package ``h2``, which the extra does not install."""
    monkeypatch.setattr(ssl.SSLObject, "selected_alpn_protocol", lambda self: "h2")
    async with serve(loopback.answers, tls) as server:
        client = IntrospectionClient(f"https://localhost:{server.port}", timeout=T)
        result, _ = await timed(client.snapshot())
        await client.aclose()

    assert result == FetchResult(ok=False, error="RemoteProtocolError: the server picked h2")


async def test_the_reason_of_a_failed_connection_is_not_long() -> None:
    result, _ = await ask(sends(b"HTTP/1.1 200 OK\r\nb:" + b"\x01" * 60_000 + b"\0\r\n\r\n"))

    assert result.status is None
    assert len(str(result.error)) <= 500


# Rows 11 and 12: cookies.


async def test_an_old_kind_of_cookie_is_not_parsed() -> None:
    async def best(name: str) -> float:
        answer = head("200 OK", "set-cookie: a=b", f"{name}: " + "a," * 40_000, length=2) + b"{}"
        times = []
        for _ in range(3):
            result, took = await ask(sends(answer))
            assert result.ok
            times.append(took)
        return min(times)

    assert await best("set-cookie2") < await best("set-cookiex") + 0.02


async def test_no_request_carries_a_cookie() -> None:
    seen: list[bool] = []

    async def gives(peer: Peer) -> None:
        while True:
            asked = await peer.reader.readuntil(b"\r\n\r\n")
            seen.append(b"\r\ncookie:" in asked.lower())
            new = [f"set-cookie: c{len(seen)}x{i}=1" for i in range(3000)]
            await peer.send(head("200 OK", *new, length=2) + b"{}")

    async with serve(gives) as server:
        url = f"http://127.0.0.1:{server.port}"
        client = IntrospectionClient(url, timeout=T)
        for _ in range(4):
            for name in CALLS:
                result, _ = await timed(call(client, name))
                assert result.ok
        await client.aclose()
        ours, seen = seen, []
        async with httpx.AsyncClient(cookies=http.cookiejar.CookieJar()) as usual:
            for _ in range(2):
                await usual.get(url)

    assert ours == [False] * 12
    assert seen == [False, True], "the control has to send one"


# Row 13: after the last byte.


@pytest.mark.parametrize("kind", ["compressed when asked to", "slow to parse"])
async def test_what_comes_after_the_last_byte_is_short(kind: str) -> None:
    # A client that asks for gzip gets it. Ours does not, so both cases send plain JSON now.
    unpacks = kind == "compressed when asked to"
    plain = b"[" + b"[[],[]]," * ((MIB - 3) // 8) + b"0]"

    async def late(peer: Peer) -> None:
        asked = (await peer.reader.readuntil(b"\r\n\r\n")).lower()
        packs = unpacks and b"gzip" in asked
        body = gzip.compress(b"[" + b"[[],[]]," * 15_000_000 + b"0]", 6) if packs else plain
        extra = ["content-encoding: gzip"] if packs else []
        begun = asyncio.get_running_loop().time()
        await peer.send(head("200 OK", *extra, length=len(body)) + body[:-1])
        await asyncio.sleep(begun + 0.85 * 4 - asyncio.get_running_loop().time())
        await peer.send(body[-1:])

    longest = 0.0

    async def beats() -> None:
        nonlocal longest
        while True:
            start = time.thread_time()  # of the processor: a busy machine does not count
            await asyncio.sleep(0.005)
            longest = max(longest, time.thread_time() - start)

    # Before 3.12 a full collection can run while JSON is read. It goes through every object of the process, which
    # are millions after the rest of the suite and few in the TUI: those of the suite are set aside.
    gc.collect()
    gc.freeze()
    try:
        beating = asyncio.ensure_future(beats())
        result, took = await ask(late, timeout=4)
        beating.cancel()
    finally:
        gc.unfreeze()

    assert result.ok, result
    assert 0 < longest < 0.5
    assert took < 5


# Row 18.


def test_the_two_reasons_are_public() -> None:
    assert (module.TOO_LARGE, module.COMPRESSED) == (TOO_LARGE, COMPRESSED)
    assert {"TOO_LARGE", "COMPRESSED"} <= set(module.__all__)
