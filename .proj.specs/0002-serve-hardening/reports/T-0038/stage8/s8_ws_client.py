"""A real WebSocket client: handshake to ws://127.0.0.1:<port>/ws with the given Host header (or the default)."""
import asyncio
import sys

import websockets


async def main() -> None:
    port, host = sys.argv[1], (sys.argv[2] if len(sys.argv) > 2 else None)
    headers = {"Host": host} if host else {}
    try:
        async with websockets.connect(f"ws://127.0.0.1:{port}/ws", additional_headers=headers) as ws:
            print(f"Host {host or '(default)'}: connected; first message:", await ws.recv())
    except websockets.exceptions.InvalidStatus as exc:
        print(f"Host {host}: handshake refused: HTTP", exc.response.status_code, exc.response.body.decode())


asyncio.run(main())
