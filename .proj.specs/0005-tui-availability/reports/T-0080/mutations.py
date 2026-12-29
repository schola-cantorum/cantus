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
JOIN = "thread.join(max(0.0, until - time.monotonic()))\n        if at_work():"
STUCK = "            if had_effect:\n"
IGNORE = "before = signal.signal(signal.SIGINT, signal.SIG_IGN)"
ENDS = "    _end_if_tls_is_at_work(status)\n"
CATCH = [(CLI, IGNORE, "before = signal.getsignal(signal.SIGINT)"), (CLI, f"            {JOIN}", "            try:\n                thread.join(max(0.0, until - time.monotonic()))\n            except KeyboardInterrupt:\n                pass\n        if at_work():")]
IS_ALIVE = (CLI, "for thread in named if thread.ident is not None]", "for thread in named if thread.is_alive()]")
TAKES = "everything_printed_arrives"
MUTATIONS = [  # row, what, [(file, old, new)], test file, a test that has to fail, what its message has to contain
    ("1", "the command is main() again", [(CLI, ENDS, "")], LEAVING, "cleanly", "atexit 1"),
    ("3", "no flush", [(CLI, "                stream.flush()", "                pass")], LEAVING, TAKES, "the last words"),
    ("3", "the status is always 0", [(CLI, "    _end_if_tls_is_at_work(status)", "    _end_if_tls_is_at_work(0)")], LEAVING, TAKES, "'app': 1"),
    ("3", "the script calls main()", [("pyproject.toml", "cantus.cli:_command", "cantus.cli:main")], LEAVING, TAKES, "'begin': 'script'"),
    ("4", "an exception takes Python's way", [(CLI, "        _end_if_tls_is_at_work(1, exc)", "        pass")], LEAVING, "an_exception", "'atexit' not in"),
    ("4", "an interrupt counts as a crash", [(CLI, "if isinstance(exc, KeyboardInterrupt):", "if False:")], LEAVING, "an_exception", "assert 1 == -2"),
    ("4", "the exception is not printed", [(CLI, "            sys.excepthook(type(exc), exc, exc.__traceback__)", "            pass")], LEAVING, "an_exception", "assert 0 == 1"),
    ("5", "SIGINT is not ignored", CATCH[:1], LEAVING, "changes_nothing", "status=-2"),
    ("5", "the handler is not put back", [(CLI, "        signal.signal(signal.SIGINT, signal.SIG_DFL if before is None else before)", "        pass")], LEAVING, "ends_in_time", "(0, False) == (0, True)"),
    ("5", "the handler is not put back when the wait fails", [(CLI, "    try:\n        yield before is not signal.SIG_IGN\n    finally:", "    yield before is not signal.SIG_IGN\n    if True:")], LEAVING, "wait_that_fails", "[1, False]"),
    ("6", "no wait", [(CLI, f"            {JOIN}", "            pass\n        if at_work():")], LEAVING, "within_the_wait", "KeyError: 'atexit'"),
    ("7", "a fixed sleep", [(CLI, "        until = time.monotonic()", "        time.sleep(0.01)\n        until = time.monotonic()")], LEAVING, "nothing_is_waited_for", "0.01"),
    ("8", "0 s", [(CLI, WAIT, "_LAST_WAIT = 0.0")], LEAVING, "a_tenth", "[0.0]"),
    ("8", "30 s", [(CLI, WAIT, "_LAST_WAIT = 30.0")], LEAVING, "a_tenth", "[30.0]"),
    ("8", "the wait for each thread", [(CLI, JOIN, "thread.join(_LAST_WAIT)\n        if at_work():")], LEAVING, "a_tenth", "[[0.1], [0.1]]"),
    ("9", "a stream that is gone is flushed", [(CLI, 'if stream is not None and not getattr(stream, "closed", False):', "if True:")], LEAVING, "stream_that_is_gone", "120"),
    ("9", "what flush raises is let through", [(CLI, "        except Exception:\n            status = 120", "        except ZeroDivisionError:\n            status = 120")], LEAVING, "nobody_reads", "'Traceback"),
    ("9", "what flush raises is ignored", [(CLI, "            status = 120", "            pass")], LEAVING, "nobody_reads", "0 != 120"),
    ("10", "a thread that is no daemon (T-0069)", [(TLS, "daemon=True", "daemon=False")], LEAVING, "is_not_ended", "TimeoutExpired"),
    ("10", "the end is in _cmd_tui", [(CLI, "    return _run_to_the_end(", "    _end_if_tls_is_at_work(7)\n    return _run_to_the_end("),
                                     (CLI, "    exit_code: int = args.func(args)\n", "    exit_code: int = args.func(args)\n    if args.func is _cmd_tui:\n        _end_if_tls_is_at_work(exit_code)\n")], LEAVING, "is_not_ended", "main(arguments)"),
    ("10", "the end is in main() without arguments", [(CLI, "    exit_code: int = args.func(args)\n", "    exit_code: int = args.func(args)\n    if argv is None:\n        _end_if_tls_is_at_work(exit_code)\n")], LEAVING, "is_not_ended", "'main()'"),
    ("10", "the end is in _run_to_the_end", [(TUI, "    return app.return_code or 0", "    from cantus.cli import _end_if_tls_is_at_work\n    _end_if_tls_is_at_work(app.return_code or 0)\n    return app.return_code or 0")], LEAVING, "is_not_ended", "main(arguments)"),
    ("11", "the status is dropped", [(CLI, "        status = main()\n", "        status = main() * 0\n")], LEAVING, "other_ways", "no textual"),
    ("11b", "the first argument is not looked at", [(CLI, 'if [word for word in sys.argv[1:] if word != "--"][:1] != ["tui"]:', "if False:")], SERVE, "not_the_end_of_serve", "os._exit 1"),
    ("-", "SIGINT is touched in any thread", [(CLI, "    if threading.current_thread() is not threading.main_thread():\n        yield False", "    if False:\n        yield False")], LEAVING, "in_another_thread", "0 != 1"),
    ("14", "threads that are no daemons are not waited for", [(CLI, "            thread.join(max(0.0, until - time.monotonic()))\n    for stream", "            pass\n    for stream")], LEAVING, "being_saved", "'saved'"),
    ("14", "one that never started is waited for", [(CLI, "not thread.daemon and thread.ident is not None and", "not thread.daemon and")], LEAVING, "never_started", "1 != 0"),
    ("14", "a TLS thread that never started is waited for", [(CLI, "for thread in named if thread.ident is not None]", "for thread in named]")], LEAVING, "never_started", "1 != 0"),
    ("14", "it waits for ever", [(CLI, "            thread.join(max(0.0, until - time.monotonic()))\n    for stream", "            thread.join()\n    for stream")], LEAVING, "being_saved", "TimeoutExpired"),
    ("17", "an excepthook that fails", [(CLI, "        except Exception:\n            sys.__exc", "        except KeyError:\n            sys.__exc")], LEAVING, "excepthook", "atexit"),
    ("14", "500 s", [(CLI, "_OTHER_WAIT = 5.0", "_OTHER_WAIT = 500.0")], LEAVING, "five_seconds", "[500.0]"),
    ("14", "the wait for each thread", [(CLI, "            thread.join(max(0.0, until - time.monotonic()))\n    for stream", "            thread.join(_OTHER_WAIT)\n    for stream")], LEAVING, "five_seconds", "'other 2': [5.0]"),
    ("15", "a program that ignores SIGINT is changed", [(CLI, STUCK, "            if True:\n")], LEAVING, "from_ignored", "SIG_DFL"),
    ("15", "Python's handler comes back in between", [(CLI, STUCK, "            signal.signal(signal.SIGINT, signal.default_int_handler)\n" + STUCK)], LEAVING, "from_ignored", "Python's"),
    ("15", "Ctrl+C stays with Python while the output is stuck", [(CLI, STUCK, "            if had_effect and not signal.signal(signal.SIGINT, signal.default_int_handler):\n")], LEAVING, "output_is_stuck", "TimeoutExpired"),
    ("16", "`--` in front of tui is not looked past", [(CLI, '[word for word in sys.argv[1:] if word != "--"][:1]', "sys.argv[1:2]")], LEAVING, "separator", "atexit"),
    ("17", "only the usual errors of a stream", [(CLI, "        except Exception:\n            status = 120", "        except (OSError, ValueError):\n            status = 120")], LEAVING, "no_usual_one", "120"),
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
    said = re.sub(r"/(?:Users|home|private)/[^ \"']*", "<path>", said[at : at + 150])
    return good, f"{'ok ' if good else 'BAD'} row {row or '-':3} {what}: {count[0] if count else 'no result'}{'; ' + wanted + ': ' + said if row else ''}"


with ThreadPoolExecutor(4) as pool:
    results = list(pool.map(run, MUTATIONS))
commit = subprocess.run(["git", "log", "-1", "--format=%h", "--", "cantus/"], capture_output=True, text=True).stdout.strip()
dirty = subprocess.run(["git", "status", "--short", "cantus/"], capture_output=True, text=True).stdout.strip()
print(f"cantus/ of {commit}{' with changes' if dirty else ''}, Python {sys.version.split()[0]}; 'ok' for a mutation: the named test failed with the expected message; for the control: nothing failed")
for _, line in results:
    print(line)
sys.exit(not all(good for good, _ in results))
