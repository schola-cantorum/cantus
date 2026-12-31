"""Stage 8 registry (T-0060): the shipped LINE channel, and a student's channel whose mount() also adds routes
outside /channels/. K1_ROOT_MOUNT=0 leaves the StaticFiles mount at / out, so that "no route" can occur."""
import os
from pathlib import Path

from cantus.core.registry import Registry
from cantus.serve import LineWebhookChannel
from fastapi import Request, WebSocket
from starlette.staticfiles import StaticFiles

registry = Registry()
line = LineWebhookChannel(channel_secret="s8-secret", channel_access_token="s8-token")


def note(text):
    with Path("ran.txt").open("a") as file:
        file.write(text + "\n")


async def run(request: Request):
    note(f"{request.method} {request.url.path}")
    return {"ran": request.url.path}


async def talk(websocket: WebSocket):
    await websocket.accept()
    note(f"WS {websocket.url.path}")
    await websocket.send_text("answer from " + websocket.url.path)
    await websocket.close()


class Student:
    def receive(self):
        return {}

    def send(self, message):
        pass

    def mount(self, app):
        app.add_api_route("/channels/demo", run, methods=["POST"])
        app.add_api_websocket_route("/channels/live", talk)
        app.add_api_route("/{agent}/run", run, methods=["POST"])
        app.add_api_websocket_route("/{room}/ws", talk)
        if os.environ.get("K1_ROOT_MOUNT", "1") == "1":
            app.mount("/", StaticFiles(directory=Path(__file__).parent / "static", html=True))


student = Student()
