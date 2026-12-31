"""K22: a student's page that echoes its input, opened by a page on another origin, in a real Chrome.

argv: path of the Chrome binary. Loopback only; the profile is a temporary folder.
"""

import json
import pathlib
import subprocess
import sys
import tempfile
import threading
import time
import urllib.parse
import warnings

import uvicorn
from fastapi import FastAPI
from fastapi.responses import HTMLResponse

import cantus
from cantus import Registry, register_tool
from cantus.config import Settings
from cantus.serve import serve

warnings.simplefilter("ignore")
RAN = []


def start(app):
    server = uvicorn.Server(uvicorn.Config(app, host="127.0.0.1", port=0, log_level="error"))
    threading.Thread(target=server.run, daemon=True).start()
    while not server.started:
        time.sleep(0.05)
    return server, server.servers[0].sockets[0].getsockname()[1]


SCRIPT = (
    "<script>fetch('/tools/add',{method:'POST',headers:{'Content-Type':'application/json'},"
    "body:'{\"a\":20,\"b\":22}'}).then(r=>r.text()).then(t=>{document.getElementById('o').textContent="
    "'answer: '+t})</script>"
)
print("request guard present:", (pathlib.Path(cantus.__file__).parent / "serve/_guard.py").exists())
print(subprocess.run([sys.argv[1], "--version"], capture_output=True, text=True).stdout.strip())
for label, settings in (("none", {}), ("bearer", {"auth_mode": "bearer", "bearer_token": "tok-1"})):
    registry = Registry()

    def add(a: int, b: int) -> int:
        """Add."""
        RAN.append((a, b))
        return a + b

    register_tool(add, registry=registry)
    app = serve(registry, settings=Settings(**settings))

    @app.get("/chat", response_class=HTMLResponse)
    def chat(q: str = ""):
        return f"<h1>You asked: {q}</h1><p id=o></p>"

    server, port = start(app)
    target = f"http://127.0.0.1:{port}/chat?q=" + urllib.parse.quote(SCRIPT)
    other = FastAPI()

    @other.get("/", response_class=HTMLResponse)
    def lure():
        return f"<script>location.href={json.dumps(target)}</script>"

    lure_server, lure_port = start(other)
    RAN.clear()
    with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as profile:
        dom = subprocess.run(
            [
                sys.argv[1],
                "--headless=new",
                "--no-first-run",
                "--disable-background-networking",
                f"--user-data-dir={profile}",
                "--virtual-time-budget=5000",
                "--dump-dom",
                f"http://localhost:{lure_port}/",
            ],
            capture_output=True,
            text=True,
            timeout=40,
        ).stdout
    seen = [part.split("<")[0] for part in dom.split(">") if part.startswith("answer: ")]
    print(f"auth {label}: tool calls {RAN}; the page shows {seen}")
    server.should_exit = lure_server.should_exit = True
