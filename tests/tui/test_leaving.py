"""`cantus tui` ends cleanly while OpenSSL is still at work in a thread (T-0069, T-0080).

First the real program in a console of its own: a pseudo-terminal, or on Windows a new console. The server asks for the
costliest key exchange there is, about a second of work for the client, and the key is pressed as soon as that work has begun.
"""

from __future__ import annotations

import argparse
import contextlib
import json
import os
import re
import signal
import socket
import ssl
import subprocess
import sys
import tempfile
import threading
import time
import traceback
from collections.abc import Iterator
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from typing import Any, NamedTuple

import pytest

pytest.importorskip("textual")
pytest.importorskip("cryptography")

from tests.tui import loopback  # noqa: E402

ROOT = Path(__file__).resolve().parents[2]
WANTED, TRIES = 3, 10  # runs in which the thread was still at work at the end, and runs at most
OK = b'HTTP/1.1 200 OK\r\ncontent-length: 2\r\nconnection: close\r\n\r\n{}'

# The program, with notes: `begun` when the client starts on the costly part; `end` which way the program took at its end,
# `atexit` or `os._exit`, and how many TLS threads were left then.
PROGRAM = """
import atexit, faulthandler, os, runpy, ssl, sys, threading
folder, how, url = sys.argv[1:]
sys.path.insert(0, os.environ["CANTUS_ROOT"])
fatal = open(os.path.join(folder, "fatal"), "w")
faulthandler.enable(fatal)

def note(way):
    left = sum(thread.name == "cantus-tui-tls" for thread in threading.enumerate())
    with open(os.path.join(folder, "end"), "w") as file:
        file.write(f"{way} {left}")

def _exit(status, real=os._exit):
    note("os._exit")
    real(status)

atexit.register(note, "atexit")
os._exit = _exit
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
sys.argv = ["cantus", "tui", "--url", url]
runpy.run_module("cantus", run_name="__main__", alter_sys=True)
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
            end = Path(folder, "end").read_text() if Path(folder, "end").exists() else "no note"
            fatal = Path(folder, "fatal").read_text()
        rest = str(result.pop("rest", ""))
        told.append({**result, "end": end})
        print(sys.platform, sys.version.split()[0], ssl.OPENSSL_VERSION, how, told[-1])
        assert result["pressed"], told
        assert (result["status"], result["settings"], result.get("screen", True), fatal) == (status, True, True, ""), (told, rest)
        assert end in ("os._exit 1", "os._exit 0", "atexit 0"), told  # "atexit 1" is the way that crashed once (T-0080)
        if how == "q":
            assert rest.strip() == "", told
        elif sys.platform != "win32":
            assert rest.count("Traceback (most recent call last)") == 1 and "made by the test" in rest, rest
            assert "Fatal Python error" not in rest and "Exception ignored" not in rest, rest
        seen += end == "os._exit 1"
        if seen == WANTED:
            return
    message = f"OpenSSL was still at work at the end of {seen} of {TRIES} runs"
    if os.environ.get("CANTUS_LEAVING_HAS_TO_BE_SEEN"):  # the job that is there for this
        assert seen, message
    elif not seen:
        pytest.skip(message)


# --- the same without OpenSSL and without speed: the call into it is held (T-0080, rows 3 to 11) --------------------------

# What runs in place of the app leaves a call of the client's own `Threads` that was given up and goes on. `options` says how
# the program begins, how the app ends, and what is special; `notes` gets what was seen.
HELD = """
import asyncio, atexit, json, os, pathlib, re, signal, sys, threading, time
folder, options = sys.argv[1], json.loads(sys.argv[2])
sys.path.insert(0, os.environ["CANTUS_ROOT"])
begin, app, special = options["begin"], options.get("app", 0), options.get("special", "")
let_go, joins, naps, handlers = threading.Event(), [], [], []
signal.signal(signal.SIGINT, signal.default_int_handler)  # a shell lets what runs in the background ignore it

def note(name, *what):
    with open(os.path.join(folder, "notes"), "a") as file:
        file.write(json.dumps([name, *what]) + chr(10))

def tls():
    return [thread for thread in threading.enumerate() if thread.name == "cantus-tui-tls"]

def _exit(status, real=os._exit):
    if special.startswith("handlers"):
        note("handlers", *handlers)
    note("os._exit", len(tls()))
    real(status)

def set_handler(number, handler, real=signal.signal):
    handlers.append(getattr(handler, "name", "Python's"))
    return real(number, handler)

def at_the_end():
    note("atexit", len(tls()), signal.getsignal(signal.SIGINT) is signal.default_int_handler, joins, naps)

def join(thread, timeout=None, real=threading.Thread.join):
    if thread.name == "other":
        clock.append(3.0)
        note(f"other {len(clock)}", timeout)
        return None
    if thread.name != "cantus-tui-tls":
        return real(thread, timeout)
    joins.append(timeout)
    if special == "ends in time":
        let_go.set()
    if special == "join fails":
        raise RuntimeError("no join")
    if special == "two":
        clock.append(0.06)
        note(f"join {len(joins)}", timeout)
        return None
    if special.startswith("interrupted") and len(joins) == 1:
        def interrupt():
            if sys.platform == "win32":
                signal.raise_signal(signal.SIGINT)
            else:
                os.kill(os.getpid(), signal.SIGINT)
            note("interrupt")
            if special == "interrupted, ends":
                time.sleep(0.2)
                let_go.set()
        threading.Timer(0.2, interrupt).start()
    return real(thread, timeout)

def hold():
    from cantus.tui._tls import Threads
    async def give_up():
        try:
            await asyncio.wait_for(Threads().run(let_go.wait), 0.05)
        except asyncio.TimeoutError:
            pass
    asyncio.run(give_up())

def run(self, *args, **kwargs):
    if special != "no thread":
        hold()
    if special == "two":
        hold()
    if special == "has ended":
        let_go.set()
        while tls():
            time.sleep(0.01)
    if special == "text":
        for stream in (sys.stdout, sys.stderr):
            stream.write("x" * 100_000)
            stream.write("the last words")
    if "nobody reads" in options:
        sys.stdout.write("x")
    if special.startswith("closed "):
        getattr(sys, special.split()[1]).close()
    if special.startswith("None "):
        setattr(sys, special.split()[1], None)
    if special.startswith("other "):
        class Other:
            def flush(self):
                raise RuntimeError("this one cannot")
        if special == "other object":
            sys.stdout = object()
        elif special == "other flush":
            sys.stdout = Other()
        else:
            sys.stdout.detach()
    if special == "saves a file":  # as Textual does with a screenshot, in a thread that Python waits for
        threading.Thread(target=lambda: (threading.Event().wait(1), note("saved"))).start()
    if special == "never ends":
        threading.Thread(target=threading.Event().wait).start()
    if special == "two others":
        for _ in range(2):
            threading.Thread(target=threading.Event().wait, name="other").start()
        time.monotonic = lambda: sum(clock)
    if special == "handlers, ignored":
        signal.signal(signal.SIGINT, signal.SIG_IGN)
    if special.startswith("handlers"):
        signal.signal = set_handler
    if special == "hook fails":
        sys.excepthook = lambda *what: 1 / 0
    if special == "not started":  # what an interrupted start() leaves behind
        threading._limbo["x"] = threading.Thread(name="cantus-tui-tls")
    naps.clear()
    if special == "two":
        time.monotonic = lambda: sum(clock)
    time.sleep = lambda seconds, real=time.sleep: (threading.current_thread() is threading.main_thread() and naps.append(seconds), real(seconds))
    if isinstance(app, str):
        raise {"KeyboardInterrupt": KeyboardInterrupt, "RuntimeError": RuntimeError("made by the test")}[app]
    self._return_code = app

clock = []
atexit.register(at_the_end)
os._exit, threading.Thread.join = _exit, join
if special == "no textual":
    sys.modules["textual"] = None
else:
    from cantus.tui.app import CantusTUI
    CantusTUI.run = run
if "wait" in options:
    import cantus.cli
    cantus.cli._LAST_WAIT = options["wait"]
if "other wait" in options:
    import cantus.cli
    cantus.cli._OTHER_WAIT = options["other wait"]
url = "http://127.0.0.1:9"
sys.argv = ["cantus", *options.get("argv", ["tui", "--url", url])]

def command():
    if begin == "module":
        import runpy
        runpy.run_module("cantus", run_name="__main__", alter_sys=True)
    else:  # what the script does that an installer makes
        import importlib
        text = pathlib.Path(os.environ["CANTUS_ROOT"], "pyproject.toml").read_text(encoding="utf-8")
        module, name = re.search(r'^cantus = "([\\w.]+):(\\w+)"$', text, re.MULTILINE).groups()
        sys.exit(getattr(importlib.import_module(module), name)())

def library():  # a program of one's own; what it gets back
    import cantus.cli, cantus.tui
    if begin == "main(arguments)":
        return cantus.cli.main(sys.argv[1:])
    if begin == "main()":
        return cantus.cli.main()
    if begin == "run_tui":
        try:
            return cantus.tui.run_tui(url) or 0
        except SystemExit as exc:
            return exc.code
    import socket, ssl
    from cantus.tui.client import IntrospectionClient
    ssl.SSLObject.do_handshake = lambda self: let_go.wait()
    server = socket.create_server(("127.0.0.1", 0))
    async def give_up():
        client = IntrospectionClient(f"https://localhost:{server.getsockname()[1]}")
        asked = asyncio.ensure_future(client.health())
        while not tls():
            await asyncio.sleep(0.01)
        asked.cancel()
        await asyncio.wait([asked])
        await client.aclose()
    asyncio.run(give_up())
    return app

if begin in ("module", "script"):
    command()
elif begin == "script in a thread":
    begin = "script"
    beside = threading.Thread(target=command)
    beside.start()
    beside.join()
else:
    note("next line", library(), len(tls()))
    sys.exit(7)
"""


class Ended(NamedTuple):
    status: int
    out: str
    err: str
    notes: dict[str, list[object]]


def held(begin: str = "module", stdout: int = subprocess.PIPE, **options: object) -> Ended:
    with tempfile.TemporaryDirectory() as folder:
        done = subprocess.run(
            [sys.executable, "-c", HELD, folder, json.dumps({"begin": begin, **options})],
            stdout=stdout, stderr=subprocess.PIPE, text=True, timeout=30, env=environment(),
        )  # fmt: skip
        notes = Path(folder, "notes")
        lines = [json.loads(line) for line in notes.read_text().splitlines()] if notes.exists() else []
    return Ended(done.returncode, done.stdout or "", done.stderr, {line[0]: line[1:] for line in lines})


def together(*cases: dict[str, Any]) -> list[Ended]:
    """Each case is a program that starts, so they run beside each other."""
    with ThreadPoolExecutor(4) as pool:
        return list(pool.map(lambda case: held(**case), cases))


def test_the_command_ends_without_pythons_end_and_everything_printed_arrives() -> None:
    cases = [{"begin": begin, "app": status, "special": "text"} for begin in ("module", "script") for status in (0, 1)]
    for case, ended in zip(cases, together(*cases), strict=True):
        assert ended.notes == {"os._exit": [1]}, case
        assert ended.status == case["app"], case
        assert [text[-20:] for text in (ended.out, ended.err)] == ["xxxxxxthe last words"] * 2, case
        assert len(ended.out) == len(ended.err) == 100_014, case


@pytest.mark.parametrize("name", ["KeyboardInterrupt", "RuntimeError"])
def test_an_exception_ends_the_command_in_the_same_way(name: str) -> None:
    plain = subprocess.run([sys.executable, "-c", f"raise {name}"], capture_output=True, text=True)
    ended, without = together({"app": name}, {"app": name, "special": "no thread"})
    assert "atexit" not in ended.notes
    assert ended.status == plain.returncode != 0
    assert ended.err.count("Traceback (most recent call last)") == 1, ended.err
    assert ended.err.strip().splitlines()[-1] == {"KeyboardInterrupt": "KeyboardInterrupt", "RuntimeError": "RuntimeError: made by the test"}[name]
    assert (without.status, without.notes["atexit"][0]) == (plain.returncode, 0)


def test_ctrl_c_during_the_wait_changes_nothing() -> None:
    cases = [{"app": app, "special": "interrupted", "wait": 3.0} for app in (0, 1, "RuntimeError")]
    *returned, crashed = together(*cases)
    assert returned == [(status, "", "", {"interrupt": [], "os._exit": [1]}) for status in (0, 1)]
    assert (crashed.status, crashed.notes) == (1, {"interrupt": [], "os._exit": [1]})
    assert crashed.err.count("Traceback") == 1, crashed.err
    assert crashed.err.strip().splitlines()[-1] == "RuntimeError: made by the test"


def test_ctrl_c_during_a_wait_that_ends_in_time() -> None:
    ended = held(app=1, special="interrupted, ends", wait=20)
    assert ended[:3] == (1, "", "")
    left, handler_as_before, *_ = ended.notes["atexit"]
    assert (left, handler_as_before) == (0, True) and "interrupt" in ended.notes


def test_a_wait_that_fails_puts_the_handler_back() -> None:
    ended = held(special="join fails")
    assert (ended.status, ended.notes["atexit"][:2]) == (1, [1, True])
    assert ended.err.strip().splitlines()[-1] == "RuntimeError: no join"


@pytest.mark.parametrize("status", [0, 1])
def test_a_call_that_ends_within_the_wait_lets_python_end(status: int) -> None:
    ended = held(app=status, special="ends in time", wait=30)
    assert ended.status == status
    assert ended.notes["atexit"][:2] == [0, True] and "os._exit" not in ended.notes


@pytest.mark.parametrize("special", ["no thread", "has ended"])
def test_without_tls_work_nothing_is_waited_for(special: str) -> None:
    assert held(special=special) == (0, "", "", {"atexit": [0, True, [], []]})


def test_the_wait_is_a_tenth_of_a_second_for_all_threads_together() -> None:
    """Two threads, which the command cannot have today. The clock is the test's own; each `join` takes 0.06 s of it."""
    ended = held(special="two")
    assert [ended.notes["join 1"], ended.notes["join 2"]] == [[0.1], [pytest.approx(0.04)]]
    assert ended.notes["os._exit"] == [2]


def test_a_stream_that_is_gone_does_not_matter() -> None:
    cases = [{"app": 1, "special": f"{how} {stream}"} for how in ("closed", "None") for stream in ("stdout", "stderr")]
    assert together(*cases) == [(1, "", "", {"os._exit": [1]})] * 4


def test_a_stream_that_is_no_usual_one_does_not_bring_back_pythons_end() -> None:
    ended = together(*({"app": 1, "special": f"other {what}"} for what in ("object", "flush", "detached")))
    assert ended == [(120, "", "", {"os._exit": [1]})] * 3


def test_an_excepthook_that_fails_does_not_either() -> None:
    ended = held(app="RuntimeError", special="hook fails")
    assert (ended.status, ended.notes) == (1, {"os._exit": [1]})
    assert ended.err.strip().splitlines()[-1] == "RuntimeError: made by the test"


def test_a_file_that_is_being_saved_is_finished() -> None:
    """And one that does not end is waited for, but not for ever."""
    saved, never = together({"special": "saves a file"}, {"special": "never ends", "other wait": 0.5})
    assert saved.notes == {"saved": [], "os._exit": [1]}
    assert never == (0, "", "", {"os._exit": [1]})


def test_the_wait_for_other_threads_is_five_seconds_for_all_together() -> None:
    ended = held(special="two others")
    assert ended.notes == {"other 1": [5.0], "other 2": [2.0], "os._exit": [1]}


def test_ctrl_c_goes_from_ignored_to_the_system() -> None:
    """Never back to Python in between; and a program that was started with it ignored keeps it so."""
    usual, ignored = together({"special": "handlers"}, {"special": "handlers, ignored"})
    assert (usual.notes["handlers"], ignored.notes["handlers"]) == (["SIG_IGN", "SIG_DFL"], ["SIG_IGN"])


def test_a_thread_that_never_started_is_not_waited_for() -> None:
    assert held(special="not started") == (0, "", "", {"os._exit": [2]})


def test_the_separator_in_front_of_tui_does_not_matter() -> None:
    parser = argparse.ArgumentParser(exit_on_error=False)
    parser.add_subparsers().add_parser("tui")
    try:
        parser.parse_args(["--", "tui"])
    except (argparse.ArgumentError, SystemExit):
        pytest.skip("this version of argparse does not take it")
    assert held(argv=["--", "tui", "--url", "http://127.0.0.1:9"]).notes == {"os._exit": [1]}


@pytest.mark.skipif(sys.platform == "win32", reason="a signal from outside")
def test_ctrl_c_works_while_the_last_output_is_stuck() -> None:
    ours, theirs = os.pipe()
    os.set_blocking(theirs, False)
    with contextlib.suppress(BlockingIOError):
        while os.write(theirs, b"x" * 512):
            pass
    os.set_blocking(theirs, True)
    with tempfile.TemporaryDirectory() as folder:
        options = json.dumps({"begin": "module", "nobody reads": True, "special": "two"})
        program = subprocess.Popen([sys.executable, "-c", HELD, folder, options], stdout=theirs, stderr=subprocess.PIPE, env=environment())
        try:
            limit = time.monotonic() + 30
            while not Path(folder, "notes").exists() and time.monotonic() < limit:
                time.sleep(0.02)
            time.sleep(1)  # it hangs in `flush` now
            assert program.poll() is None
            program.send_signal(signal.SIGINT)
            assert (program.wait(10), program.communicate()[1]) == (-signal.SIGINT, b"")
            assert "atexit" not in Path(folder, "notes").read_text()
        finally:
            program.kill()
            program.wait()
            os.close(ours)
            os.close(theirs)


def test_output_that_nobody_reads_gives_the_status_python_gives() -> None:
    ours, theirs = os.pipe()
    os.close(ours)
    try:
        ended, without = together(*({"stdout": theirs, "nobody reads": True, "special": special} for special in ("", "no thread")))
    finally:
        os.close(theirs)
    assert (ended.status, ended.err, ended.notes) == (120, "", {"os._exit": [1]})
    assert without.status == 120 and "atexit" in without.notes


def test_a_program_that_calls_cantus_is_not_ended() -> None:
    """Held for ever, so a thread that is no daemon shows here as a program that does not end."""
    cases = [{"begin": begin, "app": status} for begin in ("main(arguments)", "main()", "run_tui", "client") for status in (0, 1)]
    for case, ended in zip(cases, together(*cases), strict=True):
        assert (ended.status, ended.out, ended.err) == (7, "", ""), case
        assert ended.notes["next line"] == [case["app"], 1], case
        assert ended.notes["atexit"] == [1, True, [], []] and "os._exit" not in ended.notes, case


def test_the_command_can_run_in_another_thread() -> None:
    """There SIGINT cannot be ignored, and need not be."""
    assert held("script in a thread", app=1) == (1, "", "", {"os._exit": [1]})


def test_other_ways_through_the_command_end_as_before() -> None:
    cases = [({"argv": ["--help"]}, 0), ({"argv": ["tui", "--help"]}, 0), ({"argv": ["tui", "--colour"]}, 2), ({"special": "no textual"}, 1)]
    for (case, status), ended in zip(cases, together(*(case for case, _ in cases)), strict=True):
        assert (ended.status, ended.notes) == (status, {"atexit": [0, True, [], []]}), case
        assert "Traceback" not in ended.err, case


if __name__ == "__main__":
    try:
        _helper(*sys.argv[1:])
    except BaseException:
        Path(sys.argv[1]).write_text(json.dumps({"failed": traceback.format_exc()}))
