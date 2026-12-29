"""What the Discord gateway client logs holds no address of a proxy and no text of a library (T-0076)."""

from __future__ import annotations

import asyncio
import json
import logging
import os
import re
import secrets
import socket
import ssl

import pytest

pytest.importorskip("fastapi")
websockets = pytest.importorskip("websockets")

from cantus.serve.channels import _realtime  # noqa: E402

PROXY = (
    "Discord Gateway: the proxy settings cannot be used; check WSS_PROXY, SOCKS_PROXY and "
    "HTTPS_PROXY, also in lower case, and the proxy settings of the system. The bot tries again."
)
_WEBSOCKETS = int(websockets.__version__.split(".")[0])
reads_the_proxy = pytest.mark.skipif(
    _WEBSOCKETS < 15, reason="websockets before 15 uses no proxy by itself"
)


@pytest.fixture(autouse=True)
def _no_proxy_from_outside(monkeypatch):
    for name in list(os.environ):
        if name.lower().endswith("_proxy"):
            monkeypatch.delenv(name)


class InvalidProxy(Exception):
    """Stands for the class of that name, which websockets has since 15."""


class _Connections:
    """Takes the place of `connect`: each entry ends one attempt.

    An exception is raised instead of a connection. A list holds the frames of a connection that
    stands; an exception at its end is raised in place of the next frame.
    """

    def __init__(self, *ends):
        self._ends = list(ends)

    def __call__(self, url, **kwargs):
        self._frames = self._ends.pop(0)
        return self

    async def __aenter__(self):
        if isinstance(self._frames, Exception):
            raise self._frames
        self._frames = iter(self._frames)
        return self

    async def __aexit__(self, *exc_info):
        return None

    async def recv(self):
        frame = next(self._frames)
        if isinstance(frame, Exception):
            raise frame
        return frame

    async def send(self, frame):
        return None


async def _log_of(monkeypatch, caplog, *ends):
    """Lets the client meet each end once, without waiting, and returns the lines it logs."""
    caplog.set_level(logging.WARNING, logger="cantus.serve.channels")
    client = _realtime.GatewayClient()
    left = len(ends) or 1

    async def next_or_stop(delay):
        nonlocal left
        left -= 1
        if left == 0:
            await client.stop()

    if ends:
        monkeypatch.setattr(_realtime, "connect", _Connections(*ends))
    monkeypatch.setattr(client, "_backoff_sleep", next_or_stop)
    await asyncio.wait_for(
        client.start(bot_token="made-up", intents=0, on_event=lambda event: None), 10
    )
    return [record.getMessage() for record in caplog.records]


@pytest.mark.anyio("asyncio")
@pytest.mark.parametrize("kind", [InvalidProxy, ValueError, ImportError])
async def test_a_proxy_that_cannot_be_used_gets_the_same_line_at_every_try(
    kind, monkeypatch, caplog
):
    secret = secrets.token_hex(8)

    lines = await _log_of(monkeypatch, caplog, *[kind(f"http://user:{secret}@proxy")] * 3)

    assert lines == [PROXY] * 3


@reads_the_proxy
@pytest.mark.anyio("asyncio")
@pytest.mark.parametrize(
    ("variable", "address"),
    [
        ("HTTPS_PROXY", "{user}:{password}@127.0.0.1:9"),
        ("HTTPS_PROXY", "http://{user}:{password}@127.0.0.1:9/?x"),
        ("https_proxy", "http://{password}@127.0.0.1:9"),
        ("WSS_PROXY", "http://{user}:{password}"),
        ("SOCKS_PROXY", "{user}:{password}@127.0.0.1:9"),
    ],
)
async def test_the_address_of_a_proxy_is_not_logged(variable, address, monkeypatch, caplog):
    user, password = f"us{secrets.token_hex(5)}", f"pw{secrets.token_hex(8)}"
    monkeypatch.setenv(variable, address.format(user=user, password=password))

    # Without an end the library itself is asked. The address fails before it connects.
    lines = await _log_of(monkeypatch, caplog)

    assert lines == [PROXY]
    assert user not in caplog.text and password not in caplog.text


def _with_status(status):
    error = RuntimeError("SECRET")
    error.response = type("Response", (), {"status_code": status})()
    return error


def _certificate_error():
    error = ssl.SSLCertVerificationError(1, "SECRET")
    error.verify_message = "unable to get local issuer certificate"
    return error


def _closed(received, sent):
    def frame(code):
        return None if code is None else websockets.frames.Close(code, "SECRET")

    order = None if received is None or sent is None else False
    return websockets.exceptions.ConnectionClosedError(frame(received), frame(sent), order)


@pytest.mark.anyio("asyncio")
@pytest.mark.parametrize(
    ("error", "said"),
    [
        (OSError(61, "SECRET"), "ConnectionRefusedError|OSError (errno 61)"),
        (OSError("SECRET"), "OSError"),
        (OSError("SECRET", "a text in place of the number"), "OSError"),
        (ssl.SSLCertVerificationError(1, "SECRET"), "SSLCertVerificationError (errno 1)"),
        (
            OSError("Multiple exceptions: [Errno 61] SECRET, [Errno 60] SECRET"),
            "OSError (errno 61, 60)",
        ),
        (socket.gaierror(8, "SECRET"), "gaierror (errno 8)"),
        (
            _certificate_error(),
            "SSLCertVerificationError (unable to get local issuer certificate)",
        ),
        (_with_status(407), "RuntimeError (HTTP 407)"),
        (RuntimeError("SECRET"), "RuntimeError"),
        (_closed(1009, None), "ConnectionClosedError (received 1009)"),
        (_closed(None, 1011), "ConnectionClosedError (sent 1011)"),
        (_closed(None, None), "ConnectionClosedError (no close frame)"),
    ],
    ids=str,
)
async def test_any_other_error_is_named_by_type_and_numbers(error, said, monkeypatch, caplog):
    (line,) = await _log_of(monkeypatch, caplog, error)

    start, _, rest = line.partition("error: ")
    assert start == "Discord Gateway unexpected "
    kinds, _, numbers = said.partition(" ")
    assert rest in [f"{kind} {numbers}".strip() for kind in kinds.split("|")]


@pytest.mark.anyio("asyncio")
async def test_a_bad_frame_is_not_called_a_proxy_that_cannot_be_used(monkeypatch, caplog):
    lines = await _log_of(monkeypatch, caplog, ["SECRET, and no JSON"])

    assert lines == ["Discord Gateway unexpected error: JSONDecodeError"]


@pytest.mark.anyio("asyncio")
async def test_a_proxy_that_breaks_after_a_good_connection_gets_the_line(monkeypatch, caplog):
    hello = json.dumps({"op": 10, "d": {"heartbeat_interval": 40000}})

    lines = await _log_of(monkeypatch, caplog, [hello + "x"], ValueError("SECRET"), ["x"])

    assert [bool(re.search("proxy", line)) for line in lines] == [False, True, False]
