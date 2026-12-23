"""What is left of K1 (T-0060's S3), run in process from the repository root.

Each form needs a route declared under /channels/ and code of the student's own: middleware that rewrites the path or
the method after the checks, or a route class that overrides matches(). Every case is sent by six senders, two of them with
the valid token. A browser sends "foreign Origin, token" only after a preflight; the end of the output shows its answer. The control
sends the same request to the target by its own path. The LAN sender is a base URL and the tunnel a header; the
settings keep the default loopback host, since serve() refuses auth "none" on any other host unless told otherwise.
"""

import logging
import os
import warnings
from functools import partial

import fastapi
from fastapi import APIRouter, Depends, WebSocket
from fastapi.routing import APIRoute
from starlette.routing import Match
from starlette.testclient import TestClient, WebSocketDenialResponse

from cantus import Registry, register_tool
from cantus.config import Settings
from cantus.serve import require_auth, serve

for name in [n for n in os.environ if n.startswith("CANTUS_SERVE_")]:
    del os.environ[name]
warnings.simplefilter("ignore")
logging.disable(logging.CRITICAL)
RAN = []
NEEDS = [Depends(require_auth)]
HERE, LAN = "http://127.0.0.1:8765", "http://192.168.1.20:8765"
JSON = {"Content-Type": "application/json"}
SENDERS = {
    "page, cross-site text/plain": (HERE, {"Origin": "http://evil.example", "Content-Type": "text/plain"}),
    "page, DNS rebinding": (HERE, {"Host": "evil.example:8765", "Origin": "http://evil.example:8765", **JSON}),
    "page, DNS rebinding, token": (
        HERE,
        {"Host": "evil.example:8765", "Origin": "http://evil.example:8765", "Authorization": "Bearer tok-1", **JSON},
    ),
    "foreign Origin, token": (
        HERE,
        {"Origin": "http://evil.example", "Authorization": "Bearer tok-1", **JSON},
    ),
    "through a tunnel": (HERE, {"Host": "x.trycloudflare.com", "X-Forwarded-For": "203.0.113.7", **JSON}),
    "from the LAN": (LAN, JSON),
}


class Rewrite:
    """A student's middleware: what arrives for ``source`` is routed with ``change`` applied."""

    def __init__(self, app, source, change):
        self.app, self.source, self.change = app, source, change

    async def __call__(self, scope, receive, send):
        if scope["type"] in ("http", "websocket") and scope["path"] == self.source:
            scope = {**scope, **self.change, "raw_path": self.change.get("path", self.source).encode()}
        await self.app(scope, receive, send)


class Picky(APIRoute):
    """A student's route class: it declines a request without the header X-Kind."""

    def matches(self, scope):
        if not any(name == b"x-kind" for name, _ in scope.get("headers", [])):
            return Match.NONE, {}
        return super().matches(scope)


def build(auth):
    registry = Registry()

    def add(a: int, b: int) -> int:
        """Add."""
        RAN.append("Tool")
        return a + b

    register_tool(add, registry=registry)
    return serve(registry, settings=Settings(**auth))


def channel(app):
    @app.post("/channels/demo")
    def demo():
        RAN.append("channel route")
        return {}


def to_tool(app):
    channel(app)
    app.add_middleware(Rewrite, source="/channels/demo", change={"path": "/tools/add"})
    return "/tools/add"


def to_own_route(app, needs=()):
    channel(app)

    @app.post("/private", dependencies=needs)
    def private():
        RAN.append("own route")
        return {}

    app.add_middleware(Rewrite, source="/channels/demo", change={"path": "/private"})
    return "/private"


def method_override(app, needs=()):
    channel(app)

    @app.delete("/{a}/{b}", dependencies=needs)
    def delete(a: str, b: str):
        RAN.append("own route")
        return {}

    app.add_middleware(Rewrite, source="/channels/demo", change={"method": "DELETE"})
    return "DELETE /bot/demo"


def own_route_class(app, needs=()):
    router = APIRouter(route_class=Picky)

    @router.post("/channels/demo")
    def picky():
        RAN.append("channel route")
        return {}

    def wide(a: str, b: str):
        RAN.append("own route")
        return {}

    router.routes.append(APIRoute("/{a}/{b}", wide, methods=["POST"], dependencies=needs))
    app.include_router(router)
    return "/bot/demo"


def middleware_alone(app):
    app.add_middleware(Rewrite, source="/channels/demo", change={"path": "/tools/add"})
    return "/tools/add"


print("fastapi", fastapi.__version__)
for label, form in (
    ("(a) the path sent to a Tool", to_tool),
    ("(b) the path sent to another route of the student's", to_own_route),
    ("(b) the same, that route lists require_auth", partial(to_own_route, needs=NEEDS)),
    ("(b) the method changed, a wider route answers", method_override),
    ("(b) the same, that route lists require_auth", partial(method_override, needs=NEEDS)),
    ("(c) a route class with its own matches(), a wider route of the router answers", own_route_class),
    ("(c) the same, that route lists require_auth", partial(own_route_class, needs=NEEDS)),
    ("control: middleware as in (a), no route under /channels/", middleware_alone),
):
    for auth in ({}, {"auth_mode": "bearer", "bearer_token": "tok-1"}):
        print(f"== {label}; auth {auth.get('auth_mode', 'none')}")
        app = build(auth)
        target = form(app)
        for sender, (base, headers) in SENDERS.items():
            client = TestClient(app, base_url=base)
            RAN.clear()
            answer = client.post("/channels/demo", content=b'{"a":1,"b":2}', headers=headers)
            line = f"  {sender:28} {answer.status_code} ran={RAN}"
            RAN.clear()
            method, path = target.split() if " " in target else ("POST", target)
            direct = client.request(method, path, content=b'{"a":1,"b":2}', headers=headers)
            print(f"{line} | {target} itself: {direct.status_code} ran={RAN}")

print("== the preflight a browser sends before \"foreign Origin, token\", form (a)")
ASK = {
    "Origin": "http://evil.example",
    "Access-Control-Request-Method": "POST",
    "Access-Control-Request-Headers": "authorization,content-type",
}
for auth in ({}, {"auth_mode": "bearer", "bearer_token": "tok-1"}):
    app = build(auth)
    to_tool(app)
    answer = TestClient(app, base_url=HERE).options("/channels/demo", headers=ASK)
    allowed = [name for name in answer.headers if name.startswith("access-control-")]
    print(f"  auth {auth.get('auth_mode', 'none'):6} {answer.status_code} access-control headers={allowed}")

print("== (b) for a WebSocket: /channels/ws sent to the student's /ws, no token")
for auth in ({}, {"auth_mode": "bearer", "bearer_token": "tok-1"}):
    app = build(auth)

    @app.websocket("/channels/ws")
    async def channel_socket(ws: WebSocket):
        await ws.accept()
        await ws.send_text("channel route")

    @app.websocket("/ws")
    async def socket(ws: WebSocket):
        await ws.accept()
        await ws.send_text("own route")

    app.add_middleware(Rewrite, source="/channels/ws", change={"path": "/ws"})
    for sender in ("page, cross-site text/plain", "page, DNS rebinding", "through a tunnel", "from the LAN"):
        base, headers = SENDERS[sender]
        seen = []
        for path in ("/channels/ws", "/ws"):
            try:
                url = base.replace("http", "ws") + path
                with TestClient(app, base_url=base).websocket_connect(url, headers=headers) as ws:
                    seen.append(f"{path}: read {ws.receive_text()!r}")
            except WebSocketDenialResponse as refused:
                seen.append(f"{path}: {refused.status_code}")
        print(f"  auth {auth.get('auth_mode', 'none'):6} {sender:28} {' | '.join(seen)}")
