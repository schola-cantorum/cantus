"""Random applications: does the guard agree with the route that really answers? (T-0090)

Usage: fuzz.py <applications> <first seed>. Run it from a checkout with PYTHONPATH set to it.

Each application has a channel or a host's routes at random: FastAPI's and Starlette's routes, a
subclass, included and nested routers, mounts, `Host` routes and WebSockets, under /channels/ and
not. Each request comes from a foreign `Host`. The truth is the same request with the guard always
open: the handler that runs says where it is declared. "old" is the lookup before T-0090, as a
control that the applications can show the fault; "product" is the installed `cantus`. The exit
status is 1 when the product runs a handler that is declared outside /channels/.
"""

import asyncio
import collections
import logging
import random
import sys

import fastapi
import starlette
from fastapi import APIRouter, FastAPI
from fastapi.routing import APIRoute
from starlette.responses import PlainTextResponse
from starlette.routing import Match, Route

import cantus.serve._aliases as aliases
from cantus import Registry
from cantus.config import Settings
from cantus.serve import _guard as guard
from cantus.serve import serve

UNDER = "/channels/"
METHODS = ["GET", "HEAD", "POST", "PUT", "OPTIONS", "DELETE"]
PATHS = ("/channels/x", "/channels/x/y")
ran = []
form = "open"


def old_first_match(routes, scope):
    partial = None
    for route in routes:
        match, _ = route.matches(scope)
        if match is Match.FULL:
            return route
        if match is Match.PARTIAL and partial is None:
            partial = route
    return partial


def old_rule(routes, scope):
    route = old_first_match(routes, scope)
    if route is not None and not hasattr(route, "path"):
        route = old_first_match(guard._routes_of_included_router(route), scope)
    path = getattr(route, "path", None)
    return isinstance(path, str) and f"{path}/".startswith(UNDER)


class Guard(guard.RequestGuard):
    """The guard with its question about /channels/ answered by the form under test."""

    def _exempt(self, scope):
        if form == "product" or not guard.app_path(scope).startswith(UNDER):
            return super()._exempt(scope)
        return form == "open" or old_rule(self._owner.router.routes, dict(scope))


aliases.RequestGuard = Guard


class Subclass(APIRoute):
    """A route class of the host's own."""


def add(rng, target, prefix, depth=0):
    """Adds one route, or one router or mount with some."""
    plain = ["api", "sub", "starlette", "ws"]
    kind = rng.choice([*plain, "api", "api", "inc", "inc", "mount", "host"] if depth < 2 else plain)
    path = rng.choice(
        ["/x", "/{t}", "/{p:path}", "/x/y"]
        if prefix
        else ["/channels/x", "/channels/{t}", "/{a}/{b}", "/{p:path}", "/{a}/x", "/channels/x/y", "/{a}/{b}/y"]
    )
    declared = prefix + path
    methods = rng.sample(METHODS, rng.choice([1, 1, 1, 2]))
    routes = (target.router if isinstance(target, FastAPI) else target).routes

    async def endpoint():
        ran.append(declared)
        return "x"

    async def of_starlette(request):
        ran.append(declared)
        return PlainTextResponse("x")

    async def socket(websocket: fastapi.WebSocket):
        ran.append(declared)
        await websocket.accept()
        await websocket.close()

    if kind == "api":
        target.add_api_route(path, endpoint, methods=methods)
    elif kind == "sub":
        if isinstance(target, FastAPI):
            routes.append(Subclass(path, endpoint, methods=methods))
        else:
            target.add_api_route(path, endpoint, methods=methods, route_class_override=Subclass)
    elif kind == "starlette":
        routes.append(Route(path, of_starlette, methods=methods))
    elif kind == "ws":
        target.add_api_websocket_route(path, socket)
    elif kind == "inc":
        router = APIRouter()
        own = rng.choice(["", "/x"] if prefix else ["", "/channels", "/{z}", "/channels/x"])
        for _ in range(rng.choice([1, 2, 3])):
            add(rng, router, prefix + own, depth + 1)
        target.include_router(router, prefix=own)
    else:
        at = rng.choice(["/channels", "/{m}"])
        sub = FastAPI()

        async def inside(p: str):
            ran.append("/<host>" if kind == "host" else f"{prefix}{at}/<mounted>")
            return "x"

        sub.add_api_route("/{p:path}", inside, methods=methods)
        if kind == "mount":
            target.mount(at, sub)
        elif isinstance(target, FastAPI):
            target.host("{name}.example", sub)


async def call(app, method, path):
    """The status of a foreign request, and where the handler that ran is declared."""
    ran.clear()
    web = method == "WS"
    scope = {
        "type": "websocket" if web else "http",
        "asgi": {"version": "3.0"},
        "http_version": "1.1",
        "scheme": "ws" if web else "http",
        "path": path,
        "raw_path": path.encode(),
        "root_path": "",
        "query_string": b"",
        "headers": [(b"host", b"evil.example")],
        "server": ("127.0.0.1", 8765),
        "client": ("127.0.0.1", 5),
        "state": {},
    }
    if web:
        scope |= {"subprotocols": [], "extensions": {"websocket.http.response": {}}}
        messages = [{"type": "websocket.connect"}]
    else:
        scope["method"] = method
        messages = [{"type": "http.request", "body": b"", "more_body": False}]
    statuses = []

    async def receive():
        end = "websocket.disconnect" if web else "http.disconnect"
        return messages.pop(0) if messages else {"type": end, "code": 1000}

    async def send(message):
        if "status" in message:
            statuses.append(message["status"])

    try:
        await app(scope, receive, send)
    except Exception as error:
        statuses.append(type(error).__name__)
    return statuses[0] if statuses else None, ran[0] if ran else None


def verdict(truth, seen):
    (open_status, declared), (status, answered) = truth, seen
    if answered is not None and not f"{answered}/".startswith(UNDER):
        return "HOLE"
    if declared is None:
        return f"no handler: {open_status} -> {status}"
    if f"{declared}/".startswith(UNDER) and answered is None:
        return "own handler refused"
    return "right"


async def main(applications, first):
    global form
    counts = {name: collections.Counter() for name in ("old", "product")}
    changed = collections.Counter()
    for seed in range(first, first + applications):
        rng = random.Random(seed)
        settings = Settings(docs_url=None, openapi_url=None, redoc_url=None, dashboard=False)
        app = serve(Registry(), settings=settings)
        for _ in range(rng.choice([2, 3, 4])):
            add(rng, app, "")
        for path in PATHS:
            for method in [*METHODS, "WS"]:
                form = "open"
                truth = await call(app, method, path)
                seen = {}
                for form in counts:
                    seen[form] = await call(app, method, path)
                    said = verdict(truth, seen[form])
                    counts[form][f"{method} {said}" if said in ("HOLE", "own handler refused") else said] += 1
                if seen["old"] != seen["product"]:
                    where = [status for status, _ in seen.values()]
                    changed[f"{method} {where[0]} -> {where[1]}, open: {truth[0]} at {truth[1]}"] += 1
    return counts, changed


if __name__ == "__main__":
    logging.disable(50)
    import warnings

    warnings.simplefilter("ignore")
    applications, first = int(sys.argv[1]), int(sys.argv[2])
    results, differences = asyncio.run(main(applications, first))
    print(
        f"== {applications} applications from seed {first}; Python {sys.version.split()[0]},",
        f"fastapi {fastapi.__version__}, starlette {starlette.__version__}",
    )
    for name, counter in results.items():
        print(f"  {name}:", dict(sorted(counter.items())))
    by_status = collections.Counter()
    for text, number in differences.items():
        status, _, truth = text.partition(", open: ")
        inside = "no handler" if truth.endswith("None") else "under" if " at /channels" in truth else "outside"
        by_status[f"{status} ({inside})"] += number
    print("  the product answers otherwise than the old rule:", dict(sorted(by_status.items())))
    sys.exit(any(name.endswith("HOLE") for name in results["product"]))
