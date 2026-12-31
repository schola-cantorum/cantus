"""A real `cantus serve` with the log at INFO: Telegram's and an interaction's `send()` against loopback."""

import http.server
import json
import os
import pathlib
import secrets
import signal
import socket
import subprocess
import sys
import tempfile
import threading
import time
import urllib.request

APP = '''
import logging, os
logging.basicConfig(level="INFO")
import httpx
from cantus import Registry
from cantus.serve import TelegramWebhookChannel, DiscordRealtimeChannel
registry = Registry()
telegram = TelegramWebhookChannel("made-up", os.environ["P_BOT"])
class ToLoopback(httpx.AsyncBaseTransport):
    inner = httpx.AsyncHTTPTransport()
    async def handle_async_request(self, r):
        url = httpx.URL(os.environ["P_PLATFORM"]).copy_with(raw_path=r.url.raw_path)
        return await self.inner.handle_async_request(httpx.Request(r.method, url, content=await r.aread()))
class Go:
    """The student's own part: a route that answers through both platforms."""
    def receive(self): return {}
    def send(self, message): pass
    def mount(self, app):
        async def go():
            app.state.http_client = httpx.AsyncClient(transport=ToLoopback())
            discord = DiscordRealtimeChannel("made-up", "00" * 32, "1")
            discord._app = app
            await telegram.send({"chat_id": 1, "text": "x"})
            await discord.send({"interaction": {"id": "7", "token": os.environ["P_INTERACTION"]}})
            return "sent"
        app.add_api_route("/go", go)
go = Go()
'''


class Platform(http.server.BaseHTTPRequestHandler):
    paths = []

    def do_POST(self):
        self.rfile.read(int(self.headers["Content-Length"]))
        self.paths.append(self.path)
        self.send_response(200)
        self.end_headers()

    def log_message(self, *args):
        return None


server = http.server.ThreadingHTTPServer(("127.0.0.1", 0), Platform)
threading.Thread(target=server.serve_forever, daemon=True).start()
bot, interaction = f"1:{secrets.token_hex(16)}", secrets.token_hex(16)
with tempfile.TemporaryDirectory() as folder, socket.socket() as probe:
    pathlib.Path(folder, "info_app.py").write_text(APP)
    probe.bind(("127.0.0.1", 0))
    port = probe.getsockname()[1]
    probe.close()
    env = {k: v for k, v in os.environ.items() if "proxy" not in k.lower()}
    env |= {"PYTHONPATH": folder, "P_BOT": bot, "P_INTERACTION": interaction, "P_PLATFORM": f"http://127.0.0.1:{server.server_port}"}
    with open(pathlib.Path(folder, "out"), "w+") as out:
        running = subprocess.Popen([sys.executable, "-m", "cantus", "serve", "--registry-import", "info_app:registry", "--channels", "info_app:telegram", "info_app:go", "--port", str(port)], env=env, stdout=out, stderr=subprocess.STDOUT, cwd=folder)
        for _ in range(200):
            if "running on" in pathlib.Path(folder, "out").read_text():
                break
            time.sleep(0.1)
        answer = json.load(urllib.request.build_opener(urllib.request.ProxyHandler({})).open(f"http://127.0.0.1:{port}/go", timeout=20))
        running.send_signal(signal.SIGINT)
        running.wait(20)
        text = pathlib.Path(folder, "out").read_text()
got = [bot in Platform.paths[0], interaction in Platform.paths[1]]
print("answer:", answer, "| the platforms got the tokens:", got, "| bot token in the output:", text.count(bot), "| interaction token:", text.count(interaction))
print("\n".join("  " + line.replace(bot, "<BOT>").replace(interaction, "<INTERACTION>") for line in text.splitlines() if "HTTP Request" in line))
