"""drive.py <build> <venv> <none|bearer> <1|0 root mount> <workdir>: one real `cantus serve`, stopped by pid.

Raw sockets, so no client normalises a path. ran.txt, written by the handlers, says what ran.
Prints a verdict per request group; exit 1 if the run is vacuous (a plain local request is not answered)."""
import base64
import collections
import hashlib
import hmac
import os
import socket
import subprocess
import sys
import time
from pathlib import Path

build, venv, auth, mount, out = sys.argv[1], Path(sys.argv[2]), sys.argv[3], sys.argv[4], Path(sys.argv[5])
out.mkdir(parents=True, exist_ok=True)
(out / "ran.txt").write_text("")
with socket.socket() as free:
    free.bind(("127.0.0.1", 0))
    port = free.getsockname()[1]
with socket.socket() as probe:
    assert probe.connect_ex(("127.0.0.1", port)) != 0, "port busy"
env = {"PATH": f"{venv}/bin:/usr/bin:/bin", "HOME": os.environ["HOME"], "PYTHONPATH": str(Path(__file__).parent),
       "CANTUS_SERVE_BEARER_TOKEN": "t0k", "K1_ROOT_MOUNT": mount}
log = (out / "server.log").open("w")
server = subprocess.Popen(
    [venv / "bin/cantus", "serve", "--port", str(port), "--auth-mode", auth, "--registry-import", "k1reg:registry",
     "--channels", "k1reg:line", "k1reg:student"], cwd=out, env=env, stdout=log, stderr=log)


def ask(method, path, headers, body=b""):
    websocket = method == "WS"
    head = {"Host": f"127.0.0.1:{port}", **headers}
    if websocket:
        key = base64.b64encode(os.urandom(16)).decode()
        head |= {"Upgrade": "websocket", "Connection": "Upgrade", "Sec-WebSocket-Version": "13", "Sec-WebSocket-Key": key}
    else:
        head |= {"Connection": "close"}
    if method == "POST":
        head["Content-Length"] = str(len(body))
    text = f"{'GET' if websocket else method} {path} HTTP/1.1\r\n" + "".join(f"{k}: {v}\r\n" for k, v in head.items())
    with socket.create_connection(("127.0.0.1", port), 5) as client:
        client.sendall(text.encode() + b"\r\n" + body)
        return int(client.recv(65536).split()[1])


KINDS = {"plain": {}, "origin": {"Origin": "http://evil.example:9"}, "host": {"Host": "evil.example"},
         "relay": {"X-Forwarded-For": "1.2.3.4", "Host": "evil.example"}}
JSON = {"Content-Type": "application/json"}
REQUESTS = [("POST", "/bot/run"), ("POST", "/channels/run"), ("POST", "/%63hannels/run"), ("POST", "/channels%2Frun"),
            ("WS", "/room/ws"), ("WS", "/channels/ws"), ("GET", "/index.html"), ("GET", "/channels/..%2Findex.html"),
            ("GET", "/channels/%2e%2e%2findex.html"), ("GET", "/channels/../index.html"), ("POST", "/channels/nope"),
            ("POST", "/channels/demo/"), ("GET", "/channels/demo"), ("POST", "/channels/demo"), ("WS", "/channels/live")]
try:
    for _ in range(150):
        assert server.poll() is None, (out / "server.log").read_text()[-600:]
        try:
            socket.create_connection(("127.0.0.1", port), 0.2).close()
            break
        except OSError:
            time.sleep(0.1)
    print(f"## {build} auth={auth} root_mount={mount} port={port} pid={server.pid}")
    print(f"{'request':38}" + "".join(f"{kind:8}" for kind in KINDS))
    for method, path in REQUESTS:
        answers = [ask(method, path, JSON | extra, b"{}" if method == "POST" else b"") for extra in KINDS.values()]
        print(f"{method + ' ' + path:38}" + "".join(f"{answer:<8}" for answer in answers))
        if path == "/channels/run":
            assert answers[0] == 200, "vacuous: a plain local request does not reach the route"
    body = b'{"events": [{"type": "message"}], "destination": "U1"}'
    good = base64.b64encode(hmac.new(b"s8-secret", body, hashlib.sha256).digest()).decode()
    for name, signature in (("signed", good), ("bad signature", "bad")):
        answers = [ask("POST", "/channels/line", JSON | extra | {"X-Line-Signature": signature}, body) for extra in KINDS.values()]
        print(f"{'LINE ' + name:38}" + "".join(f"{answer:<8}" for answer in answers))
finally:
    server.terminate()
    server.wait(10)
    log.close()
ran = collections.Counter((out / "ran.txt").read_text().splitlines())
print("handlers that ran:", ", ".join(f"{name} x{count}" for name, count in sorted(ran.items())))
records = [line for line in (out / "server.log").read_text().splitlines() if "refused " in line and '"/channels/' in line]
print(f"refusal records naming /channels/: {len(records)}\n")
