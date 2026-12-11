"""A script-built app with one WebSocket route, served by uvicorn on 127.0.0.1 (stage 8, T-0038)."""
import sys

import uvicorn
from starlette.websockets import WebSocket

from cantus.config import Settings
from cantus.serve import serve
from s8_registry import registry

app = serve(registry, settings=Settings())


@app.websocket("/ws")
async def echo(websocket: WebSocket) -> None:
    await websocket.accept()
    await websocket.send_text("hello")
    await websocket.close()


uvicorn.run(app, host="127.0.0.1", port=int(sys.argv[1]))
