"""T-0069: the check of the framing on `main` and in the prototype gives the same verdict, whatever the pieces are.

usage: <env>/bin/python -I frames.py <seed> <_framing.py of main> <_framing.py of the prototype>      (20 s)
"""

import importlib.util
import random
import re
import sys
import time


def load(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    # Small limits, so that random answers meet them.
    module._LONGEST_STATUS_LINE, module._MOST_SPACES, module._MOST_LINES = 30, 6, 8
    module._LONGEST_CHUNK_LINE, module._TOO_MANY, module._SPACES = 12, 5, re.compile(rb"\s{5}")
    return module


PIECES = [b"HTTP/1.1 200 OK\r\n", b"HTTP/1.1 100 \r\n", b"\r\n", b"\n", b" ", b"\t", b"a: b\r\n", b" c\r\n", b"Transfer-Encoding: chunked\r\n",
          b"3\r\nabc\r\n", b"0\r\n", b"x", b"5;q\r\nhello\r\n", b"\r", b"yy zz"]


def verdict(module, data, cuts):
    framing, at = module.Framing(), 0
    for cut in [*cuts, len(data)]:
        try:
            framing.look_at(data[at:cut])
        except module.httpcore.RemoteProtocolError:
            return "refused", at, cut
        at = cut
    return framing._part, bytes(framing._data), framing._chunk, framing.seen


random.seed(int(sys.argv[1]))
old, new = load("old", sys.argv[2]), load("new", sys.argv[3])
count, refused, end = 0, 0, time.time() + 20
while time.time() < end:
    data = b"".join(random.choice(PIECES) for _ in range(random.randrange(1, 30)))
    data = PIECES[0] + data if random.random() < 0.7 else data
    cuts = range(1, len(data)) if random.random() < 0.4 else sorted(random.sample(range(len(data)), random.randrange(min(len(data), 12))))
    told = verdict(old, data, cuts)
    assert told == verdict(new, data, cuts), (data, list(cuts))
    count, refused = count + 1, refused + (told[0] == "refused")
print(f"seed {sys.argv[1]}, Python {sys.version.split()[0]}: {count} answers, the same verdict and state each time; {refused} refused")
