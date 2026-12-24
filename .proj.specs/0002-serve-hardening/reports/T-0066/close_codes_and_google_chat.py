"""T-0066: the close code the gateway receives, op 9 on a live session, large frames, and the Google Chat loop."""

import asyncio
import json
import logging
from websockets.asyncio.server import serve
from cantus.serve.channels._realtime import GatewayClient
from cantus.serve.channels import googlechat as g
from cantus.serve.channels._googlechat_internals import _FakeSubscriber

logging.disable(logging.CRITICAL)


class C(GatewayClient):
    limit = 10**9
    n = 0

    async def _backoff_sleep(s, d):
        s.n += 1
        if s.n >= s.limit:
            s._stop_event.set()


async def run(name, behave, limit=3):
    seen = []
    ops = []

    async def handler(ws):
        try:
            await ws.send(json.dumps({"op": 10, "d": {"heartbeat_interval": 45000}}))
            f = json.loads(await ws.recv())
            ops.append(f["op"])
            await behave(ws, f["op"])
            await ws.wait_closed()
            seen.append(ws.close_code)
        except Exception:
            seen.append(ws.close_code)

    async with serve(handler, "127.0.0.1", 0) as srv:
        c = C(f"ws://127.0.0.1:{srv.sockets[0].getsockname()[1]}")
        c.limit = limit
        await asyncio.wait_for(
            c.start(bot_token="f", intents=0, on_event=lambda e: None), 30
        )
    print(
        name,
        "| ops",
        ops,
        "| close code the gateway received",
        seen,
        "| gave up by itself:",
        c.n < limit,
        "|",
        repr(c.last_error)[:110],
    )


def R(t, d):
    return json.dumps({"op": 0, "t": t, "s": 1, "d": d})


async def ready(ws, op):
    await ws.send(R("READY", {"session_id": "S1"}) if op == 2 else R("RESUMED", {}))


async def op7(ws, op):
    await ready(ws, op)
    await ws.send(json.dumps({"op": 7, "d": None}))


async def op9t(ws, op):
    await ready(ws, op)
    await ws.send(json.dumps({"op": 9, "d": True}))


async def invalidated(ws, op):
    if op == 6:
        await ws.send(json.dumps({"op": 9, "d": False}))
        return
    await ready(ws, op)
    await ws.send(json.dumps({"op": 9, "d": False}))


async def big(ws, op):
    await ready(ws, op)
    await ws.send(R("GUILD_CREATE", {"x": "a" * (2**20 + 10)}))


async def resume4004(ws, op):
    if op == 2:
        await ready(ws, op)
        await ws.close(4000, "x")
    else:
        await ws.close(4004, "Authentication failed.")


async def gchat():
    delays = []
    err = RuntimeError("stream broke")
    rs = asyncio.sleep

    async def fs(d, *a):
        delays.append(d)
        await rs(0)

    class Sub(_FakeSubscriber):
        def subscribe(s, *a, **k):
            f = super().subscribe(*a, **k)
            s.fail_future(err)
            return f

    ch = g.GoogleChatPubSubChannel("c", "s", "sp")
    ch._build_subscriber = lambda: Sub()
    g.asyncio.sleep = fs
    try:
        await asyncio.wait_for(ch.connect(), 10)
    finally:
        g.asyncio.sleep = rs
    print(
        "googlechat, quiet subscription, every stream fails | sleeps",
        delays,
        "| gave up, last_error",
        repr(ch.last_error),
    )
    # stream that ends without error and without disconnect
    n = 0

    class Sub2(_FakeSubscriber):
        def subscribe(s, *a, **k):
            nonlocal n
            n += 1
            f = super().subscribe(*a, **k)
            f.trigger_done()
            return f

    ch = g.GoogleChatPubSubChannel("c", "s", "sp")
    ch._build_subscriber = lambda: Sub2()
    t = asyncio.create_task(ch.connect())
    await rs(1)
    await ch.disconnect()
    await t
    print("googlechat, stream ends normally by itself | reopened in 1 s:", n)


async def main():
    await run("op 7 after READY", op7)
    await run("op 9 true after READY", op9t)
    await run(
        "active session invalidated each time (READY then op 9 false)", invalidated, 100
    )
    await run("event above 1 MiB", big)
    await run("4004 on RESUME", resume4004, 4)
    await gchat()


asyncio.run(main())
