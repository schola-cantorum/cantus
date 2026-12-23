"""Shapes that the security review thought of: processor time one poll, or one step sideways, takes at a stretch.

usage: <python of a build> shapes.py <shape>...; without a name every shape
Processor time, because it does not depend on what else the machine does.
"""

import asyncio
import subprocess
import sys
import time

from cantus.tui.app import CantusTUI
from cantus.tui.client import FetchResult
from cantus.tui.widgets import SessionsPane

DISTINCT = [chr(c) for r in ((0x3400, 0x4DC0), (0x4E00, 0xA000), (0xAC00, 0xD7A4), (0x20000, 0x2FFFE)) for c in range(*r)]
FEW = [{"id": f"r{i}"} for i in range(4)]


def tables(*values):
    return [{"id": f"r{i}", "source": values[0](i), "status": values[-1](i)} for i in range(50)]


def trace(value):
    return [{"index": i, "summary": value(i)} for i in range(1000)]


# name: (sessions, steps, row of the cursor, terminal)
SHAPES = {
    "marks in a table": (tables(lambda i: chr(0x3400 + i) + "y" * 99 + "\ufe0f" * 1900), [], 0, (140, 40)),
    "accents in a table": (tables(lambda i: "yy" + "\u0301" * 1900 + "y" * 98), [], 0, (140, 40)),
    "distinct characters in a table": (tables(lambda i: "".join(DISTINCT[2000 * i : 2000 * i + 2000])), [], 0, (140, 40)),
    "wide, then narrow, in a table": (tables(lambda i: "天" * 200 + "y" * 300, lambda i: "y" * 200 + "天" * 300), [], 0, (140, 40)),
    "words that wrap badly": (FEW, trace(lambda i: " ".join("".join(DISTINCT[21 * k + 100 * i :][:21]) for k in range(4))), 0, (80, 24)),
    "single characters and spaces": (FEW, trace(lambda i: "天 " * 45), 0, (140, 40)),
    "accents in a trace": (FEW, trace(lambda i: "y" + "\u0301" * 99), 0, (140, 40)),
    "cursor on another row": (
        [{"id": f"r{i}", "source": "天" + "\x7f" * 20} for i in range(1000)],
        trace(lambda i: "".join(DISTINCT[100 * i : 100 * i + 88])), 3, (140, 40),
    ),
}


class Client:
    def __init__(self, sessions, steps):
        self.snapshots, self.steps = {"sessions": sessions}, steps

    async def snapshot(self):
        return FetchResult(True, self.snapshots, status=200)

    async def health(self):
        return FetchResult(True, {}, status=200)

    async def workflow(self, run_id):
        return FetchResult(True, {"steps": self.steps}, status=200)

    async def aclose(self):
        pass


async def main(name):
    sessions, steps, row, size = SHAPES[name]
    app = CantusTUI(client=Client(sessions, steps), poll_interval=999)
    still = []

    async def beat():
        while True:
            start = time.thread_time()
            await asyncio.sleep(0.002)
            still.append(time.thread_time() - start)

    async with app.run_test(size=size) as pilot:
        await pilot.pause()
        table = app.query_one(SessionsPane)
        table.focus()
        table.move_cursor(row=row)
        await pilot.press("5" if steps else "1")
        await pilot.pause(0.1)
        beating = asyncio.create_task(beat())
        await asyncio.sleep(0.02)
        still.clear()
        await app.action_refresh()
        await pilot.pause(0.2)
        poll = f"poll {max(still):.2f} s, in all {sum(s for s in still if s > 0.02):.2f} s"
        still.clear()
        for _ in range(0 if steps else 3):
            table.scroll_x += 100
            await pilot.pause(0.02)
        beating.cancel()
        print(f"{name:32} {poll}" + ("" if steps else f"; a step sideways {max(still):.2f} s"), flush=True)


if len(sys.argv) == 2:
    asyncio.run(main(sys.argv[1]))
else:
    for shape in sys.argv[1:] or SHAPES:
        try:
            subprocess.run([sys.executable, __file__, shape], timeout=60, stdin=subprocess.DEVNULL)
        except subprocess.TimeoutExpired:
            print(f"{shape:32} not finished after 60 s", flush=True)
