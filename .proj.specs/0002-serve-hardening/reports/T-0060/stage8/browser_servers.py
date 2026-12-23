"""browser_servers.py <outdir> <name=venv>...: a real `cantus serve` (auth bearer, root mount) per build and one page
server, each on a free port. Prints the pages to open, runs until stdin closes, then stops all of them by pid."""

import os
import socket
import subprocess
import sys
import time
from pathlib import Path

here, out = Path(__file__).parent, Path(sys.argv[1])


def free():
    with socket.socket() as s:
        s.bind(("127.0.0.1", 0))
        return s.getsockname()[1]


def wait(port):
    for _ in range(150):
        try:
            socket.create_connection(("127.0.0.1", port), 0.2).close()
            return
        except OSError:
            time.sleep(0.1)
    raise SystemExit(f"nothing listens on {port}")


started = []
page = free()
started.append(
    subprocess.Popen(
        [
            sys.executable,
            "-I",
            "-m",
            "http.server",
            str(page),
            "--bind",
            "127.0.0.1",
            "--directory",
            here / "page",
        ],
        stderr=subprocess.DEVNULL,
    )
)
wait(page)
for item in sys.argv[2:]:
    name, venv = item.split("=", 1)
    port = free()
    work = out / f"browser-{name}"
    work.mkdir(parents=True, exist_ok=True)
    (work / "ran.txt").write_text("")
    log = (work / "server.log").open("w")
    started.append(
        subprocess.Popen(
            [
                f"{venv}/bin/cantus",
                "serve",
                "--port",
                str(port),
                "--auth-mode",
                "bearer",
                "--registry-import",
                "k1reg:registry",
                "--channels",
                "k1reg:line",
                "k1reg:student",
            ],
            cwd=work,
            stdout=log,
            stderr=log,
            env={
                "PATH": f"{venv}/bin:/usr/bin:/bin",
                "HOME": os.environ["HOME"],
                "PYTHONPATH": str(here),
                "CANTUS_SERVE_BEARER_TOKEN": "t0k",
            },
        )
    )
    wait(port)
    print(
        f"{name} pid={started[-1].pid} http://localhost:{page}/attacker.html#{port}",
        flush=True,
    )
try:
    while not (out / "stop").exists():
        time.sleep(0.3)
finally:
    for p in started:
        p.terminate()
        p.wait(10)
    print("stopped", [p.pid for p in started], flush=True)
