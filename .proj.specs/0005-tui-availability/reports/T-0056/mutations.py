"""The mutations of T-0056: each breaks one behaviour in a copy of the checkout and runs the tests that should notice.

usage, from the repository root: .venv/bin/python <this file> <empty folder>
The numbers are the rows of test-plan.md. Exit status 0 when every mutation was caught.
"""

import concurrent.futures as cf
import pathlib
import re
import shutil
import subprocess
import sys

WORK, ROOT = pathlib.Path(sys.argv[1]), pathlib.Path.cwd()
T, W, A = "cantus/tui/_text.py", "cantus/tui/widgets.py", "cantus/tui/app.py"
LIMITED = "fitting = _fitting(islice(lines, ROW_LIMIT), len, PANE_LIMIT, separator=1)"

# name, row, file, old, new
MUTATIONS = [
    ("none (control)", "-", None, "", ""),
    ("1001 rows", "1", T, "islice(rows, ROW_LIMIT)", "islice(rows, ROW_LIMIT + 1)"),
    ("every row is remembered", "2", W, "return items[: self.row_count]", "return items"),
    ("only objects count", "3", W, "bounded.rows(rows, len(items))", "bounded.rows(rows, sum(isinstance(i, dict) for i in items))"),
    ("counts of the first 1000 runs", "4", W, "counts = session_counts(data.get(\"sessions\", []))", "counts = session_counts(data.get(\"sessions\", [])[:1000])"),
    ("`active` from the first 1000 runs", "4", A, "active_tool_names(sessions)", "active_tool_names(sessions[:1000])"),
    ("a malformed table keeps the notice", "5", W, "        _malformed_row(self)\n        _set_title(self)", "        _malformed_row(self)"),
    ("the text panes never drop a notice", "5", W, "        self.update(Content(text))\n        _set_title(self, bounded)", "        self.update(Content(text))\n        if bounded: _set_title(self, bounded)"),
    ("text panes have no border", "6", W, "_TextPane { border: round $accent; }", "_TextPane { }"),
    ("the title is fixed", "6", W, 'title = pane.BORDER_TITLE or ""', "title = type(pane).__name__[:-4]"),
    ("a failed refresh resets the titles", "7", A, "        if snapshot is not None:\n", "        if snapshot is None:\n            self._tools.border_title = 'Tools'\n        if snapshot is not None:\n"),
    ("999 lines", "8", T, LIMITED, LIMITED.replace("ROW_LIMIT", "ROW_LIMIT - 1")),
    ("nodes only are counted", "9", W, "len(nodes) + sum(len(edges_of(n)) for n in nodes)", "len(nodes)"),
    ("the label of an edge is not cut", "11, 12", W, "bounded.text(e.get('label'), LINE_LIMIT)", "bounded.text(e.get('label'))"),
    ("the target of an edge is not cut", "11, 12", W, "_node_label(node), LINE_LIMIT)", "_node_label(node))"),
    ("ids looked up as integers", "13", W, "(isinstance(value, str), str(value))", "(isinstance(value, str), value)"),
    ("ids looked up by their text", "14", W, "(isinstance(value, str), str(value))", "(False, str(value))"),
    ("all lines are made, then cut", "15", T, LIMITED, "lines = list(lines); " + LIMITED),
    ("hidden rows are made", "15", W, "bounded.rows(rows, len(items))", "bounded.rows(list(rows), len(items))"),
    ("a value of 501", "16", T, "VALUE_LIMIT = 500", "VALUE_LIMIT = 501"),
    ("cut inside an escape", "16", T, "return \"\".join(shown), True", "return (\"\".join(shown) + part)[:limit], True"),
    ("a cut is not noted", "16", T, "            self.cut = True\n", ""),
    ("no … after a cut", "16", T, "            shown += CUT\n", ""),
    ("left-out names are not noted", "17", W, "    bounded.cut = bounded.cut or left_out > 0\n", ""),
    ("the separators do not count", "17, 18", T, "size += separator + size_of(part)", "size += size_of(part)"),
    ("short lines after a long one", "18", T, "            break\n", "            size -= separator + size_of(part)\n            continue\n"),
    ("the limit of a pane is exclusive", "18", T, "if fitting and size > limit:", "if fitting and size >= limit:"),
    ("hidden routes are not counted", "18", W, "routes_text, bounded.hidden = bounded.listed", "routes_text, _ = bounded.listed"),
    ("Health cuts at 500", "19", T, "HEALTH_LIMIT = 24", "HEALTH_LIMIT = 500"),
    ("the depth is not cut", "19", W, "bounded.count(depth, HEALTH_LIMIT)", "depth"),
    ("the header is not cut at 80", "19", W, 'session.get("status"), LINE_LIMIT)', 'session.get("status"))'),
    ("Permissions does not cut its mode", "19", W, "posture.get(\"auth_mode\"), bounded)", "posture.get(\"auth_mode\"), bounded, None)"),
    ("a table has no limit for its text", "18, 20", T, "lambda row: sum(map(len, row))", "lambda row: 0"),
    ("the events column is not cut", "16", W, "bounded.count(session.get(\"event_count\", 0))", "str(session.get(\"event_count\", 0))"),
    ("the depth column is not cut", "16", W, "else bounded.count(depth)", "else str(depth)"),
    ("a failing update does not reset the pane", "5", A, "            pane.mark_malformed()", "            pass"),
    ("runs that the text limit hides stay rows", "2", W, "return items[: self.row_count]", "return items[:1000]"),
    ("marks take no room in a value", "16", T, "        length += len(part)\n", "        length += 0 if unicodedata.combining(character) else len(part)\n"),
    ("escapes of zero-width characters take none", "16", T, "        length += len(part)\n", '        length += 0 if unicodedata.category(character) == "Cf" else len(part)\n'),
    ("marks take no room in a pane", "18", T, "        size += separator + size_of(part)\n", '        size += separator + size_of(part) - str(part).count("\\u0301")\n'),
    ("a cut hides the number", "5", W, "if bounded is not None and bounded.hidden:", "if bounded is not None and bounded.hidden and not bounded.cut:"),
    ("a cut in the header is not told", "19", W, "header = _header(run_id, session, bounded)", "header = _header(run_id, session, Bounded())"),
    ("marks take no room in a list on one line", "24", T, "for value in values), len, limit", "for value in values), lambda s: len(s) - s.count('\\u0301'), limit"),
    ("enclosing marks take no room in a value", "24", T, "        length += len(part)\n", '        length += 0 if unicodedata.category(character) == "Me" else len(part)\n'),
    ("a cut hides the number in panes of lines", "24", W, "if bounded is not None and bounded.hidden:", "if bounded is not None and bounded.hidden and not (bounded.cut and isinstance(pane, _TextPane)):"),
    ("a cut status is not told", "24", W, 'bounded.text(session.get("status"), LINE_LIMIT)', 'Bounded().text(session.get("status"), LINE_LIMIT)'),
    ("a cut in the header is not told without a trace", "24", W, "data is None:\n            trace = NO_TRACE_TEXT", "data is None:\n            trace, bounded = NO_TRACE_TEXT, Bounded()"),
    ("zero-width escapes take one place in a table", "24", T, "lambda row: sum(map(len, row))", "lambda row: sum(len(c) - 5 * c.count('\\\\u200d') for c in row)"),
    ("a pane of 100,000", "18, 20", T, "PANE_LIMIT = 50_000", "PANE_LIMIT = 100_000"),
]


def run(number):
    name, row, file, old, new = MUTATIONS[number]
    copy = WORK / str(number)
    for part in ("cantus", "tests"):
        shutil.copytree(ROOT / part, copy / part)
    shutil.copy(ROOT / "pyproject.toml", copy)
    if file:
        text = (copy / file).read_text(encoding="utf-8")
        assert text.count(old) == 1, f"{name}: {text.count(old)} times {old!r}"
        (copy / file).write_text(text.replace(old, new), encoding="utf-8")
    line = [str(ROOT / ".venv/bin/python"), "-m", "pytest", "-q", "--no-cov", "-p", "no:cacheprovider"]
    done = subprocess.run(
        [*line, "tests/tui/test_bounds.py"],
        cwd=copy, capture_output=True, text=True, stdin=subprocess.DEVNULL, timeout=300,
    )
    failed = sorted({re.sub(r"\[.*", "", t) for t in re.findall(r"^(?:FAILED|ERROR) \S+::(\S+)", done.stdout, re.M)})
    end = done.stdout.strip().splitlines()[-1].strip("= ") if done.stdout.strip() else done.stderr[-300:]
    return done.returncode == (1 if file else 0), f"{row:10} {name:38} {end}\n" + "".join(f"           {t}\n" for t in failed)


with cf.ThreadPoolExecutor(6) as pool:
    results = list(pool.map(run, range(len(MUTATIONS))))
print("".join(text for _, text in results), end="")
print(f"{len(MUTATIONS) - 1} mutations;", "as expected" if all(ok for ok, _ in results) else "NOT AS EXPECTED")
sys.exit(not all(ok for ok, _ in results))
