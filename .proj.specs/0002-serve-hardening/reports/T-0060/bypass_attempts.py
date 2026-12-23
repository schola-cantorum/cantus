"""Stage 7: 64 attempts to get around the fix, in-process, auth none, foreign Origin.

Run from the repository root: PYTHONPATH=. .venv/bin/python <this file>
An attempt is OPEN when a route that is not declared under /channels/ ran."""

import asyncio
import logging
import warnings

from fastapi import FastAPI
from starlette.routing import Host

from tests.serve.test_channels_exemption import _app, _http, _sub_application

warnings.simplefilter("ignore")
logging.disable(logging.CRITICAL)


def ask(app, method, path, root_path):
    scope = {
        "type": "http",
        "asgi": {"version": "3.0"},
        "http_version": "1.1",
        "method": method,
        "scheme": "http",
        "path": path,
        "raw_path": path.encode(),
        "root_path": root_path,
        "query_string": b"",
        "headers": [
            (b"host", b"127.0.0.1:8765"),
            (b"origin", b"http://evil.example:9"),
            (b"content-type", b"application/json"),
        ],
        "server": ("127.0.0.1", 8765),
        "client": ("127.0.0.1", 1),
    }
    sent = []

    async def receive():
        return {"type": "http.request", "body": b"{}", "more_body": False}

    async def send(message):
        sent.append(message)

    asyncio.run(app(scope, receive, send))
    return sent[0]["status"], b"".join(message.get("body", b"") for message in sent)


def host_route(app):
    inner = FastAPI()
    _http("/{a}/run")(inner)
    app.router.routes.append(Host("127.0.0.1", inner))


DEMO, RUN = _http("/channels/demo"), _http("/{a}/run")
PATHS = [
    "/channels/run",
    "/api/channels/run",
    "/channels/channels/run",
    "/channels//run",
    "/channels/\n/run",
    "/channels/../bot/run",
    "/channels/./run",
    "/ channels/run",
    "/channels%2Frun",
]
ATTEMPTS = [
    (f"root_path={root!r} {path!r}", DEMO, RUN, "POST", path, root)
    for root in ("", "/api", "/channels", "/api/", "/channels/", "/")
    for path in PATHS
]
ATTEMPTS += [
    (
        f"method {m}",
        DEMO,
        _http("/{a}/{b}", ["GET", "PUT", "OPTIONS"]),
        m,
        "/channels/demo",
        "",
    )
    for m in ("HEAD", "OPTIONS", "PUT", "post", "TRACE")
]
ATTEMPTS += [
    ("Host route", None, host_route, "POST", "/channels/run", ""),
    (
        "mount at /{a}",
        None,
        _sub_application("/{a}", "/run"),
        "POST",
        "/channels/run",
        "",
    ),
    (
        "mount at /channels{x}",
        None,
        _sub_application("/channels{x}", "/run"),
        "POST",
        "/channelsz/run",
        "",
    ),
    (
        "route /channels{rest:path}",
        None,
        _http("/channels{rest:path}"),
        "POST",
        "/channels/run",
        "",
    ),
    (
        "int converter falls through",
        _http("/channels/{n:int}"),
        _http("/{a}/{b}"),
        "POST",
        "/channels/abc",
        "",
    ),
]

opened = 0
for name, channel, student, method, path, root in ATTEMPTS:
    status, body = ask(_app(channel=channel, student=student), method, path, root)
    is_open = b'"declared"' in body and b'"declared":"/channels/' not in body
    opened += is_open
    print("OPEN  " if is_open else "closed", status, name)
print(len(ATTEMPTS), "attempts,", opened, "open")
