"""J15: the text under a mouse selection changes before Ctrl+C. The app runs in Textual's pilot; no terminal, no mouse, and Textual's own clipboard.

usage: <env>/bin/python -I selection.py <label>
"""

import asyncio
import sys

from textual.geometry import Offset
from textual.selection import Selection

from cantus.tui.app import CantusTUI
from cantus.tui.client import FetchResult


class Server:
    """Answers at once; `word` is what the server says in its first step."""

    word = "echo hello"
    label = "tool"

    async def snapshot(self):
        run = {"id": "r1", "source": "s", "status": "completed", "event_count": 1, "started_at": ""}
        return FetchResult(ok=True, status=200, data={"sessions": [run], "tools": [], "dataflow": {"nodes": [{"id": str(n), "kind": "tool", "label": f"{self.label} {n}"} for n in range(3)], "edges": []}})

    async def health(self):
        return FetchResult(ok=True, status=200, data={"status": "ok", "cantus_version": "1"})

    async def workflow(self, run_id):
        step = {"index": 0, "kind": "action", "type": "T", "summary": self.word}
        return FetchResult(ok=True, status=200, data={"run_id": run_id, "steps": [step]})

    async def aclose(self):
        pass


async def one(changes):
    server = Server()
    app = CantusTUI(client=server, poll_interval=60)
    async with app.run_test(size=(140, 40)) as pilot:
        for _ in range(20):
            await pilot.pause(0.05)
        await pilot.press("5")
        await pilot.pause(0.1)
        pane = app.query_one("#inspector-body")
        lines = pane.body.splitlines()
        row = next(number for number, line in enumerate(lines) if server.word in line)
        column = lines[row].index(server.word)
        app.screen.selections = {pane: Selection(Offset(column, row), Offset(column + 10, row))}
        await pilot.pause(0.1)
        if changes:
            server.word = "SERVER TXT"
        await pilot.press("r")
        for _ in range(20):
            await pilot.pause(0.05)
        app.screen.action_copy_text()
        await pilot.pause(0.1)
        return app.clipboard


async def lines(changes):
    """Three lines of Dataflow, each of which begins with a label of the server."""
    server = Server()
    app = CantusTUI(client=server, poll_interval=60)
    async with app.run_test(size=(140, 40)) as pilot:
        await pilot.press("4")
        for _ in range(20):
            await pilot.pause(0.05)
        pane = app.query_one("#dataflow-body")
        app.screen.selections = {pane: Selection(Offset(0, 0), Offset(30, 2))}
        if changes:
            server.label = "SERVER"
        await pilot.press("r")
        for _ in range(20):
            await pilot.pause(0.05)
        app.screen.action_copy_text()
        await pilot.pause(0.1)
        return app.clipboard


for changes in (False, True):
    print(f"{sys.argv[1]}: selected 'echo hello'; the server changes the text: {changes}; copied: {asyncio.run(one(changes))!r}")
    print(f"{sys.argv[1]}: selected three lines of Dataflow; the server changes the labels: {changes}; copied: {asyncio.run(lines(changes))!r}")
