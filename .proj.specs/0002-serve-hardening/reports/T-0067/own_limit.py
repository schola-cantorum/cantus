"""T-0067: how a session ends when the client's own limit of 16 MiB was hit, and when it was not.

The client is the one of the checkout; the limit is set here. The gateway is on loopback.
Usage, from the repository root: `PYTHONPATH=. .venv/bin/python <this file>`. For another version of
websockets: `uv pip install --target <folder> websockets==17.4`, then `PYTHONPATH=.:<folder>`.
"""

import asyncio
import json
import logging
import platform

import websockets
from websockets.asyncio.server import serve

import cantus.serve.channels._realtime as realtime

LIMIT = 16 * 2**20
HELLO = {"op": 10, "d": {"heartbeat_interval": 45000}}
READY = {"op": 0, "t": "READY", "s": 1, "d": {"session_id": "S"}}
realtime._MAX_EVENT_BYTES = LIMIT
logging.disable(logging.CRITICAL)


def event(size):
    empty = {"op": 0, "t": "TEST_EVENT", "s": 2, "d": ""}
    return json.dumps({**empty, "d": "a" * (size - len(json.dumps(empty)))})


def pieces(size):
    text = event(size)
    return [text[i : i + 2**20] for i in range(0, size, 2**20)]


async def lost(ws):
    ws.transport.abort()


async def too_large_then_close(ws):
    await ws.send(event(LIMIT + 1))
    await ws.close(4004)


CASES = {
    "limit - 1": lambda ws: ws.send(event(LIMIT - 1)),
    "limit": lambda ws: ws.send(event(LIMIT)),
    "limit + 1": lambda ws: ws.send(event(LIMIT + 1)),
    "limit + 1 KiB": lambda ws: ws.send(event(LIMIT + 1024)),
    "2 x limit": lambda ws: ws.send(event(2 * LIMIT)),
    "limit, in pieces of 1 MiB": lambda ws: ws.send(pieces(LIMIT)),
    "limit + 1, in pieces of 1 MiB": lambda ws: ws.send(pieces(LIMIT + 1)),
    "limit + 1, then close 4004": too_large_then_close,
    "limit + 1 instead of HELLO": lambda ws: ws.send(event(LIMIT + 1)),
    "the gateway closes with 1009": lambda ws: ws.close(1009),
    "the gateway closes with 4000": lambda ws: ws.close(4000),
    "connection lost": lost,
}


def describe(exc):
    if not isinstance(exc, websockets.exceptions.ConnectionClosed):
        # The library cut the message to the limit instead of refusing it.
        return f"{type(exc).__name__} -> own limit: False"
    received, sent = (close and close.code for close in (exc.rcvd, exc.sent))
    own = received is None and sent == 1009
    cause = type(exc.__cause__).__name__
    return f"received {received}, sent {sent}, __cause__ {cause} -> own limit: {own}"


async def run(case, compression):
    ends, events = [], []

    async def gateway(ws):
        try:
            if "HELLO" not in case:
                await ws.send(json.dumps(HELLO))
                await ws.recv()
                await ws.send(json.dumps(READY))
            await CASES[case](ws)
            await ws.wait_closed()
        except websockets.exceptions.ConnectionClosed:
            pass

    async with serve(gateway, "127.0.0.1", 0, compression=compression) as server:
        port = server.sockets[0].getsockname()[1]
        client = realtime.GatewayClient(f"ws://127.0.0.1:{port}")
        done = asyncio.Event()

        async def no_reconnect(delay):
            ends.append(client.last_error)
            done.set()
            await client.stop()

        def on_event(frame):
            if frame["t"] == "TEST_EVENT":
                events.append(frame)
                done.set()

        client._backoff_sleep = no_reconnect
        task = asyncio.create_task(
            client.start(bot_token="fake", intents=0, on_event=on_event)
        )
        await asyncio.wait_for(done.wait(), 15)
        result = "delivered"
        if not events:
            result = describe(ends[0])
        await client.stop()
        await asyncio.wait({task}, timeout=5)
    print(f"  {case:31} {compression or 'plain':8} {result}")


async def main():
    print(
        f"websockets {websockets.__version__}, Python {platform.python_version()}, {platform.platform()}"
    )
    for case in CASES:
        for compression in (None, "deflate"):
            await run(case, compression)


asyncio.run(main())
