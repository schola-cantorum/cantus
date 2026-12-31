"""T-0066: every way a session ends, against a fake gateway on loopback. Never contacts Discord."""

import asyncio
import json
import logging
import sys
import cantus
from websockets.asyncio.server import serve
from cantus.serve.channels._realtime import GatewayClient

logging.basicConfig(
    level=logging.INFO, format="    LOG %(levelname)s %(message)s", stream=sys.stdout
)
logging.getLogger("websockets").setLevel(logging.ERROR)
real_sleep = asyncio.sleep


class C(GatewayClient):
    def __init__(s, uri, limit):
        super().__init__(gateway_url=uri)
        s.sleeps = []
        s.limit = limit
        s.states = []

    async def _backoff_sleep(s, d):
        s.sleeps.append(d)
        s.states.append(
            (type(s.last_error).__name__, str(s.last_error)[:90], s._session_id, s._seq)
        )
        if len(s.sleeps) >= s.limit:
            s._stop_event.set()


async def hello(ws, i=45000):
    await ws.send(json.dumps({"op": 10, "d": {"heartbeat_interval": i}}))


async def ready(ws):
    await ws.send(
        json.dumps(
            {
                "op": 0,
                "t": "READY",
                "s": 1,
                "d": {"session_id": "S1", "resume_gateway_url": "ws://example.invalid"},
            }
        )
    )


ops = []


def h(first, after_ready=False, interval=45000):
    async def handler(ws):
        try:
            await hello(ws, interval)
            f = json.loads(await ws.recv())
            ops.append(f["op"])
            if after_ready:
                if f["op"] == 2:
                    await ready(ws)
                else:
                    await ws.send(
                        json.dumps({"op": 0, "t": "RESUMED", "s": 2, "d": {}})
                    )
            await first(ws)
        except Exception:
            pass

    return handler


def close(code, reason=""):
    async def f(ws):
        await ws.close(code, reason)

    return f


def send(o):
    async def f(ws):
        await ws.send(json.dumps(o))
        await ws.wait_closed()

    return f


async def silent(ws):
    await ws.wait_closed()


async def drop(ws):
    ws.transport.abort()


async def raw_nohello(ws):
    await ws.send(json.dumps({"op": 0}))
    await ws.wait_closed()


async def badjson(ws):
    await ws.send("{nope")
    await ws.wait_closed()


CODES = {
    4000: "Unknown error",
    4001: "Unknown opcode",
    4002: "Decode error",
    4003: "Not authenticated",
    4004: "Authentication failed.",
    4005: "Already authenticated",
    4007: "Invalid seq",
    4008: "Rate limited",
    4009: "Session timed out",
    4010: "Invalid shard",
    4011: "Sharding required",
    4012: "Invalid API version",
    4013: "Invalid intent(s)",
    4014: "Disallowed intent(s).",
}
S = {}
for c, r in CODES.items():
    S[f"close{c}-before-READY"] = (h(close(c, r)), 3)
for c in (1000, 1001, 4007, 4009):
    S[f"close{c}-after-READY"] = (h(close(c, CODES.get(c, "")), True), 3)
S["tcp-abort-after-READY"] = (h(drop, True), 3)
S["op7-after-READY"] = (h(send({"op": 7, "d": None}), True), 3)
S["op9false-after-READY-or-RESUME"] = (h(send({"op": 9, "d": False}), True), 4)
S["op9true-after-READY"] = (h(send({"op": 9, "d": True}), True), 3)
S["op9false-to-IDENTIFY"] = (h(send({"op": 9, "d": False})), 50)
S["ack-miss-after-READY"] = (h(silent, True, 100), 2)
S["first-frame-not-HELLO"] = (raw_nohello, 2)
S["invalid-JSON-first"] = (badjson, 2)


async def scen(name):
    handler, limit = S[name]
    ops.clear()
    async with serve(handler, "127.0.0.1", 0) as srv:
        c = C(f"ws://127.0.0.1:{srv.sockets[0].getsockname()[1]}", limit)
        print("==", name)
        await asyncio.wait_for(
            c.start(bot_token="fake", intents=0, on_event=lambda e: None), 30
        )
        print(
            "  ops sent:",
            ops,
            "\n  backoffs:",
            c.sleeps,
            "\n  states:",
            c.states,
            "\n  end last_error:",
            repr(c.last_error)[:120],
            "stopped_by_harness:",
            len(c.sleeps) >= limit,
        )


async def refused():
    print("== nothing-listening")
    c = C("ws://127.0.0.1:1", 3)
    await c.start(bot_token="fake", intents=0, on_event=lambda e: None)
    print("  backoffs:", c.sleeps, repr(c.last_error)[:100])


async def overflow():
    """healthy sessions: READY, some events, then close 1001; count to the end"""
    logging.disable(logging.CRITICAL)
    ops.clear()
    async with serve(h(close(1001), True), "127.0.0.1", 0) as srv:
        c = C(f"ws://127.0.0.1:{srv.sockets[0].getsockname()[1]}", 10**9)
        t = asyncio.create_task(
            c.start(bot_token="fake", intents=0, on_event=lambda e: None)
        )
        try:
            await t
            r = "returned"
        except BaseException as e:
            r = repr(e)
        print(
            "== healthy-sessions-forever\n  sessions opened:",
            len(ops),
            "backoffs:",
            len(c.sleeps),
            "first",
            c.sleeps[:8],
            "last",
            c.sleeps[-1],
            "\n  start() ended with:",
            r,
            "last_error:",
            repr(c.last_error)[:80],
        )
    logging.disable(logging.NOTSET)


async def shutdown_in_backoff():
    print("== stop()-during-60s-backoff")
    c = GatewayClient(gateway_url="ws://127.0.0.1:1")

    async def long(d):
        await real_sleep(60)

    c._backoff_sleep = long
    t = asyncio.create_task(c.start(bot_token="f", intents=0, on_event=lambda e: None))
    await real_sleep(0.2)
    await c.stop()
    done, _ = await asyncio.wait({t}, timeout=1)
    print("  task done 1 s after stop():", bool(done))
    t.cancel()


async def main():
    print("cantus", cantus.__version__)

    tot = 0
    n = 1
    while n < 1000:
        tot += min(60, 2 ** (n - 1))
        n += 1
    print(f"computed wait before the 1000th attempt: {tot} s = {tot / 3600:.1f} h")
    for n in S:
        await scen(n)
    await refused()
    await shutdown_in_backoff()
    await overflow()


asyncio.run(main())
