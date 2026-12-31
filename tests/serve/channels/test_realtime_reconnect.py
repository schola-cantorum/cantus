"""When the Discord gateway client stops, when it goes on, and how long it waits (T-0066, T-0067).

Every test drives a real :class:`GatewayClient` against a fake gateway on loopback. A session
is written as the list of what the gateway does once the client has logged in: frames to send,
then a close code, or ``LOST`` for a connection that breaks without one. The reconnect waits
are recorded instead of slept. Close codes and their meaning:
https://docs.discord.com/developers/topics/opcodes-and-status-codes
"""

from __future__ import annotations

import asyncio
import hashlib
import json
import logging
import random
import time
from collections.abc import AsyncIterator, Callable, Iterable, Sequence
from contextlib import asynccontextmanager
from dataclasses import dataclass, field
from functools import partial
from itertools import repeat
from typing import Any
from urllib.parse import urlsplit

import httpx
import pytest
import websockets
import websockets.frames
from websockets.asyncio.server import ServerConnection

from cantus.core.registry import Registry
from cantus.serve import serve
from cantus.serve.channels import _realtime, discord
from cantus.serve.channels._realtime import GatewayClient
from tests.serve.channels.test_realtime_gateway import _send_hello, fake_gateway
from tests.serve.channels.test_realtime_lifecycle import _enter_app

# Generous: some tests open thousands of connections, and test runs may share the machine.
_TIMEOUT = 60.0

IDENTIFY, RESUME = 2, 6
READY: dict[str, Any] = {"op": 0, "t": "READY", "s": 1, "d": {"session_id": "S"}}
RESUMED: dict[str, Any] = {"op": 0, "t": "RESUMED", "s": 2, "d": {}}
REFUSED: dict[str, Any] = {"op": 9, "d": False}
RETRY: dict[str, Any] = {"op": 9, "d": True}
RECONNECT: dict[str, Any] = {"op": 7, "d": None}
LOST = "lost"
INSTEAD_OF_HELLO = "instead of HELLO"

STOP_CODES = (4004, 4010, 4011, 4012, 4013, 4014)
# 4006 and 4015 are not in Discord's table.
OTHER_ENDS = (4000, 4001, 4002, 4003, 4005, 4006, 4007, 4008, 4009, 4015, 1000, 1001, LOST)

Session = Sequence[Any]
# A session, or the function that chooses one by the login it answers (IDENTIFY or RESUME).
Answer = Session | Callable[[int], Session]


@dataclass(frozen=True)
class Lives:
    """A step in a session: this many simulated seconds pass."""

    seconds: float


class Clock:
    """Stands in for the client's clock; the recorded waits and ``Lives`` move it."""

    now = 0.0

    def __call__(self) -> float:
        return self.now


@pytest.fixture
def clock(monkeypatch: pytest.MonkeyPatch) -> Clock:
    simulated = Clock()
    monkeypatch.setattr(_realtime, "monotonic", simulated)
    return simulated


@pytest.fixture(autouse=True)
def _never_discord(monkeypatch: pytest.MonkeyPatch) -> None:
    """No test in this file may reach a host other than this machine."""
    real_connect = _realtime.connect

    def loopback_only(uri: str, *args: Any, **kwargs: Any) -> Any:
        assert urlsplit(uri).hostname == "127.0.0.1", f"a test tried to reach {uri}"
        return real_connect(uri, *args, **kwargs)

    monkeypatch.setattr(_realtime, "connect", loopback_only)


@dataclass
class Outcome:
    """What the gateway saw, and how the client ended."""

    logins: list[int] = field(default_factory=list)
    identified_at: list[float] = field(default_factory=list)
    connections: int = 0
    waits: list[float] = field(default_factory=list)
    still_running: bool = False
    last_error: BaseException | None = None
    events: list[dict[str, Any]] = field(default_factory=list)
    # Session id and sequence number of every RESUME.
    resumed_from: list[tuple[str, int]] = field(default_factory=list)
    # Whether each connection negotiated compression.
    compressed: list[bool] = field(default_factory=list)


async def play(
    sessions: Iterable[Answer],
    *,
    clock: Clock | None = None,
    until: Callable[[Outcome], bool] | None = None,
    token: str = "fake-token",
) -> Outcome:
    """Run the client through ``sessions``, until it stops by itself or ``until`` is true.

    Without ``until`` the client is stopped when it wants to go beyond the last session.
    """
    outcome = Outcome()
    clock = clock or Clock()
    if until is None:
        sessions = list(sessions)
        count = len(sessions)

        def until(outcome: Outcome) -> bool:
            return len(outcome.waits) >= count

    script = iter(sessions)

    async def gateway(ws: ServerConnection) -> None:
        outcome.connections += 1
        names = [extension.name for extension in ws.protocol.extensions]
        outcome.compressed.append("permessage-deflate" in names)
        answer = next(script)
        try:
            if callable(answer) or INSTEAD_OF_HELLO not in answer:
                await _send_hello(ws)
                frame = json.loads(await ws.recv())
                login = frame["op"]
                outcome.logins.append(login)
                if login == IDENTIFY:
                    outcome.identified_at.append(clock.now)
                else:
                    outcome.resumed_from.append((frame["d"]["session_id"], frame["d"]["seq"]))
                answer = answer(login) if callable(answer) else answer
            for step in answer:
                if step == INSTEAD_OF_HELLO:
                    continue
                if isinstance(step, Lives):
                    clock.now += step.seconds
                elif isinstance(step, dict):
                    await ws.send(json.dumps(step))
                elif step == LOST:
                    ws.transport.abort()
                else:
                    await ws.close(step, "reason text sent by the gateway")
            await ws.wait_closed()
        except websockets.exceptions.ConnectionClosed:
            return

    async with fake_gateway(gateway) as uri:
        client = GatewayClient(gateway_url=uri)

        async def record_the_wait(delay: float) -> None:
            outcome.waits.append(delay)
            clock.now += delay
            if until(outcome):
                outcome.still_running = True
                await client.stop()

        client._backoff_sleep = record_the_wait  # type: ignore[method-assign]
        await asyncio.wait_for(
            client.start(bot_token=token, intents=0, on_event=outcome.events.append), _TIMEOUT
        )
    outcome.last_error = client.last_error
    return outcome


# --- the close codes on which Discord says not to reconnect ------------------


@pytest.mark.anyio("asyncio")
@pytest.mark.parametrize("code", STOP_CODES)
async def test_a_code_that_forbids_reconnecting_ends_the_client(code: int) -> None:
    outcome = await play([[code], [1000]])

    assert outcome.connections == 1
    assert outcome.waits == []
    assert not outcome.still_running
    assert isinstance(outcome.last_error, websockets.exceptions.ConnectionClosedError)
    assert outcome.last_error.rcvd is not None
    assert outcome.last_error.rcvd.code == code


@pytest.mark.anyio("asyncio")
@pytest.mark.parametrize(
    "sessions",
    [
        pytest.param([[INSTEAD_OF_HELLO, 4004]], id="instead of HELLO"),
        pytest.param([[READY, LOST], [4004]], id="in answer to RESUME"),
        pytest.param([[READY, 4004]], id="after READY"),
    ],
)
async def test_a_refused_token_ends_the_client_at_any_point(sessions: list[Session]) -> None:
    outcome = await play([*sessions, [1000]])

    assert not outcome.still_running
    assert outcome.connections == len(sessions)


@pytest.mark.anyio("asyncio")
async def test_a_refused_token_ends_a_client_that_has_run_for_long() -> None:
    """A token that is reset while the bot runs: after a refusal and many sessions."""
    outcome = await play([[REFUSED], *[[4000]] * 8, [4004], [1000]])

    assert not outcome.still_running
    assert outcome.connections == 10


def _closed(received: int | None, sent: int | None) -> websockets.exceptions.ConnectionClosed:
    def frame(code: int | None) -> websockets.frames.Close | None:
        return None if code is None else websockets.frames.Close(code, "")

    # The library insists on an order when there are two frames; the client must not look at it.
    order = None if received is None or sent is None else False
    return websockets.exceptions.ConnectionClosedError(frame(received), frame(sent), order)


@pytest.mark.anyio("asyncio")
@pytest.mark.parametrize(
    ("received", "sent", "goes_on"),
    [
        pytest.param(4004, 1011, False, id="4004 crosses the close after a missed heartbeat"),
        pytest.param(1011, 4004, True, id="4004 was only sent"),
        pytest.param(None, 4004, True, id="nothing was received"),
    ],
)
async def test_only_the_received_close_code_counts(
    monkeypatch: pytest.MonkeyPatch, received: int | None, sent: int | None, goes_on: bool
) -> None:
    """The timing of closes that cross cannot be forced, so the session is replaced."""
    client = GatewayClient(gateway_url="ws://127.0.0.1:1")

    async def crossed(**_: Any) -> None:
        raise _closed(received, sent)

    waits: list[float] = []

    async def record_the_wait(delay: float) -> None:
        waits.append(delay)
        await client.stop()

    monkeypatch.setattr(client, "_run_one_session", crossed)
    monkeypatch.setattr(client, "_backoff_sleep", record_the_wait)
    await asyncio.wait_for(
        client.start(bot_token="fake", intents=0, on_event=lambda event: None), _TIMEOUT
    )

    assert bool(waits) is goes_on


@pytest.mark.anyio("asyncio")
@pytest.mark.parametrize("end", OTHER_ENDS)
async def test_every_other_end_reconnects(end: int | str) -> None:
    """An unknown code is no reason to give up."""
    outcome = await play([[end], [end]])

    assert outcome.still_running
    assert outcome.connections == 2


@pytest.mark.anyio("asyncio")
@pytest.mark.parametrize("end", [end for end in OTHER_ENDS if end not in (4007, 4009)])
async def test_every_other_end_keeps_the_session(end: int | str) -> None:
    outcome = await play([[READY, end], [RESUMED, 4000]])

    assert outcome.logins == [IDENTIFY, RESUME]


# --- what the terminal shows when the client stops ---------------------------


def _visible(caplog: pytest.LogCaptureFixture) -> list[tuple[str, str]]:
    """The records `cantus serve` shows: Python's default handler prints WARNING and above."""
    return [
        (record.levelname, record.getMessage())
        for record in caplog.records
        if record.name.startswith("cantus") and record.levelno >= logging.WARNING
    ]


@pytest.mark.anyio("asyncio")
@pytest.mark.parametrize(
    ("code", "remedy"),
    [
        (4004, ("bot token", "Reset Token", "CANTUS_SERVE_CHANNEL_DISCORD_BOT_TOKEN")),
        (4010, ("Upgrade cantus-agent",)),
        (4011, ("Remove the bot",)),
        (4012, ("Upgrade cantus-agent",)),
        (4013, ("intents=",)),
        (4014, ("intent", "MESSAGE CONTENT INTENT")),
    ],
)
async def test_a_stop_prints_one_line_with_the_cause_and_the_remedy(
    caplog: pytest.LogCaptureFixture, code: int, remedy: tuple[str, ...]
) -> None:
    caplog.set_level(logging.DEBUG, logger="cantus")
    await play([[code], [1000]])

    shown = _visible(caplog)
    assert len(shown) == 1, shown
    level, line = shown[0]
    assert level == "ERROR"
    assert line.startswith("Discord bot stopped: ")
    for words in (str(code), "restart cantus", *remedy):
        assert words in line
    assert "sent by the gateway" not in line


# --- counting ----------------------------------------------------------------


@pytest.mark.anyio("asyncio")
async def test_no_number_of_disconnects_ends_the_client() -> None:
    """The wait doubled without a bound, so the 1025th disconnect raised ``OverflowError``."""
    sessions = [[READY, LOST]] + [[RESUMED, LOST]] * 1099

    outcome = await play(sessions)

    assert outcome.still_running
    assert outcome.connections == 1100
    assert outcome.waits == [1, 2, 4, 8, 16, 32] + [60] * 1094


def _stopped_after_ten_refusals(caplog: pytest.LogCaptureFixture) -> bool:
    errors = [line for level, line in _visible(caplog) if level == "ERROR"]
    if not errors:
        return False
    assert len(errors) == 1
    for words in ("Discord bot stopped: ", "10 times in a row", "Wait", "no other program"):
        assert words in errors[0]
    return True


@pytest.mark.anyio("asyncio")
@pytest.mark.parametrize(
    "between",
    [
        pytest.param([[READY, REFUSED]], id="a session that Discord ends"),
        pytest.param([[READY, LOST], [REFUSED]], id="a session that is lost and cannot be resumed"),
    ],
)
async def test_only_refusals_in_a_row_end_the_client(
    caplog: pytest.LogCaptureFixture, between: list[Session]
) -> None:
    sessions = [[REFUSED]] * 9 + between + [[REFUSED]] * 9

    assert (await play(sessions)).still_running
    assert not _stopped_after_ten_refusals(caplog)

    caplog.clear()
    outcome = await play([*sessions, [REFUSED], [REFUSED]])
    assert not outcome.still_running
    assert outcome.connections == len(sessions) + 1
    assert _stopped_after_ten_refusals(caplog)


@pytest.mark.anyio("asyncio")
@pytest.mark.parametrize(
    "between",
    [
        pytest.param([LOST], id="connection lost"),
        pytest.param([1000], id="1000"),
        pytest.param([4000], id="4000"),
        pytest.param([RECONNECT], id="op 7"),
        pytest.param([RETRY], id="op 9 true"),
    ],
)
async def test_other_ends_between_refusals_neither_count_nor_reset(between: Session) -> None:
    sessions = [session for _ in range(9) for session in ([REFUSED], between)]

    assert (await play(sessions)).still_running

    outcome = await play([*sessions, [REFUSED], [REFUSED]])
    assert not outcome.still_running
    assert outcome.connections == 19


@pytest.mark.anyio("asyncio")
@pytest.mark.parametrize("end", [1000, 4000, 4009, LOST])
async def test_a_refusal_counts_when_the_connection_ends_right_after_it(end: int | str) -> None:
    outcome = await play([[REFUSED, end]] * 11)

    assert not outcome.still_running
    assert outcome.connections == 10


# --- sessions that Discord has ended -----------------------------------------


@pytest.mark.anyio("asyncio")
async def test_a_session_that_discord_ends_is_neither_a_refusal_nor_resumed(
    caplog: pytest.LogCaptureFixture,
) -> None:
    outcome = await play([[READY, REFUSED], [READY, REFUSED]])
    assert outcome.logins == [IDENTIFY, IDENTIFY]
    assert not [line for _, line in _visible(caplog) if "IDENTIFY rejected" in line]

    nine_more = [[READY, REFUSED]] + [[REFUSED]] * 9
    assert (await play(nine_more)).still_running
    assert not (await play([*nine_more, [REFUSED], [REFUSED]])).still_running


_LOGS_IN_AGAIN = "Discord Gateway: there is no session to continue, so the bot logs in again."


@pytest.mark.anyio("asyncio")
@pytest.mark.parametrize(
    "sessions",
    [
        pytest.param([[RETRY]], id="op 9 true to IDENTIFY"),
        pytest.param([[READY, REFUSED]], id="op 9 false after READY"),
        pytest.param([[READY, 1000], [REFUSED]], id="op 9 false to RESUME"),
        pytest.param([[1000]], id="1000 before READY"),
        pytest.param([[RECONNECT]], id="op 7 before READY"),
    ],
)
async def test_a_login_that_starts_over_is_visible(
    caplog: pytest.LogCaptureFixture, sessions: list[Session]
) -> None:
    """`cantus serve` hides INFO, so without this line a login loop would be silent."""
    await play(sessions)

    shown = _visible(caplog)
    assert len(shown) == 1, shown
    level, line = shown[0]
    assert level == "WARNING"
    assert line.startswith(_LOGS_IN_AGAIN)
    assert "no other program" in line


@pytest.mark.anyio("asyncio")
async def test_the_warning_comes_with_every_login_that_starts_over(
    caplog: pytest.LogCaptureFixture,
) -> None:
    await play([[READY, REFUSED], [RETRY]] * 6)

    assert [line.startswith(_LOGS_IN_AGAIN) for _, line in _visible(caplog)] == [True] * 12


@pytest.mark.anyio("asyncio")
@pytest.mark.parametrize(
    "session", [[4000], [READY, 4007], [READY, 4009]], ids=["4000", "4007", "4009"]
)
async def test_an_end_with_a_warning_of_its_own_gets_no_second_one(
    caplog: pytest.LogCaptureFixture, session: Session
) -> None:
    await play([session])

    shown = _visible(caplog)
    assert [level for level, _ in shown] == ["WARNING"]
    assert f"received {session[-1]}" in shown[0][1]


@pytest.mark.anyio("asyncio")
async def test_every_refusal_is_shown_with_its_number(caplog: pytest.LogCaptureFixture) -> None:
    await play([[REFUSED], [REFUSED], [READY, 4000], [4009], [REFUSED]])

    rejected = [line for _, line in _visible(caplog) if "IDENTIFY rejected" in line]
    assert [line.rpartition(" ")[2] for line in rejected] == ["(1/10)", "(2/10)", "(1/10)"]


@pytest.mark.anyio("asyncio")
async def test_a_session_that_can_be_resumed_is_no_warning(
    caplog: pytest.LogCaptureFixture,
) -> None:
    outcome = await play([[READY, RECONNECT], [RESUMED, RECONNECT]])

    assert outcome.logins == [IDENTIFY, RESUME]
    assert _visible(caplog) == []


@pytest.mark.anyio("asyncio")
@pytest.mark.parametrize("frames", [[], [READY]], ids=["before READY", "after READY"])
async def test_a_normal_stop_prints_nothing(
    caplog: pytest.LogCaptureFixture, frames: list[dict[str, Any]]
) -> None:
    logged_in = asyncio.Event()

    async def gateway(ws: ServerConnection) -> None:
        await _send_hello(ws)
        await ws.recv()
        for frame in frames:
            await ws.send(json.dumps(frame))
        logged_in.set()
        await ws.wait_closed()

    async with fake_gateway(gateway) as uri:
        client = GatewayClient(gateway_url=uri)
        task = asyncio.create_task(
            client.start(bot_token="fake", intents=0, on_event=lambda event: None)
        )
        await asyncio.wait_for(logged_in.wait(), _TIMEOUT)
        await client.stop()
        await asyncio.wait_for(task, _TIMEOUT)

    assert _visible(caplog) == []


@pytest.mark.anyio("asyncio")
@pytest.mark.parametrize("code", [4007, 4009])
@pytest.mark.parametrize(
    "before", [pytest.param([], id="right after READY"), pytest.param([LOST], id="to RESUME")]
)
async def test_a_code_that_asks_for_a_new_session_starts_one(code: int, before: Session) -> None:
    sessions = [[READY, *before], [code], [1000]] if before else [[READY, code], [1000]]

    outcome = await play(sessions)

    assert outcome.logins == ([IDENTIFY, RESUME, IDENTIFY] if before else [IDENTIFY, IDENTIFY])


# --- how often the client logs in --------------------------------------------

_DAY = 86400
# Discord resets the bot's token at 1000 IDENTIFYs in 24 hours. The gaps between logins grow
# as 1, 2, 4 ... 64 (eight logins in 127 s) and then stay at 120 s: 8 + (86400 - 127) // 120.
_MOST_LOGINS_IN_A_DAY = 726
_GAPS = [1, 2, 4, 8, 16, 32, 64, 120, 120, 120]


def _most_logins_in_a_day(outcome: Outcome) -> int:
    times = outcome.identified_at
    return max(sum(start <= time < start + _DAY for time in times) for start in times)


async def _a_day_and_two_hours(answers: Iterable[Answer], clock: Clock) -> Outcome:
    def enough(outcome: Outcome) -> bool:
        times = outcome.identified_at
        over_the_limit = len(times) > 1000 and times[-1] - times[-1001] < _DAY
        return clock.now > 26 * 3600 or over_the_limit

    outcome = await play(answers, clock=clock, until=enough)
    assert outcome.still_running, outcome.last_error
    return outcome


@pytest.mark.anyio("asyncio")
@pytest.mark.parametrize(
    ("answer", "exactly"),
    [
        pytest.param([4000], True, id="4000 before READY"),
        pytest.param([READY, REFUSED], False, id="ended right after READY"),
        pytest.param([READY, Lives(30), REFUSED], False, id="ended 30 s after READY"),
    ],
)
async def test_logins_stay_below_the_limit_of_a_day(
    clock: Clock, answer: Session, exactly: bool
) -> None:
    outcome = await _a_day_and_two_hours(repeat(answer), clock)

    assert _most_logins_in_a_day(outcome) <= _MOST_LOGINS_IN_A_DAY
    times = outcome.identified_at
    gaps = [later - earlier for earlier, later in zip(times, times[1:])][: len(_GAPS)]
    assert all(gap >= least for gap, least in zip(gaps, _GAPS)), gaps
    if exactly:
        assert gaps == _GAPS


def test_the_interval_does_not_follow_the_wall_clock() -> None:
    """The other tests replace the clock, so they cannot tell which one it is."""
    assert _realtime.monotonic is time.monotonic


@pytest.mark.anyio("asyncio")
async def test_the_interval_runs_from_the_last_login(clock: Clock) -> None:
    """A login that was 30 s ago has 90 of its 120 s left."""
    outcome = await play([[4000]] * 9 + [[READY, Lives(30), REFUSED]], clock=clock)

    assert outcome.waits[-1] == 90


def _at_random(seed: int) -> Callable[[int], Session]:
    """A gateway that ends every session in a way drawn at random."""
    draw = random.Random(seed)

    def answer(login: int) -> Session:
        lives = Lives(draw.choice([0, 0, 0, 1, 50, 500]))
        ends: list[Session] = [[4000], [4009], [1000], [LOST], [RETRY], [RECONNECT], [REFUSED]]
        if login == IDENTIFY:
            # Now and then a login fails; never by a refusal, because ten of those end the client.
            return [lives, READY, *draw.choice(ends)] if draw.random() < 0.8 else [lives, 4000]
        return [lives, *draw.choice([[], [RESUMED]]), *draw.choice(ends)]

    return answer


@pytest.mark.anyio("asyncio")
@pytest.mark.parametrize(
    "gateway",
    [
        pytest.param(
            lambda: lambda login: [READY, RECONNECT] if login == IDENTIFY else [REFUSED],
            id="op 7 and a refused RESUME",
        ),
        pytest.param(
            lambda: lambda login: [READY, LOST] if login == IDENTIFY else [RESUMED, REFUSED],
            id="ended after RESUMED",
        ),
        *(
            pytest.param(lambda seed=seed: _at_random(seed), id=f"random {seed}")
            for seed in range(4)
        ),
    ],
)
async def test_no_gateway_brings_the_logins_over_the_limit(
    clock: Clock, gateway: Callable[[], Callable[[int], Session]]
) -> None:
    outcome = await _a_day_and_two_hours(repeat(gateway()), clock)

    assert _most_logins_in_a_day(outcome) <= _MOST_LOGINS_IN_A_DAY


@pytest.mark.anyio("asyncio")
@pytest.mark.parametrize(
    "last_sessions",
    [
        pytest.param([[READY, Lives(36000), REFUSED]], id="the last login is 10 h ago"),
        pytest.param([[READY, LOST]], id="there is a session to resume"),
        pytest.param([[READY, Lives(36000), LOST], [REFUSED]], id="only a RESUME was just refused"),
    ],
)
async def test_a_bot_that_was_online_waits_a_minute_at_most(
    clock: Clock, last_sessions: list[Session]
) -> None:
    outcome = await play([[4000]] * 9 + last_sessions, clock=clock)

    assert outcome.waits[-1] == 60


# --- large events ------------------------------------------------------------

_MIB = 2**20
_LIMIT = 16 * _MIB


def _event_of(size: int, kind: str = "TEST_EVENT") -> dict[str, Any]:
    """An event whose JSON text, as the fake gateway sends it, has exactly ``size`` bytes."""
    event = {"op": 0, "t": kind, "s": 2, "d": {"session_id": "S", "text": ""}}
    event["d"] = {"session_id": "S", "text": "z" * (size - len(json.dumps(event)))}
    assert len(json.dumps(event)) == size
    return event


def _brief(events: Iterable[dict[str, Any]]) -> list[tuple[str, int, str]]:
    """Type, size and hash: a failing test must not print megabytes."""
    texts = [(event["t"], json.dumps(event).encode()) for event in events]
    return [(kind, len(text), hashlib.sha256(text).hexdigest()) for kind, text in texts]


@pytest.fixture(params=[True, False], ids=["compressed", "plain"])
def compressed(
    request: pytest.FixtureRequest, monkeypatch: pytest.MonkeyPatch, _never_discord: None
) -> bool:
    """Whether the connection compresses; the limit is for the size after decompression."""
    if not request.param:
        monkeypatch.setattr(_realtime, "connect", partial(_realtime.connect, compression=None))
    return request.param


@pytest.mark.anyio("asyncio")
@pytest.mark.parametrize("size", [2 * _MIB, _LIMIT], ids=["2 MiB", "16 MiB"])
async def test_an_event_of_up_to_16_mib_arrives(
    caplog: pytest.LogCaptureFixture, compressed: bool, size: int
) -> None:
    event = _event_of(size)

    outcome = await play([[READY, event, RECONNECT]])

    assert outcome.compressed == [compressed]
    assert _brief(outcome.events) == _brief([READY, event])
    assert outcome.logins == [IDENTIFY]
    assert _visible(caplog) == []


def _too_large(compressed: bool) -> dict[str, Any]:
    """Just above the limit. Compressed, some versions of the library cut one byte off instead."""
    return _event_of(_LIMIT + (1024 if compressed else 1))


@pytest.mark.anyio("asyncio")
async def test_a_larger_event_is_refused_and_the_client_goes_on(compressed: bool) -> None:
    """Every session ends by itself, so that a client that accepts the event fails at once."""
    large, small = _too_large(compressed), _event_of(200)

    outcome = await play([[READY, large, LOST], [large, LOST], [REFUSED], [READY, small, LOST]])

    assert outcome.connections == 4
    assert outcome.compressed == [compressed] * 4
    assert outcome.logins == [IDENTIFY, RESUME, RESUME, IDENTIFY]
    assert outcome.resumed_from == [("S", 1), ("S", 1)]
    assert outcome.waits == [1, 2, 4, 8]
    assert _brief(outcome.events) == _brief([READY, READY, small])


@pytest.mark.anyio("asyncio")
async def test_a_larger_event_is_named_as_the_cause(
    caplog: pytest.LogCaptureFixture, compressed: bool
) -> None:
    caplog.set_level(logging.DEBUG, logger="cantus")
    large, token = _too_large(compressed), "a-token-no-one-else-uses"

    outcome = await play([[READY, large, LOST], [large, LOST]], token=token)

    assert outcome.compressed == [compressed] * 2
    shown = _visible(caplog)
    assert [level for level, _ in shown] == ["WARNING", "WARNING"]
    for _, line in shown:
        for words in ("larger than 16 MiB", "cannot receive it", "tries again"):
            assert words in line
        assert "1009" not in line, "the text of the library"

    error = outcome.last_error
    assert isinstance(error, websockets.exceptions.ConnectionClosedError)
    assert error.rcvd is None
    assert error.sent is not None and error.sent.code == 1009

    records = [record for record in caplog.records if record.name.startswith("cantus")]
    texts = [str(error), repr(error)]
    texts += [text for record in records for text in (record.getMessage(), repr(record.args))]
    for secret in (token, "z" * 10):
        assert not any(secret in text for text in texts), secret


@pytest.mark.anyio("asyncio")
@pytest.mark.parametrize("end", [1009, LOST])
async def test_another_end_is_not_called_a_large_event(
    caplog: pytest.LogCaptureFixture, end: int | str
) -> None:
    await play([[READY, end]])

    _shows_only_the_old_line(caplog, "received 1009" if end == 1009 else "no close frame")


@pytest.mark.anyio("asyncio")
async def test_a_missed_heartbeat_is_not_called_a_large_event(
    caplog: pytest.LogCaptureFixture, monkeypatch: pytest.MonkeyPatch
) -> None:
    """The client closes with 1011 and receives nothing. Built, because the end is slow to come."""
    client = GatewayClient(gateway_url="ws://127.0.0.1:1")

    async def missed(**_: Any) -> None:
        raise _closed(received=None, sent=1011)

    async def stop_instead_of_waiting(delay: float) -> None:
        await client.stop()

    monkeypatch.setattr(client, "_run_one_session", missed)
    monkeypatch.setattr(client, "_backoff_sleep", stop_instead_of_waiting)
    await asyncio.wait_for(
        client.start(bot_token="fake", intents=0, on_event=lambda event: None), _TIMEOUT
    )

    _shows_only_the_old_line(caplog, "sent 1011")


def _shows_only_the_old_line(caplog: pytest.LogCaptureFixture, words: str) -> None:
    shown = _visible(caplog)
    assert len(shown) == 1, shown
    assert shown[0][1].startswith("Discord Gateway unexpected error: ")
    assert words in shown[0][1]


@pytest.mark.anyio("asyncio")
async def test_a_ready_that_is_too_large_does_not_raise_the_number_of_logins(
    clock: Clock, monkeypatch: pytest.MonkeyPatch
) -> None:
    """READY itself is too large, so every try is an IDENTIFY. A small limit spares gigabytes."""
    monkeypatch.setattr(_realtime, "_MAX_EVENT_BYTES", 1000)

    outcome = await _a_day_and_two_hours(repeat([_event_of(2000, "READY"), LOST]), clock)

    assert _brief(outcome.events) == []
    assert _most_logins_in_a_day(outcome) == _MOST_LOGINS_IN_A_DAY


# --- the token, cancelling and stopping --------------------------------------


@pytest.mark.anyio("asyncio")
@pytest.mark.parametrize(
    "sessions",
    [
        *(pytest.param([[end]], id=f"{end}") for end in (*STOP_CODES, *OTHER_ENDS)),
        pytest.param([[INSTEAD_OF_HELLO, 4004]], id="4004 instead of HELLO"),
        pytest.param([[READY, LOST], [4004]], id="4004 to RESUME"),
        pytest.param([[READY, 4004]], id="4004 after READY"),
        *(pytest.param([[READY, code]], id=f"{code} after READY") for code in (4007, 4009)),
        *(pytest.param([[READY, LOST], [code]], id=f"{code} to RESUME") for code in (4007, 4009)),
        pytest.param([[READY, LOST], [REFUSED]], id="RESUME refused"),
        pytest.param([[REFUSED]] * 11, id="ten refusals"),
        pytest.param([[REFUSED, 4000]], id="a refusal, then 4000"),
        pytest.param([[READY, LOST], [RESUMED, LOST]], id="lost after RESUMED"),
        pytest.param([[READY, RECONNECT], [RESUMED, RECONNECT]], id="op 7 after RESUMED"),
        pytest.param([[READY, REFUSED]], id="ended after READY"),
        pytest.param([[RETRY]], id="op 9 true"),
        pytest.param([[RECONNECT]], id="op 7"),
    ],
)
async def test_the_token_is_in_no_log_line_and_no_error(
    caplog: pytest.LogCaptureFixture, sessions: list[Session]
) -> None:
    caplog.set_level(logging.DEBUG, logger="cantus")
    token = "a-token-no-one-else-uses"

    outcome = await play(sessions, token=token)

    records = [record for record in caplog.records if record.name.startswith("cantus")]
    assert records
    for record in records:
        assert token not in record.getMessage()
        assert token not in repr(record.args)
    assert outcome.last_error is not None
    assert token not in str(outcome.last_error) + repr(outcome.last_error)


async def _start_and_reach(
    where: str, uri: str
) -> tuple[GatewayClient, asyncio.Task[None], asyncio.Event]:
    """A running client that is in a session or in a reconnect wait, and the end of that wait."""
    there, wait_over = asyncio.Event(), asyncio.Event()
    client = GatewayClient(gateway_url=uri)

    async def long_wait(delay: float) -> None:
        there.set()
        await wait_over.wait()

    def on_event(event: dict[str, Any]) -> None:
        if where == "in a session":
            there.set()

    client._backoff_sleep = long_wait  # type: ignore[method-assign]
    task = asyncio.create_task(client.start(bot_token="fake", intents=0, on_event=on_event))
    await asyncio.wait_for(there.wait(), _TIMEOUT)
    return client, task, wait_over


@asynccontextmanager
async def _gateway_for(where: str) -> AsyncIterator[tuple[str, list[ServerConnection]]]:
    connections: list[ServerConnection] = []

    async def gateway(ws: ServerConnection) -> None:
        connections.append(ws)
        await _send_hello(ws)
        await ws.recv()
        await ws.send(json.dumps(READY))
        if where == "in a wait":
            await ws.close(4000)
        await ws.wait_closed()

    async with fake_gateway(gateway) as uri:
        yield uri, connections


in_both_places = pytest.mark.parametrize("where", ["in a session", "in a wait"])


@pytest.mark.anyio("asyncio")
@in_both_places
async def test_a_cancel_comes_out_of_the_client(where: str) -> None:
    async with _gateway_for(where) as (uri, _):
        client, task, wait_over = await _start_and_reach(where, uri)
        task.cancel()
        # Not wait_for(): it would wait for ever on a client that swallows the cancel.
        await asyncio.wait({task}, timeout=5)
        cancelled = task.cancelled()
        wait_over.set()
        await client.stop()
        await asyncio.wait({task}, timeout=5)
        assert cancelled


@pytest.mark.anyio("asyncio")
@in_both_places
async def test_a_stop_ends_the_client_without_an_exception(where: str) -> None:
    async with _gateway_for(where) as (uri, connections):
        client, task, wait_over = await _start_and_reach(where, uri)
        await client.stop()
        if where == "in a wait":
            await asyncio.sleep(0.05)
            assert not task.done(), "a stop is noticed after the wait"
            wait_over.set()
        await asyncio.wait({task}, timeout=5)
        ended = task.done()
        task.cancel()
        assert ended
        assert task.result() is None
        assert len(connections) == 1


# --- under serve() -----------------------------------------------------------


@pytest.mark.anyio("asyncio")
async def test_a_refused_token_leaves_the_server_running(monkeypatch: pytest.MonkeyPatch) -> None:
    bodies = {}
    for refused in (False, True):
        settled = asyncio.Event()
        connections: list[ServerConnection] = []

        async def gateway(ws: ServerConnection) -> None:
            connections.append(ws)
            if len(connections) > 1:
                settled.set()
            await _send_hello(ws)
            await ws.recv()
            if refused:
                await ws.close(4004, "Authentication failed.")
            else:
                await ws.send(json.dumps(READY))
                settled.set()
            await ws.wait_closed()

        async with fake_gateway(gateway) as uri:

            class LoopbackClient(GatewayClient):
                def __init__(self) -> None:
                    super().__init__(gateway_url=uri)

                async def _backoff_sleep(self, delay: float) -> None:
                    await asyncio.sleep(0)

            monkeypatch.setattr(discord, "GatewayClient", LoopbackClient)
            channel = discord.DiscordRealtimeChannel(
                bot_token="fake", public_key="aa" * 32, application_id="1"
            )
            connect, ended = channel.connect, []

            async def recorded_connect() -> None:
                try:
                    await connect()
                    ended.append(None)
                except BaseException as exc:
                    ended.append(exc)
                    raise
                finally:
                    settled.set()

            monkeypatch.setattr(channel, "connect", recorded_connect)
            app = serve(Registry(), channels=[channel])
            async with _enter_app(app):
                await asyncio.wait_for(settled.wait(), _TIMEOUT)
                if refused:
                    assert ended == [None]
                    assert len(connections) == 1
                    error = channel.last_error
                    assert isinstance(error, websockets.exceptions.ConnectionClosedError)
                    assert error.rcvd is not None and error.rcvd.code == 4004
                transport = httpx.ASGITransport(app=app)
                async with httpx.AsyncClient(
                    transport=transport, base_url="http://127.0.0.1:8765"
                ) as http:
                    answers = [await http.get(path) for path in ("/health", "/introspection")]
                assert [answer.status_code for answer in answers] == [200, 200]
                bodies[refused] = [answer.json() for answer in answers]

    assert bodies[True] == bodies[False]
