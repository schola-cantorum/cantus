"""cantus.tui._tls — TLS whose work runs in threads, so that it cannot hold the event loop.

OpenSSL works for as long as the other side makes it: a key exchange with a long group takes most of a
second. It does so without Python's lock, so in a thread it leaves the event loop alone.

The stream is anyio's. Only its private method ``_call_sslobject_method``, through which all of its calls
into OpenSSL go, is overridden; tried with anyio 4.16.0 and 4.17.0. If a later anyio makes them in another way, TLS
works as before, on the event loop, and ``tests/tui/test_client_tls.py`` fails.
"""

from __future__ import annotations

import asyncio
import ssl
import threading
import time
from collections.abc import Awaitable, Callable
from contextlib import suppress
from functools import partial
from typing import Any

import anyio
import httpcore
from anyio.streams.tls import TLSStream

_BUSY = "the last TLS connection is still being worked on"
_AGAIN = object()

# How long after it was given up a call is waited for. A usual one ends within milliseconds: without the wait, a
# refresh would fail now and then because the request for a trace was cancelled beside it.
_PATIENCE = 1.0


class Threads:
    """Runs one call at a time, each in a thread of its own.

    A call that was given up goes on, because nothing can end it. Others wait for it until a moment after it was
    given up, and then fail; so there is never more than one that nobody waits for.
    """

    def __init__(self) -> None:
        self._given_up: threading.Thread | None = None
        self._patient_until = 0.0
        self._loop: asyncio.AbstractEventLoop | None = None
        self.stream: type[TLSStream] = type("ThreadedTLSStream", (_ThreadedTLSStream,), {"threads": self})

    async def run(self, func: Callable[..., Any], *args: Any) -> Callable[[], Any]:
        """What ``func`` did: a function that returns or raises the same."""
        loop = asyncio.get_running_loop()
        if self._loop is not loop:  # a client can be used in one loop after the other, a lock cannot
            self._loop, self._turn = loop, asyncio.Lock()
        async with self._turn:
            while self._given_up is not None and self._given_up.is_alive():
                if time.monotonic() > self._patient_until:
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

            # A daemon, and no pool: Python waits for any other thread when it ends. It can still be at work then, and a
            # crash was seen (T-0080); `cantus.cli._command` looks for the thread by its name.
            thread = threading.Thread(target=work, name="cantus-tui-tls", daemon=True)
            try:
                thread.start()
            except RuntimeError as exc:  # the system has no thread left
                raise httpcore.ConnectError(exc) from exc
            try:
                return await done
            except BaseException:
                self._given_up, self._patient_until = thread, time.monotonic() + _PATIENCE
                raise

    def take_over(self, stream: Any) -> None:
        """Have the TLS on ``stream``, a new connection of httpcore, work in threads. AttributeError: it is no such one."""
        stream.start_tls = partial(self._start_tls, type(stream), stream._stream, stream.aclose)

    async def _start_tls(
        self,
        secure: Callable[[Any], Any],
        transport: Any,
        close: Callable[[], Awaitable[None]],
        ssl_context: ssl.SSLContext,
        server_hostname: str | None = None,
        timeout: float | None = None,
    ) -> Any:
        """What httpcore's own does, with the same errors."""
        try:
            with anyio.fail_after(timeout):
                secured = await self.stream.wrap(
                    transport, ssl_context=ssl_context, hostname=server_hostname, standard_compatible=False, server_side=False
                )
        except BaseException as exc:
            await close()
            if isinstance(exc, TimeoutError):
                raise httpcore.ConnectTimeout(exc) from exc
            if isinstance(exc, (anyio.BrokenResourceError, anyio.EndOfStream, ssl.SSLError)):
                raise httpcore.ConnectError(exc) from exc
            raise
        return secure(secured)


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

    # anyio 4.17 needs Python 3.11, and mypy, which checks for 3.10, then reads other types in this method. When
    # python_version is raised in pyproject.toml, "unused-ignore" can go, and the second comment (T-0098).
    async def _call_sslobject_method(self, func: Callable[..., Any], *args: Any) -> Any:  # type: ignore[override, unused-ignore]
        while True:
            told = [lambda: _AGAIN, await self.threads.run(func, *args)]
            # anyio does with the outcome what it does with the call: it sends, receives, or turns it into its error.
            result = await super()._call_sslobject_method(lambda: told.pop()())  # type: ignore[arg-type, misc, unused-ignore]
            if result is not _AGAIN:
                return result
