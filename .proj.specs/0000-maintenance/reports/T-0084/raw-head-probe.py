"""HEAD and GET against a real `cantus serve` on loopback, read from the raw socket.

Usage: raw-head-probe.py <bin directory of the environment>. The token is made up. Prints one line
for each route and exits with status 1 when an answer is not the expected one.
"""

import os
import socket
import subprocess
import sys
import tempfile
import time
from pathlib import Path
from typing import NamedTuple

BIN = Path(sys.argv[1]).absolute()
TOKEN = "made-up-token-for-this-run"
APP = '''from cantus import Registry, register_tool, tool

@tool
def add(a: int, b: int) -> int:
    """Add."""
    return a + b

registry = Registry()
register_tool(add, registry=registry)
'''
GOOD = f"Authorization: Bearer {TOKEN}"
CASES = {  # name: (headers, status of GET on a GET route)
    "right": ([GOOD], 200),
    "none": ([], 401),
    "wrong": (["Authorization: Bearer wrong"], 401),
    "host": ([GOOD, "Host: evil.example"], 400),
    "origin": ([GOOD, "Origin: http://evil.example"], 403),
}
GET_ROUTES = ("/tools", "/skills", "/introspection/tools", "/introspection/skills", "/health")
POST_ROUTES = ("/tools/add", "/skills/add")


class Answer(NamedTuple):
    status: int
    content: int
    notice: tuple[bool, bool]  # the deprecation and the link header


def ask(port: int, method: str, path: str, headers: list[str]) -> Answer:
    lines = [f"{method} {path} HTTP/1.1", *headers, "Connection: close", "", ""]
    if not any(h.startswith("Host:") for h in headers):
        lines.insert(1, f"Host: 127.0.0.1:{port}")
    with socket.create_connection(("127.0.0.1", port), timeout=5) as conn:
        conn.sendall("\r\n".join(lines).encode())
        data = b""
        while chunk := conn.recv(65536):
            data += chunk
    head, _, content = data.partition(b"\r\n\r\n")
    low = head.lower()
    return Answer(int(head.split(b" ")[1]), len(content), (b"\r\ndeprecation:" in low, b"\r\nlink:" in low))


def started(server: subprocess.Popen, port: int, log: Path) -> None:
    """Wait until this very server says that it listens on the port."""
    for _ in range(100):
        if server.poll() is not None:
            break
        if f"Uvicorn running on http://127.0.0.1:{port}" in log.read_text():
            return
        time.sleep(0.1)
    raise SystemExit(f"the server did not start on {port}:\n{log.read_text()}")


def main() -> int:
    facts = "import cantus,fastapi,sys;print(sys.version.split()[0], fastapi.__version__, cantus.__version__)"
    python, fastapi, version = subprocess.check_output([BIN / "python", "-I", "-c", facts], text=True).split()
    print(f"python {python} fastapi {fastapi} cantus {version}")
    answered = tuple(map(int, fastapi.split(".")[:2])) >= (0, 170)
    with socket.socket() as free:
        free.bind(("127.0.0.1", 0))
        port = free.getsockname()[1]
    wrong = 0
    with tempfile.TemporaryDirectory() as folder:
        Path(folder, "probeapp.py").write_text(APP)
        env = {k: v for k, v in os.environ.items() if not k.startswith(("CANTUS", "PYTHON"))}
        env |= {"PYTHONPATH": folder, "PYTHONUNBUFFERED": "1"}
        env |= {"CANTUS_SERVE_AUTH_MODE": "bearer", "CANTUS_SERVE_BEARER_TOKEN": TOKEN}
        log = Path(folder, "log")
        command = [BIN / "cantus", "serve", "--registry-import", "probeapp:registry", "--port", str(port)]
        with log.open("w") as out:
            server = subprocess.Popen(command, cwd=folder, env=env, stdout=out, stderr=out)
        try:
            started(server, port, log)
            for path in GET_ROUTES + POST_ROUTES:
                row = []
                for name, (headers, status) in CASES.items():
                    get, head = (ask(port, method, path, headers) for method in ("GET", "HEAD"))
                    refused = name in ("host", "origin")
                    if path in POST_ROUTES and not refused:
                        want = (405, 405)
                    else:
                        want = (status, status if answered or refused else 405)
                    notice = ("skills" in path and not refused,) * 2
                    ok = (get.status, head.status) == want and head.content == 0
                    ok = ok and get.notice == head.notice == notice and get.content > 0
                    wrong += not ok
                    row.append(f"{name} {get.status}/{head.status} content {head.content} notice {sum(get.notice)}{sum(head.notice)}{'' if ok else ' WRONG'}")
                print(path.ljust(22), " | ".join(row))
        finally:
            server.terminate()
            server.wait(10)
    print(f"answers that are not as expected: {wrong}")
    return 1 if wrong else 0


if __name__ == "__main__":
    raise SystemExit(main())
