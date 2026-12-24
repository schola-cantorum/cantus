"""T-0066, design check: three simulated days. Sessions run against a loopback gateway, waits advance a fake clock.

Needs `design_prototype.patch` applied to a copy of `cantus/`; put that copy first on PYTHONPATH. Arguments, if any, select scenarios by a word of their name.
"""

import asyncio
import random
import sys
import json
import logging
import websockets
from websockets.asyncio.server import serve
import cantus.serve.channels._realtime as r

logging.disable(logging.CRITICAL)


class Clock:
    t = 0.0


clock = Clock()
r.monotonic = lambda: clock.t


async def day(name, behave, live=0.0):
    if sys.argv[1:] and not any(word in name for word in sys.argv[1:]):
        return
    clock.t = 0.0
    idents = []

    async def h(ws):
        try:
            await ws.send(json.dumps({"op": 10, "d": {"heartbeat_interval": 45000}}))
            op = json.loads(await ws.recv())["op"]
            if op == 2:
                idents.append(clock.t)
            clock.t += live
            await behave(ws, op)
            await ws.wait_closed()
        except Exception:
            pass

    async with serve(h, "127.0.0.1", 0) as s:
        c = r.GatewayClient(f"ws://127.0.0.1:{s.sockets[0].getsockname()[1]}")
        n = 0

        async def sl(d):
            nonlocal n
            n += 1
            assert d > 0
            clock.t += d
            too_many = len(idents) > 1000 and idents[-1] - idents[-1001] < 86400
            if clock.t > 3 * 86400 or too_many:
                c._stop_event.set()

        c._backoff_sleep = sl
        ended = "still running"
        try:
            await asyncio.wait_for(
                c.start(bot_token="f", intents=0, on_event=lambda e: None), 50
            )
            if not c._stop_event.is_set():
                ended = "stopped by itself"
        except OverflowError:
            ended = "OverflowError"
    worst = max(sum(1 for x in idents if a <= x < a + 86400) for a in idents)
    print(
        f"ws {websockets.__version__} | {name}: IDENTIFYs in the worst 24 h: {worst}, {ended} after {clock.t / 3600:.1f} h, first gaps {[round(b - a) for a, b in zip(idents, idents[1:])][:10]}"
    )


def R(t):
    return json.dumps({"op": 0, "t": t, "s": 1, "d": {"session_id": "S"}})
I9 = json.dumps({"op": 9, "d": False})


async def inval(ws, op):
    if op == 2:
        await ws.send(R("READY"))
    await ws.send(I9)


async def refuse(ws, op):
    await ws.send(I9)


async def c4000(ws, op):
    await ws.close(4000, "x")


async def op7(ws, op):
    if op == 2:
        await ws.send(R("READY"))
        await ws.send(json.dumps({"op": 7, "d": None}))
    else:
        await ws.send(I9)


async def c4009(ws, op):
    if op == 2:
        await ws.send(R("READY"))
    await ws.close(4009, "x")



async def resumed(ws, op):
    if op == 2:
        await ws.send(R("READY"))
        await ws.close(4000, "x")
    else:
        await ws.send(R("RESUMED"))
        await ws.send(I9)


def mixed(seed):
    """A random gateway: every session ends in a way drawn from `ENDS`."""
    rng = random.Random(seed)

    async def behave(ws, op):
        clock.t += rng.choice([0, 0, 0, 1, 50, 500])
        await rng.choice(ENDS)(ws, op)

    return behave


async def op9true(ws, op):
    await ws.send(json.dumps({"op": 9, "d": True}))


async def main():
    await day("READY then op 9 false, every time", inval)
    await day("the same, session lives 30 s", inval, 30)
    await day("4000 before READY, every time", c4000)
    await day("op 7 after READY, RESUME refused", op7)
    await day("READY then 4009, every time", c4009)
    await day("READY, lost, RESUMED, op 9 false", resumed)
    await day("every IDENTIFY refused", refuse)


    for seed in range(4):
        await day(f"random ends, seed {seed}", mixed(seed))


ENDS = [inval, c4000, op7, c4009, op9true, resumed]
asyncio.run(main())
