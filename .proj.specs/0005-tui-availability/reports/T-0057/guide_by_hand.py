"""What the guide says but no test of it can run: it needs a server, or has no old call to replace.

    <env>/bin/python guide_by_hand.py        (on 0.7.1 and on a build of the epic; loopback only)
"""

from __future__ import annotations

import asyncio
import os
import threading
import time
from http.server import BaseHTTPRequestHandler, HTTPServer
from typing import Any

import identity
from textual.widgets import DataTable

from cantus.tui import client as c
from cantus.tui.app import CantusTUI
from cantus.tui.client import FetchResult, IntrospectionClient
from cantus.tui.widgets import HealthPane, InspectorPane, SessionsPane

for name in list(os.environ):
    if name.lower().endswith("_proxy"):
        del os.environ[name]
os.environ["NO_PROXY"] = "127.0.0.1"  # without any variable httpx would ask the system for a proxy


class Slow(BaseHTTPRequestHandler):
    def log_message(self, *args: object) -> None:
        pass

    def do_GET(self) -> None:
        time.sleep(1)
        try:
            self.send_response(200)
            self.send_header("Content-Length", "2")
            self.end_headers()
            self.wfile.write(b"{}")
        except OSError:
            pass


def is_slow(result: FetchResult) -> bool:
    if hasattr(c, "TIMED_OUT"):
        return result.error == c.TIMED_OUT
    return (result.error or "").startswith("ReadTimeout")  # the line for 0.7.1 in the guide's comment


class Canned:
    def __init__(self, *runs: str) -> None:
        self.runs = runs

    async def snapshot(self) -> FetchResult:
        return FetchResult(ok=True, data={"sessions": [{"id": run} for run in self.runs]}, status=200)

    async def health(self) -> FetchResult:
        return FetchResult(ok=True, data={}, status=200)

    async def workflow(self, run_id: str) -> FetchResult:
        return FetchResult(ok=True, data={"steps": [{"index": 0, "summary": f"steps of {run_id}"}]}, status=200)

    async def aclose(self) -> None:
        pass


class Limited(Canned):
    """A3's advice; `lets_it_out` is what the advice warns of."""

    lets_it_out = False

    async def snapshot(self) -> FetchResult:
        try:
            return await asyncio.wait_for(self.never(), 0.2)
        except asyncio.TimeoutError:
            if self.lets_it_out:
                raise
            return FetchResult(ok=False, error=getattr(c, "TIMED_OUT", "timed out"))

    async def never(self) -> FetchResult:
        await asyncio.sleep(30)
        raise AssertionError


class SlowToEnd(Canned):
    """A call for steps takes a second, and a cancelled one still 0.2 s to end."""

    def __init__(self, *runs: str) -> None:
        super().__init__(*runs)
        self.asked: list[str] = []
        self.wait = 0.0

    async def workflow(self, run_id: str) -> FetchResult:
        self.asked.append(run_id)
        try:
            await asyncio.sleep(self.wait)
        except asyncio.CancelledError:
            await asyncio.sleep(0.2)
            raise
        return await super().workflow(run_id)


class Events(CantusTUI):
    """A4: which runs a subclass hears of from the event, and which from `show_run`."""

    def on_mount(self) -> None:
        self.by_event: list[Any] = []
        self.by_pane: list[Any] = []
        inspector = self.query_one(InspectorPane)
        show_run = inspector.show_run

        def noticed(run_id: Any, session: Any, data: Any, problem: Any = None) -> None:
            if self.by_pane[-1:] != [run_id]:
                self.by_pane.append(run_id)
            show_run(run_id, session, data, *([problem] if problem else []))

        inspector.show_run = noticed  # type: ignore[method-assign]

    def on_data_table_row_highlighted(self, event: DataTable.RowHighlighted) -> None:
        self.by_event.append(self.query_one(SessionsPane).current_run_id())


class Counting(CantusTUI):
    """A1: act on new data without waiting for a worker."""

    def on_mount(self) -> None:
        self.counted: list[int] = []
        pane = self.query_one(SessionsPane)
        update = pane.update_sessions

        def noticed(sessions: list[dict[str, Any]]) -> None:
            update(sessions)
            self.counted.append(pane.row_count)

        pane.update_sessions = noticed  # type: ignore[method-assign]


async def settle(app: CantusTUI, pilot: Any) -> None:
    for _ in range(4):
        await pilot.pause()
        await app.workers.wait_for_complete()


async def main() -> None:
    server = HTTPServer(("127.0.0.1", 0), Slow)
    threading.Thread(target=server.serve_forever, daemon=True).start()
    for seconds in (0.3, 30):
        client = IntrospectionClient(f"http://127.0.0.1:{server.server_port}", timeout=seconds)
        result = await client.health()
        print(f"N2, C3: timeout={seconds}, a server that takes 1 s: is_slow {is_slow(result)}, ok {result.ok}, error {result.error!r}")
        await client.aclose()

    for lets_it_out in (False, True):
        limited = Limited()
        limited.lets_it_out = lets_it_out
        app = CantusTUI(client=limited)
        try:
            async with app.run_test() as pilot:
                await pilot.pause(0.6)
                print(f"A3: the timeout gets out {lets_it_out}; Health:", app.query_one(HealthPane).body.replace("\n", " / "))
        except Exception as exc:
            print(f"A3: the timeout gets out {lets_it_out}: the app ends with", type(exc).__name__, "return code", app.return_code)

    runs = Canned("a", "b")
    events = Events(client=runs, poll_interval=60)
    async with events.run_test() as pilot:
        await settle(events, pilot)
        print("A4: after the start: event", events.by_event, "show_run", events.by_pane)
        events.query_one(SessionsPane).move_cursor(row=1)
        await settle(events, pilot)
        print("A4: after a move:    event", events.by_event, "show_run", events.by_pane)
        runs.runs = ("x", "y")
        await events.action_refresh()
        await settle(events, pilot)
        print("A4: the run is gone: event", events.by_event, "show_run", events.by_pane)

    slow = SlowToEnd("a", "b", "c")
    app = CantusTUI(client=slow, poll_interval=60)
    async with app.run_test() as pilot:
        await settle(app, pilot)
        table = app.query_one(SessionsPane)
        rows: list[dict[str, Any]] = [{"id": run} for run in slow.runs]
        slow.asked.clear()
        table.update_sessions(rows)
        table.move_cursor(row=2)
        await settle(app, pilot)
        print("A4: own update_sessions() and a move: asked for", slow.asked)
        slow.asked.clear()
        with table.prevent(DataTable.RowHighlighted):
            table.move_cursor(row=1)
        await settle(app, pilot)
        print("A4: a move inside prevent(): asked for", slow.asked)
        await app.action_refresh()
        await settle(app, pilot)
        print("A4: after the next refresh: asked for", slow.asked)
        slow.wait = 1
        for row in (0, 2):
            table.move_cursor(row=row)
            await pilot.pause(0.05)
        try:
            await app.workers.wait_for_complete()
            print("A1: wait_for_complete() after a move: returns")
        except Exception as exc:
            print("A1: wait_for_complete() after a move:", type(exc).__name__)

    waiting = SlowToEnd("a", "b")
    waiting.wait = 0.3
    app = Counting(client=waiting, poll_interval=60)
    async with app.run_test() as pilot:
        for row, wanted in enumerate(("steps of a", "steps of b")):
            app.query_one(SessionsPane).move_cursor(row=row)
            early = "[0]" in app.query_one(InspectorPane).body
            for _ in range(100):  # the block of A1
                if wanted in app.query_one(InspectorPane).body:
                    break
                await pilot.pause(0.05)
            else:
                raise AssertionError("the steps did not come")
            print(f"A1: row {row}: [0] is there at once: {early}; the loop finds:", app.query_one(InspectorPane).body.splitlines()[-1])
        app.counted.clear()
        await app.action_refresh()
        await settle(app, pilot)
        print("A1: a wrapped update_sessions() after a refresh saw", app.counted, "rows")

    same = Events(client=Canned("x", "x"), poll_interval=60)
    async with same.run_test() as pilot:
        await settle(same, pilot)
        same.query_one(SessionsPane).move_cursor(row=1)
        await settle(same, pilot)
        print("A4: a move between two runs with the same id: show_run, as in the example,", same.by_pane)


print(identity.build())
asyncio.run(main())
