"""T-0080: how the real program ends today and with a throwaway prototype of the fix, while OpenSSL is at work. POSIX.

usage, from the repository root: python ways_out.py     (each case once; a second each)
"""

import os
import pathlib
import signal
import ssl
import subprocess
import sys
import tempfile
import threading

sys.path.insert(0, str(pathlib.Path.cwd()))
from tests.tui import test_leaving as leaving  # noqa: E402

BEFORE = "sys.exit(main(["
PROTOTYPE = """
def leave(status, wait=0.2):
    import time
    until = time.monotonic() + wait
    for thread in threading.enumerate():
        if thread.name == "cantus-tui-tls":
            thread.join(max(0.0, until - time.monotonic()))
    if any(thread.name == "cantus-tui-tls" for thread in threading.enumerate()):
        for stream in (sys.stdout, sys.stderr):
            try:
                stream.flush()
            except (AttributeError, OSError, ValueError):
                pass
        os._exit(status)
    sys.exit(status)
leave(main(["""
assert BEFORE in leaving.PROGRAM


class Folders:
    def mktemp(self, name):
        return pathlib.Path(tempfile.mkdtemp(prefix=name))


class Interrupts:
    """In place of the key: SIGINT to the program, once the work has begun."""

    def __init__(self, path, folder):
        self.path, self.folder = path, folder

    def exists(self):
        if self.path.exists():
            found = subprocess.run(["pgrep", "-f", self.folder], capture_output=True, text=True).stdout.split()
            for pid in found:
                if int(pid) != os.getpid():
                    os.kill(int(pid), signal.SIGINT)
            return True
        return False


print(sys.platform, sys.version.split()[0], ssl.OPENSSL_VERSION)
server = leaving.url.__wrapped__(Folders())
url = next(server)
for name, program in (("today", leaving.PROGRAM), ("prototype", leaving.PROGRAM.replace(BEFORE, PROTOTYPE))):
    for how, key in (("q", "q"), ("crash", "2"), ("SIGINT", "")):
        folder = tempfile.mkdtemp()
        begun = pathlib.Path(folder, "begun")
        gate = Interrupts(begun, folder) if how == "SIGINT" else begun
        result = leaving.in_a_pseudo_terminal([sys.executable, "-c", program, folder, how, url], key, gate)
        end = pathlib.Path(folder, "end")
        rest = str(result["rest"])
        print(f"{name:9} {how:6} status {result['status']}, {result['seconds']:.2f} s, terminal as before {result['settings'] and result['screen']}, "
              f"atexit {'ran, threads alive ' + end.read_text() if end.exists() else 'did not run'}, tracebacks {rest.count('Traceback (most recent call last)')}, "
              f"last line {rest.strip().splitlines()[-1:] or 'none'}", flush=True)
server.close()
assert threading.active_count()
