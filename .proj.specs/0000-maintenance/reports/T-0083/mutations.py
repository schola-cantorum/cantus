"""Mutations of T-0083, rows 1 to 3: wrong ways for `cantus serve` to meet SIGINT. Run from the repository root with its Python.

Each case runs the interrupt test in a test run with SIGINT as usual ("default") and ignored, as in a background job of a shell.
`cantus/cli.py` is put back after each, but run it in a clone of its own: nothing else may use the checkout meanwhile.
The last case takes row 2 out of the test and shows what then passes. Arguments: names of cases (default: all); the last one always runs.
"""

import signal
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

def where() -> str:
    """The commit and the environment of this run."""
    import platform
    from importlib.metadata import version

    commit = subprocess.run(["git", "rev-parse", "--short", "HEAD"], capture_output=True, text=True, check=True).stdout.strip()
    return f"commit {commit}, {platform.platform()}, Python {platform.python_version()}, uvicorn {version('uvicorn')}"


CLI = Path("cantus/cli.py")
LINE = "    uvicorn.run(app, host=settings.host, port=settings.port)\n"
BARE = "uvicorn.Server(uvicorn.Config(app, host=settings.host, port=settings.port)).run()"
# The server ends by itself 0.05 s after its first answer.
AFTER_ANSWER = """    import os, threading
    server = uvicorn.Server(uvicorn.Config(app, host=settings.host, port=settings.port))
    @app.middleware("http")
    async def last(request, call_next):
        threading.Timer(0.05, lambda: {end}).start()
        return await call_next(request)
    server.run()
"""
SERVE = {
    "control": LINE,
    "KeyboardInterrupt gets out": f"    {BARE}\n",
    "ends with 130": f"    try:\n        {BARE}\n    except KeyboardInterrupt:\n        sys.exit(130)\n",
    "SIGINT is ignored": f"    uvicorn.Server.handle_exit = lambda *a: None\n{LINE}",
    "os._exit(0) on SIGINT": f"    import os\n    uvicorn.Server.handle_exit = lambda *a: os._exit(0)\n{LINE}",
    "a traceback, status 0": f"{LINE}    import traceback\n    try:\n        raise ValueError\n    except ValueError:\n        traceback.print_exc()\n",
    "ends by itself, os._exit(0)": AFTER_ANSWER.format(end="os._exit(0)"),
    "ends by itself, uvicorn's shutdown": AFTER_ANSWER.format(end='setattr(server, "should_exit", True)'),
}
EARLY = ("AssertionError: the server ended before the signal", "AssertionError: no answer")
EXPECTED = {  # how the line of the failure begins, with SIGINT as usual and ignored
    "control": "passed",
    "KeyboardInterrupt gets out": "AssertionError: expected status 0, got -2",
    "ends with 130": "AssertionError: expected status 0, got 130",
    "SIGINT is ignored": "Failed: cantus serve did not end within 30 s of SIGINT",
    "os._exit(0) on SIGINT": "AssertionError: no shutdown",
    "a traceback, status 0": "AssertionError: a traceback",
    "ends by itself, os._exit(0)": EARLY,
    "ends by itself, uvicorn's shutdown": EARLY,
}
FILE = Path("tests/cli/test_signal_handling.py")
TEST = [sys.executable, "-m", "pytest", "-q", "--no-cov", "-p", "no:cacheprovider", str(FILE)]
original, test = CLI.read_text(), FILE.read_text()
ROW_2 = "before = signal.signal(signal.SIGINT, signal.default_int_handler)"
assert original.count(LINE) == 1 and test.count(ROW_2) == 1


def runs(name: str, disposition: object) -> list[str]:
    signal.signal(signal.SIGINT, disposition)
    with ThreadPoolExecutor(3) as pool:
        done = list(pool.map(lambda _: subprocess.run(TEST, capture_output=True, text=True), range(10 if "itself" in name else 1)))
    signal.signal(signal.SIGINT, signal.default_int_handler)
    said = []
    for one in done:
        errors = [x[4:].strip() for x in one.stdout.splitlines() if x.startswith("E  ") and "; output=" in x]
        said.append("passed" if one.returncode == 0 else errors[-1].split("; output=")[0] if errors else "OTHER")
    return said


print(where(), flush=True)
wrong = 0
try:
    for name in sys.argv[1:] or SERVE:
        CLI.write_text(original.replace(LINE, SERVE[name]))
        for how, disposition in (("default", signal.default_int_handler), ("ignored", signal.SIG_IGN)):
            for why in runs(name, disposition):
                ok = why.startswith(EXPECTED[name])
                wrong += not ok
                print(f"{'as expected' if ok else 'WRONG      '} | {name} | {how} | {why}", flush=True)
    CLI.write_text(original.replace(LINE, SERVE["KeyboardInterrupt gets out"]))
    FILE.write_text(test.replace(ROW_2, "before = signal.getsignal(signal.SIGINT)"))
    for how, disposition, expected in (("default", signal.default_int_handler, "AssertionError: expected status 0, got -2"), ("ignored", signal.SIG_IGN, "passed")):
        [why] = runs("", disposition)
        wrong += why != expected
        print(f"{'as expected' if why == expected else 'WRONG      '} | the test without row 2, KeyboardInterrupt gets out | {how} | {why}", flush=True)
finally:
    CLI.write_text(original)
    FILE.write_text(test)
sys.exit(bool(wrong))
