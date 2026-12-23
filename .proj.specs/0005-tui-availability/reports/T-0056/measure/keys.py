"""How long digit keys wait in the installed `cantus tui` when a server sends the slowest answer known ("D").

usage: python keys.py <environment with cantus> <poll|r> <columns>x<lines> <pairs of presses>

poll: `3` right after an automatic refresh got its /introspection. r: `r` 1 s after that, and `3` 20 ms later. Then `5`, back to the Inspector.
Each is timed from just before tmux sends it until the other tab is on the screen, 30 s at most. An `r` for which the server gets no
/introspection of its own does not count, and is tried again; how many there were is printed.

The run begins when the machine is quiet: a load of the last minute below 2.5, and 3 million additions in less than 0.1 s (CPython 3.13 on
an Apple M1 takes 0.08 s). After five minutes without that it gives up. At the end only the additions are looked at, because this script and
the TUI raise the load themselves. Exit status: 0 no press over 1 s, 1 some were, 2 the machine was not quiet, or the run broke off.

D: Sessions, Tools and Queue with 1000 rows of 49 characters, mostly wide ones in words of three, all different, and one row more;
Permissions, Dataflow and the trace with values of 480 of them, over 50,000 for each pane; the rest of each body of 1,000,000 bytes is `{}`,
which is hidden but parsed. The cursor is on row 3, the Inspector in front.
"""

import datetime
import hashlib
import http.server
import itertools
import json
import os
import pathlib
import platform
import random
import signal
import statistics
import subprocess
import sys
import threading
import time

ENV, WHEN, SIZE, PAIRS = sys.argv[1], sys.argv[2], sys.argv[3], int(sys.argv[4])
WIDE = [chr(c) for a, b in ((0x3400, 0x4DC0), (0x4E00, 0x9FFF), (0xAC00, 0xD7A4), (0x17000, 0x187F0)) for c in range(a, b)]
MOST, LONGEST = 1_000_000, 30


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
turn, turns = itertools.count(), itertools.count()
asked, answered = [], []  # when /introspection was


class Handler(http.server.BaseHTTPRequestHandler):
    protocol_version = "HTTP/1.1"

    def log_message(self, *args):
        pass

    def do_GET(self):
        snapshots = self.path == "/introspection"
        if snapshots:
            asked.append(time.time())
            body = SNAPSHOTS[next(turn) % len(SNAPSHOTS)]
        elif self.path == "/health":
            body = b'{"cantus_version": "0"}'
        else:
            body = TRACES[next(turns) % len(TRACES)]
        self.send_response(200)
        self.send_header("content-length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)
        if snapshots:
            answered.append(time.time())


def additions():
    begun, x = time.perf_counter(), 0
    for i in range(3_000_000):
        x += i
    return time.perf_counter() - begun


def leave(status, why):
    print(f"{WHEN:4} {SIZE:7} NO RESULT: {why}; load {os.getloadavg()[0]:.1f}, additions {additions():.3f} s")
    sys.exit(status)


def tmux(*line):
    return subprocess.run(["tmux", "-L", f"keys{port}", *line], capture_output=True, text=True).stdout


def screen():
    shown = tmux("capture-pane", "-p")
    if "Dashboard" not in shown:
        leave(2, "the TUI is not on the screen")
    return shown


def wait_for(condition, why):
    begun = time.time()
    while not condition():
        if time.time() - begun > 60:
            leave(2, why)
        time.sleep(0.002)


def press(key, shown):
    """Seconds until ``shown`` is on the screen."""
    begun = time.time()
    tmux("send-keys", key)
    while time.time() - begun < LONGEST:
        if shown in screen():
            break
    return time.time() - begun


def build():
    ask = "import cantus, importlib.metadata as m; print(cantus.__file__, m.version('textual'), m.version('rich'))"
    file, textual, rich = subprocess.run([f"{ENV}/bin/python", "-I", "-c", ask], capture_output=True, text=True, check=True).stdout.split()
    code = b"".join(p.read_bytes() for p in sorted((pathlib.Path(file).parent / "tui").glob("*.py")))
    return f"cantus/tui sha256 {hashlib.sha256(code).hexdigest()[:16]}, textual {textual}, rich {rich}"


signal.signal(signal.SIGTERM, lambda *_: sys.exit(2))
server = http.server.ThreadingHTTPServer(("127.0.0.1", 0), Handler)
port = server.server_address[1]
threading.Thread(target=server.serve_forever, daemon=True).start()
print(f"# {datetime.datetime.now():%Y-%m-%d %H:%M}, {platform.platform()}, Python {platform.python_version()}; {build()}")
for _ in range(60):
    load, before = os.getloadavg()[0], additions()
    if load < 2.5 and before < 0.1:
        break
    time.sleep(5)
else:
    leave(2, "the machine was not quiet for five minutes")

columns, lines = SIZE.split("x")
command = f"TERM=screen-256color COLORTERM=truecolor exec {ENV}/bin/cantus tui --url http://127.0.0.1:{port}"
tmux("-f", "/dev/null", "new-session", "-d", "-x", columns, "-y", lines, command)
there, back, ignored = [], [], 0
try:
    wait_for(lambda: len(answered) > 1, "the TUI asked for nothing")
    time.sleep(1.2)
    if "Sessions · 1 hidden" not in screen():
        leave(2, "not 1000 rows")
    tmux("send-keys", "Tab")
    for _ in range(3):
        time.sleep(0.5)
        tmux("send-keys", "Down")
    time.sleep(0.5)
    press("5", "run r003")
    time.sleep(1)
    while len(there) < PAIRS and ignored < PAIRS:
        if "run r003" not in screen():
            leave(2, "the cursor is not on row 3, or the Inspector is not in front")
        seen = len(answered)
        wait_for(lambda: len(answered) > seen, "no automatic refresh")
        if WHEN == "r":
            time.sleep(1)
            begun = time.time()
            tmux("send-keys", "r")
        time.sleep(0.02)
        waited = press("3", "auth_mode")
        # The next automatic refresh is 2 s after the last one, so what comes in the first 0.7 s is from `r`.
        if WHEN == "r" and not any(begun <= at < begun + 0.7 for at in asked):
            ignored += 1
        else:
            there.append(waited)
        time.sleep(0.3)
        back.append(press("5", "run r003"))
    after, end = additions(), os.getloadavg()[0]
finally:
    tmux("kill-server")

if len(there) < PAIRS:
    leave(2, f"{ignored} `r` had no refresh of their own")
over = sum(w > 1 for w in there + back)
print(
    f"{WHEN:4} {SIZE:7} `3`: {min(there):.2f} / {statistics.median(there):.2f} / {max(there):.2f}, over 1 s {sum(w > 1 for w in there)} of {len(there)};  "
    f"`5`: {min(back):.2f} / {statistics.median(back):.2f} / {max(back):.2f}, over 1 s {sum(w > 1 for w in back)} of {len(back)};  "
    f"quiet: {'yes' if after < 0.1 else 'NO'} (load {load:.1f} -> {end:.1f}, additions {before:.3f} -> {after:.3f} s)"
    + (f"; {ignored} `r` without a refresh" if WHEN == "r" else "")
)
print("     `3`", " ".join(f"{w:.2f}" for w in there))
print("     `5`", " ".join(f"{w:.2f}" for w in back))
sys.exit(2 if after >= 0.1 else 1 if over else 0)
