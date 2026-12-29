"""No token of a channel in what `send()` raises or httpx logs (T-0076). All servers are on loopback."""

from __future__ import annotations

import contextlib
import http.server
import logging
import secrets
import threading
import traceback
from types import SimpleNamespace

import pytest

pytest.importorskip("fastapi")
httpx = pytest.importorskip("httpx")

from cantus.serve import _outbound  # noqa: E402
from cantus.serve.channels.discord import DiscordRealtimeChannel  # noqa: E402
from cantus.serve.channels.line import LineWebhookChannel  # noqa: E402
from cantus.serve.channels.telegram import TelegramWebhookChannel  # noqa: E402


@contextlib.contextmanager
def _platform():
    """A server that takes every POST. Yields its address and the requests it got."""
    seen = []

    class Handler(http.server.BaseHTTPRequestHandler):
        def do_POST(self):
            self.rfile.read(int(self.headers["Content-Length"]))
            seen.append((self.path, self.headers.get("Authorization")))
            self.send_response(200)
            self.end_headers()

        def log_message(self, *args):
            return None

    server = http.server.ThreadingHTTPServer(("127.0.0.1", 0), Handler)
    thread = threading.Thread(target=server.serve_forever, args=(0.01,))
    thread.start()
    try:
        yield f"http://127.0.0.1:{server.server_port}", seen
    finally:
        server.shutdown()
        thread.join()
        server.server_close()


class _ToLoopback(httpx.AsyncBaseTransport):
    """Sends every request to the platform's stand-in; httpx still logs the address it was given."""

    def __init__(self, address):
        self._address = httpx.URL(address)
        self._transport = httpx.AsyncHTTPTransport()

    async def handle_async_request(self, request):
        # A new request, because httpx logs the first one after the answer.
        url = self._address.copy_with(raw_path=request.url.raw_path)
        headers = [(name, value) for name, value in request.headers.raw if name != b"Host"]
        led = httpx.Request(request.method, url, headers=headers, content=await request.aread())
        return await self._transport.handle_async_request(led)

    async def aclose(self):
        await self._transport.aclose()


_BUILT = httpx.AsyncClient


@contextlib.asynccontextmanager
async def _client(address, monkeypatch):
    """The client an application builds, led to `address`."""
    monkeypatch.setattr(
        httpx, "AsyncClient", lambda **kwargs: _BUILT(transport=_ToLoopback(address), **kwargs)
    )
    async with _outbound.http_client() as client:
        yield client


def _line(token):
    return LineWebhookChannel("made-up", token), {}, "channel_line_access_token"


def _discord(token):
    channel = DiscordRealtimeChannel(token, "00" * 32, "1")
    return channel, {"channel_id": "1"}, "channel_discord_bot_token"


BOTH = pytest.mark.parametrize("make", [_line, _discord], ids=["line", "discord"])


@pytest.mark.anyio("asyncio")
@BOTH
@pytest.mark.parametrize(
    "token", ["{}\n", "{}\r\n", "{} ", "{}\t", "{}天", "{0}\n{0}", "{}\x7f"], ids=ascii
)
async def test_a_token_that_cannot_be_sent_is_named_and_not_shown(make, token, monkeypatch):
    secret = secrets.token_hex(16)
    channel, message, setting = make(token.format(secret))

    with _platform() as (address, seen):
        async with _client(address, monkeypatch) as client:
            channel._app = SimpleNamespace(state=SimpleNamespace(http_client=client))
            with pytest.raises(ValueError) as caught:
                await channel.send(message)

    assert type(caught.value) is ValueError
    assert str(caught.value) == f"{setting} holds a character that cannot be sent in an HTTP header"
    assert (caught.value.__cause__, caught.value.__context__) == (None, None)
    assert secret not in "".join(traceback.format_exception(caught.value))
    assert seen == []


@pytest.mark.anyio("asyncio")
@BOTH
@pytest.mark.parametrize("start", ["", " "], ids=["plain", "space-in-front"])
async def test_a_token_that_can_be_sent_arrives_as_it_is(make, start, monkeypatch):
    token = start + "".join(chr(code) for code in range(0x21, 0x7F)) + " x"
    channel, message, _ = make(token)

    with _platform() as (address, seen):
        async with _client(address, monkeypatch) as client:
            channel._app = SimpleNamespace(state=SimpleNamespace(http_client=client))
            await channel.send(message)

    ((_, header),) = seen
    assert header.partition(" ")[2] == token


@pytest.mark.anyio("asyncio")
async def test_an_interaction_does_not_ask_for_the_bot_token(monkeypatch):
    channel, _, _ = _discord("cannot be sent\n")
    message = {"interaction": {"id": "1", "token": "made-up"}}

    with _platform() as (address, seen):
        async with _client(address, monkeypatch) as client:
            channel._app = SimpleNamespace(state=SimpleNamespace(http_client=client))
            await channel.send(message)

    assert [path for path, _ in seen] == ["/api/v10/interactions/1/made-up/callback"]


@pytest.mark.anyio("asyncio")
async def test_the_log_of_httpx_shows_no_token_in_an_address(monkeypatch, caplog):
    caplog.set_level(logging.INFO)
    secret = secrets.token_hex(16)
    telegram = TelegramWebhookChannel("made-up", f"123:{secret}")
    discord, _, _ = _discord("made-up")

    with _platform() as (address, seen):
        async with _client(address, monkeypatch) as client:
            for channel in (telegram, discord):
                channel._app = SimpleNamespace(state=SimpleNamespace(http_client=client))
            await telegram.send({})
            await discord.send({"interaction": {"id": "7", "token": secret}})

    assert [secret in path for path, _ in seen] == [True, True]  # the platforms do get it
    assert secret not in caplog.text
    lines = [record.getMessage() for record in caplog.records if record.name == "httpx"]
    assert lines == [
        'HTTP Request: POST https://api.telegram.org/bot***/sendMessage "HTTP/1.0 200 OK"',
        'HTTP Request: POST https://discord.com/api/v10/interactions/7/***/callback "HTTP/1.0 200 OK"',
    ]


@pytest.mark.anyio("asyncio")
@pytest.mark.parametrize(
    ("url", "shown"),
    [
        (
            "https://api.telegram.org/file/bot123:SECRET/photo.jpg",
            "https://api.telegram.org/file/bot***/photo.jpg",
        ),
        (
            "https://discord.com/api/v10/webhooks/7/SECRET/messages",
            "https://discord.com/api/v10/webhooks/7/***/messages",
        ),
        ("https://discord.com/api/webhooks/7/SECRET", "https://discord.com/api/webhooks/7/***"),
        ("https://discordapp.com/api/webhooks/7/SECRET", "https://discordapp.com/api/webhooks/7/***"),
        (
            "https://canary.discord.com/api/webhooks/7/SECRET?wait=true",
            "https://canary.discord.com/api/webhooks/7/***?wait=true",
        ),
    ],
)
async def test_the_log_shows_no_token_when_own_code_uses_the_client(
    url, shown, monkeypatch, caplog
):
    """A file from Telegram, a later answer to an interaction, and a webhook of Discord."""
    caplog.set_level(logging.INFO)

    with _platform() as (address, _):
        async with _client(address, monkeypatch) as client:
            await client.post(url, json={})

    (line,) = [record.getMessage() for record in caplog.records if record.name == "httpx"]
    assert line == f'HTTP Request: POST {shown} "HTTP/1.0 200 OK"'


@pytest.mark.anyio("asyncio")
@pytest.mark.parametrize(
    "url",
    [
        "https://school.example/bot123:abc/sendMessage",
        "https://school.example/api/v10/interactions/7/abc/callback",
        "https://api.telegram.org/file/x",
        "https://discord.com.school.example/api/webhooks/7/abc",
        "https://discord.com/api/v10/channels/7/messages",
    ],
)
async def test_the_log_of_httpx_keeps_every_other_address(url, monkeypatch, caplog):
    caplog.set_level(logging.INFO)

    with _platform() as (address, _):
        async with _client(address, monkeypatch) as client:
            await client.post(url, json={})

    (record,) = [record for record in caplog.records if record.name == "httpx"]
    assert record.getMessage() == f'HTTP Request: POST {url} "HTTP/1.0 200 OK"'
    assert isinstance(record.args[1], httpx.URL)  # as httpx gave it to other handlers
