"""Run the installed `cantus serve` of a venv against the S-11 registries. usage: run_s11.py VENV WORKDIR"""

import json
import os
import urllib.error
import secrets
import socket
import subprocess
import sys
import threading
import time
import urllib.request
import shutil
from pathlib import Path

venv, work = Path(sys.argv[1]), Path(sys.argv[2])
here = Path(__file__).resolve().parent
shutil.rmtree(work, ignore_errors=True)
shutil.copytree(here / "reg", work, ignore=shutil.ignore_patterns("__pycache__"))
exe = venv / "bin" / "cantus"


def connects(port):
    with socket.socket() as s:
        s.settimeout(0.2)
        return s.connect_ex(("127.0.0.1", port)) == 0


def free_port():
    with socket.socket() as s:
        s.bind(("127.0.0.1", 0))
        return s.getsockname()[1]


def strays():
    r = subprocess.run(["/usr/bin/pgrep", "-fl", "cantus serve"], capture_output=True, text=True)
    return r.stdout.strip() or "none"


def run(label, module, *extra, auth="bearer"):
    port, token = free_port(), secrets.token_hex(12)
    stamp = work / f"{label}.stamp"
    env = {
        "PATH": f"{venv}/bin:/usr/bin:/bin:/usr/sbin:/sbin",
        "HOME": os.environ["HOME"],
        "PYTHONPATH": str(work),
        "PYTHONDONTWRITEBYTECODE": "1",
        "S11_STAMP": str(stamp),
    }
    if auth == "bearer":
        env["CANTUS_SERVE_BEARER_TOKEN"] = token
    cmd = [
        str(exe),
        "serve",
        "--registry-import",
        f"{module}:registry",
        "--auth-mode",
        auth,
        "--port",
        str(port),
        *extra,
    ]
    print(
        f"\n===== {label}\n$ {' '.join(cmd)}\nport {port} connectable before start: {connects(port)}"
    )
    seen, polls, stop = [], [0], threading.Event()

    def poll():
        while not stop.is_set():
            polls[0] += 1
            if connects(port):
                seen.append(time.time())
            time.sleep(0.005)

    t = threading.Thread(target=poll)
    t.start()
    p = subprocess.Popen(
        cmd, cwd=work, env=env, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True
    )
    deadline = time.time() + 40
    while p.poll() is None and not seen and time.time() < deadline:
        time.sleep(0.02)
    if p.poll() is None:
        lsof = subprocess.run(
            ["/usr/sbin/lsof", "-nP", f"-iTCP:{port}", "-sTCP:LISTEN", "-a", "-p", str(p.pid)],
            capture_output=True,
            text=True,
        ).stdout
        print(f"pid {p.pid} still running; lsof for that pid:\n{lsof}", end="")
        print(
            "GET /health ->",
            urllib.request.urlopen(f"http://127.0.0.1:{port}/health").status
            if auth == "none"
            else get(port, token),
        )
        p.terminate()
        note = " (after SIGTERM by pid)"
    else:
        note = " (exited by itself)"
    out, err = p.communicate(timeout=20)
    stop.set()
    t.join()
    out, err = out.replace(token, "<token>"), err.replace(token, "<token>")
    print(f"pid {p.pid} exit status {p.returncode}{note}")
    print(
        f"port ever connectable: {bool(seen)} ({polls[0]} polls, about every 5 ms); after exit: {connects(port)}"
    )
    print("--- stamp written by that process")
    print(stamp.read_text() if stamp.exists() else "(none)", end="")
    print(
        "socket.bind audited in that process:",
        stamp.exists() and "socket_bind" in stamp.read_text(),
    )
    print(f"--- stdout ({len(out)} chars)")
    print(out, end="")
    print(f"--- stderr ({len(err)} chars)")
    print(err, end="")
    print(
        "--- checks:",
        json.dumps(
            {
                "Traceback in stderr": "Traceback" in err,
                "stderr lines": len(err.splitlines()),
                "starts with 'cantus serve: error: '": err.startswith("cantus serve: error: "),
                "uvicorn startup text": any(
                    s in out + err
                    for s in ("Uvicorn running", "Started server process", "Application startup")
                ),
            }
        ),
    )


def get(port, token):
    req = urllib.request.Request(
        f"http://127.0.0.1:{port}/openapi.json", headers={"Authorization": f"Bearer {token}"}
    )
    with_token = urllib.request.urlopen(req).status
    try:
        without = urllib.request.urlopen(f"http://127.0.0.1:{port}/openapi.json").status
    except urllib.error.HTTPError as exc:
        without = exc.code
    return f"/openapi.json with token {with_token}, without {without}"


print("strays before:", strays())
print("console script shebang:", exe.read_text().splitlines()[0])
run("1-control-normal", "reg_normal")
run("2-drift-bearer", "reg_drift")
run("3-other-runtimeerror", "reg_mount_error", "--channels", "reg_mount_error:channel")
print("\nstrays after:", strays())
