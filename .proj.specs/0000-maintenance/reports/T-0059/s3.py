"""T-0060's S3 (what is left of K1): what a student's middleware that rewrites the path lets through. Run from the root."""

import logging
import os
import warnings

from starlette.testclient import TestClient

from cantus import Registry, register_tool
from cantus.config import Settings
from cantus.serve import serve

for name in [n for n in os.environ if n.startswith("CANTUS_SERVE_")]:
    del os.environ[name]
warnings.simplefilter("ignore")
logging.disable(logging.CRITICAL)
RAN = []


class Rewrite:
    """The middleware: a request for ``source`` is routed as ``target``."""

    def __init__(self, app, source, target):
        self.app, self.source, self.target = app, source, target

    async def __call__(self, scope, receive, send):
        if scope["type"] == "http" and scope["path"] == self.source:
            scope = {**scope, "path": self.target, "raw_path": self.target.encode()}
        await self.app(scope, receive, send)


def build(source, target, channel_route):
    registry = Registry()

    def add(a: int, b: int) -> int:
        """Add."""
        RAN.append("tool")
        return a + b

    register_tool(add, registry=registry)
    app = serve(registry, settings=Settings())
    if channel_route:

        @app.post("/channels/demo")
        def demo():
            RAN.append("channel route")
            return {}

    app.add_middleware(Rewrite, source=source, target=target)
    return app


PAGE = {"Host": "evil.example:8765", "Origin": "http://evil.example", "Content-Type": "application/json"}
PLAIN = {"Host": "127.0.0.1:8765", "Content-Type": "text/plain"}
CASES = [
    (
        "a web page, /channels/demo rewritten to the Tool, the channel route exists",
        "/channels/demo",
        True,
        PAGE,
    ),
    ("a web page, /channels/demo rewritten to the Tool, no such route", "/channels/demo", False, PAGE),
    ("a web page, /v1/add rewritten to the Tool", "/v1/add", False, PAGE),
    ("a local program without Origin, text/plain, /v1/add rewritten to the Tool", "/v1/add", False, PLAIN),
    ("the same to /tools/add directly (control)", "/unused", False, PLAIN),
]
for label, source, channel_route, headers in CASES:
    client = TestClient(build(source, "/tools/add", channel_route), base_url="http://127.0.0.1:8765")
    RAN.clear()
    path = "/tools/add" if source == "/unused" else source
    answer = client.post(path, content=b'{"a":1,"b":2}', headers=headers)
    print(f"{label}: {answer.status_code} ran={RAN}")
