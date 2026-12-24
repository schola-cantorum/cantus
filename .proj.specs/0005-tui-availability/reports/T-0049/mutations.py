"""The mutations of T-0049: each breaks one behaviour in a copy of the checkout and runs the tests that should notice.

usage, from the repository root: .venv/bin/python <this file> <empty folder>
The numbers are the rows of test-plan.md. A run stops at its third failed test. Exit status 0 when every mutation was caught.
"""

import concurrent.futures as cf
import pathlib
import re
import shutil
import subprocess
import sys

WORK, ROOT = pathlib.Path(sys.argv[1]), pathlib.Path.cwd()
A, W = "cantus/tui/app.py", "cantus/tui/widgets.py"
TESTS = ["tests/tui/test_background.py"]

# name, row, [(file, old, new)], tests
MUTATIONS = [
    ('none (control)', '-', [], TESTS),
    ('the refresh in the default group', '7', [(A, '(self._fetch, _REFRESH)', '(self._fetch, "default")')], TESTS),
    ('the trace in the default group', '7', [(A, 'run_id), _TRACE)', 'run_id), "default")')], TESTS),
    ('no slot for the refresh', '5b', [(A, '        if _over(self._refreshing):\n            self', '        if True:\n            self')], TESTS),
    ('the slot is never free', '6a', [(A, '        if _over(self._refreshing):\n            self', '        if self._refreshing is None:\n            self')], TESTS),
    ('the slot of the trace is free only when finished', '15', [(A, 'if self._tracing is not None and not _over(self._tracing):', 'if self._tracing is not None and not self._tracing.is_finished:')], TESTS),
    ('free only when the worker has finished', '6b, 15', [(A, 'return worker is None or worker.is_cancelled or worker.is_finished', 'return worker is None or worker.is_finished')], TESTS),
    ('a second refresh is queued', '5a', [(A, '            self._refreshing = self._in_background(self._fetch, _REFRESH)\n', '            self._refreshing = self._in_background(self._fetch, _REFRESH)\n        else:\n            self.call_later(self._wait_and_start)\n\n    async def _wait_and_start(self) -> None:\n        await _wait_until_ended(self._refreshing)\n        self._start_refresh()\n')], TESTS),
    ('goes on after a cancelled snapshot', '6b, 16', [(A, '        snap = await self._client.snapshot()\n        if self._unwanted():', '        snap = await self._client.snapshot()\n        if False:')], TESTS),
    ('goes on after a cancelled health', '6b, 16', [(A, '        health = await self._client.health()\n        if self._unwanted():', '        health = await self._client.health()\n        if False:')], TESTS),
    ('a cancelled trace is drawn', '11, 15', [(A, 'if self._unwanted() or run_id != ', 'if run_id != ')], TESTS),
    ('an answer for another run is drawn', '11', [(A, ' or run_id != self._sessions.current_run_id():', ':')], TESTS),
    ('the header of the time of asking', '13', [(A, 'partial(self._fetch_trace, run_id), ', 'partial(self._fetch_trace, run_id, self._sessions.current_session()), '), (A, 'async def _fetch_trace(self, run_id: str) -> None:', 'async def _fetch_trace(self, run_id: str, session: Any) -> None:'), (A, '            return\n        session = self._sessions.current_session()\n', '            return\n')], TESTS),
    ('the timer starts after the first refresh', '8b', [(A, '        self._start_refresh()\n        self.set_interval(self._poll_interval, self._tick)\n', '        self._start_refresh()\n        self.run_worker(self._later)\n\n    async def _later(self) -> None:\n        if self._refreshing is not None:\n            await self._refreshing.wait()\n        self.set_interval(self._poll_interval, self._tick)\n')], TESTS),
    ('the timer refreshes while paused', '9', [(A, '        if not self.paused:\n', '        if True:\n')], TESTS),
    ('a rebuild posts events', '12', [(W, '        with self.prevent(DataTable.RowHighlighted):  # new rows are not a selection\n', '        if True:\n')], TESTS),
    ('a failing pane posts events', '12', [(W, '        with self.prevent(DataTable.RowHighlighted):\n            super().mark_malformed()', '        if True:\n            super().mark_malformed()')], TESTS),
    ('no event for the whole refresh', '2, 10', [(A, '        snap = await self._client.snapshot()\n', '        self._sessions.set_reactive\n        self._sessions._prevent_message_types_stack.append({DataTable.RowHighlighted})\n        snap = await self._client.snapshot()\n')], TESTS),
    ('a rebuild asks again for the same run', '13', [(A, '            if rebuilt and run_id == self._traced_id:\n                return\n', '')], TESTS),
    ('a rebuild leaves any request alone', '13, 14', [(A, 'if rebuilt and run_id == self._traced_id:', 'if rebuilt:')], TESTS),
    ('Enter on the same run asks nothing', '3, 11', [(A, 'if rebuilt and run_id == self._traced_id:', 'if run_id == self._traced_id:')], TESTS),
    ('a selection cancels nothing', '10, 11', [(A, '                return\n            self._tracing.cancel()\n', '                return\n')], TESTS),
    ('the trace of the first row', '12', [(A, '        run_id = self._sessions.current_run_id()\n        if self._tracing', '        run_id = _run_id(self._sessions._rows[0]) if self._sessions._rows else None\n        if self._tracing'), (A, 'from cantus.tui.widgets import (', 'from cantus.tui.widgets import _run_id\nfrom cantus.tui.widgets import (')], TESTS),
    ('nothing is drawn without a run', '14', [(A, '            self._draw(self._inspector, lambda: self._inspector.show_run(None, None, None))\n', '            pass\n')], TESTS),
    ('nothing is drawn without a usable id', '14', [(A, '                lambda: self._inspector.show_run(MALFORMED, session, None, MALFORMED),\n', '                lambda: None,\n')], TESTS),
    ('the client is closed first', '16', [(A, '        ends = [\n', '        if self._client is not None:\n            await self._client.aclose()\n        self._client = None\n        ends = [\n')], TESTS),
    ('closed twice', '16', [(A, '            await self._client.aclose()\n', '            await self._client.aclose()\n            await self._client.aclose()\n')], TESTS),
    ('not waited for', '16', [(A, 'timeout=0.5)', 'timeout=0)')], TESTS),
    ('waited for without a limit', '16', [(A, 'timeout=0.5)', 'timeout=None)')], TESTS),
    ('only the newest are waited for', '16', [(A, '            if worker.group in (_REFRESH, _TRACE)\n', '            if worker in (self._refreshing, self._tracing)\n')], TESTS),
    ('cancelled by the app as well', '16', [(A, '        ends = [\n', '        for worker in self.workers:\n            worker.cancel()\n        ends = [\n')], TESTS),
    ('the errors of the wait come out', '16', [(A, '    with suppress(WorkerError):\n        await worker.wait()', '    await worker.wait()')], TESTS),
    ('a failure does not end the app', '17a', [(A, 'self._in_background(self._fetch, _REFRESH)', 'self.run_worker(self._fetch, group=_REFRESH, exit_on_error=False)')], TESTS),
    ('a failure of a trace does not end the app', '17a', [(A, 'self._in_background(partial(self._fetch_trace, run_id), _TRACE)', 'self.run_worker(partial(self._fetch_trace, run_id), group=_TRACE, exit_on_error=False)')], TESTS),
    ('a failure while the user leaves ends the app', '16', [(A, '            if not self._leaving:\n', '            if True:\n')], TESTS),
    ('a failure after any cancellation is dropped', '16', [(A, '            if not self._leaving:\n', '            if not get_current_worker().is_cancelled:\n')], TESTS),
    ('every failure is dropped', '17a', [(A, '            if not self._leaving:\n', '            if False:\n')], TESTS),
    ('leaving is noticed only at the unmount', '16', [(A, '        self._leaving = True  # before Textual cancels the workers\n', '')], TESTS),
    ('leaving without exit() is not noticed', '16', [(A, '        self._leaving = True  # without', '        # without')], TESTS),
    ('dropped without a word in the log', '16', [(A, 'self.log.error(f"while leaving: {type(exc).__name__}")', 'pass')], TESTS),
    ('the repr of what is dropped', '16', [(A, 'type(exc).__name__}")  #', 'exc!r}")  #')], TESTS),
    ('an exit after a crash loses what it was given', '16', [(A, 'super().exit(result, return_code or self.return_code or 0, message)', 'super().exit(return_code=self.return_code or 0)')], TESTS),
    ('leaving after a crash gives 0', '16', [(A, 'return_code or self.return_code or 0', 'return_code')], TESTS),
    ('no leaving after a crash', '16', [(A, '        self._leaving = True  # before Textual cancels the workers\n', '        if self.return_code:\n            return\n        self._leaving = True\n')], TESTS),
    ('the id of the run in the description', '18', [(A, 'group=group, description=group)', 'group=group)')], TESTS),
    ('only the cancelling is looked at, not the leaving', '16', [(A, 'return self._leaving or get_current', 'return get_current')], TESTS),
    ('a crash without a repr is left to Textual', '17a', [(A, 'repr(exc)  # Textual', 'pass  # Textual')], TESTS),
    ('no closing when the wait is cancelled', '16', [(A, 'with suppress(asyncio.CancelledError):', 'if True:')], TESTS),
    ('closed when the wait is cancelled, but no traceback', '16', [(A, '            with suppress(asyncio.CancelledError):\n                await asyncio.wait(ends, timeout=0.5)\n', '            try:\n                await asyncio.wait(ends, timeout=0.5)\n            except asyncio.CancelledError:\n                if self._client is not None:\n                    await self._client.aclose()\n                raise\n')], TESTS),
    ('waited for 4 seconds', '16', [(A, 'timeout=0.5)', 'timeout=4)')], TESTS),
    ('others get a turn before the trace', '10', [(A, '        self._start_trace(rebuilt=True)\n', '        await asyncio.sleep(0)\n        self._start_trace(rebuilt=True)\n')], TESTS),
    ('others get a turn before the panes', '10', [(A, '        # No ``await`` from here to the end', '        await asyncio.sleep(0)\n        # No ``await`` from here to the end')], TESTS),
    ('the timer calls the action of the key', '8b', [(A, '        if not self.paused:\n            self._start_refresh()\n', '        if not self.paused:\n            self.call_later(self.action_refresh)\n')], TESTS),
    ('a move in any table selects a run', '2', [(A, '        if event.data_table is self._sessions:\n            self._start_trace()\n', '        if True:\n            self._start_trace()\n')], TESTS),
]


def run(number):
    name, row, edits, tests = MUTATIONS[number]
    copy = WORK / str(number)
    for part in ("cantus", "tests"):
        shutil.copytree(ROOT / part, copy / part)
    shutil.copy(ROOT / "pyproject.toml", copy)
    held = copy / "tests/tui/held.py"
    held.write_text(held.read_text(encoding="utf-8").replace("seconds: float = 20", "seconds: float = 6"), encoding="utf-8")
    for file, old, new in edits:
        text = (copy / file).read_text(encoding="utf-8")
        assert text.count(old) == 1, f"{name}: {text.count(old)} times {old!r}"
        (copy / file).write_text(text.replace(old, new), encoding="utf-8")
    line = [str(ROOT / ".venv/bin/python"), "-m", "pytest", "-q", "--no-cov", "-p", "no:cacheprovider", "--maxfail=3", *tests]
    done = subprocess.run(line, cwd=copy, capture_output=True, text=True, stdin=subprocess.DEVNULL, timeout=900)
    failed = sorted({re.sub(r"\[.*", "", t) for t in re.findall(r"^(?:FAILED|ERROR) \S+::(\S+)", done.stdout, re.M)})
    end = done.stdout.strip().splitlines()[-1].strip("= ") if done.stdout.strip() else done.stderr[-300:]
    return done.returncode == (1 if edits else 0), f"{row:9} {name:42} {end}\n" + "".join(f"          {t}\n" for t in failed)


with cf.ThreadPoolExecutor(6) as pool:
    results = list(pool.map(run, range(len(MUTATIONS))))
print("".join(text for _, text in results), end="")
print(f"{len(MUTATIONS) - 1} mutations;", "as expected" if all(ok for ok, _ in results) else "NOT AS EXPECTED")
sys.exit(not all(ok for ok, _ in results))
