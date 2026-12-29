"""T-0083, criteria 1 and 3: today's test and the one of `7246102`, under what made the old one fail.

Run from the repository root with its Python, `cantus` on PATH. Changes nothing in the checkout.
"""

import os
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
print(where())
wrong = 0


def run(what: str, expected: tuple[bool, bool], extra: dict[str, str], *before: str, name: str = NEW) -> None:
    """The old and the new file. The old one lies outside the checkout for a moment, beside links to the rest."""
    global wrong
    for which, passes in zip(("old", "new"), expected):
        with tempfile.TemporaryDirectory() as folder:
            root = Path.cwd()
            if which == "old":
                archive = subprocess.run(["git", "archive", "7246102", "tests", "pyproject.toml", "cantus"], capture_output=True, check=True).stdout
                subprocess.run(["tar", "xf", "-", "-C", folder], input=archive, check=True)
                root = Path(folder)
            command = [sys.executable, "-m", "pytest", "-q", "--no-cov", "-W", "ignore", "-p", "no:cacheprovider", *before, name]
            path = os.pathsep.join([str(root), *filter(None, [extra.get("PYTHONPATH")])])
            done = subprocess.run(command, cwd=root, env={**os.environ, **extra, "PYTHONPATH": path}, capture_output=True, text=True)
        ok = (done.returncode == 0) == passes
        wrong += not ok
        print(f"{'as expected' if ok else 'WRONG      '} | {what} | {which} test | {done.stdout.splitlines()[-1].strip('= ')}", flush=True)


with tempfile.TemporaryDirectory() as slow, socket.socket() as other:
    Path(slow, "sitecustomize.py").write_text("import time\ntime.sleep(3)\n")
    run("the start takes 3 s longer", (False, True), {"PYTHONPATH": slow})
    other.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
    other.bind(("127.0.0.1", 18081))
    other.listen()
    run("port 18081 is held by another program", (False, True), {})
    signal.signal(signal.SIGINT, signal.SIG_IGN)
    run("the same, in a test run that ignores SIGINT", (False, True), {})
    signal.signal(signal.SIGINT, signal.default_int_handler)
run("settings of the shell", (False, True), {"CANTUS_SERVE_AUTH_MODE": "bearer", "cantus_serve_port": "1", "WEB_CONCURRENCY": "2"})
run("after the whole of tests/serve", (False, True), {}, "tests/serve", name=MAPPING)
run("alone", (True, True), {}, name=MAPPING)
sys.exit(bool(wrong))
