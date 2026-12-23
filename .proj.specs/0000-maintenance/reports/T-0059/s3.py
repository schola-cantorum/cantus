"""T-0060's S3 (what is left of K1): what a student's middleware that rewrites the path lets through. Run from the root."""

import logging
import os
import warnings

<<<<<<< HEAD
from fastapi import APIRouter
from fastapi.routing import APIRoute
from starlette.routing import Match
=======
>>>>>>> origin/main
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


<<<<<<< HEAD
def build(source, target, channel_route, **settings):
=======
def build(source, target, channel_route):
>>>>>>> origin/main
    registry = Registry()

    def add(a: int, b: int) -> int:
        """Add."""
        RAN.append("tool")
        return a + b

    register_tool(add, registry=registry)
<<<<<<< HEAD
    app = serve(registry, settings=Settings(**settings))
=======
    app = serve(registry, settings=Settings())
>>>>>>> origin/main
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
<<<<<<< HEAD

app = build("/channels/demo", "/tools/add", True, auth_mode="bearer", bearer_token="tok-1")
RAN.clear()
answer = TestClient(app, base_url="http://127.0.0.1:8765").post(
    "/channels/demo", content=b'{"a":1,"b":2}', headers=PAGE
)
print(f"the first case with auth bearer: {answer.status_code} ran={RAN}")


class Picky(APIRoute):
    """A student's own route class: it declines a request without the header X-Kind."""

    def matches(self, scope):
        if not any(name == b"x-kind" for name, _ in scope.get("headers", [])):
            return Match.NONE, {}
        return super().matches(scope)


print("== a route class of the student's own that overrides matches()")
for auth in ({}, {"auth_mode": "bearer", "bearer_token": "tok-1"}):
    app = serve(Registry(), settings=Settings(**auth))
    router = APIRouter(route_class=Picky)

    @router.post("/channels/demo")
    def picky():
        RAN.append("the picky channel route")
        return {}

    wide = APIRoute(
        "/{a}/{b}", lambda a, b: RAN.append(f"the student's /{{a}}/{{b}}, a={a}") or {}, methods=["POST"]
    )
    router.routes.append(wide)
    app.include_router(router)
    client = TestClient(app, base_url="http://127.0.0.1:8765")
    for path in ("/channels/demo", "/bot/demo", "/tools/demo"):
        RAN.clear()
        answer = client.post(path, headers=PAGE)
        print(f"{auth.get('auth_mode', 'none')}: a web page, POST {path}: {answer.status_code} ran={RAN}")
print("== middleware that sends the channel path to another route of the student's own")
for auth in ({}, {"auth_mode": "bearer", "bearer_token": "tok-1"}):
    app = serve(Registry(), settings=Settings(**auth))

    @app.post("/channels/demo")
    def demo_route():
        return {}

    @app.post("/private")
    def private():
        RAN.append("the student's /private")
        return {}

    app.add_middleware(Rewrite, source="/channels/demo", target="/private")
    client = TestClient(app, base_url="http://127.0.0.1:8765")
    for path in ("/channels/demo", "/private"):
        RAN.clear()
        answer = client.post(path, headers=PAGE)
        print(f"{auth.get('auth_mode', 'none')}: a web page, POST {path}: {answer.status_code} ran={RAN}")
=======
>>>>>>> origin/main
