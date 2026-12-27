"""Looking at an answer costs little, lets the event loop run, and does not depend on how the answer is cut (T-0069, rows 11 to 13)."""

from __future__ import annotations

import asyncio
import time
from types import SimpleNamespace

import httpcore
import pytest

from cantus.tui._framing import Framing, look_at_what_it_reads

HEAD = b"HTTP/1.1 200 OK\r\n"
CHUNKED = HEAD + b"transfer-encoding: chunked\r\n\r\n"


@pytest.mark.anyio("asyncio")
async def test_the_event_loop_has_a_turn_after_each_read() -> None:
    async def read(max_bytes: int, timeout: float | None = None) -> bytes:
        return b"x"  # at once, as when the bytes are there already

    stream = SimpleNamespace(read=read)
    look_at_what_it_reads(stream)
    turns = 0

    async def others() -> None:
        nonlocal turns
        while True:
            turns += 1
            await asyncio.sleep(0)

    beside = asyncio.create_task(others())
    for _ in range(50):
        await stream.read(65536)
    beside.cancel()

    assert turns >= 49


def spaces(count: int, line: bytes = b"a: ") -> bytes:
    """A header with that many spaces, never 100 in a row."""
    return line + b" b" * (count - line.count(b" ")) + b"\r\n"


def lines(count: int) -> bytes:
    return b"a: b\r\n" * count


# At most what is allowed, and one more: a status line and the line of a chunk with their ends, the spaces of a header, a header
# that goes on in the next line, spaces in a row, the lines of a head.
CASES = {
    "status line": (HEAD[:-2].ljust(4094, b"x") + b"\r\n\r\n", HEAD[:-2].ljust(4095, b"x") + b"\r\n\r\n"),
    "spaces": (HEAD + spaces(4096) + b"\r\n", HEAD + spaces(4097) + b"\r\n"),
    "spaces, two headers": (HEAD + spaces(4000) + spaces(4000) + b"\r\n", HEAD + spaces(4000) + spaces(4097) + b"\r\n"),
    "spaces, a line that goes on": (
        HEAD + spaces(2048) + spaces(2048, b" c") + b"\r\n",
        HEAD + spaces(2048) + spaces(2049, b" c") + b"\r\n",
    ),
    "tabs and spaces": (HEAD + b"a: " + b"\tb c" * 2047 + b"\td\r\n\r\n", HEAD + b"a: " + b"\tb c" * 2047 + b"\td e\r\n\r\n"),
    "in a row": (HEAD + b"a:" + b" " * 99 + b"b\r\n\r\n", HEAD + b"a:" + b" " * 100 + b"b\r\n\r\n"),
    "lines": (HEAD + lines(4094) + b"\r\n", HEAD + lines(4095) + b"\r\n"),
    "chunk line": (CHUNKED + b"1;".ljust(4094, b"x") + b"\r\nb\r\n0\r\n\r\n", CHUNKED + b"1;".ljust(4095, b"x") + b"\r\nb\r\n0\r\n\r\n"),
}


def pieces(answer: bytes, how: str) -> list[bytes]:
    if how == "whole":
        cuts = []
    elif how == "in thousands":
        cuts = list(range(1000, len(answer), 1000))
    else:  # around the end of each line, and around the end of the longest one
        ends = [at for at, byte in enumerate(answer) if byte == 10]
        cuts = sorted({cut for end in ends[:3] + ends[-3:] for cut in range(end - 2, end + 4) if 0 < cut < len(answer)})
    return [answer[a:b] for a, b in zip([0, *cuts], [*cuts, len(answer)], strict=True)]


@pytest.mark.parametrize("how", ["whole", "in thousands", "at the ends of lines"])
@pytest.mark.parametrize("case", CASES)
def test_the_limits_are_met_however_the_answer_is_cut(case: str, how: str) -> None:
    allowed, too_much = CASES[case]

    framing = Framing()
    for piece in pieces(allowed, how):
        framing.look_at(piece)

    framing = Framing()
    with pytest.raises(httpcore.RemoteProtocolError):
        for piece in pieces(too_much, how):
            framing.look_at(piece)


def test_a_piece_costs_the_same_after_a_long_line() -> None:
    """Processor time against processor time, so that a slow machine does not matter."""

    def cost(before: int) -> float:
        spent = []
        for _ in range(5):
            framing = Framing()
            framing.look_at(HEAD + b"a: " + b"b" * before)
            begun = time.thread_time()
            for _ in range(1000):
                framing.look_at(b"b" * 10)
            spent.append(time.thread_time() - begun)
        return min(spent)

    assert cost(80_000) < 4 * cost(1000)
