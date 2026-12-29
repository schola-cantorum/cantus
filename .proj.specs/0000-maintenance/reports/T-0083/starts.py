"""T-0083, criteria 1 and 3: today's test and the one of `7246102`, under what made the old one fail.

Run from the repository root with its Python, `cantus` on PATH. Changes nothing in the checkout.
Arguments: `sigint` or `order` for one half; without, both.
"""

import os
import re
import signal
import socket
import subprocess
import sys
import tempfile
from pathlib import Path

def where() -> str:
    """The commit and the environment of this run."""
    import platform
    from importlib.metadata import version

    commit = subprocess.run(["git", "rev-parse", "--short", "HEAD"], capture_output=True, text=True, check=True).stdout.strip()
    return f"commit {commit}, {platform.platform()}, Python {platform.python_version()}, uvicorn {version('uvicorn')}"


NEW, MAPPING = "tests/cli/test_signal_handling.py", "tests/cli/test_auth_mode_mapping.py"
wrong = 0


def run(what: str, old: str, extra: dict[str, str], *before: str, name: str = NEW) -> None:
    """The old file with the package of its commit, unpacked into a folder, and the new file in the checkout.

    `old`: a pattern for what the old test's failure must say, or "" if it passes. On a busy computer the old test can fail by its
    fixed wait before it comes to that, so it has five tries. The new test has one, and must pass.
    """
    global wrong
    for which, expected in (("old", old), ("new", "")):
        with tempfile.TemporaryDirectory() as folder:
            root = Path.cwd()
            if which == "old":
                archive = subprocess.run(["git", "archive", "7246102", "tests", "pyproject.toml", "cantus"], capture_output=True, check=True).stdout
                subprocess.run(["tar", "xf", "-", "-C", folder], input=archive, check=True)
                root = Path(folder)
            command = [sys.executable, "-m", "pytest", "-q", "--no-cov", "-W", "ignore", "-p", "no:cacheprovider", *before, name]
            path = os.pathsep.join([str(root), *filter(None, [extra.get("PYTHONPATH")])])
            for tried in range(1, 6 if which == "old" else 2):
                done = subprocess.run(command, cwd=root, env={**os.environ, **extra, "PYTHONPATH": path}, capture_output=True, text=True)
                said = " ".join(x for x in done.stdout.splitlines() if x.startswith(("E  ", "FAILED")))
                last = done.stdout.splitlines()[-1].strip("= ")
                ok = done.returncode == 0 if not expected else done.returncode == 1 and "1 failed" in last and bool(re.search(expected, said))
                if ok:
                    break
        wrong += not ok
        why = f"it says: {expected} | " if expected and ok else ""
        print(f"{'as expected' if ok else 'WRONG      '} | {what} | {which} test | {why}{last}{f', try {tried}' if which == 'old' else ''}", flush=True)


print(where(), flush=True)
signal.signal(signal.SIGINT, signal.default_int_handler)  # this script may run in the background too
halves = sys.argv[1:] or ["sigint", "order"]
if "sigint" in halves:
    with tempfile.TemporaryDirectory() as slow, socket.socket() as other:
        Path(slow, "sitecustomize.py").write_text("import time\ntime.sleep(3)\n")
        run("undisturbed", "", {})
        run("the start takes 3 s longer", "expected exit 0, got 1; .*KeyboardInterrupt", {"PYTHONPATH": slow})
        signal.signal(signal.SIGINT, signal.SIG_IGN)
        run("the same, in a test run that ignores SIGINT", "did not exit within 10s of SIGINT", {"PYTHONPATH": slow})
        signal.signal(signal.SIGINT, signal.default_int_handler)
        run("bearer in the shell, in small letters", "expected exit 0, got 1; .*requires CANTUS_SERVE_BEARER_TOKEN", {"cantus_serve_auth_mode": "bearer"})
        run("WEB_CONCURRENCY=2 in the shell", "expected exit 0, got 3; .*application as an import string", {"WEB_CONCURRENCY": "2"})
        other.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        other.bind(("127.0.0.1", 18081))
        other.listen()
        run("port 18081 is held by another program", "expected exit 0, got [13]; .*address already in use", {})
if "order" in halves:
    run("alone", "", {}, name=MAPPING)
    run("after the whole of tests/serve", "test_bearer_kebab_maps_to_bearer_enum", {}, "tests/serve", name=MAPPING)
sys.exit(bool(wrong))
