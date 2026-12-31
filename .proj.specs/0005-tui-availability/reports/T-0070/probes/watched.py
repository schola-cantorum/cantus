"""J16 again: what one run with a very large argument name costs the other clients of `cantus serve`.

usage: <env>/bin/python -I watched.py <label> <case> [case ...]      (a case is one name of CASES)

The successor of the group `trace_load` of `reports/close-out/chains.py`, whose terminal and server it uses. Another client
asks for /health again 20 ms after each answer, from the moment the dashboards start (or the call, when they are open before it), and the time is cut into windows of ten seconds: the
first ones hold the first request of each dashboard, which every build pays. One server at a time, stopped by its pid.
"""

import contextlib
import importlib.util
import pathlib
import subprocess
import sys
import threading
import time

LABEL, NAMES = sys.argv[1], sys.argv[2:]
CLOSE_OUT = pathlib.Path(__file__).resolve().parents[2] / "close-out" / "chains.py"
sys.argv = [str(CLOSE_OUT), LABEL]
spec = importlib.util.spec_from_file_location("chains", CLOSE_OUT)
chains = importlib.util.module_from_spec(spec)
spec.loader.exec_module(chains)

WINDOW, SLOW = 10, 0.05
# megabytes of the name, dashboards, whether that run is the first row, windows
CASES = {
    "50": (50, 3, True, 2), "200": (200, 3, True, 5), "small": (0, 3, True, 1), "second": (50, 3, False, 1),
    "one-50": (50, 1, True, 1), "ten-50": (50, 10, True, 2), "late-200": (200, 3, True, 5),
}
ENTER = {"50", "200"}  # after the measuring one user asks again
LATE = {"late-200"}  # the dashboards are open before the call is made, so they can see the run while it is going


@contextlib.contextmanager
def serve(port):
    """As `chains.serve`, but a server that does not end in 15 s is a result and no failure."""
    server = chains.serve(port)
    process = server.__enter__()
    try:
        yield process
    finally:
        begun = time.monotonic()
        try:
            server.__exit__(None, None, None)
            chains.say(f"server ended {time.monotonic() - begun:.1f} s after SIGTERM")
        except subprocess.TimeoutExpired:
            process.kill()
            process.wait()
            chains.say("server had not ended 15 s after SIGTERM; killed")


def case(name):
    megabytes, dashboards, first, windows = CASES[name]
    print(f"== name of {megabytes} MB (0: `a`), {dashboards} dashboards{' open before the call' if name in LATE else ''}, that run is {'the first row' if first else 'the second row'}")
    port, terminals = chains.free(), []
    with serve(port):
        def call():
            chains.say("the call was answered", chains.ask(port, "/tools/add", {"\x7f" * (megabytes * 1_000_000) or "a": 1}, seconds=60)[0])

        if not first:
            chains.ask(port, "/tools/add", {"a": 1, "b": 2})
        if name not in LATE:
            call()
        try:
            begun = time.monotonic()
            for _ in range(dashboards):
                terminals.append(chains.Terminal("--url", f"http://127.0.0.1:{port}", "--auth-mode", "bearer", env=chains.AUTH))
            for terminal in terminals:
                terminal.press("5")
            if name in LATE:
                for terminal in terminals:
                    terminal.until("no session selected", 15)
                threading.Thread(target=call).start()
                begun = time.monotonic()
            waits, good, bad = [], 0, 0
            while (at := time.monotonic() - begun) < windows * WINDOW:
                try:
                    status = chains.ask(port, "/health", seconds=60)[0]
                except (OSError, IndexError, ValueError):  # no answer, or none that can be read
                    status = None
                good, bad = good + (status == 200), bad + (status != 200)
                waits.append((at, time.monotonic() - begun))
                time.sleep(0.02)
            chains.say(f"/health: {good} answered 200, {bad} did not; an answer that took over {SLOW} s counts as waiting, {sum(end - start > SLOW for start, end in waits)} did")
            chains.say(f"waiting in all {sum(end - start for start, end in waits if end - start > SLOW):.1f} s")
            for number in range(windows):
                low, high = number * WINDOW, (number + 1) * WINDOW
                held = sum(max(0, min(end, high) - max(start, low)) for start, end in waits if end - start > SLOW)
                slowest = max((end - start for start, end in waits if start < high and end > low), default=0)
                chains.say(f"{low:2} to {high} s", f"waiting {held / WINDOW:4.0%}", f"slowest /health in it {slowest:.2f} s")
            for terminal in terminals:
                body = [line.strip("│╰╯─ ") for line in terminal.screen().splitlines()]
                at = next((i for i, line in enumerate(body) if line.startswith("run ")), None)
                chains.say("Inspector", " / ".join(line for line in body[at:at + 5] if line)[:200] if at is not None else "nothing")
                terminal.press("1")
            time.sleep(0.5)
            if name in ENTER:
                time.sleep(3)  # the measuring is over; nobody asks now
                terminals[0].press("5", "Enter")
                chains.say("Enter in the Inspector: `(loading…)` within 1 s", terminals[0].until("(loading", 1))
                chains.say("then the text again", terminals[0].until("not asked", 15))
                terminals[0].press("1")
                terminals[0].until("Sessions", 2)
            chains.say(f"dashboards that say up: {sum('up ·' in t.screen() for t in terminals)}")
        finally:
            for terminal in terminals:
                terminal.close()


for name in NAMES:
    case(name)
