"""T-0066: a gateway that accepts the WebSocket and never sends HELLO. Loopback only."""

import asyncio

from websockets.asyncio.server import serve

from cantus.serve.channels._realtime import GatewayClient


async def main() -> None:
    connections = 0

    async def silent(ws):
        nonlocal connections
        connections += 1
        await ws.wait_closed()

    async with serve(silent, "127.0.0.1", 0) as server:
        client = GatewayClient(f"ws://127.0.0.1:{server.sockets[0].getsockname()[1]}")
        task = asyncio.create_task(
            client.start(bot_token="fake", intents=0, on_event=print)
        )
        # Longer than two keepalive rounds of the websockets library (20 s interval, 20 s timeout).
        await asyncio.sleep(45)
        print(
            f"after 45 s: connections {connections}, still waiting: {not task.done()}, last_error {client.last_error!r}"
        )
        await client.stop()
        task.cancel()


asyncio.run(main())
