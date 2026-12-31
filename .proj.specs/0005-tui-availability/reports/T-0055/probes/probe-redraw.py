"""What drawing the Inspector once more in a refresh costs: the pane of ec8de4c, with the trace of keys.py. No key is timed.

usage, from the repository root: PYTHONPATH=. .venv/bin/python <this file> <columns>x<lines>
"""

import asyncio
import os
import random
import statistics
import sys
import time
from typing import Any

from cantus.tui.widgets import InspectorPane, format_replay
from tests.tui.held import HeldClient, tui

WIDE = [chr(c) for a, b in ((0x3400, 0x4DC0), (0x4E00, 0x9FFF), (0xAC00, 0xD7A4), (0x17000, 0x187F0)) for c in range(a, b)]


def words(pick: random.Random, length: int) -> str:
    return "".join("".join(pick.choices(WIDE, k=3)) + " " for _ in range(length // 4 + 1))[:length]


def data(seed: int) -> dict[str, Any]:
    pick = random.Random(seed)
    return {"steps": [{"index": i, "summary": words(pick, 480)} for i in range(105)] + [{}] * 200_000}


def said(name: str, times: list[float]) -> None:
    print(f"{name:52} median {statistics.median(times):.3f} s, most {max(times):.3f} s, n={len(times)}")


async def main() -> None:
    traces, times = [data(i) for i in range(10)], []
    for trace in traces:
        begun = time.perf_counter()
        format_replay(trace["steps"])
        times.append(time.perf_counter() - begun)
    said("making the text of a trace", times)
    app = tui(HeldClient())
    columns, lines = map(int, sys.argv[1].split("x"))
    async with app.run_test(size=(columns, lines)) as pilot:
        await pilot.press("5")
        pane = app.query_one(InspectorPane)
        for name, number in (("the answer", 1), ("the header, then the answer, in turns of their own", 2)):
            times = []
            for i, trace in enumerate(traces):
                begun = time.perf_counter()
                for part in range(number):
                    old = traces[i - 1] if number == 2 and part == 0 else trace
                    pane.show_run("r3", {"id": "r3", "source": f"s{i}", "status": str(part)}, old)
                    await pilot.pause()
                times.append(time.perf_counter() - begun)
            said(name, times)
    print(f"load {os.getloadavg()[0]:.1f}")


asyncio.run(main())
