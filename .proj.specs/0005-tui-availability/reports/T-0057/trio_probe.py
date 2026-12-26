"""Whether `IntrospectionClient` works under Trio; needs the package `trio`. Loopback only.

    <env>/bin/python trio_probe.py        (on 0.7.1 and on a build of the epic)
"""

from __future__ import annotations

import os
import threading
from http.server import BaseHTTPRequestHandler, HTTPServer

import anyio
import identity

from cantus.tui.client import IntrospectionClient

for name in list(os.environ):
    if name.lower().endswith("_proxy"):
        del os.environ[name]
os.environ["NO_PROXY"] = "127.0.0.1"  # without any variable httpx would ask the system for a proxy


class Server(BaseHTTPRequestHandler):
    def log_message(self, *args: object) -> None:
        pass

    def do_GET(self) -> None:
        self.send_response(200)
        self.send_header("Content-Length", "2")
        self.end_headers()
        self.wfile.write(b"{}")


async def ask(url: str) -> str:
    client = IntrospectionClient(url)
    try:
        result = await client.health()
        return f"{result}"
    except Exception as exc:
        return f"raises {type(exc).__name__}: {str(exc)[:200]}"
    finally:
        await client.aclose()


print(identity.build())
server = HTTPServer(("127.0.0.1", 0), Server)
threading.Thread(target=server.serve_forever, daemon=True).start()
for backend in ("asyncio", "trio"):
    print(f"{backend}:", anyio.run(ask, f"http://127.0.0.1:{server.server_port}", backend=backend))
