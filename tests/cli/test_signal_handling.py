"""Ctrl-C on a real `cantus serve` ends it with status 0, after its shutdown.

cantus.cli.main leaves KeyboardInterrupt uncaught: uvicorn's own signal handler drives the shutdown.
The signal is sent once the server has answered, never after a fixed time, and the system picks the port.
"""

from __future__ import annotations

import os
import re
import signal
import subprocess
import sys
import threading
import time
import urllib.request
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[2]
TO_ANSWER, TO_END = 60, 30  # seconds: limits for a busy computer, not waits


def _answers(port: str) -> bool:
    opener = urllib.request.build_opener(urllib.request.ProxyHandler({}))
    try:
        with opener.open(f"http://127.0.0.1:{port}/tools", timeout=TO_ANSWER) as answer:
            return bool(answer.status == 200)
    except OSError:
        return False


@pytest.mark.skipif(sys.platform == "win32", reason="SIGINT as POSIX has it; no test covers Ctrl-C on Windows")
def test_keyboard_interrupt_exits_0():
    env = {k: v for k, v in os.environ.items() if not k.startswith("CANTUS_SERVE_")}
    env["PYTHONPATH"] = os.pathsep.join(filter(None, [str(ROOT), env.get("PYTHONPATH")]))
    command = ["cantus", "serve", "--registry-import", "tests.cli.fixture_registry:registry", "--port", "0"]
    # A job in the background of a shell ignores SIGINT and hands that on. Then a wrong end can have status 0.
    before = signal.signal(signal.SIGINT, signal.default_int_handler)
    try:
        proc = subprocess.Popen(command, stdout=subprocess.DEVNULL, stderr=subprocess.PIPE, text=True, env=env)
    finally:
        signal.signal(signal.SIGINT, before)
    lines: list[str] = []

    def read() -> None:
        for line in proc.stderr:
            lines.append(line)

    reader = threading.Thread(target=read, daemon=True)
    reader.start()
    try:
        port, limit = None, time.monotonic() + TO_ANSWER
        while port is None and proc.poll() is None and time.monotonic() < limit:
            time.sleep(0.05)
            port = re.search(r"running on http://127\.0\.0\.1:(\d+)", "".join(lines))
        assert port, f"cantus serve did not start; stderr={''.join(lines)!r}"
        assert _answers(port[1]), f"no answer; stderr={''.join(lines)!r}"
        time.sleep(1)  # a server that ends by itself after an answer has the time to show it
        assert _answers(port[1]) and proc.poll() is None and "Shutting down" not in "".join(lines), (
            f"the server ended before the signal; stderr={''.join(lines)!r}"
        )

        proc.send_signal(signal.SIGINT)
        try:
            status = proc.wait(timeout=TO_END)
        except subprocess.TimeoutExpired:
            pytest.fail(f"cantus serve did not end within {TO_END} s of SIGINT; stderr={''.join(lines)!r}")
        reader.join(timeout=5)
        said = "".join(lines)
        assert status == 0, f"expected status 0, got {status}; stderr={said!r}"
        assert "Application shutdown complete." in said, f"no shutdown; stderr={said!r}"
        assert "Traceback" not in said, f"a traceback; stderr={said!r}"
    finally:
        if proc.poll() is None:
            proc.kill()
            proc.wait()
