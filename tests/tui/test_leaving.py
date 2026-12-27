"""`cantus tui` ends cleanly while OpenSSL is still at work in a thread (T-0069, rows 9 and 10).

The real program in a console of its own: a pseudo-terminal, or on Windows a new console. The server asks for the costliest
key exchange there is, about a second of work for the client, and the key is pressed as soon as that work has begun.
"""

from __future__ import annotations

import json
import os
import re
import socket
import ssl
import subprocess
import sys
import tempfile
import threading
import time
import traceback
from collections.abc import Iterator
from pathlib import Path

import pytest

pytest.importorskip("textual")
pytest.importorskip("cryptography")

from tests.tui import loopback  # noqa: E402

ROOT = Path(__file__).resolve().parents[2]
WANTED, TRIES = 3, 10  # runs in which the thread was still at work at the end, and runs at most
OK = b'HTTP/1.1 200 OK\r\ncontent-length: 2\r\nconnection: close\r\n\r\n{}'

# The program, with notes: `begun` when the client starts on the costly part, `end` what was left at the very end.
PROGRAM = """
import atexit, faulthandler, os, ssl, sys, threading
folder, how, url = sys.argv[1:]
sys.path.insert(0, os.environ["CANTUS_ROOT"])
fatal = open(os.path.join(folder, "fatal"), "w")
faulthandler.enable(fatal)

def left():
    alive = sum(thread.name == "cantus-tui-tls" and thread.is_alive() for thread in threading.enumerate())
    with open(os.path.join(folder, "end"), "w") as file:
        file.write(str(alive))

atexit.register(left)
real, calls = ssl.SSLObject.do_handshake, []

def do_handshake(self):
    calls.append(1)
    if len(calls) == 2:  # the first call only makes the greeting
        open(os.path.join(folder, "begun"), "w").close()
    return real(self)

ssl.SSLObject.do_handshake = do_handshake
if how == "crash":
    from cantus.tui.app import CantusTUI

    def action_show_tab(self, tab):
        raise RuntimeError("made by the test")

    CantusTUI.action_show_tab = action_show_tab
from cantus.cli import main
sys.exit(main(["tui", "--url", url]))
"""


@pytest.fixture(scope="module")
def url(tmp_path_factory: pytest.TempPathFactory) -> Iterator[str]:
    """A server whose key exchange takes the client as long as OpenSSL allows; in threads, so that it can compute as well."""
    folder = tmp_path_factory.mktemp("tls")
    public, context = loopback.only_dhe(folder, bits=10_000)
    listener = socket.create_server(("127.0.0.1", 0), backlog=16)

    def one(raw: socket.socket) -> None:
        try:
            raw.settimeout(60)
            with context.wrap_socket(raw, server_side=True) as peer:
                peer.recv(65536)
                peer.sendall(OK)
        except OSError:
            pass

    def accept() -> None:
        while True:
            try:
                raw, _ = listener.accept()
            except OSError:
                return
            threading.Thread(target=one, args=[raw], daemon=True).start()

    threading.Thread(target=accept, daemon=True).start()
    before = os.environ.get("SSL_CERT_FILE")
    os.environ["SSL_CERT_FILE"] = str(public)
    yield f"https://localhost:{listener.getsockname()[1]}"
    listener.close()
    if before is None:
        del os.environ["SSL_CERT_FILE"]
    else:
        os.environ["SSL_CERT_FILE"] = before


def environment() -> dict[str, str]:
    kept = {k: v for k, v in os.environ.items() if "PROXY" not in k.upper() and not k.startswith("CANTUS_SERVE")}
    return {**kept, "CANTUS_ROOT": str(ROOT), "PYTHONPATH": str(ROOT), "TERM": "xterm-256color", "NO_COLOR": "1"}


def in_a_pseudo_terminal(command: list[str], key: str, begun: Path) -> dict[str, object]:
    """Run the command, press the key once the costly part has begun, and look at what is left."""
    import fcntl
    import pty
    import select
    import struct
    import termios

    ours, theirs = pty.openpty()
    fcntl.ioctl(theirs, termios.TIOCSWINSZ, struct.pack("HHHH", 32, 110, 0, 0))
    before = termios.tcgetattr(theirs)
    program = subprocess.Popen(command, stdin=theirs, stdout=theirs, stderr=theirs, env=environment(), start_new_session=True)
    output, pressed, limit = b"", 0.0, time.monotonic() + 60
    try:
        while time.monotonic() < limit:
            if select.select([ours], [], [], 0.02)[0]:
                output += os.read(ours, 65536)
            elif program.poll() is not None:
                break
            if not pressed and begun.exists() and b"\x1b[?1049h" in output:
                os.write(ours, key.encode())
                pressed = time.monotonic()
        took = time.monotonic() - pressed
        after = termios.tcgetattr(theirs)
    finally:
        if program.poll() is None:
            program.kill()
        program.wait()
        os.close(ours)
        os.close(theirs)
    screen, _, rest = output.rpartition(b"\x1b[?1049l")
    return {
        "status": program.returncode, "pressed": bool(pressed), "seconds": took,
        "settings": before == after, "screen": bool(screen) and b"\x1b[?25h" in rest and b"\x1b[?1049h" not in rest,
        "rest": re.sub(r"\x1b\[[0-9;?<>=]*[a-zA-Z]", "", rest.decode(errors="replace")),
    }  # fmt: skip


def in_a_new_console(command: list[str], key: str, begun: Path) -> dict[str, object]:
    """The same on Windows. What is printed there cannot be read from here; the console's settings can."""
    told = begun.with_name("told")
    helper = [sys.executable, str(Path(__file__)), str(told), key, str(begun), *command]
    subprocess.run(helper, env=environment(), creationflags=subprocess.CREATE_NEW_CONSOLE, timeout=90)  # type: ignore[attr-defined]
    result: dict[str, object] = json.loads(told.read_text())
    assert "failed" not in result, result["failed"]  # nobody sees what the helper prints
    return result


def _helper(told: str, key: str, begun: str, *command: str) -> None:
    """Runs inside the new console, which the program shares."""
    import ctypes
    from ctypes import wintypes

    kernel = ctypes.WinDLL("kernel32", use_last_error=True)  # type: ignore[attr-defined]

    class Key(ctypes.Structure):
        _fields_ = [("down", wintypes.BOOL), ("repeat", wintypes.WORD), ("code", wintypes.WORD), ("scan", wintypes.WORD),
                    ("char", wintypes.WCHAR), ("control", wintypes.DWORD)]  # fmt: skip

    class Record(ctypes.Structure):
        _fields_ = [("type", wintypes.WORD), ("key", Key)]

    kernel.CreateFileW.restype = wintypes.HANDLE
    read_and_write, shared, existing = 0xC0000000, 3, 3
    handles = [wintypes.HANDLE(kernel.CreateFileW(name, read_and_write, shared, None, existing, 0, None)) for name in ("CONIN$", "CONOUT$")]
    with open("CONIN$", "rb", buffering=0) as keyboard, open("CONOUT$", "wb", buffering=0) as screen:

        def modes() -> list[int]:
            values = []
            for handle in handles:
                mode = wintypes.DWORD()
                if not kernel.GetConsoleMode(handle, ctypes.byref(mode)):
                    raise ctypes.WinError(ctypes.get_last_error())  # type: ignore[attr-defined]
                values.append(mode.value)
            return values

        before = modes()
        program = subprocess.Popen(command, stdin=keyboard, stdout=screen, stderr=screen)
        pressed, during, limit = 0.0, before, time.monotonic() + 60
        while program.poll() is None and time.monotonic() < limit:
            time.sleep(0.02)
            if not pressed and Path(begun).exists() and modes() != before:
                during = modes()
                for down in (True, False):
                    record, written = Record(1, Key(down, 1, ord(key.upper()), 0, key, 0)), wintypes.DWORD()
                    if not kernel.WriteConsoleInputW(handles[0], ctypes.byref(record), 1, ctypes.byref(written)):
                        raise ctypes.WinError(ctypes.get_last_error())  # type: ignore[attr-defined]
                pressed = time.monotonic()
        took = time.monotonic() - pressed
        if program.poll() is None:
            program.kill()
        program.wait()
        after = modes()
    result = {"status": program.returncode, "pressed": bool(pressed), "seconds": took, "settings": after == before, "modes": [before, during, after]}
    Path(told).write_text(json.dumps(result))


@pytest.mark.parametrize(("how", "key", "status"), [("q", "q", 0), ("crash", "2", 1)])
def test_it_ends_cleanly_while_openssl_is_at_work(how: str, key: str, status: int, url: str) -> None:
    run = in_a_new_console if sys.platform == "win32" else in_a_pseudo_terminal
    seen, told = 0, []
    for _ in range(TRIES):
        with tempfile.TemporaryDirectory() as folder:
            command = [sys.executable, "-c", PROGRAM, folder, how, url]
            result = run(command, key, Path(folder, "begun"))
            alive = Path(folder, "end").read_text() if Path(folder, "end").exists() else "no note"
            fatal = Path(folder, "fatal").read_text()
        rest = str(result.pop("rest", ""))
        told.append({**result, "thread": alive})
        print(sys.platform, sys.version.split()[0], ssl.OPENSSL_VERSION, how, told[-1])
        assert result["pressed"], told
        assert (result["status"], result["settings"], result.get("screen", True), fatal) == (status, True, True, ""), (told, rest)
        assert alive in ("0", "1"), told
        if how == "q":
            assert rest.strip() == "", told
        elif sys.platform != "win32":
            assert rest.count("Traceback (most recent call last)") == 1 and "made by the test" in rest, rest
            assert "Fatal Python error" not in rest and "Exception ignored" not in rest, rest
        seen += alive == "1"
        if seen == WANTED:
            return
    message = f"OpenSSL was still at work in {seen} of {TRIES} runs, not in {WANTED}"
    if os.environ.get("CANTUS_LEAVING_HAS_TO_BE_SEEN"):  # the job that is there for this
        assert seen, message
    elif not seen:
        pytest.skip(message)


if __name__ == "__main__":
    try:
        _helper(*sys.argv[1:])
    except BaseException:
        Path(sys.argv[1]).write_text(json.dumps({"failed": traceback.format_exc()}))
