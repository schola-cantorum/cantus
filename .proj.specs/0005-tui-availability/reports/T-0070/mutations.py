"""T-0070: each change to the product must make the named tests fail. Run from the repository root, on copies in a temporary folder.

usage: .venv/bin/python <this file> > mutations.txt        (about half a minute; each change runs its own test, the control runs all)
"""

import pathlib
import re
import shutil
import subprocess
import sys
import tempfile
from concurrent.futures import ThreadPoolExecutor

ROOT = pathlib.Path.cwd()
APP, TESTS = "cantus/tui/app.py", "tests/tui/test_not_asked_again.py"
LEAVE = "leave = rebuilt and same and self._costly and (self._stopped or not fresh)"
MUTATIONS = [  # row, what, old, new, a test that has to fail, what its message has to contain
    ("2b", "a selection leaves the steps alone as a refresh does", LEAVE, LEAVE.replace("rebuilt and ", ""), "enter_on_the_row", "['r0']"),
    ("5", "every refresh clears the flags", LEAVE, "leave = False", "moves_the_run", "['r0', 'r0'] == ['r0']"),
    ("5", "a new selection counts as a refresh", LEAVE, LEAVE.replace("rebuilt and same and ", ""), "another_run_and_back", "['r0'] == ['r0', 'r1', 'r0']"),
    ("5b", "a new selection does not clear the flag of final steps", "        if not same:\n            self._final = False\n", "", "do_not_hide", "(loading"),
    ("6", "every run counts as ended", 'session.get("status") in ("completed", "error")', "True", "has_not_ended", "not asked"),
    ("7", "`ended` is read when the answer comes", "stopped = costly and ended", "stopped = costly and _ended(self._sessions.current_session())", "from_before_the_end_does", "['r0'] == ['r0', 'r0']"),
    ("8", "every error stops the asking", "costly = result.error in _NOT_ASKED_AGAIN", "costly = result.error is not None", "every_other_answer", "== 'compressed response'"),
    ("9", "steps stop the asking", "self._costly, self._stopped = costly, stopped", "self._costly = self._stopped = ended", "every_other_answer", "assert 1 == 2"),
    ("10", "the key works at any time", "if not self._stopped or self", "if self", "key_is_for_the_inspector", "== (1, 1)"),
    ("10", "the key works in every tab", 'if not self._stopped or self.query_one(TabbedContent).active != "inspector":', "if not self._stopped:", "key_is_for_the_inspector", "== (1, 2)"),
    ("10", "the key is swallowed", "            raise SkipAction()", "            return", "key_is_for_the_inspector", "(1, 0) == (1, 1)"),
    ("11", "steps from before the end are final", "self._final = ended and isinstance", "self._final = isinstance", "are_not_final", "a part"),
    ("12", "a refresh returns before the header", "        if run_id is not None:\n            self._draw", "        if leave:\n            return\n        if run_id is not None:\n            self._draw", "header_follows", "tool:add"),
    ("-", "the flags are set although drawing failed", "            costly = result.error in _NOT_ASKED_AGAIN\n", "            costly = result.error in _NOT_ASKED_AGAIN\n            self._costly, self._stopped = costly, costly and ended\n", "not_drawn", "['r0'] == ['r0', 'r0']"),
    ("-", "steps count as final before they are drawn", "self._below, self._final = (result.data, problem), False", "self._below, self._final = (result.data, problem), ended and bool(result.data)", "steps_that_were_not_drawn", "timed out"),
    ("-", "the flag of steps drawn before is kept", "self._below, self._final = (result.data, problem), False", "self._below = result.data, problem", "steps_that_were_not_drawn", "timed out"),
    ("-", "an answer without steps counts as steps", "isinstance(steps, list) and bool(steps)", "result.ok", "answer_without_steps", "timed out"),
    ("-", "a header counts as drawn although it was not", "        self._header = None  # until it is drawn\n", "        self._header = header\n", "header_that_was_not_drawn", "'?' == "),
    ("1", "too large does not stop the asking", "    TOO_LARGE: f", "    'x': f", "no_refresh_asks_again", "['r0', 'r0'"),
    ("4", "steps do not stay", "if not (stopped and self._final and result.error == TIMED_OUT):", "if True:", "steps_stay", "assert False"),
    ("4", "steps stay also after too large", "self._final and result.error == TIMED_OUT", "self._final", "steps_stay", "cannot be shown"),
    ("4b", "a refresh without a list asks", "(self._stopped or not fresh)", "self._stopped", "without_a_list", "== ['r0']"),
    ("2", "no `(loading…)` while it asks again", "if not same or again:", "if not same:", "enter_in_the_inspector", "(loading"),
    ("", "control, nothing changed", "import asyncio\n", "import asyncio\n", "test", None),
]


def run(mutation):
    row, what, old, new, wanted, message = mutation
    with tempfile.TemporaryDirectory() as folder:
        copy = pathlib.Path(folder)
        for part in ("cantus", "tests"):
            shutil.copytree(ROOT / part, copy / part, ignore=shutil.ignore_patterns("__pycache__"))
        shutil.copy(ROOT / "pyproject.toml", copy)
        text = (copy / APP).read_text()
        assert text.count(old) == 1, (what, text.count(old))
        (copy / APP).write_text(text.replace(old, new))
        where = subprocess.run([sys.executable, "-c", "import cantus; print(cantus.__file__)"], cwd=copy, env={"PYTHONPATH": str(copy)}, capture_output=True, text=True).stdout
        assert pathlib.Path(where.strip()).resolve().is_relative_to(copy.resolve()), where
        done = subprocess.run([sys.executable, "-m", "pytest", "-q", "--no-cov", "-p", "no:cacheprovider", "-vv", "--tb=short", "-k", wanted, TESTS],
                              cwd=copy, env={"PYTHONPATH": str(copy), "PATH": "/usr/bin:/bin"}, capture_output=True, text=True)
    failed = re.findall(r"^FAILED \S+::(\w+)", done.stdout, re.M)
    count = re.search(r"\d+ (failed|passed)[\w ,]*", done.stdout)
    # the lines of the failures of the wanted test only
    parts = re.split(r"^_+ (\w+)\b.* _+$", done.stdout, flags=re.M)
    said = " ".join(line[1:].strip() for name, body in zip(parts[1::2], parts[2::2]) if wanted in name for line in body.splitlines() if line.startswith("E "))
    if not row:
        good = done.returncode == 0
    else:
        good = any(wanted in name for name in failed) and (message is None or message in said)
    first = said[:150]
    return good, f"{'ok ' if good else 'BAD'} row {row or '-':3} {what}: {count[0] if count else 'no result'}{'; ' + wanted + ': ' + first if row else ''}"


with ThreadPoolExecutor(5) as pool:
    results = list(pool.map(run, MUTATIONS))
commit = subprocess.run(["git", "log", "-1", "--format=%h", "--", "cantus/"], capture_output=True, text=True).stdout.strip()
dirty = subprocess.run(["git", "status", "--short", "cantus/"], capture_output=True, text=True).stdout.strip()
print(f"cantus/ of {commit}{' with changes' if dirty else ''}, Python {sys.version.split()[0]}; 'ok' for a mutation: the named test failed with the expected message; for the control: nothing failed")
for _, line in results:
    print(line)
sys.exit(not all(good for good, _ in results))
