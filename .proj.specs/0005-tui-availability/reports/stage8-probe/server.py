"""server.py <port> <mode-file>: a stub `cantus serve` whose behaviour is the word in the mode file.

fast            small honest answers
drip-<path>     that path (introspection, health, workflow) sends one byte a second
late-r0         the first request for the trace of run r0 takes 3 s, every other answer is immediate
gzip            /introspection is gzip-encoded whatever the client asked for
toolarge        /introspection is valid JSON of 1 MiB + 1 byte
tiny            /introspection holds about 1 MB of two-byte sessions
product         1000 nodes with one id and 1000 edges
wide            1000 sessions and 1000 Tools with long values, 1000 steps; just under 1 MiB
"""

import gzip
import json
import pathlib
import sys
import time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

MODE = pathlib.Path(sys.argv[2])
LOG = MODE.with_suffix(".log")
MIB = 1024 * 1024
LATE = []


def session(i, width=4):
    return {"id": f"r{i}", "source": "s" * width, "status": "completed", "started_at": "t", "event_count": 1}


BASE = {"sessions": [session(i) for i in range(3)], "tools": [], "queues": [], "permissions": {}, "dataflow": {}}
GRAPH = {"nodes": [{"id": "a"}] * 1000, "edges": [{"source": "a", "target": "a"}] * 1000}
WIDE = {
    **BASE,
    "sessions": [session(i, 400) for i in range(1000)],
    "tools": [{"name": f"t{i}", "description": "d" * 400, "args_schema": {}} for i in range(1000)],
}


def body(mode, name, path):
    if name == "health":
        return b'{"cantus_version": "stub"}'
    if name == "workflow":
        n, text = (1000, "x" * 900) if mode == "wide" else (1, "trace-of-" + path.rsplit("/", 1)[1])
        return json.dumps({"steps": [{"index": i, "kind": "k", "type": "t", "summary": text} for i in range(n)]}).encode()
    if mode == "toolarge":
        raw = json.dumps(BASE).encode()
        return raw + b" " * (MIB + 1 - len(raw))
    if mode == "tiny":
        return json.dumps({**BASE, "sessions": [0] * 500_000}, separators=(",", ":")).encode()
    return json.dumps({"product": {**BASE, "dataflow": GRAPH}, "wide": WIDE}.get(mode, BASE)).encode()


class Handler(BaseHTTPRequestHandler):
    def do_GET(self):
        name = "workflow" if "/workflows/" in self.path else self.path.strip("/")
        mode = MODE.read_text().strip()
        with LOG.open("a") as log:
            log.write(f"{mode} {self.path} {self.headers.get('accept-encoding')}\n")
        raw, slow = body(mode, name, self.path), mode == f"drip-{name}"
        if mode == "late-r0" and self.path.endswith("/r0") and not LATE:
            LATE.append(True)
            time.sleep(3)
        zipped = mode == "gzip" and name == "introspection"
        raw = gzip.compress(raw) if zipped else raw
        try:
            self.send_response(200)
            if zipped:
                self.send_header("Content-Encoding", "gzip")
            self.send_header("Content-Length", str(len(raw) + (600 if slow else 0)))
            self.end_headers()
            for _ in range(600 if slow else 0):
                self.wfile.write(b" ")
                self.wfile.flush()
                time.sleep(1)
            self.wfile.write(raw)
        except OSError:
            pass

    def log_message(self, *args):
        pass


ThreadingHTTPServer(("127.0.0.1", int(sys.argv[1])), Handler).serve_forever()
