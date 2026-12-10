"""A real WebSocket client: handshake to ws://127.0.0.1:<port>/ws, optionally through a 'relay' header."""
import asyncio
import sys

import websockets


async def main() -> None:
    port, relay = sys.argv[1], sys.argv[2] == "relay"
    headers = {"X-Forwarded-For": "1.2.3.4"} if relay else {}
    try:
        async with websockets.connect(f"ws://127.0.0.1:{port}/ws", additional_headers=headers) as ws:
            print("connected; first message:", await ws.recv())
    except websockets.exceptions.InvalidStatus as exc:
        print("handshake refused: HTTP", exc.response.status_code, exc.response.body.decode())


asyncio.run(main())
