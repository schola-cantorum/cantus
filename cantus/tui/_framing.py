"""cantus.tui._framing — look at an HTTP/1.1 answer before h11 reads it.

h11 0.16 matches a header line, and the line in front of a chunk, with patterns that take time by
the square of the spaces in a row: one line of 90 kB can hold the event loop for up to a minute,
with every key and the deadline of the request. Nobody writes such a line except to do that. The
repair for h11 is https://github.com/python-hyper/h11/pull/233.

On macOS its patterns for the status line and for a header with spaces or tabs in it also make the
process keep memory (on Linux they were not seen to; Windows was not measured): 60 answers with one
such line of 60 kB left more than 300 MB. The jump is somewhere above 14,000 characters or gaps, for
status lines lower on Python 3.10 than on later ones, and below it is a few MB. That repair is not
about this. So the limits on spaces in a row can go once every h11 that the ``tui`` extra allows has
it, and the others only when such answers are shown to take little memory.

Only the framing is looked at: the head, the lines in front of chunks, and what follows the last
chunk. A body may hold anything. Where the framing ends is found the way h11 finds it. An unfinished
part is kept here as well as in h11, which gives up on one at the 100 KiB that httpcore sets.
"""

from __future__ import annotations

import asyncio
import re
from typing import Any

import httpcore

# In a head or a trailer the patterns stay fast with fewer in a row, however many such runs there
# are. In the line of a chunk each run costs again, so that line has a short limit.
_TOO_MANY = 100
_LONGEST_CHUNK_LINE = 4096
# What takes memory is each character of the status line, and each gap in a header, counted with the
# lines that continue it. The limits stay far below the jump. A long header without gaps takes nothing.
_LONGEST_STATUS_LINE = 4096
_MOST_SPACES = 4096
# Many short headers take memory as well, until the garbage of the requests is collected.
_MOST_LINES = 4096
_SPACES = re.compile(rb"\s{%d}" % _TOO_MANY)

_NEXT_LINE = re.compile(rb"\n(?=[^ \t])")  # one that begins with a space continues the line before
_BLANK_LINE = re.compile(rb"\n\r?\n")
_NO_LINES = re.compile(rb"\r?\n")
_INTERIM = re.compile(rb"HTTP/\d\.\d 1(?!01)\d\d")  # a 101 is the last answer of a connection
_CHUNKED = re.compile(rb"^transfer-encoding:", re.IGNORECASE | re.MULTILINE)
_CHUNK_SIZE = re.compile(rb"[0-9A-Fa-f]{1,20}")


class Framing:
    """Follows the answer on one connection."""

    def __init__(self) -> None:
        self.restart()

    def restart(self) -> None:
        """Begin with a new answer; what was read before, such as a SOCKS proxy's greeting, is none."""
        self._part = "head"  # then "chunk line" and "trailer", or "rest": nothing more to look at
        self._data = bytearray()  # of the part so far
        self._looked = 0  # how much of it was looked at before
        self._line = 0  # where its last line begins, which can go on
        self._gaps = 0  # the spaces and tabs of that line that were looked at
        self._lines = 0  # how many it has, without its last one
        self._chunk = 0  # what is still to come of a chunk
        self.seen = False  # whether any of it was looked at

    def look_at(self, data: bytes) -> None:
        """Take the next bytes; raises at spaces, a line or a number of lines over the limits.

        The limits are far below what makes h11 slow or takes much memory, and above what servers send.
        """
        self.seen = self.seen or bool(data)
        self._data += data
        while self._part != "rest" and self._data:
            if self._chunk:
                passed = min(self._chunk, len(self._data))
                self._chunk -= passed
                del self._data[:passed]
                continue
            end = self._end()
            until = len(self._data) if end is None else end
            if self._costly(until) or _SPACES.search(self._data, max(0, self._looked - _TOO_MANY), until):
                raise httpcore.RemoteProtocolError("an answer that would cost too much to read")
            if end is None:
                self._looked = len(self._data)
                return
            framing = bytes(self._data[:end])
            del self._data[:end]
            self._looked = self._line = self._gaps = self._lines = 0
            self._next(framing)
        if self._part == "rest":
            self._data.clear()

    def _costly(self, until: int) -> bool:
        """Whether this part has too many lines, or a line that is too long or has too many spaces."""
        if self._part == "chunk line":
            return until > _LONGEST_CHUNK_LINE
        ends = [end.end() for end in _NEXT_LINE.finditer(self._data, max(0, self._looked - 1), until)]
        self._lines += len(ends)
        if self._lines >= _MOST_LINES:
            return True
        new = self._looked  # only what is new is counted
        for begin, end in zip([self._line, *ends], [*ends, until]):
            if begin != self._line:
                self._line, self._gaps, new = begin, 0, begin
            self._gaps += self._data.count(b" ", new, end) + self._data.count(b"\t", new, end)
            if begin == 0 and self._part == "head":
                costly = end > _LONGEST_STATUS_LINE
            else:
                costly = self._gaps > _MOST_SPACES
            if costly:
                return True
        return False

    def _end(self) -> int | None:
        """Where this part ends, or None when that has not come yet."""
        if self._part == "chunk line":
            at = self._data.find(b"\r\n", max(0, self._looked - 1))
            return None if at < 0 else at + 2
        none = _NO_LINES.match(self._data)
        found = none or _BLANK_LINE.search(self._data, max(0, self._looked - 2))
        return found.end() if found else None

    def _next(self, framing: bytes) -> None:
        if self._part == "chunk line":
            size = _CHUNK_SIZE.match(framing)
            length = int(size.group(), 16) if size else None
            if length:
                self._chunk = length + len(b"\r\n")
            else:  # the last chunk, or a line that h11 refuses
                self._part = "rest" if length is None else "trailer"
        elif self._part == "head" and _INTERIM.match(framing):
            pass  # another head follows
        elif self._part == "head" and _CHUNKED.search(framing):
            self._part = "chunk line"
        else:
            self._part = "rest"


def look_at_what_it_reads(stream: Any) -> Framing:
    """Have ``stream``, a new connection of httpcore, refuse such an answer when it reads one."""
    read, framing = stream.read, Framing()

    async def checked(max_bytes: int, timeout: float | None = None) -> bytes:
        data: bytes = await read(max_bytes, timeout)
        framing.look_at(data)
        await asyncio.sleep(0)  # the keys get a turn between two reads
        return data

    stream.read = checked
    return framing


def refuse_http_2(stream: Any) -> None:
    """Refuse a TLS connection on which the server picked what this client did not offer."""
    tls = stream.get_extra_info("ssl_object")
    picked = tls.selected_alpn_protocol() if tls is not None else None
    if picked not in (None, "http/1.1"):
        raise httpcore.RemoteProtocolError(f"the server picked {picked}")
