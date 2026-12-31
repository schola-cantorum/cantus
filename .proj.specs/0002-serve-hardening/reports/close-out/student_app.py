"""serve() plus the kinds of route a student may add. argv: port, Settings as JSON."""

import json
import pathlib
import sys
import tempfile
import warnings

import uvicorn
from fastapi import WebSocket
from starlette.staticfiles import StaticFiles

import cantus
from cantus import Registry, register_tool
from cantus.config import Settings
from cantus.serve import serve

warnings.simplefilter("ignore")


port = int(sys.argv[1])
reg = Registry()


def add(a: int, b: int) -> int:
    "add"
    return a + b


register_tool(add, registry=reg)
app = serve(reg, settings=Settings(port=port, **json.loads(sys.argv[2])))


@app.post("/{agent}/run")
def run(agent: str):
    print("ROUTE RAN run agent=" + agent, flush=True)
    return {"agent": agent}


@app.websocket("/{room}/ws")
async def ws(w: WebSocket, room: str):
    await w.accept()
    m = await w.receive_text()
    print("ROUTE RAN ws room=" + room + " message=" + m, flush=True)
    await w.send_text("answer from the agent: secret-" + room)
    await w.close()


d = pathlib.Path(tempfile.mkdtemp())
(d / "index.html").write_text("STATIC-FILE")
app.mount("/", StaticFiles(directory=d))
print(
    "version",
    cantus.__version__,
    "has guard",
    (pathlib.Path(cantus.__file__).parent / "serve/_guard.py").exists(),
    flush=True,
)
uvicorn.run(app, host="127.0.0.1", port=port, log_level="warning")
