"""T-0080: what Python says about a living daemon thread after a real SIGINT during `join()`. POSIX; run it in the foreground.

usage: python interrupted_join.py
"""

import os
import signal
import sys
import threading
import time


def seen(thread):
    return f"is_alive {thread.is_alive()}, in enumerate() {thread in threading.enumerate()}"


def interrupted(handler):
    """Join for 0.3 s a thread that a call holds, with SIGINT after 0.1 s."""
    signal.signal(signal.SIGINT, handler)
    let_go, beats = threading.Event(), []
    thread = threading.Thread(target=lambda: [beats.append(1) for _ in iter(lambda: let_go.wait(0.01), True)], daemon=True)
    thread.start()
    threading.Timer(0.1, os.kill, (os.getpid(), signal.SIGINT)).start()
    begun, raised = time.monotonic(), "nothing"
    try:
        thread.join(0.3)
    except KeyboardInterrupt:
        raised = "KeyboardInterrupt"
    took, after = time.monotonic() - begun, seen(thread)
    before = len(beats)
    time.sleep(0.1)
    working = len(beats) > before
    begun = time.monotonic()
    thread.join(0.2)
    again = time.monotonic() - begun
    print(f"  raised {raised} after {took:.2f} s; {after}; still working {working}; a second join(0.2) took {again:.2f} s; ", end="")
    let_go.set()
    time.sleep(0.1)
    print(f"let go: {seen(thread)}", flush=True)


print(sys.platform, sys.version.split()[0])
for name, handler in (("Python's handler", signal.default_int_handler), ("SIG_IGN", signal.SIG_IGN)):
    print(" ", name)
    interrupted(handler)
