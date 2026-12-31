"""Servers on 127.0.0.1 that control when each byte is sent and see when a connection closes (T-0052).

respx delivers an answer whole, so it cannot show a slow server, a handshake that is never answered, or a
connection left open. Everything here runs in the event loop of the test.
"""

from __future__ import annotations

import asyncio
import base64
import datetime
import ipaddress
import ssl
from collections.abc import AsyncIterator, Awaitable, Callable
from contextlib import asynccontextmanager, suppress
from dataclasses import dataclass, field
from pathlib import Path

from cryptography import x509
from cryptography.hazmat.primitives import hashes, serialization
from cryptography.hazmat.primitives.asymmetric import ec, rsa
from cryptography.x509.oid import NameOID

OK = b"HTTP/1.1 200 OK\r\ncontent-length: 2\r\n\r\n{}"


@dataclass
class Peer:
    """One accepted connection.

    ``closed`` is set when the client has closed it, and only then: not when a script fails.
    """

    reader: asyncio.StreamReader
    writer: asyncio.StreamWriter
    requests: list[str] = field(default_factory=list)
    closed: asyncio.Event = field(default_factory=asyncio.Event)
    answered: int = 0

    async def request(self) -> str:
        """The first line of the next request."""
        head = (await self.reader.readuntil(b"\r\n\r\n")).decode("latin-1")
        self.requests.append(head.splitlines()[0])
        return self.requests[-1]

    async def send(self, data: bytes) -> None:
        self.writer.write(data)
        await self.writer.drain()

    async def until_closed(self) -> None:
        with suppress(ConnectionError):
            while await self.reader.read(65536):
                pass
        self.closed.set()


Script = Callable[[Peer], Awaitable[None]]


@dataclass
class Server:
    port: int = 0
    peers: list[Peer] = field(default_factory=list)

    @property
    def requests(self) -> list[str]:
        return [line for peer in self.peers for line in peer.requests]

    async def all_closed(self, within: float = 1.0) -> bool:
        """Whether every connection is closed by the client in time."""
        waits = [asyncio.ensure_future(peer.closed.wait()) for peer in self.peers]
        if not waits:
            return True
        _, late = await asyncio.wait(waits, timeout=within)
        for task in late:
            task.cancel()
        return not late

    async def reached(self, connections: int = 1, requests: int = 0) -> None:
        """Wait, for 5 s at most, until that many connections and requests have arrived."""

        async def poll() -> None:
            while len(self.peers) < connections or len(self.requests) < requests:
                await asyncio.sleep(0.005)

        await asyncio.wait_for(poll(), 5)


@asynccontextmanager
async def serve(script: Script, tls: ssl.SSLContext | None = None) -> AsyncIterator[Server]:
    """Run ``script`` for every connection; with ``tls`` after the handshake."""
    server, tasks = Server(), set()

    async def accept(reader: asyncio.StreamReader, writer: asyncio.StreamWriter) -> None:
        tasks.add(asyncio.current_task())
        peer = Peer(reader, writer)
        server.peers.append(peer)
        try:
            with suppress(ConnectionError, asyncio.IncompleteReadError):
                await script(peer)
            await peer.until_closed()
        finally:
            writer.close()

    listener = await asyncio.start_server(accept, "127.0.0.1", 0, ssl=tls, backlog=512)
    server.port = listener.sockets[0].getsockname()[1]
    try:
        yield server
    finally:
        listener.close()
        for task in tasks:
            task.cancel()
        await asyncio.gather(*tasks, return_exceptions=True)


# --- scripts --------------------------------------------------------------------------------


async def silent(peer: Peer) -> None:
    """Never sends a byte; on a port without TLS this is a handshake that is never answered."""


async def takes_a_request(peer: Peer) -> None:
    """Reads one request and never answers it."""
    await peer.request()


async def answers(peer: Peer) -> None:
    """Answers every request at once."""
    while await peer.request():
        await peer.send(OK)


async def not_tls(peer: Peer) -> None:
    """Answers whatever comes with something that is no TLS."""
    await peer.reader.read(65536)
    await peer.send(b"this is not TLS\r\n")


def drips(head: bytes, piece: bytes, every: float) -> Script:
    """Sends ``head``, then ``piece`` again and again."""

    async def script(peer: Peer) -> None:
        await peer.request()
        await peer.send(head)
        while True:
            await asyncio.sleep(every)
            await peer.send(piece)

    return script


def tunnel(
    port: int, *, before: float = 0.0, gate: asyncio.Event | None = None
) -> Script:
    """A proxy that answers ``CONNECT`` after ``before`` seconds and leads to ``port`` once ``gate`` is set."""

    async def script(peer: Peer) -> None:
        await peer.request()
        await asyncio.sleep(before)
        await peer.send(b"HTTP/1.1 200 Connection established\r\n\r\n")
        peer.answered += 1
        await relay(port, gate)(peer)

    return script


def relay(port: int, gate: asyncio.Event | None = None) -> Script:
    """Passes every byte on to ``port`` and back, from the moment ``gate`` is set."""

    async def script(peer: Peer) -> None:
        if gate is not None:
            await gate.wait()
        reader, writer = await asyncio.open_connection("127.0.0.1", port)
        pumps = [
            asyncio.ensure_future(_pump(peer.reader, writer)),
            asyncio.ensure_future(_pump(reader, peer.writer)),
        ]
        try:
            await asyncio.wait(pumps, return_when=asyncio.FIRST_COMPLETED)
        finally:
            for pump in pumps:
                pump.cancel()
            await asyncio.gather(*pumps, return_exceptions=True)
            writer.close()

    return script


async def _pump(reader: asyncio.StreamReader, writer: asyncio.StreamWriter) -> None:
    with suppress(ConnectionError):
        while data := await reader.read(65536):
            writer.write(data)
            await writer.drain()


# --- TLS ------------------------------------------------------------------------------------


def certificate(
    folder: Path, *, rsa_key: bool = False, host: str | None = "localhost", also: str | None = None, address: str | None = "127.0.0.1"
) -> tuple[Path, ssl.SSLContext]:
    """A certificate for ``host``, ``also`` and ``address``, valid for a day, and a server context with it."""
    key = rsa.generate_private_key(65537, 2048) if rsa_key else ec.generate_private_key(ec.SECP256R1())
    name = x509.Name([x509.NameAttribute(NameOID.COMMON_NAME, "a test of cantus")])
    now = datetime.datetime.now(datetime.timezone.utc)
    names: list[x509.GeneralName] = [x509.DNSName(known) for known in (host, also) if known]
    if address:
        names.append(x509.IPAddress(ipaddress.ip_address(address)))
    signed = (
        x509.CertificateBuilder()
        .subject_name(name)
        .issuer_name(name)
        .public_key(key.public_key())
        .serial_number(x509.random_serial_number())
        .not_valid_before(now - datetime.timedelta(hours=1))
        .not_valid_after(now + datetime.timedelta(days=1))
        .add_extension(x509.SubjectAlternativeName(names), critical=False)
        .add_extension(x509.BasicConstraints(ca=True, path_length=None), critical=True)
        .sign(key, hashes.SHA256())
    )
    public, private = folder / "cert.pem", folder / "key.pem"
    public.write_bytes(signed.public_bytes(serialization.Encoding.PEM))
    private.write_bytes(
        key.private_bytes(
            serialization.Encoding.PEM,
            serialization.PrivateFormat.PKCS8,
            serialization.NoEncryption(),
        )
    )
    context = ssl.SSLContext(ssl.PROTOCOL_TLS_SERVER)
    context.load_cert_chain(public, private)
    return public, context


def only_dhe(folder: Path, bits: int = 2048) -> tuple[Path, ssl.SSLContext]:
    """The same for a server that offers nothing but finite-field DHE, with a group of that many bits."""
    public, context = certificate(folder, rsa_key=True)
    context.maximum_version = ssl.TLSVersion.TLSv1_2
    context.set_ciphers("DHE-RSA-AES128-GCM-SHA256")
    modulus = (1 << (bits - 1)) + int.from_bytes(b"no prime" * 30, "big") * 2 + 1  # which nothing here needs
    numbers = b"".join(_der(2, n.to_bytes(n.bit_length() // 8 + 1, "big")) for n in (modulus, 2))
    group = base64.encodebytes(_der(0x30, numbers)).decode()
    (folder / "dh.pem").write_text(f"-----BEGIN DH PARAMETERS-----\n{group}-----END DH PARAMETERS-----\n")
    context.load_dh_params(str(folder / "dh.pem"))  # Windows takes no Path
    return public, context


def _der(tag: int, raw: bytes) -> bytes:
    size = len(raw)
    return bytes([tag]) + (bytes([size]) if size < 128 else b"\x82" + size.to_bytes(2, "big")) + raw
