"""AC-15 / TR-73: default Settings, but uvicorn binds 0.0.0.0. Also carries a WebSocket route."""
import sys

import uvicorn
from starlette.websockets import WebSocket

from cantus.serve import serve
from s8_registry import registry

app = serve(registry)


async def echo(websocket: WebSocket) -> None:
    await websocket.accept()
    await websocket.send_text("hello")
    await websocket.close()


app.add_api_websocket_route("/ws", echo)
uvicorn.run(app, host="0.0.0.0", port=int(sys.argv[1]))
