"""Stage-8 target for the WebSocket row: the app from serve() plus one WebSocket route, under uvicorn."""
import sys

import uvicorn
from starlette.websockets import WebSocket

from cantus import tool
from cantus.config import Settings
from cantus.core.registry import Registry
from cantus.serve import serve


@tool
def add(a: int, b: int) -> int:
    """Add two integers."""
    return a + b


app = serve(Registry(tools=[add]), settings=Settings())


async def echo(websocket: WebSocket) -> None:
    await websocket.accept()
    await websocket.send_text("hello")
    await websocket.close()


app.add_api_websocket_route("/ws", echo)

if __name__ == "__main__":
    uvicorn.run(app, host="127.0.0.1", port=int(sys.argv[1]), log_level="info")
