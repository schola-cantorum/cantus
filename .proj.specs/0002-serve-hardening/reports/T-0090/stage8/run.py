"""Stage 8 of T-0090: a real `cantus serve` with LINE and a wider GET route, raw requests on loopback.

Usage: stage8.py <label> <venv> [<label> <venv> ...]. Secrets are made up for the run.
"""

import pathlib
import secrets
import signal
import socket
import subprocess
import sys
import tempfile
import time

APP = '''
import os
from cantus import Registry
from cantus.serve import LineWebhookChannel
registry = Registry()
line = LineWebhookChannel(os.environ["P_SECRET"], "made-up")
class Site:
    """What a student adds beside the channel."""
    def receive(self): return {}
    def send(self, message): pass
    def mount(self, app):
        def page(path: str):
            print("HANDLER RAN", path, flush=True)
            return "x"
        app.add_api_route("/{path:path}", page, methods=["GET"])
site = Site()
'''


def raw(port, method, path, headers, body=b""):
    with socket.create_connection(("127.0.0.1", port), 5) as s:
        lines = [
            f"{method} {path} HTTP/1.1",
            "Connection: close",
            f"Content-Length: {len(body)}",
        ]
        lines += [f"{k}: {v}" for k, v in headers.items()]
        s.sendall("\r\n".join(lines).encode() + b"\r\n\r\n" + body)
        data = b""
        while piece := s.recv(4096):
            data += piece
    return int(data.split()[1])


def run(label, venv):
    import base64
    import hashlib
    import hmac

    secret, token = secrets.token_hex(12), secrets.token_hex(12)
    python = str(pathlib.Path(venv, "bin/python"))
    versions = subprocess.run(
        [
            python,
            "-I",
            "-c",
            "import cantus,fastapi,starlette,sys;print('cantus',cantus.__version__,'fastapi',fastapi.__version__,'starlette',starlette.__version__,'Python',sys.version.split()[0])",
        ],
        capture_output=True,
        text=True,
    ).stdout.strip()
    print(f"== {label}: {versions}")
    for mode in ("none", "bearer"):
        with tempfile.TemporaryDirectory() as d:
            pathlib.Path(d, "stage8_app.py").write_text(APP)
            with socket.socket() as probe:
                probe.bind(("127.0.0.1", 0))
                port = probe.getsockname()[1]
            log = open(pathlib.Path(d, "out"), "w+")
            p = subprocess.Popen(
                [
                    str(pathlib.Path(venv, "bin/cantus").absolute()),
                    "serve",
                    "--registry-import",
                    "stage8_app:registry",
                    "--channels",
                    "stage8_app:line",
                    "stage8_app:site",
                    "--port",
                    str(port),
                    "--auth-mode",
                    mode,
                ],
                cwd=d,
                env={
                    "PATH": "/usr/bin:/bin",
                    "PYTHONPATH": d,
                    "P_SECRET": secret,
                    "CANTUS_SERVE_BEARER_TOKEN": token,
                    "HOME": d,
                },
                stdout=log,
                stderr=subprocess.STDOUT,
            )
            try:
                for _ in range(150):
                    if "running on" in pathlib.Path(d, "out").read_text():
                        break
                    time.sleep(0.1)
                else:
                    print(
                        "NOT VERIFIED: did not start",
                        pathlib.Path(d, "out").read_text()[-500:],
                    )
                    continue

                def ask(name, method, path, headers, body=b""):
                    before = pathlib.Path(d, "out").read_text().count("HANDLER RAN")
                    status = raw(port, method, path, headers, body)
                    time.sleep(0.05)
                    text = pathlib.Path(d, "out").read_text()
                    print(
                        f"  {mode:6} {name:22} {method:4} {path:16} {status} {'HANDLER RAN' if text.count('HANDLER RAN') > before else '-'}"
                    )

                good = f"127.0.0.1:{port}"
                foreign = {
                    "foreign Host": {"Host": "evil.example"},
                    "foreign Origin": {"Host": good, "Origin": "http://evil.example"},
                    "relayed": {
                        "Host": "x.trycloudflare.com",
                        "X-Forwarded-For": "1.2.3.4",
                    },
                }
                ask("control: permitted", "HEAD", "/channels/line", {"Host": good})
                ask("control: permitted", "GET", "/page", {"Host": good})
                for name, headers in foreign.items():
                    for method in ("HEAD", "GET"):
                        ask(name, method, "/channels/line", headers)
                    ask(name, "HEAD", "/page", headers)
                body = b'{"events":[]}'
                sign = base64.b64encode(
                    hmac.new(secret.encode(), body, hashlib.sha256).digest()
                ).decode()
                ask(
                    "webhook, signed",
                    "POST",
                    "/channels/line",
                    {
                        **foreign["relayed"],
                        "X-Line-Signature": sign,
                        "Content-Type": "application/json",
                    },
                    body,
                )
                ask(
                    "webhook, wrong",
                    "POST",
                    "/channels/line",
                    {
                        **foreign["relayed"],
                        "X-Line-Signature": "x",
                        "Content-Type": "application/json",
                    },
                    body,
                )
                records = [
                    line.split("refused ")[1][:60]
                    for line in pathlib.Path(d, "out").read_text().splitlines()
                    if "refused " in line
                ]
                print(f"  {mode:6} refusal records: {len(records)}")
            finally:
                p.send_signal(signal.SIGINT)
                p.wait(15)


args = sys.argv[1:]
for label, venv in zip(args[::2], args[1::2]):
    run(label, venv)
