import asyncio
import io
import json
import logging
import secrets
import sys
import threading
import http.server
import traceback
import httpx
import websockets
from websockets.asyncio.server import serve as wsserve
from cantus.serve.channels import line, telegram, discord, _realtime, googlechat

buf = io.StringIO()
logging.basicConfig(stream=buf, level="DEBUG")


class H(http.server.BaseHTTPRequestHandler):
    def do_POST(self):
        self.rfile.read(int(self.headers.get("content-length", 0)))
        self.send_response(200)
        self.end_headers()

    def log_message(self, *a):
        pass


srv = http.server.ThreadingHTTPServer(("127.0.0.1", 0), H)
threading.Thread(target=srv.serve_forever, daemon=True).start()
base = f"http://127.0.0.1:{srv.server_port}"


def cnt(t):
    o = buf.getvalue()
    lv = {}
    for entry in o.splitlines():
        if t[2:12] in entry:
            k = ":".join(entry.split(":")[:2])
            lv[k] = lv.get(k, 0) + 1
    buf.truncate(0)
    buf.seek(0)
    return lv


class A:
    pass


async def main():
    class ToLoopback(
        httpx.AsyncHTTPTransport
    ):  # Telegram's address is fixed in the code
        async def handle_async_request(self, r):
            r = httpx.Request(
                r.method,
                httpx.URL(base).copy_with(path="/telegram"),
                headers=r.headers,
                content=await r.aread(),
            )
            return await super().handle_async_request(r)

    mounts = {"all://api.telegram.org": ToLoopback()}
    async with httpx.AsyncClient(trust_env=False, mounts=mounts) as c:
        app = A()
        app.state = A()
        app.state.http_client = c
        line._LINE_REPLY_URL = base + "/x"
        discord._DISCORD_API_BASE = base
        googlechat._GOOGLE_CHAT_API_BASE = base
        for suffix in ("", "\n", "天", " "):
            t = "7" * 3 + ":" + secrets.token_hex(16)
            chans = {
                "line": (line.LineWebhookChannel("s", t + suffix), {}),
                "discord": (
                    discord.DiscordRealtimeChannel(t + suffix, "00" * 32, "1"),
                    {"channel_id": "1"},
                ),
                "discord-interaction": (
                    discord.DiscordRealtimeChannel("b", "00" * 32, "1"),
                    {"interaction": {"id": "1", "token": t + suffix}},
                ),
            }
            if not suffix:
                chans["telegram"] = (telegram.TelegramWebhookChannel("s", t), {})
            for n, (ch, m) in chans.items():
                ch._app = app
                msg = "ok"
                try:
                    await ch.send(m)
                except Exception as e:
                    msg = type(e).__name__ + (
                        " SECRET in traceback"
                        if t in traceback.format_exc()
                        else " clean"
                    )
                print(repr(suffix), n, msg, "log:", cnt(t))

    # gateway
    async def gw(ws):
        await ws.send(json.dumps({"op": 10, "d": {"heartbeat_interval": 40000}}))
        await ws.recv()
        await ws.close(4004, "x")

    async with wsserve(gw, "127.0.0.1", 0) as s:
        t = "MT" + secrets.token_hex(20)
        buf.truncate(0)
        buf.seek(0)
        g = _realtime.GatewayClient(f"ws://127.0.0.1:{s.sockets[0].getsockname()[1]}")
        await g.start(bot_token=t, intents=1, on_event=print)
        print(
            "gateway",
            [
                line.replace(t[:10], "<TOK>")[:170]
                for line in buf.getvalue().splitlines()
                if t[:6] in line
            ],
            cnt(t),
        )


print(sys.version.split()[0], websockets.__version__, httpx.__version__)
asyncio.run(main())
