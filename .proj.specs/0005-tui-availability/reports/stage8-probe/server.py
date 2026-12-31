"""server.py <port> <mode-file>: a stub `cantus serve` whose behaviour is the word in the mode file.

fast            small honest answers
drip-<what>     introspection, health, or the trace of one run (r0, r1) comes one byte a second
late-r0         the first request for the trace of run r0 takes 3 s, every other answer is immediate
gzip            /introspection is gzip-encoded whatever the client asked for
toolarge        /introspection is valid JSON of 1 MiB + 1 byte
spaces          /introspection has a header of 90,000 spaces and a zero byte, which h11 reads for up to a minute
chunk-spaces    the same in the line of a chunk, with a lone line feed after them
redirect        /introspection answers 302 to //xn--a/, a URL that httpx reads but cannot use
tiny            /introspection holds about 1 MB of two-byte sessions
product         1000 nodes with one id and 1000 edges
label           one node with a label of 900 kB and 999 edges to it (label-small: 20 kB)
collide         as many nodes as fit 1 MiB, with integer ids that Python hashes to one value
chunks          /introspection is a 256 kB body with four sessions, in chunks of one byte
informational   /introspection is an endless run of `100 Continue` answers
wide-cell       one session with a source of 900 kB, then 999 small ones
wide-cell-del   the same with U+007F, which takes one byte and is shown as four characters
wide-text       every pane over its limit, with values that all differ, of characters two columns wide: the width of
                other text is known faster or remembered; and a trace of 1000 steps of 100 such characters
many-cells      tables of 627 rows with 40 such characters in a cell, the other panes in words of three
wide            1000 sessions and 1000 Tools with long values, 1000 steps; just under 1 MiB

Each request has a line in the log when it starts, `start <time> <number> <mode> <path>`, and one when it
ends, `end <time> <number> sent` or `gone` when its client left first. A request without an end is in
flight, or its client left less than about two seconds ago.
"""

import gzip
import itertools
import json
import pathlib
import sys
import time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

MODE = pathlib.Path(sys.argv[2])
LOG = MODE.with_suffix(".log")
MIB = 1024 * 1024
LATE = []
NUMBERS = itertools.count(1)


def session(i, width=4):
    return {"id": f"r{i}", "source": "s" * width, "status": "completed", "started_at": "t", "event_count": 1}


def small(value):
    return json.dumps(value, separators=(",", ":"), ensure_ascii=False).encode()  # U+007F stays one byte


def label(size):
    return {"nodes": [{"id": 0, "label": "L" * size}], "edges": [{"source": 0, "target": 0}] * 999}


BASE = {"sessions": [session(i) for i in range(3)], "tools": [], "queues": [], "permissions": {}, "dataflow": {}}
GOING = {**BASE, "sessions": [{**session(0), "status": "running"}, session(1), session(2)]}
GRAPHS = {
    "product": {"nodes": [{"id": "a"}] * 1000, "edges": [{"source": "a", "target": "a"}] * 1000},
    "label": label(900_000),
    "label-small": label(20_000),
    "collide": {"nodes": [{"id": (2**61 - 1) * i} for i in range(32_000)], "edges": []},
}
WIDE = {
    **BASE,
    "sessions": [session(i, 400) for i in range(1000)],
    "tools": [{"name": f"t{i}", "description": "d" * 400, "args_schema": {}} for i in range(1000)],
}
# Two columns wide each: extension A, the unified ideographs, Hangul, and the supplementary ideographs.
DISTINCT = [chr(c) for r in ((0x3400, 0x4DC0), (0x4E00, 0xA000), (0xAC00, 0xD7A4), (0x20000, 0x2FFFE)) for c in range(*r)]


def full():
    """Every pane over its limit of 50,000 characters, in values of 480 that all differ and are not all ASCII."""
    value = ("".join(DISTINCT[(480 * i + n) % len(DISTINCT)] for n in range(480)) for i in itertools.count())
    return {
        "sessions": [{"id": f"r{i}", "source": next(value), "status": next(value), "started_at": next(value)} for i in range(37)],
        "tools": [{"name": next(value), "description": next(value)} for _ in range(54)],
        "queues": [{"channel": next(value), "kind": next(value)} for _ in range(54)],
        "permissions": {"gated_routes": [next(value) for _ in range(106)]},
        "dataflow": {"nodes": [{"id": next(value), "kind": next(value)} for _ in range(54)]},
    }


def cells():
    """The slowest answer known (T-0056): tables of many short cells, the other panes in words of three characters."""
    number = itertools.count()

    def text(*sizes):
        start = 100 * next(number)
        return " ".join("".join(DISTINCT[(start + 4 * i + n) % len(DISTINCT)] for n in range(size)) for i, size in enumerate(sizes))

    words = (3,) * 22
    return {
        "sessions": [{"id": f"r{i}", "source": text(40), "status": text(40), "started_at": text(40)} for i in range(627)],
        "tools": [{"name": text(40), "description": text(40)} for _ in range(627)],
        "queues": [{"channel": text(40), "kind": text(40)} for _ in range(627)],
        "permissions": {"gated_routes": [text(*words) for _ in range(300)]},
        "dataflow": {"nodes": [{"id": text(*words), "kind": text(*words)} for _ in range(150)]},
    }


def body(mode, what):
    if what == "health":
        return b'{"cantus_version": "stub"}'
    if what != "introspection":
        n, text = (1000, "x" * 900) if mode == "wide" else (1, f"trace-of-{what}")
        steps = [{"index": i, "kind": "k", "type": "t", "summary": text} for i in range(n)]
        if mode == "wide-text":
            steps = [{**steps[0], "index": i, "summary": "".join(DISTINCT[100 * i : 100 * i + 100])} for i in range(1000)]
        if mode == "many-cells":
            steps = [{**steps[0], "index": i, "summary": " ".join("".join(DISTINCT[88 * i + 4 * k : 88 * i + 4 * k + 3]) for k in range(22))} for i in range(1000)]
        return small({"steps": steps})
    if mode == "toolarge":
        return small(BASE).ljust(MIB + 1)
    if mode == "chunks":  # a quarter of the limit, so that it ends well before the deadline
        return small({**BASE, "sessions": [session(i) for i in range(4)]}).ljust(MIB // 4)
    if mode == "tiny":
        return small({**BASE, "sessions": [0] * 500_000})
    if mode == "wide-cell":
        return small({**BASE, "sessions": [session(0, 900_000)] + [session(i) for i in range(1, 1000)]})
    if mode == "wide-cell-del":
        first = {**session(0), "source": "\x7f" * 900_000}
        return small({**BASE, "sessions": [first] + [session(i) for i in range(1, 1000)]})
    if mode == "wide-text":
        return small(full())
    if mode == "many-cells":
        return small(cells())
    if mode in GRAPHS:
        return small({**BASE, "dataflow": GRAPHS[mode]})
    return small({"wide": WIDE, "going": GOING}.get(mode, BASE))


def log(event, number, rest):
    with LOG.open("a") as file:
        file.write(f"{event} {time.time():.3f} {number} {rest}\n")


class Handler(BaseHTTPRequestHandler):
    protocol_version = "HTTP/1.1"

    def do_GET(self):
        mode, number = MODE.read_text().strip(), next(NUMBERS)
        log("start", number, f"{mode} {self.path}")
        try:
            self.answer(mode, self.path.rsplit("/", 1)[1])
        except OSError:
            self.close_connection = True
            log("end", number, "gone")
        else:
            log("end", number, "sent")

    def answer(self, mode, what):
        raw, slow = body(mode, what), mode == f"drip-{what}"
        if mode == "late-r0" and what == "r0" and not LATE:
            LATE.append(True)
            time.sleep(3)
        if mode == "spaces" and what == "introspection":
            self.wfile.write(b"HTTP/1.1 200 OK\r\na:" + b" " * 90_000 + b"\0\r\n\r\n")
            self.close_connection = True
            return
        if mode == "chunk-spaces" and what == "introspection":
            self.wfile.write(b"HTTP/1.1 200 OK\r\ntransfer-encoding: chunked\r\n\r\n5;x" + b" " * 90_000 + b"\nx\r\n")
            self.close_connection = True
            return
        if mode == "redirect" and what == "introspection":
            self.send_response(302)
            self.send_header("Location", "//xn--a/")
            self.send_header("Content-Length", "0")
            self.end_headers()
            return
        while mode == "informational" and what == "introspection":
            self.wfile.write(b"HTTP/1.1 100 \r\n\r\n" * 4096)
        zipped = mode == "gzip" and what == "introspection"
        raw = gzip.compress(raw) if zipped else raw
        self.send_response(200)
        if zipped:
            self.send_header("Content-Encoding", "gzip")
        if mode == "chunks" and what == "introspection":
            self.send_header("Transfer-Encoding", "chunked")
            self.end_headers()
            self.wfile.write(b"".join(b"1\r\n%c\r\n" % byte for byte in raw) + b"0\r\n\r\n")
            return
        self.send_header("Content-Length", str(len(raw) + (600 if slow else 0)))
        self.end_headers()
        for _ in range(600 if slow else 0):
            self.wfile.write(b" ")
            self.wfile.flush()
            time.sleep(1)
        self.wfile.write(raw)

    def log_message(self, *args):
        pass


if __name__ == "__main__":
    ThreadingHTTPServer(("127.0.0.1", int(sys.argv[1])), Handler).serve_forever()
