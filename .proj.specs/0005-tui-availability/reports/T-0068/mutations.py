"""The mutations of T-0068: each breaks one behaviour in a copy of the checkout and runs the tests that should notice.

usage, from the repository root: .venv/bin/python <this file> <empty folder>
The numbers are the rows of test-plan.md. Exit status 0 when every mutation was caught and the control passed.
"""

import concurrent.futures as cf
import pathlib
import re
import subprocess
import sys

WORK, ROOT = pathlib.Path(sys.argv[1]).resolve(), pathlib.Path.cwd()
INIT, A, C, M = "cantus/tui/__init__.py", "cantus/tui/app.py", "cantus/tui/client.py", "cantus/cli.py"
CLI, BACK, SECRET, LATE = (f"tests/tui/test_{n}.py" for n in ("cli_tui", "background", "no_secret", "client_deadline"))
PAGE = "tests/docs/test_tui_page.py"
ZH = "docs/site/zh-tw/tui.md"
BOUNDS = "not _SHORTEST_INTERVAL <= seconds <= sys.float_info.max"
IN_APP = "        _check_interval(poll_interval)\n"
TYPE = "        type=_poll_interval,"
LATER = "    from cantus.tui import _run_to_the_end\n"
CLOSES = "                await stream.aclose()\n        if body is None and self._closed"
# The request ends 0.6 s after the cancellation, its connection 0.6 s later.
SLOWLY = """                with anyio.CancelScope(shield=True):
                    await anyio.sleep(0.6)
                asyncio.get_running_loop().call_later(0.6, lambda: asyncio.ensure_future(stream.aclose()))
        if body is None and self._closed"""

# name, row, [(file, old, new)], the test file, -k
MUTATIONS = [
    ("none (control)", "-", [], f"{CLI} {PAGE}", ""),
    ("none (control)", "-", [], f"{BACK} {SECRET} {LATE}", "slow_trace_does or without_the_login or cancelling_closes"),
    ("a value below the bound is let through", "1", [(INIT, BOUNDS, "not 0 < seconds <= sys.float_info.max")], CLI, "refuse"),
    ("infinity is let through", "1", [(INIT, BOUNDS, "not _SHORTEST_INTERVAL <= seconds")], CLI, "refuse"),
    ("the comparison is turned round, so nan passes", "1", [(INIT, BOUNDS, "seconds < _SHORTEST_INTERVAL or seconds > sys.float_info.max")], CLI, "refuse"),
    ("argparse's own words for a text", "1", [(M, "        seconds = float(text)\n", "        pass\n"), (M, "    try:\n        pass\n", "    seconds = float(text)\n    try:\n")], CLI, "like_any_wrong"),
    ("the line without the usage", "1", [(M, "        raise argparse.ArgumentTypeError(_INTERVAL_RULE) from None", "        print('cantus tui: error: argument --poll-interval:', _INTERVAL_RULE, file=sys.stderr)\n        raise SystemExit(2)")], CLI, "like_any_wrong"),
    ("the bound itself is refused", "2", [(INIT, BOUNDS, "not _SHORTEST_INTERVAL < seconds <= sys.float_info.max")], CLI, "as_it_is"),
    ("the bound is higher", "2", [(INIT, "_SHORTEST_INTERVAL = 0.01", "_SHORTEST_INTERVAL = 0.02")], CLI, "as_it_is"),
    ("a large number is refused", "2", [(INIT, BOUNDS, "not _SHORTEST_INTERVAL <= seconds <= 1e9")], CLI, "as_it_is"),
    ("True is a number", "3", [(INIT, "        isinstance(seconds, bool)\n        or not", "        not")], CLI, "app_refuses"),
    ("the constructor does not check", "4", [(A, IN_APP, "")], CLI, "run_tui_refuses"),
    ("the constructor does not check", "3", [(A, IN_APP, "")], CLI, "app_refuses"),
    ("the timer gets another number", "5", [(A, "self.set_interval(self._poll_interval,", "self.set_interval(86400,")], BACK, "slow_trace_does"),
    ("the check comes after the import of Textual", "6", [(M, TYPE, "        type=float,"), (M, LATER, LATER + "    _poll_interval(str(args.poll_interval))\n")], CLI, "missing_extra"),
    ("the package needs Textual when it is imported", "6", [(INIT, "import sys\n\n_SHORTEST", "import sys\n\nimport textual\n\n_SHORTEST")], CLI, "missing_extra"),
    ("the help does not name the bound", "7", [(M, " ticks, at least 0.01 (", " ticks (")], CLI, "help"),
    ("the page names another bound", "8", [(ZH, "最小是 `0.01`", "最小是 `0.1`")], PAGE, "intervals"),
    ("whatever looks like a scheme is kept", "11", [(C, 'r"^(https?://)?.*@"', 'r"^([a-z][a-z0-9+.-]*://)?.*@"')], SECRET, "without_the_login"),
    ("HTTPS:// in capitals is masked", "11", [(C, "re.IGNORECASE | ", "")], SECRET, "without_the_login"),
    ("another letter counts as an s", "11", [(C, " | re.ASCII", "")], SECRET, "without_the_login"),
    ("the connection closes 1.2 s after the cancellation", "13", [(C, CLOSES, SLOWLY)], LATE, "cancelling_closes"),
    ("none (control: the same with the helper as it was, a second for each half)", "13", [(C, CLOSES, SLOWLY), (LATE, "all_closed(max(0, until - time.monotonic()))", "all_closed()")], LATE, "cancelling_closes_the_connection and handshake and not proxy"),
]


def run(number: int) -> tuple[bool, str]:
    name, row, changes, files, only = MUTATIONS[number]
    copy = WORK / str(number)
    copy.mkdir(parents=True)
    names = subprocess.run(["git", "ls-files", "-co", "--exclude-standard", "cantus", "tests", "docs", "examples", "scripts", "notebooks", "pyproject.toml", "README.md"], capture_output=True, text=True, check=True).stdout.split("\n")
    subprocess.run(["rsync", "-a", "--files-from=-", f"{ROOT}/", copy], input="\n".join(filter(None, names)), text=True, check=True)
    subprocess.run(["git", "init", "-q", str(copy)], check=True)  # the tests of the pages ask git
    for file, old, new in changes:
        text = (copy / file).read_text(encoding="utf-8")
        if text.count(old) != 1:
            return False, f"NOT APPLIED ({text.count(old)} places): {name}"
        (copy / file).write_text(text.replace(old, new), encoding="utf-8")
    env = {"PATH": f"{ROOT}/.venv/bin:/usr/bin:/bin", "PYTHONPATH": str(copy), "HOME": str(WORK)}
    line = [sys.executable, "-m", "pytest", "-q", "-x", "-p", "no:cacheprovider", *files.split(), *(["-k", only] if only else [])]
    done = subprocess.run(line, cwd=copy, env=env, capture_output=True, text=True, timeout=100)
    out = done.stdout
    first = next((x[4:].strip()[:150] for x in out.splitlines() if x.startswith("E  ")), "-").replace(str(copy), "<copy>")
    breaks = not name.startswith("none")
    expected = 1 if breaks else 0
    test = re.search(r"^FAILED \S+?::(\w+)", out, re.M)
    said = f"{test[1]}: {first}" if test else out.strip().splitlines()[-1].strip("= ")
    broken = bool(breaks and not test)  # an error is no failed test
    return done.returncode == expected and not broken, f"{'caught' if breaks and done.returncode == 1 else 'passed' if done.returncode == 0 else 'STATUS ' + str(done.returncode)} | row {row} | {name} | {said}"


with cf.ThreadPoolExecutor(4) as pool:
    results = list(pool.map(run, range(len(MUTATIONS))))
print("\n".join(("" if good else "!! ") + text for good, text in results))
sys.exit(not all(good for good, _ in results))
