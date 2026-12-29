"""Run the ``bot.py`` of a channel page as a reader does, next to a chat platform that is not real (T-0081).

The page's script is a process of its own. Its HTTPS requests go to a proxy on loopback
(``HTTPS_PROXY``) that leads to a fake platform and refuses every other host; a test that
causes such a request fails. The script trusts only the certificate made for the test
(``SSL_CERT_FILE``, and an empty ``SSL_CERT_DIR``), so past the proxy it would fail in the TLS
handshake. Both hold as long as the clients of cantus read these variables: a cantus that
switched that off (``trust_env=False``) could reach a real platform, with made-up secrets. One client does not know proxies, websockets before version 15:
see ``Gateway.starter``.

``CANTUS_DOCS_BOT_PYTHON`` names another interpreter for the script, for example that of an
environment with the published wheel. ADR-0003 has the pages of ``IN_SCOPE_PAGES`` run
without a network and without a server; these pages need both, so they run here instead.
"""

from __future__ import annotations

import asyncio
import json
import os
import signal
import socket
import ssl
import subprocess
import sys
import tempfile
from collections.abc import AsyncIterator
from contextlib import asynccontextmanager, suppress
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

import httpx

from websockets.asyncio.server import ServerConnection
from websockets.asyncio.server import serve as serve_websocket

from tests.docs.pages import SITE, parse_page
from tests.tui.loopback import certificate

TIMEOUT = 20.0
PYTHON = os.environ.get("CANTUS_DOCS_BOT_PYTHON") or sys.executable


def websockets_uses_the_proxy() -> bool:
    """Whether the websockets of the script's interpreter is version 15 or later."""
    asked = "import importlib.metadata as m; print(m.version('websockets').split('.')[0])"
    printed = subprocess.run([PYTHON, "-c", asked], capture_output=True, text=True, check=True)
    return int(printed.stdout) >= 15


def script_of(page: str) -> str:
    """The one Python block of an English channel page that starts with ``# bot.py``."""
    blocks = parse_page((SITE / "channels" / f"{page}.md").read_text(encoding="utf-8")).python_blocks
    scripts = [block.lines for block in blocks if block.lines[0] == "# bot.py"]
    assert len(scripts) == 1, f"{page}: {len(scripts)} blocks start with '# bot.py'"
    return "\n".join(scripts[0]) + "\n"


@dataclass(frozen=True)
class Request:
    """One request the platform got."""

    line: str
    headers: dict[str, str]
    body: Any


@dataclass
class Platform:
    """The fake platform: what it got, and what it answers next (200 when ``next_answers`` is empty).

    ``ports`` holds the hosts that the proxy knows, each with the local port that stands for it.
    ``problems`` holds what must not happen; ``platform()`` fails if there is any.
    """

    host: str
    environment: dict[str, str]
    tls: ssl.SSLContext
    ports: dict[str, int] = field(default_factory=dict)
    next_answers: list[tuple[int, str]] = field(default_factory=list)
    problems: list[str] = field(default_factory=list)
    _requests: asyncio.Queue[Request] = field(default_factory=asyncio.Queue)

    async def request(self) -> Request:
        """The next request, waiting for it if need be."""
        try:
            return await asyncio.wait_for(self._requests.get(), TIMEOUT)
        except asyncio.TimeoutError:
            raise AssertionError(f"no reply reached {self.host} in {TIMEOUT:g} s; {self.problems}") from None

    def nothing_else(self) -> bool:
        """Whether every request the platform got has been read."""
        return self._requests.empty()

    async def _serve(self, reader: asyncio.StreamReader, writer: asyncio.StreamWriter) -> None:
        head: list[str] = []
        try:
            head = (await reader.readuntil(b"\r\n\r\n")).decode().split("\r\n")
            headers = {k.lower(): v for k, _, v in (line.partition(": ") for line in head[1:] if line)}
            body = json.loads(await reader.readexactly(int(headers["content-length"])))
            status, text = self.next_answers.pop(0) if self.next_answers else (200, "{}")
            writer.write(
                f"HTTP/1.1 {status} X\r\ncontent-length: {len(text)}\r\nconnection: close\r\n\r\n{text}".encode()
            )
            await writer.drain()
            await reader.read()  # until the bot has read the answer and closed the connection
            self._requests.put_nowait(Request(head[0], headers, body))
        except Exception as error:
            self.problems.append(f"{self.host} could not read {head[:1]}: {error!r}")
        finally:
            writer.close()


@asynccontextmanager
async def platform(host: str, folder: Path) -> AsyncIterator[Platform]:
    """A platform that answers as ``host``."""
    public, tls = certificate(folder, host=host, also=GATEWAY_HOST)
    no_certificates = folder / "no-certificates"
    no_certificates.mkdir()
    fake = Platform(host, {}, tls)
    server = await asyncio.start_server(fake._serve, "127.0.0.1", 0, ssl=tls)
    fake.ports[host] = server.sockets[0].getsockname()[1]

    async def _pump(reader: asyncio.StreamReader, writer: asyncio.StreamWriter) -> None:
        with suppress(ConnectionError):
            while piece := await reader.read(65536):
                writer.write(piece)
                await writer.drain()
        writer.close()

    async def _proxy(reader: asyncio.StreamReader, writer: asyncio.StreamWriter) -> None:
        with suppress(asyncio.IncompleteReadError, ConnectionError):
            target = (await reader.readuntil(b"\r\n\r\n")).decode().split()[1]
            port = fake.ports.get(target.removesuffix(":443"))
            if port is None:  # never a way out of this computer
                fake.problems.append(f"the bot asked for {target}")
                writer.close()
                return
            writer.write(b"HTTP/1.1 200 OK\r\n\r\n")
            inner, outer = await asyncio.open_connection("127.0.0.1", port)
            await asyncio.gather(_pump(reader, outer), _pump(inner, writer))

    proxy = await asyncio.start_server(_proxy, "127.0.0.1", 0)
    fake.environment = {
        "HTTPS_PROXY": f"http://127.0.0.1:{proxy.sockets[0].getsockname()[1]}",
        "SSL_CERT_FILE": str(public),
        "SSL_CERT_DIR": str(no_certificates),
    }
    try:
        yield fake
        assert not fake.problems, fake.problems
    finally:
        proxy.close()
        server.close()


# --- Discord's gateway ----------------------------------------------------------------------

GATEWAY_HOST = "gateway.discord.gg"


@dataclass
class Gateway:
    """The fake gateway: a bot that has logged in gets what ``dispatch`` is given."""

    port: int = 0
    logins: list[dict[str, Any]] = field(default_factory=list)
    closed: asyncio.Queue[int | None] = field(default_factory=asyncio.Queue)
    _frames: asyncio.Queue[dict[str, Any]] = field(default_factory=asyncio.Queue)

    def dispatch(self, kind: str, data: Any) -> None:
        """Send one event of this kind."""
        self._frames.put_nowait({"op": 0, "t": kind, "s": 2, "d": data})

    async def _session(self, peer: ServerConnection) -> None:
        await peer.send(json.dumps({"op": 10, "d": {"heartbeat_interval": 45000}}))
        self.logins.append(json.loads(await peer.recv()))
        await peer.send(json.dumps({"op": 0, "t": "READY", "s": 1, "d": {"session_id": "S"}}))

        async def _send() -> None:
            while True:
                await peer.send(json.dumps(await self._frames.get()))

        sender = asyncio.create_task(_send())
        await peer.wait_closed()
        sender.cancel()
        self.closed.put_nowait(peer.close_code)

    def starter(self) -> str:
        """A script that runs ``bot.py`` with this gateway in place of Discord's.

        For websockets before 15, which the ``providers`` extra asks for: it does not use
        ``HTTPS_PROXY``, so the bot would try to call Discord.
        """
        return (
            "import functools, runpy\n"
            "from cantus.serve.channels import discord\n"
            "discord.GatewayClient = functools.partial(\n"
            f"    discord.GatewayClient, gateway_url='ws://127.0.0.1:{self.port}')\n"
            "runpy.run_path('bot.py', run_name='__main__')\n"
        )


@asynccontextmanager
async def gateway(tls: ssl.SSLContext | None) -> AsyncIterator[Gateway]:
    """A gateway on loopback, with TLS if a context is given."""
    fake = Gateway()
    async with serve_websocket(fake._session, "127.0.0.1", 0, ssl=tls) as server:
        fake.port = next(iter(server.sockets)).getsockname()[1]
        yield fake


def free_port() -> int:
    """A port of loopback that nothing uses now."""
    with socket.socket() as probe:
        probe.bind(("127.0.0.1", 0))
        port: int = probe.getsockname()[1]
        return port


async def printed_by(process: asyncio.subprocess.Process) -> str:
    """All a process prints until its end; it is killed if that does not come."""
    try:
        printed, _ = await asyncio.wait_for(process.communicate(), TIMEOUT)
    except asyncio.TimeoutError:
        process.kill()
        with suppress(asyncio.TimeoutError):
            await asyncio.wait_for(process.wait(), 5)
        raise AssertionError("the process did not end") from None
    return printed.decode()


@dataclass
class Bot:
    """A started ``bot.py``."""

    process: asyncio.subprocess.Process
    folder: Path
    port: int
    environment: dict[str, str]
    client: httpx.AsyncClient

    async def output(self) -> str:
        """Wait for the end of the process and return all it printed."""
        return await printed_by(self.process)

    async def interrupt(self) -> str:
        """Press Ctrl-C and return all the bot printed."""
        self.process.send_signal(signal.SIGINT)
        return await self.output()

    async def health(self) -> int:
        """The status of ``/health``, once the server is up."""
        for _ in range(int(TIMEOUT * 20)):
            assert self.process.returncode is None, await self.output()
            try:
                return (await self.client.get("/health")).status_code
            except httpx.ConnectError:
                pass
            except httpx.ReadTimeout:
                raise AssertionError("the server is up and does not answer") from None
            await asyncio.sleep(0.05)
        raise AssertionError("the server did not start")


@asynccontextmanager
async def bot(
    source: str,
    environment: dict[str, str],
    *,
    port: int | None = None,
    starter: str | None = None,
) -> AsyncIterator[Bot]:
    """``python bot.py`` in an empty folder, with nothing but ``environment`` set.

    ``environment`` contains that of a ``platform()``, which keeps the bot from the real one.
    ``starter`` is a script that runs in place of ``bot.py`` and runs it.
    """
    assert "HTTPS_PROXY" in environment, "start a bot next to a platform() only"
    port = port or free_port()
    if signal.getsignal(signal.SIGINT) is signal.SIG_IGN:
        # So it is in a test run that a shell started in the background, and the bot would
        # inherit it. A handler of our own is not inherited: the bot then starts as usual.
        signal.signal(signal.SIGINT, signal.default_int_handler)
    with tempfile.TemporaryDirectory(prefix="cantus-bot-") as name:
        folder = Path(name)
        (folder / "bot.py").write_text(source, encoding="utf-8")
        if starter is not None:
            (folder / "start.py").write_text(starter, encoding="utf-8")
        variables = {
            "PATH": os.pathsep.join([str(Path(PYTHON).parent), os.environ["PATH"]]),
            "HOME": name,
            "CANTUS_SERVE_PORT": str(port),
            "PYTHONUNBUFFERED": "1",
            **environment,
        }
        process = await asyncio.create_subprocess_exec(
            PYTHON,
            "bot.py" if starter is None else "start.py",
            cwd=folder,
            env=variables,
            stdout=asyncio.subprocess.PIPE,
            stderr=asyncio.subprocess.STDOUT,
        )
        async with httpx.AsyncClient(
            base_url=f"http://127.0.0.1:{port}", trust_env=False, timeout=5
        ) as client:
            try:
                yield Bot(process, folder, port, variables, client)
            finally:
                if process.returncode is None:
                    process.kill()
                    await process.communicate()


def with_answer(source: str, body: str) -> str:
    """The script with another body of the student's ``answer()``."""
    printed = '    return f"echo: {text}"\n'
    assert source.count(printed) == 1
    return source.replace(printed, body)
