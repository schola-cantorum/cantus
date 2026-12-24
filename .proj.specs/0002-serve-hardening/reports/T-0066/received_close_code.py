"""What exc.rcvd / exc.sent hold per websockets version, at each point the client can meet a close."""

import asyncio
import websockets
from websockets.asyncio.server import serve
from websockets.asyncio.client import connect


async def case(name, code, when):
    async def h(ws):
        if when == "recv":
            await ws.close(code, "r")
            return
        await ws.send("hello")
        if when == "send":
            await ws.close(code, "r")
            return
        await ws.recv()
        await ws.close(code, "r")

    async with serve(h, "127.0.0.1", 0) as s:
        try:
            async with connect(f"ws://127.0.0.1:{s.sockets[0].getsockname()[1]}") as ws:
                await ws.recv()
                if when == "send":
                    await asyncio.sleep(0.05)
                await ws.send("identify")
                async for _ in ws:
                    pass
                print(name, "iterator ended")
        except Exception as e:
            print(
                name,
                type(e).__name__,
                "rcvd",
                e.rcvd and e.rcvd.code,
                "sent",
                e.sent and e.sent.code,
            )


async def main():
    print("websockets", websockets.__version__)
    for w in ("recv", "send", "iter"):
        await case(f"4004 at {w}:", 4004, w)
    await case("1000 at iter:", 1000, "iter")


asyncio.run(main())
