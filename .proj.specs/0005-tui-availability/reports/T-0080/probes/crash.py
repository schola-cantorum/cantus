"""T-0080: end `cantus tui` while OpenSSL is at work, until it crashes or a number of valid exits is reached. POSIX.

usage, from the repository root: python crash.py <valid exits> plain|edge [folder of the core files]

An exit is valid when the TLS thread was alive at Python's atexit, or when the program crashed. `plain` presses `q` when CI does, as soon as
the costly part begins. `edge` moves the key, so that the work ends about when the program does: later after a valid exit, earlier after another.
"""

import collections
import pathlib
import platform
import signal
import ssl
import subprocess
import sys
import tempfile
import time

ROOT = pathlib.Path.cwd()
sys.path.insert(0, str(ROOT))
from tests.tui import test_leaving as leaving  # noqa: E402

COARSE, FINE = 0.1, 0.02  # seconds; the second once the edge was met


class Folders:
    def mktemp(self, name):
        return pathlib.Path(tempfile.mkdtemp(prefix=name))


class Later:
    """A path that exists only some time after its file does."""

    def __init__(self, path, delay):
        self.path, self.delay, self.seen = path, delay, None

    def exists(self):
        if self.seen is None and self.path.exists():
            self.seen = time.monotonic()
        return self.seen is not None and time.monotonic() - self.seen >= self.delay


def backtrace(cores):
    for core in sorted(pathlib.Path(cores).glob("core*")):
        print(f"--- {core.name}", flush=True)
        command = ["gdb", "-batch", "-ex", "info threads", "-ex", "thread apply all bt 40", "-ex", "info sharedlibrary", sys.executable, str(core)]
        subprocess.run(command, stdin=subprocess.DEVNULL, check=False)
        core.unlink()


def main():
    wanted, how, cores = int(sys.argv[1]), sys.argv[2], sys.argv[3] if len(sys.argv) > 3 else None
    print(platform.platform(), platform.machine(), "Python", sys.version.split()[0], ssl.OPENSSL_VERSION, how, flush=True)
    server = leaving.url.__wrapped__(Folders())
    url = next(server)
    counted, delay, step, crashed, tried = collections.Counter(), 0.0, COARSE, 0, 0
    while counted["valid"] < wanted and tried < 4 * wanted:
        tried += 1
        with tempfile.TemporaryDirectory() as name:
            folder = pathlib.Path(name)
            result = leaving.in_a_pseudo_terminal([sys.executable, "-c", leaving.PROGRAM, name, "q", url], "q", Later(folder / "begun", delay))
            alive = (folder / "end").read_text() if (folder / "end").exists() else "no note"
            fatal = (folder / "fatal").read_text()
        status = result["status"]
        valid = alive == "1" or status not in (0,)
        counted["valid"] += valid
        counted[f"status {status}, thread {alive}"] += 1
        if status or fatal or str(result["rest"]).strip():
            crashed += 1
            named = signal.Signals(-status).name if status < 0 else status
            print(f"exit {tried}: {named}, key {delay:.2f} s after the beginning, {result['seconds']:.2f} s after the key, thread {alive}, "
                  f"terminal as before {result['settings'] and result['screen']}, faulthandler {fatal!r}, printed {result['rest']!r}", flush=True)
            if cores:
                backtrace(cores)
        if how == "edge":
            step = step if alive == "1" else FINE
            delay = delay + step if alive == "1" else max(0.0, delay - step)
    print(f"{tried} exits, {counted['valid']} valid, {crashed} not clean, last delay {delay:.2f} s: {dict(counted)}")
    server.close()


main()
