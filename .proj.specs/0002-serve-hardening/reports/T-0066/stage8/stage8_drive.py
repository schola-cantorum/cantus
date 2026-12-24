"""T-0066 and T-0067, stage 8: real `cantus serve` processes, one per mode, all at once.

Usage: <this file> <venv> <output file> [<mode> ...]; without a mode, all of them.
"""

import json
import os
import signal
import socket
import subprocess
import sys
import tempfile
import time
import urllib.request

MODES = [
    "healthy",
    "4004",
    "4014",
    "ten-refusals",
    "four-refusals-real-waits",
    "op9-after-READY",
    "op9-true",
    "1100-sessions",
    "large-event",
    "too-large-event",
]
HERE = os.path.dirname(os.path.abspath(__file__))
venv, out = os.path.abspath(sys.argv[1]), os.path.abspath(sys.argv[2])
MODES = sys.argv[3:] or MODES
work = tempfile.mkdtemp()


def get(port, path):
    with urllib.request.urlopen(f"http://127.0.0.1:{port}{path}", timeout=5) as answer:
        return answer.status, answer.read().decode()


runs = []
for mode in MODES:
    with socket.socket() as probe:
        probe.bind(("127.0.0.1", 0))
        port = probe.getsockname()[1]
    env = {
        k: v for k, v in os.environ.items() if not k.startswith(("CANTUS_", "PYTHON"))
    }
    env |= {
        "MODE": mode,
        "REPORT": f"{work}/{mode}.jsonl",
        "PYTHONPATH": HERE,
        "CANTUS_SERVE_AUTH_MODE": "none",
    }
    command = [
        f"{venv}/bin/cantus",
        "serve",
        "--host",
        "127.0.0.1",
        "--port",
        str(port),
    ]
    command += [
        "--registry-import",
        "stage8_bot:registry",
        "--channels",
        "stage8_bot:channel",
    ]
    log = open(f"{work}/{mode}.log", "w")
    runs.append(
        (
            mode,
            port,
            subprocess.Popen(command, cwd=work, env=env, stdout=log, stderr=log),
        )
    )
for _, port, process in runs:
    for _ in range(150):
        assert process.poll() is None, "the server ended"
        try:
            get(port, "/health")
            break
        except OSError:
            time.sleep(0.2)
time.sleep(
    12
)  # real waits: 1 + 2 + 4 + 8 s would be the fifth login; four refusals need 7 s and then 8 s more
time.sleep(5)
with open(out, "w") as result:
    print(
        "command: cantus serve --host 127.0.0.1 --port <free port> --registry-import stage8_bot:registry --channels stage8_bot:channel, auth none",
        file=result,
    )
    for mode, port, process in runs:
        health, snapshot = get(port, "/health"), get(port, "/introspection")
        with open(f"{work}/{mode}.log") as log:
            before = log.read()
        with open(f"{work}/{mode}.jsonl") as report:
            notes = [json.loads(line) for line in report]
        process.send_signal(signal.SIGINT)
        status = process.wait(20)
        with open(f"{work}/{mode}.log") as log:
            after = log.read()[len(before) :]
        start = notes[0]["at"]
        print(
            f"\n== {mode}\n/health {health[0]} {health[1]}  /introspection {snapshot[0]}, {len(snapshot[1])} bytes",
            file=result,
        )
        print(
            "logins at (s): "
            + ", ".join(
                f"{n['number']}:{n['login']} {n['at'] - start:.1f}"
                for n in notes
                if "login" in n
            ),
            file=result,
        )
        arrived = [n for n in notes if "event" in n]
        if "event" in mode:
            print(
                "events that arrived at (s): "
                + (
                    ", ".join(
                        f"{n['at'] - start:.1f} ({n['size']} bytes)" for n in arrived
                    )
                    or "none"
                ),
                file=result,
            )
        print(
            "connect(): "
            + (
                "; ".join(
                    str({k: v for k, v in n.items() if k != "at"})
                    for n in notes
                    if "connect" in n
                )
                or "still running"
            ),
            file=result,
        )
        lines = [
            line
            for line in before.splitlines()
            if line.startswith("Discord")
            or "Traceback" in line
            or line.startswith("OverflowError")
        ]
        print(
            f"terminal, {len(lines)} lines about the bot or an error:",
            *dict.fromkeys(f"  {lines.count(line)} x {line}" for line in lines),
            sep="\n",
            file=result,
        )
        late = [line for line in after.splitlines() if not line.startswith("INFO:")]
        print(
            f"exit status after Ctrl-C: {status}; other lines at shutdown: {late or 'none'}",
            file=result,
        )
        print(
            f"token in the terminal output: {'throwaway-token' in before + after}",
            file=result,
        )
