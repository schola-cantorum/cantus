"""Shared by the registries: one Tool, and a stamp of what this very process imported."""

import json
import os
import platform
import sys
import cantus
import cantus.cli
import fastapi
import starlette
import uvicorn
from cantus import tool
from cantus.core.registry import Registry


@tool
def add(a: int, b: int) -> int:
    """Add two integers."""
    return a + b


registry = Registry(tools=[add])


def stamp(**more):
    with open(os.environ["S11_STAMP"], "a") as fh:
        fh.write(
            json.dumps(
                more
                or {
                    "pid": os.getpid(),
                    "argv0": sys.argv[0],
                    "executable": sys.executable,
                    "cantus": cantus.__file__,
                    "cantus.cli": cantus.cli.__file__,
                    "version": cantus.__version__,
                    "python": sys.version.split()[0],
                    "platform": platform.platform(),
                    "fastapi": fastapi.__version__,
                    "starlette": starlette.__version__,
                    "uvicorn": uvicorn.__version__,
                    "cwd": os.getcwd(),
                }
            )
            + "\n"
        )


stamp()


def _audit(event, args):
    # Fires inside this process on every socket.bind(), however short-lived the socket is.
    if event == "socket.bind":
        stamp(socket_bind=repr(args[1]))


sys.addaudithook(_audit)
