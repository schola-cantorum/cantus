"""Does the check of `cantus.tui._framing` refuse a legal answer, or let one pass that keeps h11 busy? Random answers, cut
at random places, through both.

usage, from the repository root: .venv/bin/python <this file> <seed> [seconds]

`good`: legal answers whose bodies are full of runs of spaces and of text that looks like framing. None may be refused, and h11
has to read the whole body. `bad`: parts in random order, with runs of up to 60,000 spaces, line ends and controls anywhere. What
the check lets pass may not keep h11 busy: the longest time of one call is printed.
"""

import os
import random
import sys
import time

sys.path.insert(0, os.getcwd())

import h11  # noqa: E402
import httpcore  # noqa: E402

from cantus.tui._framing import Framing  # noqa: E402

ODD = [b"\0", b"\n", b"\r", b"\x0b", b"x", b":", b";", b"\r\n", b"\n\n", b"0\r\n", b"5;", b"a:", b"\xff"]
LOOKS = [b"\r\n\r\n", b"0\r\n\r\n", b"a:", b"5;", b"transfer-encoding: chunked\r\n\r\n", b"HTTP/1.1 100 C\r\n\r\n", b"\n \n"]


def run(random_, most):
    return random_.choice([b" ", b"\t", b" \n", b"\n", b"\r\n "]) * random_.randint(0, most)


def good(r):
    body = b"".join(r.choice([run(r, 3000), r.choice(LOOKS), b"x" * r.randint(0, 50)]) for _ in range(r.randint(0, 8)))
    head = b"HTTP/1.1 100 C\r\nq: 1\r\n\r\n" * r.randint(0, 2) + r.choice([b"HTTP/1.1 200 OK", b"HTTP/1.1 404 N", b"HTTP/1.1 302"]) + b"\r\n"
    head += r.choice([b"", b"transfer-encoding-x: chunked\r\n", b"x-transfer-encoding: chunked\r\n"])
    head += b"".join(b"h%d:%b%b\r\n" % (i, b" " * r.randint(0, 90), b"v") for i in range(r.randint(0, 3)))
    if r.random() < 0.3:
        return head + b"content-length: %d\r\n\r\n" % len(body) + body, body
    out, rest = head + r.choice([b"Transfer-Encoding: chunked\r\n\r\n", b"transfer-encoding:chunked\n\n"]), body
    while rest:
        size = r.randint(1, len(rest))
        out += b"%x%b\r\n%b\r\n" % (size, r.choice([b"", b";a=b", b" " * r.randint(0, 90)]), rest[:size])
        rest = rest[size:]
    return out + b"0\r\n" + b"t: 1\r\n" * r.randint(0, 2) + b"\r\n", body


def bad(r):
    parts = [b"HTTP/1.1 200 OK\r\n", b"HTTP/1.1 100 C\r\n", b"transfer-encoding: chunked\r\n", b"content-length: 9\r\n", b"\r\n", b"5\r\nxxxxx\r\n", b"5;a", b"0\r\n", b"a:", b"\r\n\r\n"]
    start = r.choice([b"HTTP/1.1 200 OK\r\ntransfer-encoding: chunked\r\n\r\n", b"HTTP/1.1 200 OK\r\n", b""])
    return start + b"".join(r.choice([run(r, 60_000), r.choice(parts), r.choice(ODD), b"x " * r.randint(0, 9000), (b" " * r.randint(60, 99) + b"x") * r.randint(1, 900)]) for _ in range(r.randint(1, 7)))


def through(r, data):
    """The body h11 gave, why it ended, and the longest call."""
    client, check, got, longest = h11.Connection(h11.CLIENT, max_incomplete_event_size=100 * 1024), Framing(), b"", 0.0
    client.send(h11.Request(method="GET", target="/", headers=[("host", "a")]))
    client.send(h11.EndOfMessage())
    while data:
        size = r.choice([1, 7, 500, 1000, 1001, 65536, len(data)])
        piece, data = data[:size], data[size:]
        if size < 500 and len(data) > 5000:
            continue_with = 5000  # a few crumbs are enough
            piece, data = piece + data[:continue_with], data[continue_with:]
        start = time.thread_time()
        try:
            check.look_at(piece)
            client.receive_data(piece)
            while True:
                event = client.next_event()
                if isinstance(event, h11.Data):
                    got += event.data
                if event in (h11.NEED_DATA, h11.PAUSED) or isinstance(event, h11.EndOfMessage):
                    break
        except httpcore.RemoteProtocolError:
            return got, "refused", max(longest, time.thread_time() - start)
        except h11.RemoteProtocolError:
            return got, "h11", max(longest, time.thread_time() - start)
        longest = max(longest, time.thread_time() - start)
        if isinstance(event, h11.EndOfMessage):
            return got, "end", longest
    return got, "more", longest


random_, end = random.Random(int(sys.argv[1])), time.time() + float(sys.argv[2] if len(sys.argv) > 2 else 20)
count, worst, how = 0, 0.0, {}
while time.time() < end:
    answer, body = good(random_)
    got, why, longest = through(random_, answer)
    assert (got, why) == (body, "end"), (why, answer[:300])
    worst = max(worst, longest)
    _, why, longest = through(random_, bad(random_))
    worst, how[why] = max(worst, longest), how.get(why, 0) + 1
    count += 1
print(f"seed {sys.argv[1]}: {count} good answers, none refused, all read whole; {count} bad ones {how}; longest call {worst:.3f} s")
