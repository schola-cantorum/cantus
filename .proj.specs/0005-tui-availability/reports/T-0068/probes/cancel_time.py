"""Seconds from `cancel()` to the end of the request and to the closed connection, per stage (TR-54).

usage: python -m pytest -c /dev/null --rootdir . -p no:cacheprovider -q -s <this file>   (from the repository root)
"""

import asyncio
import time

import pytest

from cantus.tui.client import IntrospectionClient
from tests.tui import loopback
from tests.tui.loopback import serve


@pytest.mark.anyio("asyncio")
@pytest.mark.parametrize("stage", ["handshake", "behind a proxy", "headers", "body"])
async def test_measure(stage, monkeypatch):
    script = {"headers": loopback.takes_a_request, "body": loopback.drips(b"HTTP/1.1 200 OK\r\nContent-Type: application/json\r\n\r\n", b" ", 0.05)}.get(stage, loopback.silent)
    slowest = [0.0, 0.0]
    for _ in range(10):
        async with serve(script) as server, serve(loopback.tunnel(server.port)) as proxy:
            behind = stage == "behind a proxy"
            if behind:
                monkeypatch.setenv("HTTPS_PROXY", f"http://127.0.0.1:{proxy.port}")
            scheme = "http" if stage in ("headers", "body") else "https"
            host = "localhost" if behind else "127.0.0.1"
            client = IntrospectionClient(f"{scheme}://{host}:{server.port}", timeout=5)
            request = asyncio.ensure_future(client.snapshot())
            await (proxy if behind else server).reached(requests=1 if behind or scheme == "http" else 0)
            await asyncio.sleep(0.15)
            began = time.monotonic()
            request.cancel()
            await asyncio.wait({request}, timeout=1)
            ended = time.monotonic() - began
            assert request.cancelled()
            assert await (proxy if behind else server).all_closed()
            slowest = [max(slowest[0], ended), max(slowest[1], time.monotonic() - began)]
            await client.aclose()
    print(f"\n{stage}: slowest of 10: request ended {slowest[0]:.4f} s, connection closed {slowest[1]:.4f} s")
