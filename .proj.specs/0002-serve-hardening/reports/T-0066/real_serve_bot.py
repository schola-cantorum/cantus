"""Real `cantus serve` process; the Discord client is pointed at a loopback fake gateway, never at Discord."""

import os
import asyncio
import functools
import json
import threading
import cantus.serve.channels.discord as dm
from cantus import Registry
from cantus.serve.channels._realtime import GatewayClient
from websockets.asyncio.server import serve as wss

MODE = os.environ["MODE"]
port = [None]
up = threading.Event()


async def h(ws):
    await ws.send(json.dumps({"op": 10, "d": {"heartbeat_interval": 45000}}))
    await ws.recv()
    if MODE == "4004":
        await ws.close(4004, "Authentication failed.")
    elif MODE == "4014":
        await ws.close(4014, "Disallowed intent(s).")
    elif MODE == "healthy":
        await ws.send(
            json.dumps({"op": 0, "t": "READY", "s": 1, "d": {"session_id": "S"}})
        )
        await ws.wait_closed()
    else:
        await ws.send(
            json.dumps({"op": 0, "t": "READY", "s": 1, "d": {"session_id": "S"}})
        )
        await ws.close(1001)


def bg():
    async def m():
        async with wss(h, "127.0.0.1", 0) as s:
            port[0] = s.sockets[0].getsockname()[1]
            up.set()
            await asyncio.Future()

    asyncio.run(m())


threading.Thread(target=bg, daemon=True).start()
up.wait()


class G(GatewayClient):
    async def start(self, **k):
        try:
            await super().start(**k)
            r = "returned"
        except BaseException as e:
            r = repr(e)
            raise
        finally:
            open(f"task-{MODE}.txt", "w").write(r)

    async def _backoff_sleep(self, d):
        if MODE != "overflow":
            await super()._backoff_sleep(d)


dm.GatewayClient = functools.partial(G, f"ws://127.0.0.1:{port[0]}")
registry = Registry()
channel = dm.DiscordRealtimeChannel(
    bot_token="fake", public_key="aa" * 32, application_id="1"
)
