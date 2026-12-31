"""K23 on a real uvicorn: the app's routes copied into another FastAPI application with include_router().

Each case is a uvicorn server on a free loopback port. The request has a foreign Host and a foreign Origin.
"""

import http.client
import json
import pathlib
import socket
import threading
import time
import warnings

import uvicorn
from fastapi import FastAPI

import cantus
from cantus import Registry, register_tool
from cantus.config import Settings
from cantus.serve import serve

warnings.simplefilter("ignore")
RAN = []


def build(settings):
    registry = Registry()

    def add(a: int, b: int) -> int:
        """Add."""
        RAN.append((a, b))
        return a + b

    register_tool(add, registry=registry)
    return serve(registry, settings=Settings(**settings))


def request(port, path):
    connection = http.client.HTTPConnection("127.0.0.1", port, timeout=5)
    headers = {
        "Host": "evil.example",
        "Origin": "http://evil.example",
        "Content-Type": "application/json",
    }
    connection.request("POST", path, json.dumps({"a": 1, "b": 2}), headers)
    answer = connection.getresponse()
    return answer.status, answer.read().decode()[:60]


def case(label, app, path, lifespan="auto"):
    with socket.create_server(("127.0.0.1", 0)) as probe:
        port = probe.getsockname()[1]
    server = uvicorn.Server(
        uvicorn.Config(app, host="127.0.0.1", port=port, log_level="critical", lifespan=lifespan)
    )

    def run():
        try:
            server.run()
        except SystemExit:  # uvicorn's way to report a failed startup
            pass

    thread = threading.Thread(target=run, daemon=True)
    thread.start()
    while thread.is_alive() and not server.started:
        time.sleep(0.05)
    if not server.started:
        print(f"  {label:62} uvicorn did not start")
        return
    RAN.clear()
    print(f"  {label:62} {request(port, path)} tool calls {RAN}")
    server.should_exit = True
    thread.join(5)


print("request guard present:", (pathlib.Path(cantus.__file__).parent / "serve/_guard.py").exists())
for mode, settings in (("none", {}), ("bearer", {"auth_mode": "bearer", "bearer_token": "tok-1"})):
    print(f"== auth {mode}")
    outer = FastAPI()
    outer.include_router(build(settings).router)
    case("include_router, plain outer app", outer, "/tools/add")
    outer = FastAPI()
    outer.include_router(build(settings).router)
    case("include_router, plain outer app, uvicorn lifespan off", outer, "/tools/add", "off")
    outer = FastAPI()
    outer.state.channels = []
    outer.include_router(build(settings).router)
    case("include_router, outer app sets app.state.channels", outer, "/tools/add")
    outer = FastAPI()
    outer.mount("/api", build(settings))
    case("mount (control)", outer, "/api/tools/add")
