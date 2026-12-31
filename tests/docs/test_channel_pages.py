"""The channel pages show bots that work, and say what does not (T-0081, OQ-011).

The ``bot.py`` of a page runs unchanged as a process, next to a fake platform on loopback
(``tests/docs/fake_platform.py``). Only the English script runs; the zh-tw one is compared
with it. No script runs on Windows; the tests that only read the pages do. ADR-0003.
"""

from __future__ import annotations

import asyncio
import base64
import hashlib
import hmac
import json
import os
import re
import socket
import sys
from collections.abc import AsyncIterator
from contextlib import asynccontextmanager
from dataclasses import dataclass
from pathlib import Path
from typing import Any

import pytest

pytest.importorskip("fastapi")
pytest.importorskip("cryptography")
pytest.importorskip("websockets")
pytest.importorskip("nacl")

from nacl.signing import SigningKey  # noqa: E402

from tests.docs.fake_platform import (  # noqa: E402
    GATEWAY_HOST,
    PYTHON,
    TIMEOUT,
    Bot,
    Gateway,
    Platform,
    bot,
    gateway,
    platform,
    printed_by,
    script_of,
    websockets_uses_the_proxy,
    with_answer,
)
from tests.docs.pages import ROOT, SITE, parse_page  # noqa: E402
from tests.docs.parity import compare_pair_files  # noqa: E402

posix = pytest.mark.skipif(sys.platform == "win32", reason="sends SIGINT and runs bash")

BEARER = "made-up-bearer-token"
SECRETS = {
    "line": {
        "CANTUS_SERVE_CHANNEL_LINE_SECRET": "made-up-line-secret",
        "CANTUS_SERVE_CHANNEL_LINE_ACCESS_TOKEN": "made-up-line-access-token",
    },
    "telegram": {
        "CANTUS_SERVE_CHANNEL_TELEGRAM_BOT_TOKEN": "123456:made-up-telegram-bot-token",
        "CANTUS_SERVE_CHANNEL_TELEGRAM_SECRET_TOKEN": "made-up-telegram-secret",
    },
    "discord": {"CANTUS_SERVE_CHANNEL_DISCORD_BOT_TOKEN": "made-up-discord-bot-token"},
}
HOSTS = {"line": "api.line.me", "telegram": "api.telegram.org", "discord": "discord.com"}
DISCORD_KEY = SigningKey(b"made-up-discord-key-of-32-bytes!")
DISCORD_PUBLIC = {  # not secrets
    "CANTUS_SERVE_CHANNEL_DISCORD_PUBLIC_KEY": DISCORD_KEY.verify_key.encode().hex(),
    "CANTUS_SERVE_CHANNEL_DISCORD_APPLICATION_ID": "1",
}


@dataclass
class Chat:
    """One bot with its platform; the test plays the platform's users."""

    page: str
    bot: Bot
    platform: Platform
    gateway: Gateway | None = None

    def event(self, text: str) -> dict[str, Any]:
        """What the platform sends for a text message; the reply is addressed with ``text`` too."""
        if self.page == "line":
            return {"type": "message", "replyToken": f"to {text}", "message": {"type": "text", "text": text}}
        if self.page == "discord":
            return {"channel_id": f"to-{text}", "content": text, "author": {"id": "7"}}
        return {"update_id": 1, "message": {"chat": {"id": f"to {text}"}, "text": text}}

    async def deliver(self, *events: Any, signed: bool = True) -> int:
        """Send events as the platform does (LINE: all in one request; Discord: over the gateway)."""
        if self.gateway is not None:
            for event in events:
                self.gateway.dispatch("MESSAGE_CREATE", event)
            return 200
        payloads = [{"destination": "U", "events": events}] if self.page == "line" else events
        return await self.post(*payloads, signed=signed)

    async def post(self, *payloads: Any, signed: bool = True) -> int:
        """Send these payloads to the webhook as they are."""
        statuses = set()
        for payload in payloads:
            body = json.dumps(payload).encode()
            if self.page == "line":
                key = SECRETS["line"]["CANTUS_SERVE_CHANNEL_LINE_SECRET"].encode()
                mark = base64.b64encode(hmac.new(key, body, hashlib.sha256).digest()).decode()
                name = "X-Line-Signature"
            else:
                mark = SECRETS["telegram"]["CANTUS_SERVE_CHANNEL_TELEGRAM_SECRET_TOKEN"]
                name = "X-Telegram-Bot-Api-Secret-Token"
            answer = await self.bot.client.post(
                f"/channels/{self.page}", content=body, headers={name: mark if signed else "wrong"}
            )
            statuses.add(answer.status_code)
        (status,) = statuses
        return status

    async def reply(self) -> str:
        """The next reply at the platform, checked for its address and its credential."""
        request = await self.platform.request()
        if self.page == "line":
            token = SECRETS["line"]["CANTUS_SERVE_CHANNEL_LINE_ACCESS_TOKEN"]
            assert request.line == "POST /v2/bot/message/reply HTTP/1.1"
            assert request.headers["authorization"] == f"Bearer {token}"
            (message,) = request.body["messages"]
            assert request.body["replyToken"] == message["text"].replace("echo: ", "to ")
            text = message["text"]
        elif self.page == "discord":
            token = SECRETS["discord"]["CANTUS_SERVE_CHANNEL_DISCORD_BOT_TOKEN"]
            text = request.body["content"]
            assert request.headers["authorization"] == f"Bot {token}"
            target = text.replace("echo: ", "to-")
            assert request.line == f"POST /api/v10/channels/{target}/messages HTTP/1.1"
        else:
            token = SECRETS["telegram"]["CANTUS_SERVE_CHANNEL_TELEGRAM_BOT_TOKEN"]
            assert request.line == f"POST /bot{token}/sendMessage HTTP/1.1"
            assert request.body["chat_id"] == request.body["text"].replace("echo: ", "to ")
            text = request.body["text"]
        assert isinstance(text, str)
        return text


@asynccontextmanager
async def _gateway_of(page: str, fake: Platform) -> AsyncIterator[Gateway | None]:
    if page != "discord":
        yield None
        return
    async with gateway(fake.tls if websockets_uses_the_proxy() else None) as events:
        fake.ports[GATEWAY_HOST] = events.port
        yield events


@asynccontextmanager
async def started(
    page: str, folder: Path, source: str | None = None, *, port: int | None = None, **variables: str | None
) -> AsyncIterator[Chat]:
    """The page's bot, just started; ``None`` takes a variable away."""
    async with platform(HOSTS[page], folder) as fake, _gateway_of(page, fake) as events:
        environment = {**_environment(page, fake), **variables}
        starter = None if events is None or websockets_uses_the_proxy() else events.starter()
        given = {name: value for name, value in environment.items() if value is not None}
        async with bot(source or script_of(page), given, port=port, starter=starter) as running:
            yield Chat(page, running, fake, events)


def _environment(page: str, fake: Platform) -> dict[str, str]:
    """What a reader has set, and the way to the fake platform."""
    return {"CANTUS_SERVE_BEARER_TOKEN": BEARER, **SECRETS[page], **DISCORD_PUBLIC, **fake.environment}


@asynccontextmanager
async def chat(page: str, folder: Path, source: str | None = None, **variables: str) -> AsyncIterator[Chat]:
    """The page's bot, up and listening."""
    async with started(page, folder, source, **variables) as talk:
        assert await talk.bot.health() == 401, "the server asks for the token"
        yield talk


both = pytest.mark.parametrize("page", ["line", "telegram"])
all_three = pytest.mark.parametrize("page", ["line", "telegram", "discord"])


# --- row 1 ----------------------------------------------------------------------------------


@posix
@both
def test_the_bot_of_the_page_replies(page: str, tmp_path: Path) -> None:
    async def scenario() -> None:
        async with chat(page, tmp_path) as talk:
            assert await talk.deliver(talk.event("forged"), signed=False) == 401
            sticker = talk.event("a sticker")
            del sticker["message"]["text"]
            sticker["message"]["type"] = "sticker"
            assert await talk.deliver({"type": "follow", "update_id": 1}, sticker) == 200
            assert await talk.deliver(talk.event("one"), talk.event("two")) == 200

            assert [await talk.reply(), await talk.reply()] == ["echo: one", "echo: two"]
            assert talk.platform.nothing_else()
            assert NO_REPLY not in await talk.bot.interrupt()
            assert talk.platform.nothing_else()

    asyncio.run(scenario())


# --- row 2 ----------------------------------------------------------------------------------


def _is_clean(printed: str, page: str) -> None:
    """The bot ended without a traceback and printed no secret."""
    assert "Traceback" not in printed, printed
    _has_no_secret(printed, page)


def _has_no_secret(printed: str, page: str) -> None:
    for secret in (BEARER, *SECRETS[page].values()):
        assert secret not in printed


@posix
@all_three
def test_ctrl_c_ends_the_bot(page: str, tmp_path: Path) -> None:
    async def scenario() -> None:
        async with chat(page, tmp_path) as talk:
            await talk.deliver(talk.event("one"))
            await talk.reply()

            printed = await talk.bot.interrupt()

            assert talk.bot.process.returncode == 0, printed
            if talk.gateway is not None:
                assert await asyncio.wait_for(talk.gateway.closed.get(), TIMEOUT) == 1000
            _is_clean(printed, page)

    asyncio.run(scenario())


# --- row 3 ----------------------------------------------------------------------------------

NO_REPLY = "One message got no reply:"
_RAISES = """\
    if text == "bad":
        raise ValueError("made-up-secret-of-the-student")
    return f"echo: {text}"
"""


@posix
@all_three
@pytest.mark.parametrize("fault", ["the platform refuses", "answer() raises", "fields are missing"])
def test_the_bot_goes_on_after_an_event_it_cannot_answer(page: str, fault: str, tmp_path: Path) -> None:
    async def scenario() -> None:
        async with chat(page, tmp_path, with_answer(script_of(page), _RAISES)) as talk:
            bad = talk.event("bad")
            if fault == "the platform refuses":
                bad = talk.event("refused")
                talk.platform.next_answers = [(400, "made-up-secret-of-the-platform")]
            elif fault == "fields are missing":
                bad = {"type": "message", "message": None}

            await talk.deliver(bad, talk.event("good"))

            replies = ["echo: refused"] if fault == "the platform refuses" else []
            for expected in [*replies, "echo: good"]:
                assert await talk.reply() == expected
            printed = await talk.bot.interrupt()
            kinds = {"the platform refuses": "ChannelSendError", "answer() raises": "ValueError"}
            missing = "KeyError" if page == "discord" else "TypeError"
            assert f"{NO_REPLY} {kinds.get(fault, missing)}\n" in printed
            assert printed.count(NO_REPLY) == 1
            assert "made-up-secret" not in printed
            _is_clean(printed, page)

    asyncio.run(scenario())


@posix
def test_the_line_bot_goes_on_after_a_list_of_events_it_cannot_read(tmp_path: Path) -> None:
    async def scenario() -> None:
        async with chat("line", tmp_path) as talk:
            unreadable = [{"events": None}, {"events": [1]}, {}, [1]]
            assert await talk.post(*unreadable) == 200
            await talk.deliver(talk.event("good"))

            assert await talk.reply() == "echo: good"
            printed = await talk.bot.interrupt()
            assert printed.count(NO_REPLY) == len(unreadable)
            _is_clean(printed, "line")

    asyncio.run(scenario())


# --- row 4 ----------------------------------------------------------------------------------

_WAITS = """\
    import pathlib, time
    pathlib.Path("started").touch()
    while not pathlib.Path("go").exists():
        time.sleep(0.01)
    return f"echo: {text}"
"""


async def _appears(path: Path) -> None:
    for _ in range(int(TIMEOUT * 100)):
        if path.exists():
            return
        await asyncio.sleep(0.01)
    raise AssertionError(f"{path.name} did not appear")


@posix
@all_three
def test_a_slow_answer_does_not_stop_the_server(page: str, tmp_path: Path) -> None:
    async def scenario() -> None:
        async with chat(page, tmp_path, with_answer(script_of(page), _WAITS)) as talk:
            await talk.deliver(talk.event("one"), talk.event("two"))
            await _appears(talk.bot.folder / "started")

            assert await talk.bot.health() == 401, "the server answers in the meantime"
            assert talk.platform.nothing_else()

            (talk.bot.folder / "go").touch()
            assert [await talk.reply(), await talk.reply()] == ["echo: one", "echo: two"]

    asyncio.run(scenario())


# --- row 5 ----------------------------------------------------------------------------------


@posix
@all_three
def test_the_bot_does_not_start_without_a_token(page: str, tmp_path: Path) -> None:
    async def scenario() -> None:
        async with started(page, tmp_path, CANTUS_SERVE_BEARER_TOKEN=None) as talk:
            printed = await talk.bot.output()
            assert talk.bot.process.returncode not in (0, None)
            last = printed.strip().splitlines()[-1]
            assert "CANTUS_SERVE_BEARER_TOKEN" in last

    asyncio.run(scenario())


@posix
@all_three
def test_the_bot_does_not_start_on_a_port_in_use(page: str, tmp_path: Path) -> None:
    async def scenario() -> None:
        with socket.socket() as other:
            other.bind(("127.0.0.1", 0))
            other.listen()
            async with started(page, tmp_path, port=other.getsockname()[1]) as talk:
                printed = await talk.bot.output()
                assert talk.bot.process.returncode not in (0, None)
                assert "address already in use" in printed
                if page == "discord" and websockets_uses_the_proxy():
                    # Its bot is calling the gateway at that moment. websockets (seen with
                    # 17.4, through a proxy) then prints "Future exception was never retrieved" with
                    # a traceback in some runs.
                    _has_no_secret(printed, page)
                else:
                    _is_clean(printed, page)

    asyncio.run(scenario())


@posix
@both
def test_a_variable_does_not_switch_authentication_off(page: str, tmp_path: Path) -> None:
    async def scenario() -> None:
        async with chat(page, tmp_path, CANTUS_SERVE_AUTH_MODE="none"):
            pass  # chat() has checked that the server asks for the token

    asyncio.run(scenario())


# --- row 6 ----------------------------------------------------------------------------------


def _shell_blocks(page: str) -> list[str]:
    fences = parse_page((SITE / "channels" / f"{page}.md").read_text(encoding="utf-8")).fences
    return ["\n".join(fence.lines) for fence in fences if fence.is_shell]


async def _in_bash(script: str, folder: Path, environment: dict[str, str]) -> str:
    process = await asyncio.create_subprocess_exec(
        "bash", "-c", script, cwd=folder, env=environment,
        stdout=asyncio.subprocess.PIPE, stderr=asyncio.subprocess.STDOUT,
    )  # fmt: skip
    return await printed_by(process)


@posix
@both
def test_the_self_test_sends_nothing_to_the_platform(page: str, tmp_path: Path) -> None:
    async def scenario() -> None:
        (block,) = [b for b in _shell_blocks(page) if f"127.0.0.1:8765/channels/{page}" in b]
        async with chat(page, tmp_path) as talk:
            command = block.replace("127.0.0.1:8765", f"127.0.0.1:{talk.bot.port}")
            printed = await _in_bash(command, talk.bot.folder, talk.bot.environment)
            assert "HTTP/1.1 200 OK" in printed
            assert '{"ok":true}' in printed
            # The queue is first in, first out: a reply to the self-test would come before this one.
            await talk.deliver(talk.event("real"))
            first = await talk.platform.request()
            assert "echo: real" in json.dumps(first.body)
            assert NO_REPLY not in await talk.bot.interrupt()

    asyncio.run(scenario())


@posix
@all_three
def test_answer_can_be_tried_alone(page: str, tmp_path: Path) -> None:
    (tmp_path / "bot.py").write_text(script_of(page), encoding="utf-8")
    (alone,) = [block for block in _shell_blocks(page) if "import bot" in block]

    async def scenario() -> None:
        async with platform(HOSTS[page], tmp_path) as fake:
            path = os.pathsep.join([str(Path(PYTHON).parent), os.environ["PATH"]])
            printed = await _in_bash(alone, tmp_path, {**_environment(page, fake), "PATH": path})
            assert printed.strip().splitlines()[-1] == "echo: hi", printed

    asyncio.run(scenario())


# --- rows 7 and 8 ---------------------------------------------------------------------------

LANGUAGES = ("", "zh-tw/")
languages = pytest.mark.parametrize("language", LANGUAGES, ids=["en", "zh-tw"])


def _text(page: str, language: str) -> str:
    return (SITE / language / "channels" / f"{page}.md").read_text(encoding="utf-8")


STARTS = re.compile(r"(?:^|[\s;&|/])(?:uv run|uvicorn|python[\d.]*)\s+(?!-c\b)")


@languages
@pytest.mark.parametrize("page", ["line", "telegram", "discord"])
def test_the_page_starts_one_process(page: str, language: str) -> None:
    parsed = parse_page(_text(page, language))
    assert not parsed.malformed
    lines = [line.strip() for fence in parsed.fences if fence.is_shell for line in fence.lines]

    assert [line for line in lines if STARTS.search(line)] == ["python bot.py"]
    assert not [line for line in lines if re.search(r"\bcantus serve\b", line)]
    assert [block.lines[0] for block in parsed.python_blocks if block.lines[0].startswith("# ")] == ["# bot.py"]


TUNNEL = "cloudflared tunnel "
SIZE = re.compile(r"no size limit|沒有大小上限")
AFTER_CLASS = re.compile(r"close (?:it|the tunnel)[^.]* after class|下課[^。]*關掉")


@languages
@pytest.mark.parametrize("page", ["line", "telegram", "discord", "google-chat"])
def test_the_page_warns_before_it_opens_a_tunnel(page: str, language: str) -> None:
    text = _text(page, language)
    if TUNNEL not in text:
        assert page in ("discord", "google-chat"), "these two need no tunnel"
        return
    before = text[: text.index(TUNNEL)]

    assert AFTER_CLASS.search(before)
    if page == "line":
        assert SIZE.search(before)
        assert re.search(r"before it checks the signature|才檢查簽章", before)
    else:
        assert page == "telegram"
        assert not SIZE.search(text), "that is LINE's issue: Telegram's header is checked first"
        assert re.search(r"checks (?:that|the) header before it reads|先比對這個 header，才讀", before)
        assert re.search(r"stall|停住", before)


def _step(text: str, number: int) -> str:
    [step] = [part for part in text.split("\n## ") if part.startswith(f"{number}. ")]
    return step


# T-0100: what step 8 says of the tunnel, by how the paragraph begins; ``{}`` is what a program on the port gets.
_RESTART = {
    "en": {
        "The tunnel leads to the port": ["another program that takes the port can be reached from the internet", "it gets {}. So:"],
        "- **Other people use this computer too:**": ["close the tunnel before each restart", "open it again when the bot is ready", "repeat step 7"],
        "- **Only you use this computer:**": ["may leave the tunnel open", "at once", "not gone"],
        "- **The bot does not start again:**": ["close the tunnel"],
        "- **You stop working:**": ["close the tunnel first, then stop the bot"],
        "To restart less often": ["let the bot run", "another terminal", "folder of `bot.py`", "same Python environment", "steps 2 and 4 to the values they have in the terminal of the bot", "as in step 4"],
    },
    "zh-tw": {
        "tunnel 連到的是那個 port": ["從網際網路就連得到它", "它也會收到{}。所以："],
        "- **這台電腦也有別人在用：**": ["每次重新啟動 bot 之前，先關掉 tunnel", "等 bot 準備好再打開", "重做第 7 步"],
        "- **這台電腦只有你在用：**": ["馬上就會重新啟動", "可以讓 tunnel 開著", "仍然存在"],
        "- **bot 沒有順利啟動：**": ["關掉 tunnel"],
        "- **你要停止工作了：**": ["先關掉 tunnel，再停掉 bot"],
        "想少重啟幾次": ["讓 bot 繼續跑", "另外開一個終端機", "`bot.py` 的資料夾", "同一個 Python 環境", "第 2 步和第 4 步的變數設成和執行 bot 的終端機一樣的值", "照第 4 步單獨試"],
    },
}
_GETS = {
    ("line", "en"): "the messages to your bot",
    ("line", "zh-tw"): "傳給 bot 的訊息",
    ("telegram", "en"): "the messages to your bot and your `secret_token`",
    ("telegram", "zh-tw"): "傳給 bot 的訊息和你的 `secret_token`",
}


@languages
@pytest.mark.parametrize("page", ["line", "telegram", "discord"])
def test_the_page_says_what_to_leave_before_a_restart(page: str, language: str) -> None:
    text = _text(page, language)
    [leave] = [line for line in _step(text, 4).splitlines() if line.startswith(("If `cantus tui` is open", "如果 `cantus tui` 還開著"))]
    assert re.search(r"press `q` there before you stop or restart the bot|停掉或重新啟動 bot 之前，請先在那裡按 `q`", leave)
    assert re.search(r"another program can take its port, .* the token|別的程式可能佔用它的 port，.*token", leave)
    assert re.search(r"set a new token|換一個新的 token", leave)
    if page == "discord":
        assert not re.search(r"[Cc]lose the tunnel|關掉 tunnel", text), "this bot has none"


@pytest.mark.parametrize(("language", "start"), [(language, start) for language, places in _RESTART.items() for start in places])
@pytest.mark.parametrize("page", ["line", "telegram"])
def test_step_8_says_what_becomes_of_the_tunnel(page: str, language: str, start: str) -> None:
    text = _text(page, "" if language == "en" else f"{language}/")
    [line] = [line for line in _step(text, 8).splitlines() if line.startswith(start)]
    assert [one for one in _RESTART[language][start] if one.format(_GETS[page, language]) not in line] == []
    if page == "telegram" and start in ("- **The bot does not start again:**", "- **bot 沒有順利啟動：**"):
        assert re.search(r"make a new `secret_token` as in step 2|照第 2 步換一個新的 `secret_token`", line), "whoever had the port may have it"


@languages
@pytest.mark.parametrize("page", ["line", "telegram"])
def test_the_steps_that_step_8_names_are_the_right_ones(page: str, language: str) -> None:
    text = _text(page, language)
    assert "export CANTUS_SERVE_CHANNEL_" in _step(text, 2)
    assert "CANTUS_SERVE_BEARER_TOKEN" in _step(text, 4) and "bot.answer(" in _step(text, 4)
    assert re.search(r"setWebhook|Webhook URL", _step(text, 7))


@languages
@pytest.mark.parametrize("page", ["line", "telegram", "discord"])
def test_the_page_says_which_tools_the_agent_of_a_bot_gets(page: str, language: str) -> None:
    [line] = [line for line in _text(page, language).split("\n## ")[-1].splitlines() if re.search("stranger|陌生人", line)]
    assert re.search(r"no Tool that you would not hand to a stranger|不會交給陌生人使用的 Tool，就不要給", line)
    assert re.search(r"Whoever may write to the bot decides what the agent reads|能傳訊息給 bot 的人，決定了 agent 會讀到什麼", line)


# --- row 9 ----------------------------------------------------------------------------------


async def _slash_command(talk: Chat) -> Any:
    """Deliver ``/ping`` with Discord's signature, and return the server's answer."""
    body = json.dumps({"type": 2, "id": "9", "token": "made-up", "data": {"name": "ping"}}).encode()
    signature = DISCORD_KEY.sign(b"1700000000" + body).signature.hex()
    answer = await talk.bot.client.post(
        "/channels/discord/interactions",
        content=body,
        headers={"X-Signature-Ed25519": signature, "X-Signature-Timestamp": "1700000000"},
    )
    assert answer.status_code == 200
    return answer.json()


@posix
def test_the_discord_bot_replies_to_people_only(tmp_path: Path) -> None:
    async def scenario() -> None:
        async with chat("discord", tmp_path) as talk:
            assert talk.gateway is not None
            assert await _slash_command(talk) == {"type": 5}
            await talk.deliver(
                {**talk.event("echo"), "author": {"id": "1", "bot": True}},
                {**talk.event(""), "content": ""},
                talk.event("one"),
                talk.event("two"),
            )

            assert [await talk.reply(), await talk.reply()] == ["echo: one", "echo: two"]
            assert talk.platform.nothing_else()
            (login,) = talk.gateway.logins
            assert (login["op"], login["d"]["token"]) == (2, SECRETS["discord"]["CANTUS_SERVE_CHANNEL_DISCORD_BOT_TOKEN"])
            assert NO_REPLY not in await talk.bot.interrupt()
            assert talk.platform.nothing_else()

    asyncio.run(scenario())


_ANSWERS_PING = """\
async def handle(event):
    if event.get("t") == "INTERACTION_CREATE":
        reply = {"type": 4, "data": {"content": "pong"}}
        await discord.send({"interaction": event["d"], "data": reply})
        return
"""


@posix
def test_a_slash_command_over_the_gateway_can_be_answered(tmp_path: Path) -> None:
    """What the page says of the way that it does not teach."""
    handle = "async def handle(event):\n"
    source = script_of("discord")
    assert source.count(handle) == 1

    async def scenario() -> None:
        async with chat("discord", tmp_path, source.replace(handle, _ANSWERS_PING)) as talk:
            assert talk.gateway is not None
            talk.gateway.dispatch(
                "INTERACTION_CREATE",
                {"type": 2, "id": "9", "token": "made-up", "data": {"name": "ping"}},
            )

            request = await talk.platform.request()

            assert request.line == "POST /api/v10/interactions/9/made-up/callback HTTP/1.1"
            assert "authorization" not in request.headers
            assert request.body == {"type": 4, "data": {"content": "pong"}}

    try:
        asyncio.run(scenario())
    except AssertionError as error:
        pages = "docs/site/channels/discord.md and its zh-tw version"
        raise AssertionError(f"correct section 6 of {pages}: {error}") from error


# --- rows 10 and 11 -------------------------------------------------------------------------

_CORRECT = "it works now: correct docs/site/channels/{0}.md and its zh-tw version"


def _client(channel: Any) -> Any:
    from fastapi.testclient import TestClient

    from cantus import Registry
    from cantus.config import Settings
    from cantus.serve import serve

    settings = Settings(auth_mode="bearer", bearer_token=BEARER)
    return TestClient(serve(Registry(), channels=[channel], settings=settings), base_url="http://127.0.0.1")


def test_a_slash_command_over_http_reaches_the_queue_without_the_key_send_wants() -> None:
    from cantus.serve import DiscordRealtimeChannel

    channel = DiscordRealtimeChannel("made-up", DISCORD_KEY.verify_key.encode().hex(), "1")
    body = b'{"type":2,"id":"9","token":"made-up","data":{"name":"ping"}}'
    signature = DISCORD_KEY.sign(b"1" + body).signature.hex()

    answer = _client(channel).post(  # no lifespan: the channel must not connect
        "/channels/discord/interactions",
        content=body,
        headers={"X-Signature-Ed25519": signature, "X-Signature-Timestamp": "1"},
    )

    assert answer.json() == {"type": 5}, _CORRECT.format("discord")
    assert "interaction" not in channel.receive(), _CORRECT.format("discord")


def _google_chat_error() -> str:
    """What ``send()`` of the Google Chat channel says under ``serve()``."""
    from cantus.serve import GoogleChatPubSubChannel

    channel = GoogleChatPubSubChannel("/no/such/file.json", "projects/p/subscriptions/s", "spaces/AAAA")
    with _client(channel):  # started, so that a channel that the server prepares would be ready
        try:
            asyncio.run(channel.send({"data": {"text": "hello back"}}))
        except RuntimeError as error:
            return str(error)
        except Exception as error:  # the credentials do not exist: send() got further than it did
            return type(error).__name__
    return "nothing"


def test_google_chat_cannot_send_and_does_not_show_its_queue() -> None:
    from cantus.serve import GoogleChatPubSubChannel

    assert _google_chat_error().startswith("GoogleChatPubSubChannel.send requires"), _CORRECT.format("google-chat")
    assert not hasattr(GoogleChatPubSubChannel, "queue_depth"), _CORRECT.format("google-chat")


NOT_VERIFIED = re.compile(r"not verified|沒有驗證過", re.IGNORECASE)


@languages
def test_the_discord_page_says_which_way_of_slash_commands_does_not_work(language: str) -> None:
    text = _text("discord", language)
    (heading,) = [line for line in text.splitlines() if re.match(r"## .*(slash command)", line, re.IGNORECASE)]
    section = text.split(heading)[1].split("\n## ")[0]

    http, gateway = (point for point in section.splitlines() if point.startswith("- "))
    for words in ("HTTP", "Interactions Endpoint URL", "type 5", "`interaction`", "`send()`"):
        assert words in http
    assert re.search(r"cannot answer|沒辦法回覆", http)
    assert re.search(r"[Ll]eave that field empty|留空", http)
    for words in ("`INTERACTION_CREATE`", "`send()`"):
        assert words in gateway
    assert NOT_VERIFIED.search(section)
    assert "/callback" not in "".join(_shell_blocks("discord"))
    assert "applications/$APP_ID/commands" not in text


@languages
def test_the_google_chat_page_says_that_it_cannot_reply(language: str) -> None:
    text = _text("google-chat", language)
    start = text.split("\n## ")[0]

    assert re.search(r"cannot reply|不能回覆", start), "before the reader sets up a cloud project"
    assert NOT_VERIFIED.search(start)
    quote = re.search(r"`RuntimeError: (GoogleChatPubSubChannel\.send[^`]*)`", text)
    assert quote is not None
    assert _google_chat_error().startswith(quote[1])


@languages
def test_step_8_of_google_chat_promises_no_reply(language: str) -> None:
    text = _text("google-chat", language)
    (step,) = [part for part in text.split("\n## ") if part.startswith("8. ")]

    assert re.search(r"There is no reply|不會有回覆", step)
    assert "hello back" not in text
    assert not re.search(r"bot (replies|will reply|answers)|bot (就)?會(在[^。]*)?回", step)


# --- what the platforms' documentation says (2026-12-29) ------------------------------------


@languages
def test_the_line_page_creates_the_channel_where_line_still_does(language: str) -> None:
    text = _text("line", language)
    (step,) = [part for part in text.split("\n## ") if part.startswith("1. ")]

    assert "Create a new channel" not in text, "the Developers Console has not done that since 2024-09-04"
    assert re.search(r"\n2\. .*LINE Official Account Manager.*(switch on|啟用).*Messaging API", step)
    assert re.search(r"\n4\. .*LINE Developers Console", step)
    assert re.search(r"\*\*Issue\*\*.*\*\*Basic settings\*\*|\*\*Basic settings\*\*.*\*\*Issue\*\*", text)
    assert "getting-started/" in step
    assert "2026-12-29" in step
    assert re.search(r"not clicked through|沒有實際點過", step)
    assert not re.search(r"can't be reissued|rebuild the whole channel|沒辦法單獨重發", text)


@pytest.mark.parametrize(
    "page",
    ["docs/quickstart-desktop.md", "docs/site/quickstart-desktop.md", "docs/site/zh-tw/quickstart-desktop.md"],
)
def test_the_quickstart_sends_webhooks_to_the_channel_pages(page: str) -> None:
    text = (ROOT / page).read_text(encoding="utf-8")
    (paragraph,) = [line for line in text.splitlines() if "cloudflared" in line and "HTTPS URL" in line]

    assert re.search(r"no webhook route|沒有 webhook 的路由", paragraph)
    linked = {((ROOT / page).parent / target).resolve() for target in re.findall(r"\]\((\S+\.md)\)", paragraph)}
    assert {target.name for target in linked} == {"line.md", "telegram.md"}
    assert all(target.is_file() for target in linked)


@languages
@pytest.mark.parametrize("page", ["line", "telegram", "discord", "google-chat"])
def test_cantus_reads_every_variable_the_page_names(page: str, language: str) -> None:
    from cantus.config import Settings

    read = {f"CANTUS_SERVE_{name.upper()}" for name in Settings.model_fields}
    named = set(re.findall(r"CANTUS[A-Z0-9_]*[*]?", _text(page, language)))
    of_this_page = f"CANTUS_SERVE_CHANNEL_{page.upper().replace('-', '_')}_"

    assert len(named) >= 3
    for name in named - {"CANTUS_SERVE_BEARER_TOKEN"}:
        assert name.startswith(of_this_page)
        if name.endswith("*"):
            assert [known for known in read if known.startswith(name[:-1])], name
        else:
            assert name in read


# --- row 12 ---------------------------------------------------------------------------------


@pytest.mark.parametrize("page", ["line", "telegram", "discord", "google-chat"])
def test_the_two_languages_have_the_same_code(page: str) -> None:
    english, chinese = (SITE / language / "channels" / f"{page}.md" for language in LANGUAGES)

    assert compare_pair_files(english, chinese) == []
