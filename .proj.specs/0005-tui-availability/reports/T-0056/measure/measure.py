"""How long one poll holds the event loop, and what it costs in memory, for one kind of long answer.

usage: <python of a build> measure.py <what> <size> <character> [<tables: none|full|mixed>] [<columns>x<lines>]

what       cell    one cell of <size> characters beside 999 small rows
           rows    <size> characters spread over a table of 1000 rows
           auth    `auth_mode` of <size> characters
           trace   <size> characters spread over 1000 steps, about 1000 lines
character  x, del (U+007F, shown as four), cjk (one character again and again), han (all distinct), emoji
tables     full: Sessions and Tools hold 1000 rows of U+007F as well, 3 MB as shown
           mixed: the same with one Chinese character in each value; text that is not all ASCII is slow to measure

The size counts characters as sent.
It prints the longest standstill of three polls and, for the worst poll, the sum of those over 20 ms.
"""

import asyncio
import os
import resource
import signal
import sys
import time

from cantus.tui.app import CantusTUI
from cantus.tui.client import FetchResult

signal.alarm(50)
WHAT, SIZE, KIND = sys.argv[1], int(sys.argv[2]), sys.argv[3]
TABLES = (sys.argv[4:5] or ["none"])[0]
FIRST = "天" if TABLES == "mixed" else ""
DISTINCT = [chr(c) for r in ((0x3400, 0x4DC0), (0x4E00, 0xA000), (0xAC00, 0xD7A4), (0x20000, 0x2FFFE)) for c in range(*r)]
COLUMNS, LINES = map(int, (sys.argv[5] if len(sys.argv) > 5 else "140x40").split("x"))
TAB = {"cell": "1", "rows": "1", "auth": "3", "trace": "5"}[WHAT]
if KIND == "han":
    TEXT = "".join(DISTINCT[i % len(DISTINCT)] for i in range(SIZE))
else:
    TEXT = ({"x": "x", "del": "\x7f", "cjk": "天", "emoji": "👩🏽‍💻🎉"}[KIND] * SIZE)[:SIZE]
PIECE = max(1, SIZE // 1000)
PIECES = [TEXT[i * PIECE : (i + 1) * PIECE] for i in range(1000)]
SMALL = {"sessions": [{"id": f"r{i}"} for i in range(4)], "tools": [], "queues": [], "permissions": {}, "dataflow": {}}
BIG, STEPS = dict(SMALL), []
if TABLES != "none":
    BIG["sessions"] = [{"id": f"r{i}", "source": FIRST + "\x7f" * 250} for i in range(1000)]
    BIG["tools"] = [{"name": f"t{i}", "description": FIRST + "\x7f" * 490} for i in range(1000)]
if WHAT == "cell":
    BIG["sessions"] = [{"id": "w", "source": TEXT}] + [{"id": f"r{i}"} for i in range(999)]
elif WHAT == "rows":
    BIG["sessions"] = [{"id": f"r{i}", "source": piece} for i, piece in enumerate(PIECES)]
elif WHAT == "auth":
    BIG["permissions"] = {"auth_mode": TEXT}
else:
    STEPS = [{"index": i, "summary": piece} for i, piece in enumerate(PIECES)]


class Client:
    long = False

    async def snapshot(self):
        return FetchResult(True, BIG if self.long else SMALL, status=200)

    async def health(self):
        return FetchResult(True, {}, status=200)

    async def workflow(self, run_id):
        return FetchResult(True, {"steps": STEPS if self.long else []}, status=200)

    async def aclose(self):
        pass


def memory():
    return resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / (1e6 if sys.platform == "darwin" else 1e3)


async def main():
    client = Client()
    app = CantusTUI(client=client, poll_interval=999)
    still, results = [], []

    async def beat():
        while True:
            start = time.perf_counter()
            await asyncio.sleep(0.002)
            still.append(time.perf_counter() - start)

    async with app.run_test(size=(COLUMNS, LINES)) as pilot:
        await pilot.press(TAB)
        await pilot.pause()
        client.long, before = True, memory()
        beating = asyncio.create_task(beat())
        for _ in range(3):
            await asyncio.sleep(0.02)
            still.clear()
            await app.action_refresh()
            await pilot.pause(0.25)
            results.append((max(still), sum(s for s in still if s > 0.02)))
        beating.cancel()
        grown = memory() - before
    longest, total = max(r[0] for r in results), max(r[1] for r in results)
    print(
        f"{WHAT:6}{SIZE:9} {KIND:6}tables {TABLES:5} {COLUMNS}x{LINES:<4}"
        f" longest {longest:.2f} s, in all {total:.2f} s, +{grown:.0f} MB",
        flush=True,
    )
    os._exit(0)


asyncio.run(main())
