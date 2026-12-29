"""Mutations of T-0083, rows 1 to 3: wrong ways for `cantus serve` to meet SIGINT. Run from the repository root with its Python.

Each case runs the interrupt test in a test run with SIGINT as usual ("default") and ignored, as in a background job of a shell.
`cantus/cli.py` is put back after each. Arguments: names of cases (default: all).
"""

import signal
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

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
TEST = [sys.executable, "-m", "pytest", "-q", "--no-cov", "-p", "no:cacheprovider", "tests/cli/test_signal_handling.py"]
original = CLI.read_text()
assert original.count(LINE) == 1
wrong = 0
for name in sys.argv[1:] or SERVE:
    try:
        CLI.write_text(original.replace(LINE, SERVE[name]))
        for how, disposition in (("default", signal.default_int_handler), ("ignored", signal.SIG_IGN)):
            signal.signal(signal.SIGINT, disposition)
            with ThreadPoolExecutor(3) as pool:
                runs = list(pool.map(lambda _: subprocess.run(TEST, capture_output=True, text=True), range(10 if "itself" in name else 1)))
            signal.signal(signal.SIGINT, signal.default_int_handler)
            for done in runs:
                errors = [x[4:].strip() for x in done.stdout.splitlines() if x.startswith("E  ")]
                why = next((x.split("; stderr=")[0] for x in reversed(errors) if "; stderr=" in x), "passed" if not errors else "OTHER " + errors[0][:80])
                ok = (why == "passed") == (name == "control") and not why.startswith("OTHER") and (done.returncode == 0) == (why == "passed")
                wrong += not ok
                print(f"{'as expected' if ok else 'WRONG      '} | {name} | {how} | {why}", flush=True)
    finally:
        CLI.write_text(original)
sys.exit(bool(wrong))
