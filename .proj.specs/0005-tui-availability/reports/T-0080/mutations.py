"""T-0080: each change to the product must make the named test fail. Run from the repository root, on copies in a temporary folder.

usage: <python 3.13> <this file> > mutations.txt; <python 3.10> <this file> before-3.13 >> mutations.txt     (a minute; in the foreground)
"""

import pathlib
import re
import shutil
import subprocess
import sys
import tempfile
from concurrent.futures import ThreadPoolExecutor

ROOT = pathlib.Path.cwd()
CLI, TUI, TLS = "cantus/cli.py", "cantus/tui/__init__.py", "cantus/tui/_tls.py"
LEAVING, SERVE = "tests/tui/test_leaving.py", "tests/cli/test_exit_codes.py"
WAIT = "_LAST_WAIT = 0.1"
JOIN = "thread.join(max(0.0, until - time.monotonic()))"
IGNORE = "before = signal.signal(signal.SIGINT, signal.SIG_IGN)"
ENDS = "    with _no_interrupt():\n        if _tls_still_at_work():\n            _end_at_once(status)\n"
CATCH = [(CLI, IGNORE, "before = signal.getsignal(signal.SIGINT)"), (CLI, f"        {JOIN}", f"        try:\n            {JOIN}\n        except KeyboardInterrupt:\n            pass")]
IS_ALIVE = (CLI, 'if thread.name == "cantus-tui-tls"]', 'if thread.name == "cantus-tui-tls" and thread.is_alive()]')
TAKES = "everything_printed_arrives"
MUTATIONS = [  # row, what, [(file, old, new)], test file, a test that has to fail, what its message has to contain
    ("1", "the command is main() again", [(CLI, ENDS, "")], LEAVING, "cleanly", "atexit 1"),
    ("3", "no flush", [(CLI, "            stream.flush()", "            pass")], LEAVING, TAKES, "the last words"),
    ("3", "the status is always 0", [(CLI, "            _end_at_once(status)", "            _end_at_once(0)")], LEAVING, TAKES, "'app': 1"),
    ("3", "the script calls main()", [("pyproject.toml", "cantus.cli:_command", "cantus.cli:main")], LEAVING, TAKES, "'begin': 'script'"),
    ("4", "an exception takes Python's way", [(CLI, "                _end_at_once(1, interrupted", "                print(1, interrupted")], LEAVING, "an_exception", "'atexit' not in"),
    ("4", "an interrupt counts as a crash", [(CLI, "interrupted=isinstance(exc, KeyboardInterrupt)", "interrupted=False")], LEAVING, "an_exception", "assert 1 == -2"),
    ("4", "the exception is not printed", [(CLI, "sys.excepthook(type(exc), exc, exc.__traceback__)", "pass")], LEAVING, "an_exception", "assert 0 == 1"),
    ("5", "SIGINT is not ignored", CATCH[:1], LEAVING, "changes_nothing", "-2 != 0"),
    ("5", "the handler is not put back", [(CLI, "        signal.signal(signal.SIGINT, signal.SIG_DFL if before is None else before)", "        pass")], LEAVING, "ends_in_time", "(0, False) == (0, True)"),
    ("5", "the handler is not put back when the wait fails", [(CLI, "    try:\n        yield\n    finally:\n        signal", "    yield\n    if True:\n        signal")], LEAVING, "wait_that_fails", "[1, False]"),
    ("6", "no wait", [(CLI, f"        {JOIN}", "        pass")], LEAVING, "within_the_wait", "KeyError: 'atexit'"),
    ("7", "a fixed sleep", [(CLI, "    until = time.monotonic()", "    time.sleep(0.01)\n    until = time.monotonic()")], LEAVING, "nothing_is_waited_for", "0.01"),
    ("8", "0 s", [(CLI, WAIT, "_LAST_WAIT = 0.0")], LEAVING, "a_tenth", "0.09 < 0.0"),
    ("8", "30 s", [(CLI, WAIT, "_LAST_WAIT = 30.0")], LEAVING, "a_tenth", "30.0 <= 0.1"),
    ("8", "the wait for each thread", [(CLI, JOIN, "thread.join(_LAST_WAIT)")], LEAVING, "a_tenth", "0.1 <="),
    ("9", "a stream that is gone is flushed", [(CLI, "if stream is None or stream.closed:", "if False:")], LEAVING, "stream_that_is_gone", "120"),
    ("9", "what flush raises is let through", [(CLI, "except (OSError, ValueError):", "except ZeroDivisionError:")], LEAVING, "nobody_reads", "'Traceback"),
    ("9", "what flush raises is ignored", [(CLI, "            status = 120", "            pass")], LEAVING, "nobody_reads", "0 != 120"),
    ("10", "a thread that is no daemon (T-0069)", [(TLS, "daemon=True", "daemon=False")], LEAVING, "is_not_ended", "TimeoutExpired"),
    ("10", "the end is in _cmd_tui", [(CLI, "    return _run_to_the_end(", "    if _tls_still_at_work():\n        _end_at_once(7)\n    return _run_to_the_end("),
                                     (CLI, "    exit_code: int = args.func(args)\n", "    exit_code: int = args.func(args)\n    if args.func is _cmd_tui and _tls_still_at_work():\n        _end_at_once(exit_code)\n")], LEAVING, "is_not_ended", "main(arguments)"),
    ("10", "the end is in main() without arguments", [(CLI, "    exit_code: int = args.func(args)\n", "    exit_code: int = args.func(args)\n    if argv is None and _tls_still_at_work():\n        _end_at_once(exit_code)\n")], LEAVING, "is_not_ended", "'main()'"),
    ("10", "the end is in _run_to_the_end", [(TUI, "    return app.return_code or 0", "    from cantus.cli import _end_at_once, _tls_still_at_work\n    if _tls_still_at_work():\n        _end_at_once(app.return_code or 0)\n    return app.return_code or 0")], LEAVING, "is_not_ended", "main(arguments)"),
    ("11", "the status is dropped", [(CLI, "        status = main()\n", "        status = main() * 0\n")], LEAVING, "other_ways", "no textual"),
    ("11b", "the first argument is not looked at", [(CLI, 'if sys.argv[1:2] != ["tui"]:', "if False:")], SERVE, "not_the_end_of_serve", "os._exit 1"),
    ("-", "SIGINT is touched in any thread", [(CLI, "    if threading.current_thread() is not threading.main_thread():\n        yield", "    if False:\n        yield")], LEAVING, "in_another_thread", "0 != 1"),
    ("", "control, nothing changed", [], LEAVING, "", None),
    ("", "control, nothing changed", [], SERVE, "", None),
]  # fmt: skip
if "before-3.13" in sys.argv:
    MUTATIONS = [
        ("5", "the interrupt is caught and is_alive() asked", [*CATCH, IS_ALIVE], LEAVING, "changes_nothing", "atexit"),
        ("", "control, nothing changed", [], LEAVING, "", None),
    ]


def run(mutation):
    row, what, edits, tests, wanted, message = mutation
    with tempfile.TemporaryDirectory() as folder:
        copy = pathlib.Path(folder)
        for part in ("cantus", "tests"):
            shutil.copytree(ROOT / part, copy / part, ignore=shutil.ignore_patterns("__pycache__"))
        shutil.copy(ROOT / "pyproject.toml", copy)
        for name, old, new in edits:
            text = (copy / name).read_text()
            assert text.count(old) == 1, (what, text.count(old))
            (copy / name).write_text(text.replace(old, new))
        environment = {"PYTHONPATH": str(copy), "PATH": "/usr/bin:/bin"}
        where = subprocess.run([sys.executable, "-c", "import cantus; print(cantus.__file__)"], cwd=copy, env=environment, capture_output=True, text=True).stdout
        assert pathlib.Path(where.strip()).resolve().is_relative_to(copy.resolve()), where
        done = subprocess.run([sys.executable, "-m", "pytest", "-q", "-o", "addopts=", "-p", "no:cacheprovider", "-vv", "--tb=short", "-k", wanted, tests],
                              cwd=copy, env=environment, capture_output=True, text=True)
    count = re.search(r"\d+ (failed|passed)[\w ,]*", done.stdout)
    said = " ".join(line[1:].strip() for line in done.stdout.splitlines() if line.startswith("E "))
    good = done.returncode == 0 if not row else done.returncode == 1 and "failed" in count[0] and message in said
    at = max(0, said.find(message) - 60) if message else 0
    return good, f"{'ok ' if good else 'BAD'} row {row or '-':3} {what}: {count[0] if count else 'no result'}{'; ' + wanted + ': ' + said[at : at + 150] if row else ''}"


with ThreadPoolExecutor(4) as pool:
    results = list(pool.map(run, MUTATIONS))
commit = subprocess.run(["git", "log", "-1", "--format=%h", "--", "cantus/"], capture_output=True, text=True).stdout.strip()
dirty = subprocess.run(["git", "status", "--short", "cantus/"], capture_output=True, text=True).stdout.strip()
print(f"cantus/ of {commit}{' with changes' if dirty else ''}, Python {sys.version.split()[0]}; 'ok' for a mutation: the named test failed with the expected message; for the control: nothing failed")
for _, line in results:
    print(line)
sys.exit(not all(good for good, _ in results))
