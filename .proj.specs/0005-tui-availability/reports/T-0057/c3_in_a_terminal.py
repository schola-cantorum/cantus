"""Run the block of C3 as the guide has it, in tmux, against a server that needs 7 s for each answer.

    .venv/bin/python c3_in_a_terminal.py <env>/bin/python

Only the address is changed. Default `cantus tui` could not show this server: it gives a request 5 s.
"""

from __future__ import annotations

import subprocess
import sys
import tempfile
import threading
import time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

ROOT = Path(__file__).resolve().parents[4]
GUIDE = ROOT / "docs/migrations/MIGRATION_v0.7.1_to_v0.7.2.md"


class Slow(BaseHTTPRequestHandler):
    def log_message(self, *args: object) -> None:
        pass

    def do_GET(self) -> None:
        time.sleep(7)
        body = b'{"cantus_version": "slow-9.9"}' if self.path == "/health" else b'{"sessions": []}'
        try:
            self.send_response(200)
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)
        except OSError:
            pass


def tmux(*what: str) -> str:
    return subprocess.run(["tmux", "-L", "cantus-c3", *what], capture_output=True, text=True, check=True).stdout


def main(python: str) -> int:
    text = GUIDE.read_text(encoding="utf-8")
    block = text[text.index("app = CantusTUI(client=IntrospectionClient(") :].split("```")[0]
    block = text.split(block)[0].rsplit("```python\n", 1)[1] + block
    server = ThreadingHTTPServer(("127.0.0.1", 0), Slow)
    threading.Thread(target=server.serve_forever, daemon=True).start()
    print(subprocess.run([python, str(Path(__file__).with_name("identity.py"))], capture_output=True, text=True).stdout.strip())
    with tempfile.TemporaryDirectory() as folder:
        program = Path(folder) / "c3.py"
        program.write_text(block.replace("127.0.0.1:8765", f"127.0.0.1:{server.server_port}"), encoding="utf-8")
        shell = f"NO_PROXY=127.0.0.1 no_proxy=127.0.0.1 {python} -B {program}; echo STATUS $?; sleep 30"
        tmux("new-session", "-d", "-x", "140", "-y", "40", shell)
        try:
            end = time.monotonic() + 25
            while (shown := "up · cantus slow-9.9" in tmux("capture-pane", "-p")) is False and time.monotonic() < end:
                time.sleep(0.5)
            print("Health shows the server that needs 7 s:", shown)
            tmux("send-keys", "q")
            time.sleep(1.5)
            status = [line for line in tmux("capture-pane", "-p").splitlines() if line.startswith("STATUS")]
            print("after q:", status)
        finally:
            tmux("kill-server")
    return 0 if shown and status == ["STATUS 0"] else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1]))
