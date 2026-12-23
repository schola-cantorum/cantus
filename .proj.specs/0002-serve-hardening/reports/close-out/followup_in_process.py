"""Follow-up to the chain analysis: more shapes of K1 (F1, F2) and a router that drops the guard (F4).

Apps built by serve(), called with constructed ASGI scopes on a loopback connection. "page" is a request a
web page can cause: a foreign Host (DNS rebinding) and a foreign Origin.
"""

import asyncio
import json
import pathlib
import warnings

from fastapi import APIRouter, FastAPI
from fastapi.responses import PlainTextResponse
from starlette.middleware.cors import CORSMiddleware

import cantus
from cantus import Registry, register_tool
from cantus.config import Settings
from cantus.serve import serve

warnings.simplefilter("ignore")
RAN = []
PAGE = {"host": "evil.example:8765", "origin": "http://evil.example"}
LOCAL = {"host": "127.0.0.1:8765", "origin": "http://evil.example"}
JSON = {"content-type": "application/json"}
ADD = json.dumps({"a": 1, "b": 2}).encode()
BEARER = {"auth_mode": "bearer", "bearer_token": "tok-1"}


def build(**settings):
    registry = Registry()

    def add(a: int, b: int) -> int:
        """Add."""
        RAN.append("tool add")
        return a + b

    register_tool(add, registry=registry)
    return serve(registry, settings=Settings(**settings))


def call(app, method, path, headers, body=b""):
    sent = []

    async def receive():
        return {"type": "http.request", "body": body, "more_body": False}

    async def send(message):
        sent.append(message)

    scope = {
        "type": "http",
        "asgi": {"version": "3.0"},
        "http_version": "1.1",
        "method": method,
        "scheme": "http",
        "path": path,
        "raw_path": path.encode(),
        "query_string": b"",
        "root_path": "",
        "server": ("127.0.0.1", 8765),
        "client": ("127.0.0.1", 1),
        "headers": [(k.encode(), v.encode()) for k, v in headers.items()],
    }
    RAN.clear()
    try:
        asyncio.run(app(scope, receive, send))
    except Exception as error:  # what a server would turn into a 500
        if not sent:
            return f"raised {type(error).__name__}", {}, ""
    head = {k.decode().lower(): v.decode() for k, v in sent[0]["headers"]}
    return sent[0]["status"], head, b"".join(m.get("body", b"") for m in sent[1:]).decode()[:70]


def show(label, result):
    status, head, body = result
    allow = head.get("access-control-allow-origin")
    print(f"  {label:58} {status} ran={RAN} {body}" + (f" | allow-origin {allow}" if allow else ""))


print("request guard present:", (pathlib.Path(cantus.__file__).parent / "serve/_guard.py").exists())
for mode, settings in (("none", {}), ("bearer", BEARER)):
    print(f"== F1 what a page reaches under /channels/, auth {mode}")
    app = build(**settings)

    @app.get("/{one}/")
    def one(one: str):
        RAN.append("route /{one}/")
        return {"one": one}

    included = APIRouter()

    @included.post("/{agent}/included")
    def from_router(agent: str):
        RAN.append("included route")
        return {"agent": agent}

    app.include_router(included)
    sub = FastAPI()

    @sub.get("/hello")
    def hello():
        RAN.append("sub-application")
        return {"hello": "sub"}

    app.mount("/{tenant}/sub", sub)

    @app.middleware("http")
    async def log(request, call_next):
        RAN.append("student middleware")
        return await call_next(request)

    @app.exception_handler(404)
    async def missing(request, error):
        RAN.append("404 handler")
        return PlainTextResponse("student 404 page", 200)

    for method, control, path in (
        ("GET", "/bot/", "/channels/"),
        ("POST", "/bot/included", "/channels/included"),
        ("GET", "/bot/sub/hello", "/channels/sub/hello"),
        ("GET", "/bot/sub/openapi.json", "/channels/sub/openapi.json"),
        ("GET", "/nope", "/channels/nope"),
    ):
        show(f"{method} {control} (control)", call(app, method, control, PAGE))
        show(f"{method} {path}", call(app, method, path, PAGE))

print("== F2 a student's CORSMiddleware(allow_origins=['*']), auth bearer, JSON from another origin")
app = build(**BEARER)


@app.post("/{agent}/question")
def question(agent: str, q: dict):
    RAN.append("route question")
    return {"agent": agent}


app.add_middleware(CORSMiddleware, allow_origins=["*"], allow_methods=["*"], allow_headers=["*"])
PREFLIGHT = {
    **LOCAL,
    "access-control-request-method": "POST",
    "access-control-request-headers": "content-type",
}
for path in ("/bot/question", "/channels/question", "/tools/add"):
    show(f"OPTIONS {path}", call(app, "OPTIONS", path, PREFLIGHT))
    show(f"POST {path}", call(app, "POST", path, {**LOCAL, **JSON}, b'{"text":"hi"}'))

print("== F4 the app's routes moved into another FastAPI application, foreign Host, JSON tool call")
for mode, settings in (("none", {}), ("bearer", BEARER)):
    outer = FastAPI()
    outer.include_router(build(**settings).router)
    show(
        f"{mode}: outer.include_router(app.router)", call(outer, "POST", "/tools/add", {**PAGE, **JSON}, ADD)
    )
    plain = {**LOCAL, "content-type": "text/plain"}
    show(f"{mode}: the same, cross-site text/plain", call(outer, "POST", "/tools/add", plain, ADD))
    if settings:
        token = {**PAGE, **JSON, "authorization": "Bearer tok-1"}
        show(f"{mode}: the same, with the token", call(outer, "POST", "/tools/add", token, ADD))
    outer = FastAPI()
    outer.mount("/api", build(**settings))
    show(f"{mode}: outer.mount('/api', app)", call(outer, "POST", "/api/tools/add", {**PAGE, **JSON}, ADD))
