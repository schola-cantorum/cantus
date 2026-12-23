"""How long a digit key waits in the installed `cantus tui` when a server sends the slowest answer known ("D").

usage: python keys.py <environment with cantus> <poll|r> <columns>x<lines> <presses>

poll: `3` right after an automatic refresh got its /introspection. r: `r` between two of them, and `3` 20 ms later. Counted is the time
until the Permissions tab is on the screen of tmux. Each run waits up to five minutes for a quiet machine: a load of the last minute below
2.5 and a loop of additions that takes less than 0.1 s. It prints both, before and after, so that a run on a busy machine shows itself.

D: Sessions, Tools and Queue with 1000 rows of 49 wide characters in words of three, all different; Permissions, Dataflow and the trace with
values of 480 of them, 50,000 for each pane; the rest of each MiB is `{}`, which is hidden but parsed. The cursor is on row 3, the Inspector
in front.
"""

import http.server
import itertools
import json
import os
import random
import statistics
import subprocess
import sys
import threading
import time

ENV, WHEN, SIZE, PRESSES = sys.argv[1], sys.argv[2], sys.argv[3], int(sys.argv[4])
WIDE = [chr(c) for a, b in ((0x3400, 0x4DC0), (0x4E00, 0x9FFF), (0xAC00, 0xD7A4), (0x17000, 0x187F0)) for c in range(a, b)]
MOST = 1_000_000


def words(pick, length):
    return "".join("".join(pick.choices(WIDE, k=3)) + " " for _ in range(length // 4 + 1))[:length]


def filled(body, items):
    """The body as JSON, with as many `{}` in ``items`` as fit."""
    size = len(json.dumps(body, ensure_ascii=False, separators=(",", ":")).encode())
    items.extend([{}] * ((MOST - size) // 3 - 1))
    return json.dumps(body, ensure_ascii=False, separators=(",", ":")).encode()


def snapshot(seed):
    pick = random.Random(seed)
    nodes = [{"id": words(pick, 240), "kind": words(pick, 237)} for _ in range(105)]
    return filled(
        {
            "sessions": [
                {"id": f"r{i:03}", "source": words(pick, 15), "status": words(pick, 15), "started_at": words(pick, 14), "event_count": 1}
                for i in range(1001)
            ],
            "tools": [{"name": words(pick, 24), "description": words(pick, 24)} for _ in range(1001)],
            "queues": [{"channel": words(pick, 24), "kind": words(pick, 24), "depth": 1} for _ in range(1001)],
            "permissions": {"gated_routes": [words(pick, 480) for _ in range(105)]},
            "dataflow": {"nodes": nodes},
        },
        nodes,
    )


def trace(seed):
    pick = random.Random(seed)
    steps = [{"index": i, "summary": words(pick, 480)} for i in range(105)]
    return filled({"steps": steps}, steps)


SNAPSHOTS, TRACES = [snapshot(i) for i in range(5)], [trace(i + 10) for i in range(7)]
turn, turns, polls = itertools.count(), itertools.count(), []


class Handler(http.server.BaseHTTPRequestHandler):
    protocol_version = "HTTP/1.1"

    def log_message(self, *args):
        pass

    def do_GET(self):
        if self.path == "/health":
            body = b'{"cantus_version": "0"}'
        elif self.path == "/introspection":
            body = SNAPSHOTS[next(turn) % len(SNAPSHOTS)]
        else:
            body = TRACES[next(turns) % len(TRACES)]
        self.send_response(200)
        self.send_header("content-length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)
        if self.path == "/introspection":
            polls.append(time.time())


def additions():
    begun, x = time.perf_counter(), 0
    for i in range(3_000_000):
        x += i
    return time.perf_counter() - begun


def quiet():
    for _ in range(60):
        if os.getloadavg()[0] < 2.5 and additions() < 0.1:
            return
        time.sleep(5)


def machine():
    return "load {:.1f} {:.1f} {:.1f}, additions {:.3f} s".format(*os.getloadavg(), additions())


def tmux(*line):
    return subprocess.run(["tmux", "-L", f"keys{port}", *line], capture_output=True, text=True).stdout


def until(shown, within=30):
    begun = time.time()
    while time.time() - begun < within:
        if ("auth_mode" in tmux("capture-pane", "-p")) is shown:
            return time.time() - begun
    raise SystemExit("the tab did not change")


server = http.server.ThreadingHTTPServer(("127.0.0.1", 0), Handler)
port = server.server_address[1]
threading.Thread(target=server.serve_forever, daemon=True).start()
quiet()
before = machine()
columns, lines = SIZE.split("x")
command = f"TERM=screen-256color COLORTERM=truecolor exec {ENV}/bin/cantus tui --url http://127.0.0.1:{port}"
tmux("-f", "/dev/null", "new-session", "-d", "-x", columns, "-y", lines, command)
try:
    while len(polls) < 2:
        time.sleep(0.05)
    time.sleep(1.2)
    tmux("send-keys", "Tab")
    for _ in range(3):
        time.sleep(0.5)
        tmux("send-keys", "Down")
    time.sleep(0.5)
    tmux("send-keys", "5")
    time.sleep(1.5)
    waits = []
    for _ in range(PRESSES):
        seen = len(polls)
        while len(polls) == seen:
            time.sleep(0.002)
        if WHEN == "r":
            time.sleep(1)
            tmux("send-keys", "r")
        time.sleep(0.02)
        tmux("send-keys", "3")
        waits.append(until(True))
        time.sleep(0.3)
        tmux("send-keys", "5")
        until(False)
    after = machine()
finally:
    tmux("kill-server")
ordered = sorted(waits)
over = sum(w > 1 for w in waits)
print(f"{WHEN:4} {SIZE:7} {ordered[0]:.2f} / {statistics.median(waits):.2f} / {ordered[-1]:.2f}  over 1 s: {over} of {PRESSES}  | {before} -> {after}")
print("    ", " ".join(f"{w:.2f}" for w in waits))
