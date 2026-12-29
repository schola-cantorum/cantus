"""Ctrl-C on a real `cantus serve` ends it with status 0, after its shutdown.

cantus.cli.main leaves KeyboardInterrupt uncaught: uvicorn's own signal handler drives the shutdown.
The signal is sent once the server has answered, however long the start takes, and the system picks the port.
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
TO_ANSWER, TO_END = 60, 30  # seconds, for each step: limits for a busy computer, not waits


def _get_tools(port: str) -> object:
    """The status of `GET /tools`, or what went wrong. Around any proxy that the environment names."""
    opener = urllib.request.build_opener(urllib.request.ProxyHandler({}))
    try:
        with opener.open(f"http://127.0.0.1:{port}/tools", timeout=TO_ANSWER) as answer:
            return answer.status
    except OSError as error:
        return repr(error)


@pytest.mark.skipif(sys.platform == "win32", reason="SIGINT as POSIX has it; no test covers Ctrl-C on Windows")
def test_keyboard_interrupt_exits_0():
    ours = ("CANTUS_SERVE_", "WEB_CONCURRENCY")  # what cantus and uvicorn would read
    env = {k: v for k, v in os.environ.items() if not k.upper().startswith(ours)}
    env["PYTHONPATH"] = os.pathsep.join(filter(None, [str(ROOT), env.get("PYTHONPATH")]))
    command = ["cantus", "serve", "--registry-import", "tests.cli.fixture_registry:registry", "--port", "0"]
    # A job in the background of a shell ignores SIGINT and hands that on. Then a wrong end can have status 0.
    before = signal.signal(signal.SIGINT, signal.default_int_handler)
    try:
        proc = subprocess.Popen(command, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, env=env)
    finally:
        signal.signal(signal.SIGINT, before)
    lines: list[str] = []

    def read() -> None:
        for line in proc.stdout:
            lines.append(line)

    reader = threading.Thread(target=read, daemon=True)

    def said() -> str:
        if proc.poll() is not None:
            reader.join(TO_END)
        return "".join(lines)

    try:
        reader.start()
        port, limit = None, time.monotonic() + TO_ANSWER
        while port is None and proc.poll() is None and time.monotonic() < limit:
            time.sleep(0.05)
            port = re.search(r"running on http://127\.0\.0\.1:(\d+)", "".join(lines))
        assert port, f"cantus serve did not start; output={said()!r}"
        first = _get_tools(port[1])
        assert first == 200, f"no answer: {first}; output={said()!r}"
        time.sleep(1)  # a server that ends by itself after an answer has the time to show it
        second = _get_tools(port[1])
        assert second == 200 and proc.poll() is None and "Shutting down" not in said(), (
            f"the server ended before the signal: {second}; output={said()!r}"
        )

        proc.send_signal(signal.SIGINT)
        try:
            status = proc.wait(timeout=TO_END)
        except subprocess.TimeoutExpired:
            pytest.fail(f"cantus serve did not end within {TO_END} s of SIGINT; output={said()!r}")
        assert status == 0, f"expected status 0, got {status}; output={said()!r}"
        assert "Application shutdown complete." in said(), f"no shutdown; output={said()!r}"
        assert "Traceback" not in said(), f"a traceback; output={said()!r}"
        assert not reader.is_alive(), f"a process of the server is left behind; output={said()!r}"
    finally:
        if proc.poll() is None:
            proc.kill()
            proc.wait()
        reader.join(TO_END)
        if not reader.is_alive():  # closing waits for a reader; a process left behind would hold the pipe open
            proc.stdout.close()
