"""T-0037 relay probe: report what a relay delivers to uvicorn.

A plain ASGI app, no cantus import and no side effects. Every HTTP request is
answered with a JSON object holding the request's `scope["server"]`,
`scope["client"]`, `scope["root_path"]`, method, path and raw headers, and the
same object is appended as one line to the file named by `RELAY_PROBE_LOG`
(default `relay-probe.jsonl` in the working directory).

Run: python echo_scope.py [--host 127.0.0.1] [--port 8765] [--label NAME]
"""

from __future__ import annotations

import argparse
import json
import os
import sys
import time


def make_app(label: str):
    log_path = os.environ.get("RELAY_PROBE_LOG", "relay-probe.jsonl")

    async def app(scope, receive, send):
        if scope["type"] == "lifespan":
            while True:
                message = await receive()
                if message["type"] == "lifespan.startup":
                    await send({"type": "lifespan.startup.complete"})
                elif message["type"] == "lifespan.shutdown":
                    await send({"type": "lifespan.shutdown.complete"})
                    return
        if scope["type"] != "http":
            return
        record = {
            "label": label,
            "time": time.strftime("%Y-%m-%dT%H:%M:%S%z"),
            "server": scope.get("server"),
            "client": scope.get("client"),
            "root_path": scope.get("root_path", ""),
            "method": scope["method"],
            "path": scope["path"],
            "headers": [[k.decode("latin-1"), v.decode("latin-1")] for k, v in scope["headers"]],
        }
        with open(log_path, "a", encoding="utf-8") as handle:
            handle.write(json.dumps(record) + "\n")
        body = json.dumps(record, indent=2).encode()
        await send({"type": "http.response.start", "status": 200,
                    "headers": [(b"content-type", b"application/json")]})
        await send({"type": "http.response.body", "body": body})

    return app


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--host", default="127.0.0.1")
    parser.add_argument("--port", type=int, default=8765)
    parser.add_argument("--label", default="direct")
    args = parser.parse_args()
    import uvicorn

    # uvicorn defaults, as `cantus serve` runs it (cantus/cli.py: uvicorn.run(app, host=..., port=...)).
    uvicorn.run(make_app(args.label), host=args.host, port=args.port)
    return 0


if __name__ == "__main__":
    sys.exit(main())
