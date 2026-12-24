"""The memory of the installed `cantus tui` in tmux while each answer has one long line.

usage: python memory_tui.py <environment with cantus> <plain|status|tabs>
"""

import socketserver
import subprocess
import sys
import threading
import time

ENV, KIND = sys.argv[1:]
END = b"\r\ncontent-length: 2\r\n\r\n{}"
ANSWER = {
    "plain": b"HTTP/1.1 200 OK" + END,
    "status": b"HTTP/1.1 200 " + b"R" * 60_000 + END,
    "tabs": b"HTTP/1.1 200 OK\r\nx: " + b"\ty" * 30_000 + END,
}[KIND]
answers = 0


class Handler(socketserver.StreamRequestHandler):
    def handle(self):
        global answers
        while self.rfile.readline().strip():
            pass
        answers += 1
        try:
            self.wfile.write(ANSWER)
        except OSError:
            pass


class Server(socketserver.ThreadingTCPServer):
    daemon_threads = True


def run(*line):
    return subprocess.run(line, capture_output=True, text=True).stdout


server = Server(("127.0.0.1", 0), Handler)
port = server.server_address[1]
threading.Thread(target=server.serve_forever, daemon=True).start()
tmux = ("tmux", "-L", f"memory{port}")
tui = f"exec {ENV}/bin/cantus tui --url http://127.0.0.1:{port} --poll-interval 0.2"
run(*tmux, "-f", "/dev/null", "new-session", "-d", "-x", "140", "-y", "40", tui)
pid, peak, begun = run(*tmux, "list-panes", "-F", "#{pane_pid}").strip(), 0, time.time()
while time.time() - begun < 20:
    peak = max(peak, int(run("ps", "-o", "rss=", "-p", pid).strip() or 0))
    time.sleep(0.3)
screen = run(*tmux, "capture-pane", "-p")
run(*tmux, "kill-server")
health = [line for line in screen.splitlines() if "up ·" in line or "server unreachable" in line]
print(f"{KIND:6} {answers:4} answers in 20 s: peak {peak / 1024:4.0f} MB; {health[0].strip(' │')[-60:] if health else '?'}")
