"""A client that answers when the test says so, for the tests of the background work of ``CantusTUI``."""

from __future__ import annotations

import asyncio
import functools
import sys
from collections.abc import Awaitable, Callable
from typing import Any

import pytest

from cantus.tui.app import CantusTUI
from cantus.tui.client import FetchResult
from cantus.tui.widgets import InspectorPane, SessionsPane

EVERY = 60  # seconds between two ticks: none comes by itself during a test
_clients: list[HeldClient] = []  # of the running test


def answer(data: Any) -> FetchResult:
    return FetchResult(ok=True, data=data, status=200)


def roll_up(*runs: Any) -> FetchResult:
    """An answer with these runs: an id, or a whole row."""
    rows = [run if isinstance(run, dict) else {"id": run, "source": f"from-{run}", "status": "running"} for run in runs]
    return answer({"sessions": rows})


def trace(text: str) -> FetchResult:
    return answer({"steps": [{"index": 0, "summary": text}]})


HEALTH = answer({"cantus_version": "9.9"})


class Call:
    """One request and what became of it."""

    def __init__(self, kind: str, run_id: str | None) -> None:
        self.kind, self.run_id = kind, run_id
        self.cancelled = 0
        self.ended = False
        self.answer: asyncio.Future[FetchResult] = asyncio.get_running_loop().create_future()

    @property
    def open(self) -> bool:
        """Neither answered nor cancelled."""
        return not self.ended and not self.cancelled

    def let(self, result: FetchResult) -> None:
        if not self.answer.done():
            self.answer.set_result(result)


class NoRepr(RuntimeError):
    def __repr__(self) -> str:
        raise ValueError("no repr")


class HeldClient:
    """Holds the calls whose kind is in ``hold``; the others are answered at once.

    ``stubborn``: a held call goes on after its cancellation, until it is answered. ``slow``: seconds that it
    takes to end after its cancellation. ``raises``: what a kind of call raises. ``breaks``: a kind of call raises
    this in place of ``CancelledError`` when it is cancelled.
    """

    def __init__(self, *runs: Any, hold: str = "", stubborn: bool = False, slow: float = 0.0) -> None:
        self.roll_up = roll_up(*(runs or ("r0", "r1", "r2", "r3")))
        self.hold = set(hold.split())
        self.stubborn, self.slow = stubborn, slow
        self.raises: dict[str, BaseException] = {}
        self.breaks: dict[str, BaseException] = {}
        self.released = False
        self.calls: list[Call] = []
        self.log: list[str] = []
        _clients.append(self)

    async def _ask(self, kind: str, run_id: str | None = None) -> FetchResult:
        call = Call(kind, run_id)
        self.calls.append(call)
        try:
            if kind in self.raises:
                raise self.raises[kind]
            if kind not in self.hold or self.released:
                return {"snapshot": self.roll_up, "health": HEALTH}.get(kind) or trace(f"steps of {run_id}")
            while True:
                try:
                    return await asyncio.shield(call.answer)
                except asyncio.CancelledError:
                    call.cancelled += 1
                    self.log.append("cancelled")
                    if not self.stubborn:
                        await asyncio.sleep(self.slow)
                        if kind in self.breaks:
                            raise self.breaks[kind] from None
                        raise
        finally:
            call.ended = True
            if call.cancelled:
                self.log.append("ended")

    async def snapshot(self) -> FetchResult:
        return await self._ask("snapshot")

    async def health(self) -> FetchResult:
        return await self._ask("health")

    async def workflow(self, run_id: str) -> FetchResult:
        return await self._ask("trace", run_id)

    async def aclose(self) -> None:
        self.log.append("aclose")

    def of(self, kind: str) -> list[Call]:
        return [call for call in self.calls if call.kind == kind]

    def last(self, kind: str) -> Call:
        return self.of(kind)[-1]

    def traces(self) -> list[str | None]:
        """The ids of all requests for a trace, in order."""
        return [call.run_id for call in self.of("trace")]

    def release(self) -> None:
        """Answers everything and holds nothing any more."""
        self.released = True
        for call in self.calls:
            call.let(FetchResult(ok=False, error="released"))


class ByHand(CantusTUI):
    """``tick()`` queues what the poll timer would call; the timer itself never fires during a test."""

    def set_interval(self, interval: float, callback: Any = None, **options: Any) -> Any:
        if interval == EVERY:
            self.on_tick = callback
        return super().set_interval(interval, callback, **options)

    def tick(self) -> None:
        self.call_later(self.on_tick)


def tui(client: HeldClient, cls: Any = ByHand, every: float = EVERY) -> Any:
    return cls(url="http://cantus.test", client=client, poll_interval=every)


def shown(app: Any) -> str:
    """The text of the Inspector."""
    return str(app.query_one(InspectorPane).visual.plain)


def sessions(app: Any) -> SessionsPane:
    pane: SessionsPane = app.query_one(SessionsPane)
    return pane


def limited(test: Callable[..., Awaitable[None]], seconds: float = 20) -> Any:
    """An outer limit. Whatever is held then is answered, or the event loop could not be closed."""

    @functools.wraps(test)
    async def run(*args: Any, **kwargs: Any) -> None:
        _clients.clear()
        task = asyncio.ensure_future(test(*args, **kwargs))
        done, _ = await asyncio.wait({task}, timeout=seconds)
        for client in _clients:
            client.release()
        if not done:
            at = " > ".join(f"{frame.f_code.co_name}:{frame.f_lineno}" for frame in task.get_stack())
            task.cancel()
            await asyncio.wait({task}, timeout=2)
            pytest.fail(f"not over within {seconds} s, at {at}", pytrace=False)
        task.result()

    return pytest.mark.anyio("asyncio")(run)


def use_tasks(kind: str) -> None:
    """``eager``: tasks begin at once, as in a real terminal on Python 3.12 and later."""
    if kind == "eager":
        if sys.version_info < (3, 12):
            pytest.skip("Python 3.12 brought eager tasks")
        asyncio.get_running_loop().set_task_factory(asyncio.eager_task_factory)
