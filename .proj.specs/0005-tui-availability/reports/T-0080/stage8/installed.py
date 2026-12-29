"""T-0080, stage 8: how the installed `cantus tui` ends, in a pseudo-terminal or in a real Windows console.

usage, from the repository root: python installed.py <python of the build's environment> <wheel> <commit> after|before [--many N]

`after` expects the hard end, `before` (the control, the wheel of 2580608) Python's own. The server and the terminal are those of
tests/tui/test_leaving.py. The program is the environment's own `cantus` script, or `python -m cantus`, started outside the checkout and
without PYTHONPATH. Keep the path of the environment under 100 characters: for a longer one the installer starts the script through `sh`, which on
macOS takes the terminal with it when it ends. A `sitecustomize` in that environment (NOTES) notes what happens; for a crash it replaces one action of the app.
"""

import collections
import hashlib
import json
import os
import pathlib
import platform
import signal
import socket
import subprocess
import sys
import tempfile
import threading
import time

ROOT = pathlib.Path(__file__).resolve().parents[5]
sys.path.insert(0, str(ROOT))
from tests.tui import loopback  # noqa: E402
from tests.tui import test_leaving as leaving  # noqa: E402

WINDOWS = sys.platform == "win32"
NOTES = '''
import os
folder = os.environ.get("T0080_FOLDER")
if folder:
    import atexit, ssl, sys, threading

    def note(name, text):
        with open(os.path.join(folder, name), "w", encoding="utf-8") as file:
            file.write(text)

    def ending(way):
        cantus = sys.modules.get("cantus")
        note("file", str(cantus and cantus.__file__))
        note("end", f"{way} {sum(thread.name == 'cantus-tui-tls' for thread in threading.enumerate())}")

    def _exit(status, real=os._exit):
        ending("os._exit")
        real(status)

    def kill(pid, number, real=os.kill):
        if pid == os.getpid():
            ending("signal")
        real(pid, number)

    def begun():
        if os.environ.get("T0080_CRASH"):
            def action_show_tab(self, tab):
                raise RuntimeError("made by the test")
            sys.modules["cantus.tui.app"].CantusTUI.action_show_tab = action_show_tab
        note("begun", "")

    def do_handshake(self, real=ssl.SSLObject.do_handshake, calls=[]):
        calls.append(1)
        if len(calls) == 2:  # the first call only makes the greeting
            begun()
        return real(self)

    note("loaded", str(os.getpid()))
    atexit.register(ending, "atexit")
    os._exit, os.kill, ssl.SSLObject.do_handshake = _exit, kill, do_handshake
    if os.environ.get("T0080_HTTP"):
        timer = threading.Timer(2.0, begun)
        timer.daemon = True
        timer.start()
'''


class Folders:
    def mktemp(self, name):
        return pathlib.Path(tempfile.mkdtemp(prefix=name))


class Interrupts:
    """In place of a key: SIGINT to the program, once OpenSSL is at work."""

    def __init__(self, folder):
        self.folder = folder

    def exists(self):
        if (self.folder / "begun").exists():
            os.kill(int((self.folder / "loaded").read_text()), signal.SIGINT)
            return True
        return False


def in_console(told, key, begun, screen, *command):
    """Windows, inside the new console: run the program as the test does, then read what the console shows."""
    import ctypes
    from ctypes import wintypes

    leaving._helper(told, key, begun, *command)
    kernel = ctypes.WinDLL("kernel32", use_last_error=True)

    class Info(ctypes.Structure):
        _fields_ = [("size", wintypes._COORD), ("cursor", wintypes._COORD), ("attributes", wintypes.WORD), ("window", wintypes.SMALL_RECT), ("most", wintypes._COORD)]

    kernel.CreateFileW.restype = wintypes.HANDLE
    kernel.ReadConsoleOutputCharacterW.argtypes = [wintypes.HANDLE, wintypes.LPWSTR, wintypes.DWORD, wintypes._COORD, ctypes.POINTER(wintypes.DWORD)]
    handle = wintypes.HANDLE(kernel.CreateFileW("CONOUT$", 0xC0000000, 3, None, 3, 0, None))
    info = Info()
    if not kernel.GetConsoleScreenBufferInfo(handle, ctypes.byref(info)):
        raise ctypes.WinError(ctypes.get_last_error())
    lines = []
    for row in range(info.cursor.Y + 1):
        text, read = ctypes.create_unicode_buffer(info.size.X + 1), wintypes.DWORD()
        if not kernel.ReadConsoleOutputCharacterW(handle, text, info.size.X, wintypes._COORD(0, row), ctypes.byref(read)):
            raise ctypes.WinError(ctypes.get_last_error())
        lines.append(text.value.rstrip())
    pathlib.Path(screen).write_text("\n".join(lines), encoding="utf-8")


def one(command, how, folder):
    kept = {k: v for k, v in os.environ.items() if "PROXY" not in k.upper() and not k.startswith(("CANTUS_", "PYTHON"))}
    kept |= {"T0080_FOLDER": str(folder), "TERM": "xterm-256color", "NO_COLOR": "1", "T0080_CRASH": "1" if how == "crash" else "", "T0080_HTTP": "1" if how == "http" else ""}
    key = {"crash": "2", "SIGINT": ""}.get(how, "q")
    if not WINDOWS:
        leaving.environment = lambda: kept
        result = leaving.in_a_pseudo_terminal(command, key, Interrupts(folder) if how == "SIGINT" else folder / "begun")
        printed = str(result.pop("rest"))
    else:
        arguments = [sys.executable, __file__, "--console", str(folder / "told"), key, str(folder / "begun"), str(folder / "screen"), *command]
        subprocess.run(arguments, env=kept, creationflags=subprocess.CREATE_NEW_CONSOLE, timeout=120)
        result = json.loads((folder / "told").read_text())
        assert "failed" not in result, result["failed"]
        printed = (folder / "screen").read_text(encoding="utf-8")
    notes = {name: (folder / name).read_text(encoding="utf-8") if (folder / name).exists() else "" for name in ("loaded", "end", "file")}
    return result, printed, notes


def main():
    python, wheel, commit, build = pathlib.Path(sys.argv[1]).absolute(), pathlib.Path(sys.argv[2]), sys.argv[3], sys.argv[4]
    outside = pathlib.Path(tempfile.mkdtemp()).resolve()
    site = subprocess.run([python, "-c", "import sysconfig; print(sysconfig.get_path('purelib'))"], capture_output=True, text=True, cwd=outside, check=True).stdout.strip()
    pathlib.Path(site, "sitecustomize.py").write_text(NOTES, encoding="utf-8")
    env = python.parent.parent
    print(f"commit {commit}, {wheel.name} sha256 {hashlib.sha256(wheel.read_bytes()).hexdigest()}, {platform.platform()} {platform.machine()}")
    print(subprocess.run([python, "-c", "import ssl, sys, textual; print('Python', sys.version.split()[0], ssl.OPENSSL_VERSION, 'textual', textual.__version__)"],
                         capture_output=True, text=True, cwd=outside, check=True).stdout.strip(), flush=True)  # fmt: skip
    os.chdir(outside)
    costly = leaving.url.__wrapped__(Folders())
    costly_url = next(costly)
    script, module = [str(python.parent / ("cantus.exe" if WINDOWS else "cantus"))], [str(python), "-m", "cantus"]
    if "--many" in sys.argv:
        wanted, seen, tried, bad = int(sys.argv[sys.argv.index("--many") + 1]), collections.Counter(), 0, 0
        while seen["valid"] < wanted and tried < 2 * wanted:
            tried += 1
            result, printed, notes = one([*script, "tui", "--url", costly_url], "q", Folders().mktemp("t"))
            seen["valid"] += notes["end"].endswith(" 1")
            seen[f"status {result['status']}, {notes['end']}"] += 1
            bad += result["status"] != 0 or bool(printed.strip()) or not result["settings"] or not result["screen"]
        print(f"{tried} exits, {seen['valid']} with OpenSSL at work when the command decided, {bad} not clean: {dict(seen)}")
        return bad or seen["valid"] < wanted

    # the usual server: an ordinary certificate; and plain http
    public, context = loopback.certificate(Folders().mktemp("usual"))
    listener = socket.create_server(("127.0.0.1", 0), backlog=16)

    def answer(tls):
        def serve(raw):
            try:
                with (context.wrap_socket(raw, server_side=True) if tls else raw) as peer:
                    peer.recv(65536)
                    peer.sendall(leaving.OK)
            except OSError:
                pass

        return serve

    def accept(source, serve):
        while True:
            threading.Thread(target=serve, args=[source.accept()[0]], daemon=True).start()

    plain = socket.create_server(("127.0.0.1", 0), backlog=16)
    for source, tls in ((listener, True), (plain, False)):
        threading.Thread(target=accept, args=(source, answer(tls)), daemon=True).start()
    costly_certificate = os.environ["SSL_CERT_FILE"]
    failed = 0
    ways = ["q", "crash", *([] if WINDOWS else ["SIGINT"]), "usual", "http"]
    for how in ways:
        port = {"usual": listener, "http": plain}.get(how)
        url = costly_url if port is None else f"{'https' if how == 'usual' else 'http'}://localhost:{port.getsockname()[1]}"
        os.environ["SSL_CERT_FILE"] = str(public) if how == "usual" else costly_certificate
        for number in range(5 if port is None else 2):
            command = module if number % 2 else script
            folder = Folders().mktemp("t")
            begun = time.monotonic()
            result, printed, notes = one([*command, "tui", "--url", url], how, folder)
            minus = how == "SIGINT" and sys.version_info < (3, 11)
            status = {"crash": 1, "SIGINT": -signal.SIGINT if minus else 0}.get(how, 0)
            tracebacks = printed.count("Traceback (most recent call last)")
            wanted_end = "atexit 0" if port is not None else "atexit 1" if build == "before" else "signal 1" if minus else "os._exit 1"
            good = (result["status"], result["settings"], result.get("screen", True), notes["end"], tracebacks) == (status, True, True, wanted_end, int(how == "crash" or minus))
            good = good and bool(notes["loaded"]) and pathlib.Path(notes["file"]).resolve().is_relative_to(env.resolve()) and (tracebacks > 0 or not printed.strip())
            good = good and (how != "crash" or "made by the test" in printed) and "Fatal Python error" not in printed and "Exception ignored" not in printed
            failed += not good
            print(f"{'ok  ' if good else 'FAIL'} {how:6} {'python -m cantus' if number % 2 else 'cantus':16} status {result['status']}, {result['seconds']:.2f} s after the key, "
                  f"terminal as before {result['settings'] and result.get('screen', True)}, end: {notes['end']}, tracebacks {tracebacks}, "
                  f"cantus {notes['file'].replace(str(env), '<env>')}, whole run {time.monotonic() - begun:.1f} s", flush=True)
            if not good:
                print("     printed:", repr(printed[-1500:]))
    costly.close()
    return failed


if __name__ == "__main__":
    if "--console" in sys.argv[1:2]:
        try:
            in_console(*sys.argv[2:])
        except BaseException:
            import traceback

            pathlib.Path(sys.argv[2]).write_text(json.dumps({"failed": traceback.format_exc()}))
    else:
        sys.exit(bool(main()))
