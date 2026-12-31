"""A finished run whose steps are on the screen, while an honest Tool holds `cantus serve` for a while (J10).

usage: <env>/bin/python -I slow_tool.py <label> <seconds> [first]

Which build keeps the steps, and which needs a key afterwards? With `first` the user moves to another finished run while the Tool
runs, so the steps of that one were never there. Uses the terminal and the server of `reports/close-out/chains.py`.
"""

import importlib.util
import pathlib
import sys
import threading
import time

LABEL, SECONDS, LATE = sys.argv[1], float(sys.argv[2]), sys.argv[3:] == ["first"]
CLOSE_OUT = pathlib.Path(__file__).resolve().parents[2] / "close-out" / "chains.py"
sys.argv = [str(CLOSE_OUT), LABEL]
spec = importlib.util.spec_from_file_location("chains", CLOSE_OUT)
chains = importlib.util.module_from_spec(spec)
spec.loader.exec_module(chains)


def inspector(terminal):
    body = [line.strip("│╰╯─ ") for line in terminal.screen().splitlines()]
    at = next((i for i, line in enumerate(body) if line.startswith("run ")), None)
    return "nothing" if at is None else " / ".join(line for line in body[at:at + 6] if line)[:170]


print(f"== a Tool of {SECONDS:g} s; the user {'moves to another finished run meanwhile' if LATE else 'stays on a finished run whose steps are shown'}")
port = chains.free()
with chains.serve(port):
    for _ in range(2):
        chains.ask(port, "/tools/add", {"a": 1, "b": 2})
    terminal = chains.Terminal("--url", f"http://127.0.0.1:{port}", "--auth-mode", "bearer", env=chains.AUTH)
    try:
        terminal.until("completed", 15)
        if LATE:
            terminal.press("Tab")
        else:
            terminal.press("5")
        time.sleep(1)
        begun = time.monotonic()
        chains.say(f"{0:4.1f} s", inspector(terminal))
        answered = []

        def call():
            at = time.monotonic()
            answered.append((*chains.ask(port, "/tools/slow", {"seconds": SECONDS}, seconds=SECONDS + 30), time.monotonic() - at))

        slow = threading.Thread(target=call)
        slow.start()
        if LATE:
            time.sleep(0.5)
            terminal.press("Down", "5")
        last = None
        while time.monotonic() - begun < SECONDS + 8:
            now = inspector(terminal)
            if now != last:
                chains.say(f"{time.monotonic() - begun:4.1f} s", now)
            last = now
            time.sleep(0.2)
        slow.join()
        if not (answered and answered[0][0] == 200 and answered[0][1] == {"result": "done"} and answered[0][2] >= SECONDS):
            raise SystemExit(f"the Tool did not run as it should: {answered}")
        chains.say(f"the Tool answered 200 after {answered[0][2]:.1f} s")
        print("  Enter on the Inspector:")
        terminal.press("Enter")
        time.sleep(1.5)
        chains.say(inspector(terminal))
    finally:
        terminal.close()
