"""T-0080: how long OpenSSL goes on after `main()` has returned, when `q` is pressed at a random moment of the costly call.

usage, from the repository root: python left_over.py <exits for each size> [bits ...]     Windows too, there in new consoles
"""

import collections
import pathlib
import platform
import random
import ssl
import sys
import tempfile

sys.path.insert(0, str(pathlib.Path.cwd()))
from tests.tui import test_leaving as leaving  # noqa: E402

SPAN = {2048: 0.01, 4096: 0.04, 8192: 0.25, 10_000: 0.0}  # about how long the call takes; for the last one the key comes at once, as in the test
NOTE = """
import time
status = main(["tui", "--url", url])
returned = time.monotonic()
at_work = [thread for thread in threading.enumerate() if thread.name == "cantus-tui-tls"]
for thread in at_work:
    thread.join()
with open(os.path.join(folder, "left"), "w") as file:
    file.write(str(time.monotonic() - returned if at_work else 0.0))
sys.exit(status)
"""
END, BEGUN = 'sys.exit(main(["tui", "--url", url]))\n', 'open(os.path.join(folder, "begun"), "w").close()'
assert END in leaving.PROGRAM and BEGUN in leaving.PROGRAM
real = leaving.loopback.only_dhe


class Folders:
    def mktemp(self, name):
        return pathlib.Path(tempfile.mkdtemp(prefix=name))


run = leaving.in_a_new_console if sys.platform == "win32" else leaving.in_a_pseudo_terminal
print(platform.platform(), platform.machine(), "Python", sys.version.split()[0], ssl.OPENSSL_VERSION, flush=True)
for bits in map(int, sys.argv[2:] or SPAN):
    leaving.loopback.only_dhe = lambda folder, bits, size=bits: real(folder, bits=size)
    server = leaving.url.__wrapped__(Folders())
    url, left, statuses = next(server), [], collections.Counter()
    for _ in range(int(sys.argv[1])):
        delay = random.uniform(0, SPAN[bits])
        program = leaving.PROGRAM.replace(END, NOTE).replace(BEGUN, f"threading.Timer({delay}, lambda: {BEGUN}).start()")
        with tempfile.TemporaryDirectory() as folder:
            result = run([sys.executable, "-c", program, folder, "q", url], "q", pathlib.Path(folder, "begun"))
            left.append(float(pathlib.Path(folder, "left").read_text()))
        statuses[result["status"]] += 1
    server.close()
    left.sort()
    over = {wait: sum(value > wait for value in left) for wait in (0, 0.05, 0.1, 0.2)}
    print(f"{bits:6} bits: still at work after a wait of 0 / 0.05 / 0.1 / 0.2 s: {' / '.join(map(str, over.values()))} of {len(left)}; "
          f"left over: least {left[0]:.2f}, median {left[len(left) // 2]:.2f}, most {left[-1]:.2f} s; status {dict(statuses)}", flush=True)
