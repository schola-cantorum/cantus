"""cantus.tui._tls — TLS whose work runs in threads, so that it cannot hold the event loop.

OpenSSL works for as long as the other side makes it: a key exchange with a long group takes most of a
second. It does so without Python's lock, so in a thread it leaves the event loop alone.
"""

from __future__ import annotations

import asyncio
import ssl
import threading
from collections.abc import Callable
from contextlib import suppress
from typing import Any

import anyio
import httpcore
from anyio.streams.tls import TLSStream

_BUSY = "the last TLS connection is still being worked on"
_AGAIN = object()

# How long a call waits for one that was given up. A usual one ends within milliseconds.
_PATIENCE = 1.0


class Threads:
    """Runs one call at a time, each in a thread of its own.

    A call that was given up goes on, because nothing can end it. Until it ends, every later one fails at once.
    """

    def __init__(self) -> None:
        self._given_up: threading.Thread | None = None
        self._loop: asyncio.AbstractEventLoop | None = None
        self.stream: type[TLSStream] = type("ThreadedTLSStream", (_ThreadedTLSStream,), {"threads": self})

    async def run(self, func: Callable[..., Any], *args: Any) -> Callable[[], Any]:
        """What ``func`` did: a function that returns or raises the same."""
        loop = asyncio.get_running_loop()
        if self._loop is not loop:  # a client can be used in one loop after the other, a lock cannot
            self._loop, self._turn = loop, asyncio.Lock()
        async with self._turn:
            patient = loop.time() + _PATIENCE
            while self._given_up is not None and self._given_up.is_alive():
                if loop.time() > patient:
                    raise httpcore.ConnectError(_BUSY)
                await asyncio.sleep(0.01)
            done: asyncio.Future[Callable[[], Any]] = loop.create_future()

            def tell(outcome: Callable[[], Any]) -> None:
                if not done.done():
                    done.set_result(outcome)

            def work() -> None:
                outcome = _outcome(func, *args)
                with suppress(RuntimeError):  # the loop is closed: the program has left
                    loop.call_soon_threadsafe(tell, outcome)

            # A daemon, and no pool: Python waits for any other thread when it ends.
            thread = threading.Thread(target=work, name="cantus-tui-tls", daemon=True)
            try:
                thread.start()
            except RuntimeError as exc:  # the system has no thread left
                raise httpcore.ConnectError(exc) from exc
            try:
                return await done
            except BaseException:
                self._given_up = thread
                raise

    async def start_tls(
        self, stream: Any, ssl_context: ssl.SSLContext, server_hostname: str | None = None, timeout: float | None = None
    ) -> Any:
        """In place of the ``start_tls`` of ``stream``, a connection of httpcore, whose errors it raises."""
        try:
            with anyio.fail_after(timeout):
                secured = await self.stream.wrap(
                    stream._stream, ssl_context=ssl_context, hostname=server_hostname, standard_compatible=False, server_side=False
                )
        except BaseException as exc:
            await stream.aclose()
            if isinstance(exc, TimeoutError):
                raise httpcore.ConnectTimeout(exc) from exc
            if isinstance(exc, (anyio.BrokenResourceError, anyio.EndOfStream, ssl.SSLError)):
                raise httpcore.ConnectError(exc) from exc
            raise
        return type(stream)(secured)


def _outcome(func: Callable[..., Any], *args: Any) -> Callable[[], Any]:
    try:
        result = func(*args)
    except BaseException as exc:
        failed = exc

        def again() -> Any:
            raise failed

        return again
    return lambda: result


class _ThreadedTLSStream(TLSStream):
    """anyio's stream; only its calls into OpenSSL are made in a thread."""

    threads: Threads

    async def _call_sslobject_method(self, func: Callable[..., Any], *args: Any) -> Any:  # type: ignore[override]
        while True:
            told = [lambda: _AGAIN, await self.threads.run(func, *args)]
            # anyio does with the outcome what it does with the call: it sends, receives, or turns it into its error.
            result = await super()._call_sslobject_method(lambda: told.pop()())
            if result is not _AGAIN:
                return result
