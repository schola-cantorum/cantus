"""Stage-8 stub (T-0041): replays the JSON in a fixture file and logs each request.

usage: stub_server.py <port> <fixture.json> <request.log>; the file is read again per request.
"""

import json
import sys
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

PORT, FIXTURE, LOG = int(sys.argv[1]), sys.argv[2], sys.argv[3]


class Handler(BaseHTTPRequestHandler):
    def do_GET(self) -> None:
        with open(FIXTURE, encoding="utf-8") as f:
            fixture = json.load(f)
        name = (
            "workflow"
            if self.path.startswith("/introspection/workflows/")
            else self.path.strip("/")
        )
        answer = fixture.get(name, {"status": 404, "body": {"detail": "Not Found"}})
        raw = json.dumps(answer["body"]).encode()
        with open(LOG, "a", encoding="utf-8") as f:
            f.write(f"{self.path} {answer['status']}\n")
        self.send_response(answer["status"])
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(raw)))
        self.end_headers()
        self.wfile.write(raw)

    def log_message(self, *args: object) -> None:
        pass


ThreadingHTTPServer(("127.0.0.1", PORT), Handler).serve_forever()
