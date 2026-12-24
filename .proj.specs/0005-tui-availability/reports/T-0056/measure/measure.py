"""What `cantus tui` spends on the worst answers known, in processor time of its event loop.

usage: <python of a build> measure.py [<limit of a pane>]    all shapes, about a minute
       <python of a build> measure.py <limit> <shape>        one shape, in this process

Processor time depends less than the clock on what else the machine does, but on a busy one it still grew by more than half:
run it alone. "longest" is the longest time without a chance for a
key, "in all" the sum of those over 20 ms in the worst of three polls: a key pressed at the start of a poll can wait that long. A
limit replaces the build's own, to compare limits; 0 leaves it. Each body is below 1 MiB, the limit that T-0053 sets.
"""

import asyncio
import hashlib
import importlib.metadata
import json
import os
import pathlib
import platform
import subprocess
import sys
import time

import cantus
import cantus.tui._text
import cantus.tui.widgets
from cantus.tui.app import CantusTUI
from cantus.tui.client import FetchResult
from cantus.tui.widgets import SessionsPane

LIMIT = int(sys.argv[1]) if len(sys.argv) > 1 else 0
if LIMIT:
    cantus.tui._text.PANE_LIMIT = cantus.tui.widgets.PANE_LIMIT = LIMIT
MIB = 1024 * 1024
WIDE = [chr(c) for r in ((0x3400, 0x4DC0), (0x4E00, 0xA000), (0xAC00, 0xD7A4), (0x20000, 0x2FFFE)) for c in range(*r)]
FEW = {"sessions": [{"id": f"r{i}"} for i in range(4)], "tools": [], "queues": [], "permissions": {}, "dataflow": {}}
SIZE, SMALL, TINY = (140, 40), (80, 24), (30, 10)


def distinct(start, count):
    return "".join(WIDE[(start + i) % len(WIDE)] for i in range(count))


def full(size, text, first="sessions", room=255_000):
    """/introspection with ``size`` characters in a pane, ``first`` before the others, while ``room`` lasts.

    Values have 480 characters and all differ. The room is what 1 MiB holds of characters of three and four bytes.
    """
    number, names = iter(range(10**9)), ["sessions", "tools", "queues", "gated_routes", "dataflow"]
    share, names = {}, [first, *(n for n in names if n != first)]
    for name in names:
        share[name] = min(size, room)
        room -= share[name]

    def values(count, columns):
        return [{c: text(next(number)) for c in columns} for _ in range(count // (480 * len(columns)) + 2)]

    return {
        "sessions": [{"id": f"r{i}", **row} for i, row in enumerate(values(share["sessions"], ("source", "status", "started_at")))],
        "tools": values(share["tools"], ("name", "description")),
        "queues": values(share["queues"], ("channel", "kind")),
        "permissions": {"gated_routes": [text(next(number)) for _ in range(share["gated_routes"] // 480 + 2)]},
        "dataflow": {"nodes": values(share["dataflow"], ("id", "kind"))},
    }


def wide(number):
    return distinct(480 * number, 480)


def words(number, size=480):
    """Words of three wide characters, which wrap badly in a narrow terminal."""
    return " ".join(distinct(size * number + i, 3) for i in range(0, size - 3, 4))


def escapes(number):
    return WIDE[number] + "\x7f" * 119


def many_cells(size):
    """The slowest known: tables of many short cells, and the other panes in words of three wide characters."""
    count, number = min(1000, size // 80 + 2), iter(range(10**9))

    def values(rows, columns, text):
        return [{c: text(next(number)) for c in columns} for _ in range(rows)]

    def short(n):
        return distinct(40 * n, 40)

    def text(n):
        return words(n, 88)

    return {
        "sessions": [{"id": f"r{i}", **row} for i, row in enumerate(values(count, ("source", "status", "started_at"), short))],
        "tools": values(count, ("name", "description"), short),
        "queues": values(count, ("channel", "kind"), short),
        "permissions": {"gated_routes": [text(next(number)) for _ in range(300)]},
        "dataflow": {"nodes": values(150, ("id", "kind"), text)},
    }


def trace(characters):
    """1000 steps that fill the limit of a pane with characters that all differ."""
    return [{"index": i, "summary": distinct(i * characters, characters)} for i in range(1000)]


def rows(value):
    """60 sessions with three long cells; ``value`` makes each from a character that is in no other."""
    return {**FEW, "sessions": [{"id": f"r{i}", **{c: value(WIDE[3 * i + n]) for n, c in enumerate(("source", "status", "started_at"))}} for i in range(60)]}


ROOM = LIMIT or 50_000
# name: (/introspection, steps, terminal, tab, whether to step sideways through Sessions, row of its cursor)
SHAPES = {
    "all panes full, Inspector": lambda: (full(ROOM, wide), trace(max(20, ROOM // 1000 - 14)), SIZE, "5", False),
    "the same, 80x24": lambda: (full(ROOM, wide), trace(max(20, ROOM // 1000 - 14)), SMALL, "5", False),
    "all panes full, Dashboard": lambda: (full(ROOM, wide), [], SIZE, "1", False),
    "all panes full, Permissions": lambda: (full(ROOM, wide, "gated_routes"), [], SIZE, "3", False),
    "all panes full, Dataflow": lambda: (full(ROOM, wide, "dataflow"), [], SIZE, "4", False),
    "the cursor on row 3, Inspector": lambda: (full(ROOM, wide), trace(max(20, ROOM // 1000 - 14)), SIZE, "5", False, 3),
    "the cursor on row 3, 80x24": lambda: (full(ROOM, wide), trace(max(20, ROOM // 1000 - 14)), SMALL, "5", False, 3),
    "the same in words, 30x10": lambda: (
        full(ROOM, words), [{"index": i, "summary": words(i, max(20, ROOM // 1000 - 14))} for i in range(1000)], TINY, "5", False, 3
    ),
    "many cells and words, 30x10": lambda: (
        many_cells(ROOM), [{"index": i, "summary": words(i, 88)} for i in range(1000)], TINY, "5", False, 3
    ),
    "all panes full of escapes": lambda: (full(200_000, escapes, room=10**7), [{"summary": escapes(i)} for i in range(1000)], SIZE, "5", False),
    "a trace of 270,000": lambda: (FEW, trace(270), SIZE, "5", False),
    "one cell of 900,000 escapes": lambda: ({**FEW, "sessions": [{"id": "r0", "source": "\x7f" * 900_000}]}, [], SIZE, "1", False),
    "auth_mode of 1,000,000 escapes": lambda: ({**FEW, "permissions": {"auth_mode": "\x7f" * 1_000_000}}, [], SIZE, "3", False),
    "gated_routes, 200,000 escapes": lambda: ({**FEW, "permissions": {"gated_routes": ["\x7f" * 200] * 1000}}, [], SIZE, "3", False),
    "sideways: letters, selectors": lambda: (rows(lambda c: c + "y" * 99 + "\ufe0f" * 1900), [], SIZE, "1", True),
    "sideways: accents": lambda: (rows(lambda c: c + "y" * 99 + "\u0301" * 1900), [], SIZE, "1", True),
    "sideways: wide, then accents": lambda: (rows(lambda c: c + "天" * 249 + "\u0301" * 250), [], SIZE, "1", True),
    "sideways: old Hangul": lambda: (rows(lambda c: c + "天" * 150 + "\ud7b0" * 349), [], SIZE, "1", True),
}


class Client:
    def __init__(self, snapshot, steps):
        self.answers, self.now = (snapshot, {"steps": steps}), False

    async def snapshot(self):
        return FetchResult(True, self.answers[0] if self.now else FEW, status=200)

    async def health(self):
        return FetchResult(True, {}, status=200)

    async def workflow(self, run_id):
        await asyncio.sleep(0.02)  # as a server nearby
        return FetchResult(True, self.answers[1] if self.now else {"steps": []}, status=200)

    async def aclose(self):
        pass


async def main(name):
    snapshot, steps, size, tab, sideways, row = (*SHAPES[name](), 0)[:6]
    largest = max(len(json.dumps(b, ensure_ascii=False).encode()) for b in (snapshot, steps))
    client = Client(snapshot, steps)
    app = CantusTUI(client=client, poll_interval=999)
    still, polls, scrolled = [], [], []

    async def beat():
        while True:
            start = time.thread_time()
            await asyncio.sleep(0.002)
            still.append(time.thread_time() - start)

    async with app.run_test(size=size) as pilot:
        table = app.query_one(SessionsPane)
        table.move_cursor(row=row)
        await pilot.press(tab)
        await pilot.pause()
        client.now = True
        beating = asyncio.create_task(beat())
        for _ in range(3):
            await asyncio.sleep(0.02)
            still.clear()
            await app.action_refresh()
            await pilot.pause(0.25)
            polls.append((max(still), sum(s for s in still if s > 0.02)))
        while sideways and table.scroll_x < table.max_scroll_x - 1 and len(scrolled) < 12 and sum(scrolled) < 15:
            still.clear()
            table.scroll_x = min(table.scroll_x + 31, table.max_scroll_x)
            await pilot.pause(0.02)
            scrolled.append(max(still))
        beating.cancel()
        end = f"; a step sideways {max(scrolled):.2f}" if scrolled else "; did not scroll" if sideways else ""
        over = "" if largest < MIB else f"  (body of {largest / MIB:.1f} MiB)"
        print(f"{name:32} longest {max(p[0] for p in polls):.2f}  in all {max(p[1] for p in polls):.2f}{end}{over}", flush=True)


if len(sys.argv) > 2:
    asyncio.run(main(sys.argv[2]))
else:
    versions = " ".join(f"{p} {importlib.metadata.version(p)}" for p in ("textual", "rich"))
    where = pathlib.Path(cantus.__file__).parent
    digest = hashlib.sha256(b"".join((where / "tui" / f"{n}.py").read_bytes() for n in ("_text", "app", "client", "widgets")))
    load = " ".join(f"{x:.1f}" for x in os.getloadavg())
    print(f"# {time.strftime('%Y-%m-%d %H:%M')}, load {load}; {where.parent.parent.parent.parent.name}/.../cantus, tui/*.py sha256 {digest.hexdigest()[:16]}")
    print(f"# {platform.platform()} {platform.processor()}, Python {platform.python_version()}, {versions}; limit {LIMIT or 'of the build'}", flush=True)
    for shape in SHAPES:
        try:
            subprocess.run([sys.executable, __file__, str(LIMIT), shape], timeout=100, stdin=subprocess.DEVNULL)
        except subprocess.TimeoutExpired:
            print(f"{shape:32} not finished after 100 s", flush=True)
