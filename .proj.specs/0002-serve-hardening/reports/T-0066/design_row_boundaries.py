"""T-0066, design check: the boundaries of rows 5 to 11b against wrong implementations.

Throwaway: run with a patched copy of `cantus/` first on PYTHONPATH. Loopback only. Not the ticket's tests.
"""

import asyncio
import json
import logging

from websockets.asyncio.server import serve

import cantus.serve.channels._realtime as r

now = 0.0
r.monotonic = lambda: now
records = []


class Keep(logging.Handler):
    def emit(self, record):
        records.append(record)


logging.getLogger("cantus").addHandler(Keep())
logging.getLogger("cantus").setLevel(logging.DEBUG)
logging.getLogger("cantus").propagate = False

READY = {"op": 0, "t": "READY", "s": 1, "d": {"session_id": "S"}}
RESUMED = {"op": 0, "t": "RESUMED", "s": 2, "d": {}}
NO, YES = {"op": 9, "d": False}, {"op": 9, "d": True}


async def run(script, last=None):
    """Each script item is one session: frames to send, then a close code, "abort" or None."""
    global now
    now, ops, waits = 0.0, [], []
    records.clear()
    items = iter(script)

    async def handler(ws):
        try:
            await ws.send(json.dumps({"op": 10, "d": {"heartbeat_interval": 45000}}))
            ops.append(json.loads(await ws.recv())["op"])
            for step in next(items):
                if isinstance(step, dict):
                    await ws.send(json.dumps(step))
                elif step == "abort":
                    ws.transport.abort()
                else:
                    await ws.close(step)
            await ws.wait_closed()
        except Exception:
            pass

    async with serve(handler, "127.0.0.1", 0) as server:
        client = r.GatewayClient(f"ws://127.0.0.1:{server.sockets[0].getsockname()[1]}")

        async def wait(delay):
            global now
            waits.append(round(delay))
            now += delay if last is None else last
            if len(waits) >= len(script):
                client._stop_event.set()

        client._backoff_sleep = wait
        await asyncio.wait_for(
            client.start(bot_token="fake", intents=0, on_event=lambda e: None), 50
        )
    warned = sum(1 for x in records if x.levelno == logging.WARNING)
    return ops, waits, len(waits) >= len(script), warned


async def main():
    bad = []

    def check(name, ok):
        if not ok:
            bad.append(name)

    lost = [[READY, "abort"]] + [[RESUMED, "abort"]] * 99
    _, waits, _, _ = await run(lost)
    check("row 5, exact waits", waits == [1, 2, 4, 8, 16, 32] + [60] * 94)

    refusal = [NO]
    script = [refusal] * 9 + [[READY, "abort"], [NO]] + [refusal] * 9
    ops, _, runs, _ = await run(script)
    check("row 6, nine, READY, lost, RESUME refused, nine", runs and ops[10] == 6)
    _, _, runs, _ = await run(script + [refusal, refusal])
    check("row 6, the next stops", not runs)

    for name, end in {
        "lost": ["abort"],
        "1000": [1000],
        "4000": [4000],
        "op 7": [{"op": 7, "d": None}],
        "op 9 true": [YES],
    }.items():
        nine = [x for _ in range(9) for x in (refusal, end)]
        _, _, runs, _ = await run(nine)
        check(f"row 7, {name} after each of nine", runs)
        ops, _, runs, _ = await run(nine + [refusal, refusal])
        check(f"row 7, {name}, the tenth stops", not runs and len(ops) == 19)
    for code in (1000, 4000, 4009, "abort"):
        ops, _, runs, _ = await run([[NO, code]] * 12)
        check(f"row 7, {code} right after op 9", not runs and len(ops) == 10)

    for code in (4007, 4009):
        ops, *_ = await run([[READY, code], [NO]])
        check(f"row 9, {code} right after READY", ops == [2, 2])
        ops, *_ = await run([[READY, "abort"], [code], [NO]])
        check(f"row 9, {code} in answer to RESUME", ops == [2, 6, 2])

    _, waits, _, _ = await run(
        [[READY, "abort"]] + [[RESUMED, "abort"]] * 9 + [[NO], [NO]], last=3600.0
    )
    check("row 11b, RESUME refused just now, last IDENTIFY 10 h ago", waits[10] == 60)

    for name, script in {
        "op 9 true after IDENTIFY": [[YES], [NO]],
        "op 9 false after READY": [[READY, NO], [NO]],
        "op 7 before READY": [[{"op": 7, "d": None}], [NO]],
        "1000 before READY": [[1000], [NO]],
        "4000 before READY": [[4000], [NO]],
        "4009 after READY": [[READY, 4009], [NO]],
    }.items():
        _, _, _, warned = await run(script[:1])
        check(f"row 8, one WARNING: {name} (got {warned})", warned == 1)
    _, _, _, warned = await run([[READY, "abort"], [NO]])
    check(
        f"row 8, one WARNING each: lost, then RESUME refused (got {warned})",
        warned == 2,
    )
    print("caught by: " + "; ".join(bad) if bad else "passes every boundary")


asyncio.run(main())
