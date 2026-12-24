"""T-0066 and T-0067, stage 8: the registry and channel that `cantus serve` loads. MODE chooses the fake gateway.

The Discord client is the installed one; only its address is changed, to a gateway on loopback. In the modes of
`SKIPPED_WAITS` the reconnect waits are skipped as well. A connection to any other host fails.
"""

import asyncio
import json
import os
import threading
import time
from urllib.parse import urlsplit

from websockets.asyncio.server import serve

import cantus.serve.channels._realtime as realtime
import cantus.serve.channels.discord as discord
from cantus import Registry

MODE, REPORT = os.environ["MODE"], os.environ["REPORT"]
SKIPPED_WAITS = {"ten-refusals", "1100-sessions"}
READY = {"op": 0, "t": "READY", "s": 1, "d": {"session_id": "S"}}
RESUMED = {"op": 0, "t": "RESUMED", "s": 2, "d": {}}
NO, YES = {"op": 9, "d": False}, {"op": 9, "d": True}
logins = []


def event_of(size):
    empty = {"op": 0, "t": "TEST_EVENT", "s": 2, "d": ""}
    return {**empty, "d": "z" * (size - len(json.dumps(empty)))}


# Sent after READY and again after every RESUME.
LARGE = {"large-event": 2 * 2**20, "too-large-event": 16 * 2**20 + 1024}


def note(**what):
    with open(REPORT, "a") as report:
        report.write(json.dumps({"at": round(time.monotonic(), 2), **what}) + "\n")


def answer(login):
    count = len(logins)
    return {
        "healthy": [READY],
        "4004": [4004],
        "4014": [4014],
        "ten-refusals": [NO],
        "four-refusals-real-waits": [NO] if count <= 4 else [READY],
        "op9-after-READY": [READY, NO],
        "op9-true": [YES],
        **{
            mode: [*([READY] if login == 2 else []), event_of(size)]
            for mode, size in LARGE.items()
            if mode == MODE
        },
        "1100-sessions": [
            READY if login == 2 else RESUMED,
            *([] if count > 1100 else [1001]),
        ],
    }[MODE]


async def gateway(ws):
    try:
        await ws.send(json.dumps({"op": 10, "d": {"heartbeat_interval": 45000}}))
        login = json.loads(await ws.recv())["op"]
        logins.append(login)
        if MODE != "1100-sessions" or len(logins) in (1, 2, 1024, 1025, 1026, 1101):
            note(login={2: "IDENTIFY", 6: "RESUME"}[login], number=len(logins))
        for step in answer(login):
            await (
                ws.send(json.dumps(step))
                if isinstance(step, dict)
                else ws.close(step, "from the gateway")
            )
        await ws.wait_closed()
    except Exception as exc:  # the client went away
        note(gateway=type(exc).__name__)


port, up = [], threading.Event()


def run_gateway():
    async def main():
        async with serve(gateway, "127.0.0.1", 0) as server:
            port.append(server.sockets[0].getsockname()[1])
            up.set()
            await asyncio.Future()

    asyncio.run(main())


threading.Thread(target=run_gateway, daemon=True).start()
up.wait()
real_connect = realtime.connect


def loopback_only(uri, *args, **kwargs):
    assert urlsplit(uri).hostname == "127.0.0.1", uri
    return real_connect(uri, *args, **kwargs)


realtime.connect = loopback_only


class Client(realtime.GatewayClient):
    def __init__(self):
        super().__init__(gateway_url=f"ws://127.0.0.1:{port[0]}")

    async def start(self, *, on_event, **kwargs):
        def noted(event):
            if event["t"] == "TEST_EVENT":
                note(event=event["t"], size=len(json.dumps(event)))
            on_event(event)

        kwargs["on_event"] = noted
        try:
            await super().start(**kwargs)
            note(connect="returned", last_error=repr(self.last_error)[:90])
        except BaseException as exc:
            note(connect=repr(exc)[:90])
            raise


if MODE in SKIPPED_WAITS:

    async def no_wait(self, delay):
        await asyncio.sleep(0)

    Client._backoff_sleep = no_wait
discord.GatewayClient = Client
registry = Registry()
channel = discord.DiscordRealtimeChannel(
    bot_token="throwaway-token-of-this-run", public_key="aa" * 32, application_id="1"
)
