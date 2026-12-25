"""The mutations of T-0055: each breaks one behaviour in a copy of the checkout and runs the tests that should notice.

usage, from the repository root: .venv/bin/python <this file> <empty folder> <new|old>
new: those of this ticket; each runs only the tests named with it. old: those of T-0049, on its tests, the ones whose text has
changed since in their new form. The numbers are the rows of test-plan.md. Exit status 0 when every mutation was caught.
"""

import concurrent.futures as cf
import pathlib
import re
import shutil
import subprocess
import sys

WORK, WHICH, ROOT = pathlib.Path(sys.argv[1]), sys.argv[2], pathlib.Path.cwd()
A, W, D = "cantus/tui/app.py", "cantus/tui/widgets.py", "docs/site/zh-tw/tui.md"
NEW, PAGE = "tests/tui/test_inspector.py", "tests/docs/test_tui_page.py"
DRAWS = "            self._draw(self._inspector, lambda: self._show_run(run_id, unless_same_header=same))\n"
STARTS = "            self._tracing = self._in_background(partial(self._fetch_trace, run_id), _TRACE)\n"
CLEARS = "        if not same:\n            # Before the request starts: a worker can have its answer in that same step.\n            self._below = None, LOADING_TEXT\n"
SAME = "        same = selection == self._shown\n        self._shown = selection\n"
TAKEN = "        if self._shown is not None and self._shown.moves == before:\n"
EVENT = " and self._selection() != self._shown:\n            self._start_trace()\n"
DROPPED = "if self._unwanted() or self._selection() != self._shown:"
KEPT = "            self._below = result.data, _trace_problem(result)\n"
STAYS = "            if 0 <= row < len(ids) and ids[row] == previous:\n"
FOLLOWS = "            elif previous is not None and previous in ids:\n                self.move_cursor(row=ids.index(previous))\n"
RULES = '("text_align", "text_overflow", "text_wrap", "line_pad")'

# name, row, [(file, old, new)], the tests: -k
MUTATIONS = [
    ("none (control)", "-", [], ""),
    ("the text is not exported", "18", [(W, '    "LOADING_TEXT",\n', "")], "exported"),
    ("(loading…) is not drawn", "1, 2", [(A, DRAWS, "            if same:\n                self._draw(self._inspector, lambda: self._show_run(run_id, unless_same_header=same))\n")], "first_rows or another_row_shows"),
    ("the request starts before the lines are cleared", "1, 2", [(A, CLEARS, ""), (A, DRAWS, "            pass\n"), (A, STARTS, STARTS + "            if not same:\n                self._below = None, LOADING_TEXT\n" + DRAWS)], "first_rows or another_row_shows"),
    ("the title keeps the notice of the run before", "3", [(W, '    pane.border_title = title\n', '    if title != "Inspector":\n        pane.border_title = title\n')], "title_says_nothing"),
    ("the title loses the notice of the lines", "6b", [(W, "        self._show(_Headed(header, self._below), bounded)\n", "        self._show(_Headed(header, self._below), Bounded())\n")], "title_follows_the_header"),
    ("Enter draws (loading…)", "4", [(A, SAME, "        same = rebuilt and selection == self._shown\n        self._shown = selection\n")], "same_run_again"),
    ("Enter clears the kept lines", "4b", [(A, CLEARS, "        if not (same and rebuilt):\n            self._below = None, LOADING_TEXT\n")], "enter_keeps"),
    ("every rebuild is another run", "5", [(A, SAME, "        same = not rebuilt and selection == self._shown\n        self._shown = selection\n")], "a_refresh_keeps_the_text"),
    ("a late answer is kept before the look at the cancellation", "5b", [(A, "        result = await self._client.workflow(run_id)\n", "        result = await self._client.workflow(run_id)\n        self._below = result.data, _trace_problem(result)\n")], "late_answer"),
    ("the header is not drawn again", "6", [(A, "        if unless_same_header and header == self._header:", "        if unless_same_header:")], "header_follows_its_row"),
    ("the header has the values of the time of the answer", "6", [(A, "        session = self._sessions.current_session()\n        header =", "        session = self._sessions.current_session()\n        if unless_same_header:\n            session = getattr(self, '_old', session)\n        self._old = session\n        header =")], "header_follows_its_row"),
    ("a new header brings (loading…)", "6", [(A, CLEARS, "        if not same or rebuilt:\n            self._below = None, LOADING_TEXT\n")], "header_follows_its_row"),
    ("the kept lines are not cleared for another run", "6", [(A, CLEARS, "        if self._shown is None:\n            self._below = None, LOADING_TEXT\n")], "keeps_no_lines"),
    ("the answer is not kept", "6", [(A, KEPT, ""), (A, "            self._show_run(run_id)\n\n        self._draw(self._inspector, update)\n", "            self._inspector.show_run(run_id, self._sessions.current_session(), result.data, _trace_problem(result))\n\n        self._draw(self._inspector, update)\n")], "header_follows_its_row"),
    ("the header is drawn at every refresh", "6c", [(A, "        if unless_same_header and header == self._header:", "        if False:")], "subclass_sees"),
    ("only the text of the header is compared", "6c", [(A, "header == self._header:", "header[0] == self._header[0]:")], "only_the_cut"),
    ("the header is drawn past show_run", "17b", [(A, "        self._inspector.show_run(run_id, session, *self._below)\n", "        if unless_same_header:\n            from cantus.tui.widgets import InspectorPane\n\n            InspectorPane.show_run(self._inspector, run_id, session, *self._below)\n            return\n        self._inspector.show_run(run_id, session, *self._below)\n")], "subclass_sees"),
    ("kept lines for another width", "6d", [(W, "(width, style, options.post_style, selected)", "(style, options.post_style, selected)")], "plain_text"),
    ("kept lines for another trace", "6d", [(W, "        if below != self._below.plain:\n", "        if not self._below.plain:\n")], "plain_text or header_follows_its_row"),
    ("kept lines for another alignment", "6d", [(W, RULES, '("text_overflow", "text_wrap", "line_pad")')], "plain_text"),
    ("kept lines for another wrapping", "6d", [(W, RULES, '("text_align", "text_overflow", "line_pad")')], "plain_text"),
    ("kept lines for another overflow", "6d", [(W, RULES, '("text_align", "text_wrap", "line_pad")')], "plain_text"),
    ("kept lines for another padding", "6d", [(W, RULES, '("text_align", "text_overflow", "text_wrap")')], "plain_text"),
    ("kept lines for another style", "6d", [(W, "(width, style, options.post_style, selected)", "(width, options.post_style, selected)")], "plain_text"),
    ("kept lines for another selection by mouse", "6d", [(W, "        selected = options.selection, options.selection_style\n", "        selected = None\n")], "plain_text"),
    ("a selection whose text is gone stays", "stage 7", [(W, "        self._drop_lost_selection()\n", "")], "mouse_selects or another_pane_stays or forget_as_well"),
    ("only a selection that would raise is forgotten", "stage 7", [(W, "            if selection.extract(self.body).strip(\"\\n\"):\n                return\n", "            selection.extract(self.body)\n            return\n")], "mouse_selects"),
    ("the end of a line counts as text", "stage 7", [(W, ".strip(\"\\n\"):\n                return\n", ":\n                return\n")], "mouse_selects"),
    ("no guard while the mouse selects", "stage 7", [(W, "        with suppress(IndexError):\n            return super().get_selection(selection)\n        return None\n", "        return super().get_selection(selection)\n")], "text_gets_shorter or from_the_border"),
    ("every selection is forgotten", "stage 7", [(W, "            if selection.extract(self.body).strip(\"\\n\"):\n                return\n", "            pass\n")], "mouse_selects"),
    ("the selections of all panes are forgotten", "stage 7", [(W, "        self.screen.selections = others\n", "        self.screen.selections = {}\n")], "another_pane_stays"),
    ("kept lines for another style of a selection", "6d", [(W, "selected = options.selection, options.selection_style", "selected = options.selection")], "plain_text"),
    ("the empty first line is drawn", "6d", [(W, "options)[1:])[:height]", "options))[:height]")], "plain_text"),
    ("the empty first line counts", "6d", [(W, "self._below.get_height(rules, width) - 1", "self._below.get_height(rules, width)")], "plain_text"),
    ("another column is a selection", "7", [(W, "        if old.row != new.row and not", "        if old != new and not")], "another_column"),
    ("every event asks", "7, 14", [(A, EVENT, ":\n            self._start_trace()\n")], "another_column or between_a_move"),
    ("every event asks, several moves", "14b", [(A, EVENT, ":\n            self._start_trace()\n")], "several_moves"),
    ("a move by code is no selection", "7b", [(A, "_Selection(self._sessions._selections, self._sessions.current_run_id())", "_Selection(0, None)")], "another_row_is"),
    ("the cursor does not stay on its row", "8", [(W, STAYS, "            if False:\n")], "stays_on_its_row"),
    ("rows without a usable id are not compared", "8", [(W, STAYS, "            if previous is not None and row < len(ids) and ids[row] == previous:\n")], "stays_on_its_row or without_an_id"),
    ("the first row with the id goes first", "8", [(W, STAYS, "            if previous not in ids[:row] and row < len(ids) and ids[row] == previous:\n")], "stays_on_its_row"),
    ("row -1 is a row", "8", [(W, "            if 0 <= row <", "            if row <")], "in_an_empty_list"),
    ("the cursor does not follow", "9", [(W, FOLLOWS, "")], "follows_the_run"),
    ("the last row with the id", "9", [(W, "ids.index(previous))", "len(ids) - 1 - ids[::-1].index(previous))")], "follows_the_run"),
    ("the cursor stays on its index whatever is there", "9, 10", [(W, STAYS, "            if row < len(ids):\n")], "follows_the_run or takes_the_place"),
    ("the row's index in place of the count", "9c", [(A, "_Selection(self._sessions._selections, ", "_Selection(self._sessions.cursor_row, "), (A, TAKEN, "        if False:\n")], "follows_the_run or change_without"),
    ("a rebuild counts as a selection", "9c", [(W, " and not self._rebuilding:", ":"), (A, TAKEN, "        if False:\n")], "follows_the_run or change_without"),
    ("counting stops after a rebuild", "9c", [(W, "            self._rebuilding = outer\n", "            pass\n")], "every_refresh or without_an_event or another_row_shows"),
    ("only the count is compared when an answer is drawn", "9d", [(A, DROPPED, "if self._unwanted() or self._shown is None or self._selection().moves != self._shown.moves:")], "change_without"),
    ("only the count is compared when a request starts", "10, 12", [(A, SAME, "        same = self._shown is not None and selection.moves == self._shown.moves\n        self._shown = selection\n")], "takes_the_place or every_time"),
    ("only the id is compared when a request starts", "2, 14", [(A, SAME, "        same = self._shown is not None and selection.run_id == self._shown.run_id\n        self._shown = selection\n")], "same_id"),
    ("the count is not taken over after a rebuild", "9e", [(A, TAKEN, "        if False:\n")], "every_refresh"),
    ("the count is always taken over", "9e", [(A, TAKEN, "        if self._shown is not None:\n")], "every_refresh"),
    ("a watcher that a subclass can replace", "9e", [(W, '        self.watch(self, "cursor_coordinate", self._count_selection, init=False)\n', ""), (W, "    def _count_selection(self, old: Coordinate, new: Coordinate) -> None:\n", "    def watch_cursor_coordinate(self, old: Coordinate, new: Coordinate) -> None:\n        super().watch_cursor_coordinate(old, new)\n")], "without_an_event"),
    ("the header of a row without an id is drawn once", "11", [(A, "        elif run_id is None:\n", "        elif run_id is None and same:\n            pass\n        elif run_id is None:\n")], "without_an_id"),
    ("an empty list leaves the run", "13b", [(A, SAME, "        same = selection == self._shown\n        if self._sessions.has_selection():\n            self._shown = selection\n")], "comes_back"),
    ("a row without an id leaves the run", "13b", [(A, SAME, "        same = selection == self._shown\n        if run_id or not self._sessions.has_selection():\n            self._shown = selection\n")], "comes_back"),
    ("no (loading…) for an id that is refused", "13c", [(A, "    if result.ok or (result.status is None and result.error != INVALID_RUN_ID):\n", "    if result.ok or result.status is None:\n")], "is_refused"),
    ("(loading…) for a row without an id", "13", [(A, "show_run(MALFORMED, session, None, MALFORMED)", "show_run(MALFORMED, session, None, LOADING_TEXT)")], "ends_the_loading"),
    ("Enter does not open the tab", "13, 4", [(A, '            self.query_one(TabbedContent).active = "inspector"\n', "")], "ends_the_loading or same_run_again"),
    ("an answer between a move and its event is drawn", "14b", [(A, DROPPED, "if self._unwanted() or run_id != self._sessions.current_run_id():")], "to_the_same_id"),
    ("the slot is never free", "15", [(A, "return worker is None or worker.is_cancelled or worker.is_finished", "return worker is None")], "stay_loading"),
    ("nothing is asked for when a refresh failed", "16", [(A, "        self._start_trace(rebuilt=True)\n", "        if snapshot is not None:\n            self._start_trace(rebuilt=True)\n")], "all_the_same"),
    ("the run is kept only when it could be drawn", "17", [(A, SAME, "        same = selection == self._shown\n"), (A, "        self._inspector.show_run(run_id, session, *self._below)\n", "        self._inspector.show_run(run_id, session, *self._below)\n        self._shown = self._selection()\n")], "drawing_fails"),
    ("an answer of another kind ends the app", "17", [(A, "        def update() -> None:\n" + KEPT, "        self._below = result.data, _trace_problem(result)\n\n        def update() -> None:\n")], "no_result"),
    ("the page does not say (loading…)", "19", [(D, "下面顯示 `(loading…)`", "下面顯示 `(loading)`"), (D, "`(loading…)` 就可能", "它就可能"), (D, "`(loading…)`、第一行", "它、第一行")], PAGE),
]

# Those of T-0049 that no longer find their text, in their new form.
CHANGED = {
    "a cancelled trace is drawn": [(A, DROPPED, "if self._selection() != self._shown:")],
    "an answer for another run is drawn": [(A, DROPPED, "if self._unwanted():")],
    "the header of the time of asking": [(A, "partial(self._fetch_trace, run_id), ", "partial(self._fetch_trace, run_id, self._sessions.current_session()), "), (A, "async def _fetch_trace(self, run_id: str) -> None:", "async def _fetch_trace(self, run_id: str, session: Any) -> None:"), (A, "            self._show_run(run_id)\n\n        self._draw(self._inspector, update)\n", "            self._inspector.show_run(run_id, session, *self._below)\n\n        self._draw(self._inspector, update)\n")],
    "a rebuild posts events": [(W, "            with self.prevent(DataTable.RowHighlighted):\n                yield\n", "            yield\n")],
    "a failing pane posts events": [(W, "        with self._rebuild():\n            super().mark_malformed()", "        if True:\n            super().mark_malformed()")],
    "a rebuild asks again for the same run": [(A, "            if rebuilt and same:\n                return\n", "")],
    "a rebuild leaves any request alone": [(A, "if rebuilt and same:", "if rebuilt:")],
    "Enter on the same run asks nothing": [(A, "if rebuilt and same:", "if same:")],
    "the trace of the first row": [(A, "        run_id = selection.run_id\n", "        run_id = _run_id(self._sessions._rows[0]) if self._sessions._rows else None\n"), (A, "from cantus.tui.widgets import (", "from cantus.tui.widgets import _run_id\nfrom cantus.tui.widgets import (")],
    "a move in any table selects a run": [(A, "        if event.data_table is self._sessions" + EVENT, "        if True:\n            self._start_trace()\n")],
}
OLD = ["tests/tui/test_background.py", "-k", "not leaving_with_work and not fails_when_the_user_leaves"]


def old_ones():
    source = (ROOT / ".proj.specs/0005-tui-availability/reports/T-0049/mutations.py").read_text(encoding="utf-8")
    names = {}
    exec(source[source.index("A, W =") : source.index("def run(")], names)
    assert set(CHANGED) <= {name for name, *_ in names["MUTATIONS"]}
    # The slow tests about leaving run only for the mutations of row 16.
    return [
        (name, row, CHANGED.get(name, edits), ["tests/tui/test_background.py"] if "16" in row or not edits else OLD)
        for name, row, edits, _ in names["MUTATIONS"]
    ]


def new_ones():
    return [(name, row, edits, [PAGE, "-k", "until_the_steps"] if which == PAGE else [NEW, "-k", which]) for name, row, edits, which in MUTATIONS]


CHOSEN = {"new": new_ones, "old": old_ones}[WHICH]()
stale = [(name, old) for name, _, edits, _ in CHOSEN for file, old, _ in edits if (ROOT / file).read_text(encoding="utf-8").count(old) != 1]
if stale:
    sys.exit("\n".join(f"{name}: not once in the file: {old!r}" for name, old in stale))


def run(number):
    name, row, edits, tests = CHOSEN[number]
    copy = WORK / str(number)
    for part in ("cantus", "tests"):
        shutil.copytree(ROOT / part, copy / part)
    shutil.copytree(ROOT / "docs/site", copy / "docs/site", ignore=shutil.ignore_patterns("node_modules", ".vitepress"))
    shutil.copy(ROOT / "pyproject.toml", copy)
    subprocess.run(["git", "init", "-q", str(copy)], check=True)  # the tests of the pages ask git for the state of the tree
    held = copy / "tests/tui/held.py"
    held.write_text(held.read_text(encoding="utf-8").replace("seconds: float = 20", "seconds: float = 6"), encoding="utf-8")
    for file, old, new in edits:
        text = (copy / file).read_text(encoding="utf-8")
        assert text.count(old) == 1, f"{name}: {text.count(old)} times {old!r}"
        (copy / file).write_text(text.replace(old, new), encoding="utf-8")
    line = [str(ROOT / ".venv/bin/python"), "-m", "pytest", "-q", "--no-cov", "-p", "no:cacheprovider", "--maxfail=3", *tests]
    done = subprocess.run(line, cwd=copy, capture_output=True, text=True, stdin=subprocess.DEVNULL, timeout=900)
    failed = sorted({re.sub(r"\[.*", "", t) for t in re.findall(r"^(?:FAILED|ERROR) \S+::(\S+)", done.stdout, re.M)})
    reasons = sorted(set(re.findall(r"^E   ((?:Assertion|Attribute|Type|Name|Runtime)?Error\b.*|Failed: .*)", done.stdout, re.M)))[:2]
    end = done.stdout.strip().splitlines()[-1].strip("= ") if done.stdout.strip() else done.stderr[-300:]
    shutil.rmtree(copy)
    text = f"{row:9} {name:42} {end}\n" + "".join(f"          {t}\n" for t in failed) + "".join(f"            {r[:150]}\n" for r in reasons)
    return done.returncode == (1 if edits else 0), text


with cf.ThreadPoolExecutor(6) as pool:
    results = list(pool.map(run, range(len(CHOSEN))))
print("".join(("" if ok else "NOT CAUGHT ") + text for ok, text in results), end="")
print(f"{len(CHOSEN) - 1} mutations;", "as expected" if all(ok for ok, _ in results) else "NOT AS EXPECTED")
sys.exit(not all(ok for ok, _ in results))
