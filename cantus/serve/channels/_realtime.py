"""cantus.serve.channels._realtime — Discord Gateway WebSocket client (v0.4.6).

Internal module wrapping a single Discord Gateway v10 JSON-encoded WebSocket
session for ``DiscordRealtimeChannel``. Public surface lives in
``cantus/serve/channels/discord.py``; nothing in this module is re-exported
from ``cantus.serve``.

Cross-platform wheel matrix: Linux x86_64 / macOS arm64+x86_64 / Windows AMD64
× CPython 3.10–3.13 all have prebuilt wheels for the ``websockets`` dependency
(pure-Python so no compile step) and the ``pynacl`` dependency consumed in
sibling ``_ed25519.py``. See ``pyproject.toml [project.optional-dependencies]
serve`` for the version pins.

The module deliberately omits any ``nacl`` import — Phase 3 of the B2 change
owns ``_ed25519.py`` independently and this client must remain importable
even before that phase lands.
"""

from __future__ import annotations

import asyncio
import contextlib
import json
import logging
import re
import ssl
from enum import IntEnum
from time import monotonic
from typing import TYPE_CHECKING, Any, Final

import websockets
from websockets.asyncio.client import ClientConnection, connect

if TYPE_CHECKING:
    from collections.abc import Callable


logger = logging.getLogger("cantus.serve.channels")


class Opcode(IntEnum):
    """Discord Gateway v10 opcodes used by cantus.

    Only the opcodes cantus exchanges are listed; voice, presence-update, and
    request-guild-members are out of scope for the student echo-bot use case.
    """

    DISPATCH = 0
    HEARTBEAT = 1
    IDENTIFY = 2
    RESUME = 6
    RECONNECT = 7
    INVALID_SESSION = 9
    HELLO = 10
    HEARTBEAT_ACK = 11


_DEFAULT_GATEWAY_URL: Final[str] = "wss://gateway.discord.gg/?v=10&encoding=json"
_MAX_BACKOFF_SECONDS: Final[float] = 60.0
# The number of attempts has no bound, so the exponent needs one: 2 ** 1024 is no float.
_MAX_BACKOFF_EXPONENT: Final[int] = 7
# Discord resets a bot's token at 1000 IDENTIFYs in 24 hours, which is one per 86.4 s.
_MAX_IDENTIFY_INTERVAL_SECONDS: Final[float] = 120.0
_DEFAULT_MAX_IDENTIFY_FAILURES: Final[int] = 10
# The largest message that the client accepts, after decompression. The library's default is
# 1 MiB. Finite, so that one message cannot fill the memory.
_MAX_EVENT_BYTES: Final[int] = 16 * 2**20
# Discord publishes ~41250ms in practice. The 100..120000 ms window guards
# against (a) malicious / corrupted HELLO frames driving CPU thrashing at
# heartbeat=0 and (b) silently-broken connections sitting on multi-minute
# intervals that defeat the ACK-miss safety net.
_HEARTBEAT_INTERVAL_MIN_MS: Final[int] = 100
_HEARTBEAT_INTERVAL_MAX_MS: Final[int] = 120000
# Close codes on which Discord says not to reconnect:
# https://docs.discord.com/developers/topics/opcodes-and-status-codes
# Each comes with the cause and the remedy that the log shows.
_CLOSE_CODES_THAT_STOP: Final[dict[int, tuple[str, str]]] = {
    4004: (
        "Discord refused the bot token (close code 4004).",
        "On the Bot tab of the Discord Developer Portal, press Reset Token, put the new token where "
        "you set the old one (CANTUS_SERVE_CHANNEL_DISCORD_BOT_TOKEN or bot_token=), then restart "
        "cantus.",
    ),
    4010: (
        "Discord does not accept how cantus connects (close code 4010).",
        "Upgrade cantus-agent, then restart cantus.",
    ),
    4011: (
        "the bot is in more Discord servers than one connection may serve (close code 4011).",
        "Remove the bot from some of them, then restart cantus.",
    ),
    4012: (
        "Discord does not accept how cantus connects (close code 4012).",
        "Upgrade cantus-agent, then restart cantus.",
    ),
    4013: (
        "the intents value is not valid (close code 4013).",
        "Correct intents= of DiscordRealtimeChannel, then restart cantus.",
    ),
    4014: (
        "the bot asks for an intent that is not enabled for it (close code 4014).",
        "On the Bot tab of the Discord Developer Portal, turn on every privileged intent that you "
        "ask for (by default MESSAGE CONTENT INTENT), then restart cantus.",
    ),
}
# The names that websockets reads for a `wss` address; it does not read ALL_PROXY.
_PROXY_CANNOT_BE_USED: Final[str] = (
    "Discord Gateway: the proxy settings cannot be used; check WSS_PROXY, SOCKS_PROXY and "
    "HTTPS_PROXY, also in lower case, and the proxy settings of the system. The bot tries again."
)
# Close codes that ask for a new session: the old one must not be resumed.
_CLOSE_CODES_FOR_A_NEW_SESSION: Final[frozenset[int]] = frozenset({4007, 4009})


class _IdentifyRejectedError(Exception):
    """Discord refused our IDENTIFY: op 9 with d == False, no READY since it was sent."""


class _ResumableError(Exception):
    """Session ended in a way that can be retried with backoff.

    Covers op 7 RECONNECT requests, op 9 unless it refuses an IDENTIFY, a
    normal close after login (1000, 1001 or no code), a first frame that is
    no HELLO or has an interval out of bounds, and a frame that is no JSON
    object. Every other end arrives as the exception it is, mostly
    ``ConnectionClosed``.
    """


class GatewayClient:
    """Discord Gateway v10 WebSocket client — one connection per cantus bot.

    Lifecycle:

    1. Caller awaits :meth:`start` from the FastAPI lifespan as a long-lived
       ``asyncio.Task``. ``start`` runs the reconnect loop until :meth:`stop`
       is called, Discord closes with a code that says not to reconnect (a
       wrong token, an intent that is not enabled, …), or it refuses 10
       IDENTIFYs with no READY in between.
    2. Each session: TLS WebSocket connect → wait op 10 HELLO → start a
       heartbeat coroutine sending op 1 every ``heartbeat_interval`` ms →
       send op 6 RESUME (if session_id is known) or op 2 IDENTIFY → loop on
       received frames → dispatch op 0 events to ``on_event``.
    3. On disconnect: wait 1, 2, 4 … 60 seconds and reconnect. The wait never
       goes back to 1, and no number of disconnects ends the loop.
       ``_session_id`` is preserved across reconnects so we attempt RESUME
       first; after op 9, 4007 or 4009 we discard it and send a fresh IDENTIFY
       on the *next* connect. Between two IDENTIFYs lie at least 1, 2, 4 … 120
       seconds, even if that makes the wait longer than 60, so that one client
       stays below Discord's 1000 a day.

    The class is intentionally single-use (``start`` may not be called twice
    on the same instance) to mirror cantus' channel-instance-per-lifespan
    discipline.
    """

    def __init__(
        self,
        gateway_url: str = _DEFAULT_GATEWAY_URL,
        *,
        max_identify_failures: int = _DEFAULT_MAX_IDENTIFY_FAILURES,
    ) -> None:
        self._gateway_url = gateway_url
        self._max_identify_failures = max_identify_failures
        self._session_id: str | None = None
        self._seq: int | None = None
        self._stop_event = asyncio.Event()
        self._started = False
        self._ws: ClientConnection | None = None
        # Whether the current connection stood. An error before that can be the proxy's.
        self._connected = False
        # Whether READY arrived in the current connection.
        self._ready = False
        # Refused logins since the last READY.
        self._identify_failures = 0
        self._last_identify_at: float | None = None
        self._heartbeat_acked: bool = True
        self._heartbeat_interval_ms: float = 0.0
        self.last_error: BaseException | None = None

    # ----- public API ------------------------------------------------------

    async def start(
        self,
        *,
        bot_token: str,
        intents: int,
        on_event: Callable[[dict[str, Any]], None],
    ) -> None:
        """Run the reconnect loop until :meth:`stop` or an end that retrying cannot cure.

        Does NOT raise out of the coroutine — if reconnect stops, ``last_error``
        is set and the coroutine returns cleanly. This is essential because
        the caller wraps ``start`` in ``asyncio.create_task`` from the FastAPI
        lifespan and nothing looks at that task: a raised exception would leave
        the bot offline without a word.
        """

        if self._started:
            raise RuntimeError("GatewayClient.start() may only be called once")
        self._started = True

        attempts = 0

        while not self._stop_event.is_set():
            if attempts > 0:
                await self._backoff_sleep(self._reconnect_delay(attempts))
                if self._stop_event.is_set():
                    return

            try:
                await self._run_one_session(
                    bot_token=bot_token,
                    intents=intents,
                    on_event=on_event,
                )
            except _IdentifyRejectedError as exc:
                self._identify_failures += 1
                self.last_error = exc
                logger.warning(
                    "Discord Gateway IDENTIFY rejected (%d/%d)",
                    self._identify_failures,
                    self._max_identify_failures,
                )
                if self._identify_failures >= self._max_identify_failures:
                    _log_stopped(
                        f"Discord refused the login {self._identify_failures} times in a row (op 9).",
                        "Wait about ten minutes, make sure that no other program uses this bot "
                        "token, then restart cantus.",
                    )
                    return
                attempts += 1
            except _ResumableError as exc:
                self.last_error = exc
                logger.info("Discord Gateway resumable error: %s", exc)
                if not self._can_resume() and not self._stop_event.is_set():
                    # `cantus serve` does not show INFO, and a login loop must be visible.
                    logger.warning(
                        "Discord Gateway: there is no session to continue, so the bot logs in "
                        "again. If this keeps happening, make sure that no other program uses "
                        "this bot token."
                    )
                attempts += 1
            except asyncio.CancelledError:
                raise
            except Exception as exc:  # noqa: BLE001 — defensive: never crash lifespan
                self.last_error = exc
                code = _received_close_code(exc)
                if code in _CLOSE_CODES_THAT_STOP:
                    _log_stopped(*_CLOSE_CODES_THAT_STOP[code])
                    return
                if code in _CLOSE_CODES_FOR_A_NEW_SESSION:
                    self._forget_session()
                if _event_was_too_large(exc):
                    logger.warning(
                        "Discord Gateway: Discord sent an event larger than %d MiB, the most that "
                        "cantus accepts, so the bot cannot receive it. The bot reconnects and tries "
                        "again. While this line keeps coming back, the bot misses events.",
                        _MAX_EVENT_BYTES // 2**20,
                    )
                    attempts += 1
                    continue
                if not self._connected and _is_about_the_proxy(exc):
                    logger.warning(_PROXY_CANNOT_BE_USED)
                else:
                    logger.warning("Discord Gateway unexpected error: %s", _described(exc))
                attempts += 1

    def _reconnect_delay(self, attempts: int) -> float:
        """Seconds to wait before the next connection, after ``attempts`` that ended."""

        growth = float(2 ** min(attempts - 1, _MAX_BACKOFF_EXPONENT))
        delay = min(_MAX_BACKOFF_SECONDS, growth)
        if self._last_identify_at is not None and not self._can_resume():
            # ``attempts`` never goes back, so the interval between two IDENTIFYs does not
            # shrink either: at most 726 of them in 24 hours. RESUME does not count.
            interval = min(_MAX_IDENTIFY_INTERVAL_SECONDS, growth)
            delay = max(delay, interval - (monotonic() - self._last_identify_at))
        return delay

    async def _backoff_sleep(self, delay: float) -> None:
        """Reconnect-backoff wait.

        Exposed as a method so tests can monkeypatch a no-op replacement
        without leaking into the ``websockets`` library's internal
        ``asyncio.sleep`` calls (keep-alive ping interval, close timeout, …).
        """

        await asyncio.sleep(delay)

    async def stop(self) -> None:
        """Signal the reconnect loop to exit and close any open WebSocket."""

        self._stop_event.set()
        ws = self._ws
        if ws is not None:
            try:
                await ws.close(code=1000, reason="cantus shutdown")
            except Exception:  # noqa: BLE001 — close on shutdown is best-effort
                pass

    # ----- internals -------------------------------------------------------

    def _can_resume(self) -> bool:
        """Whether the next login will be a RESUME instead of an IDENTIFY."""

        return self._session_id is not None and self._seq is not None

    def _forget_session(self) -> None:
        self._session_id = None
        self._seq = None

    async def _run_one_session(
        self,
        *,
        bot_token: str,
        intents: int,
        on_event: Callable[[dict[str, Any]], None],
    ) -> None:
        """One WebSocket session — HELLO, IDENTIFY/RESUME, heartbeat, dispatch."""

        heartbeat_task: asyncio.Task[None] | None = None
        self._ready = False
        self._connected = False

        async with connect(self._gateway_url, max_size=_MAX_EVENT_BYTES) as ws:
            self._connected = True
            self._ws = ws
            try:
                # First frame must be op 10 HELLO.
                hello_raw = await ws.recv()
                hello = _decode_frame(hello_raw)
                if hello.get("op") != Opcode.HELLO:
                    raise _ResumableError(
                        f"expected op 10 HELLO, got op {hello.get('op')}"
                    )
                interval_ms = float(hello["d"]["heartbeat_interval"])
                if not (
                    _HEARTBEAT_INTERVAL_MIN_MS
                    <= interval_ms
                    <= _HEARTBEAT_INTERVAL_MAX_MS
                ):
                    raise _ResumableError(
                        f"HELLO heartbeat_interval out of bounds "
                        f"[{_HEARTBEAT_INTERVAL_MIN_MS}, "
                        f"{_HEARTBEAT_INTERVAL_MAX_MS}] ms"
                    )
                self._heartbeat_interval_ms = interval_ms
                self._heartbeat_acked = True
                heartbeat_task = asyncio.create_task(self._heartbeat_loop(ws))

                # Decide RESUME vs fresh IDENTIFY.
                resuming = self._can_resume()
                if resuming:
                    await _send_frame(
                        ws,
                        {
                            "op": Opcode.RESUME,
                            "d": {
                                "token": bot_token,
                                "session_id": self._session_id,
                                "seq": self._seq,
                            },
                        },
                    )
                else:
                    self._last_identify_at = monotonic()
                    await _send_frame(
                        ws,
                        {
                            "op": Opcode.IDENTIFY,
                            "d": {
                                "token": bot_token,
                                "intents": intents,
                                "properties": {
                                    "$os": "linux",
                                    "$browser": "cantus",
                                    "$device": "cantus",
                                },
                            },
                        },
                    )

                # Frame loop.
                async for raw in ws:
                    frame = _decode_frame(raw)
                    op = frame.get("op")
                    if op == Opcode.DISPATCH:
                        self._accept_dispatch_frame(frame, on_event)
                    elif op == Opcode.HEARTBEAT_ACK:
                        self._heartbeat_acked = True
                    elif op == Opcode.HEARTBEAT:
                        # Discord requested an immediate heartbeat.
                        await _send_frame(
                            ws, {"op": Opcode.HEARTBEAT, "d": self._seq}
                        )
                    elif op == Opcode.RECONNECT:
                        # Discord told us to reconnect; keep session.
                        raise _ResumableError("server requested reconnect (op 7)")
                    elif op == Opcode.INVALID_SESSION:
                        # d == False → session unrecoverable, drop and re-IDENTIFY.
                        # d == True → may retry; treat as resumable.
                        d = frame.get("d")
                        if d is False:
                            if resuming:
                                # Drop session so the next attempt sends IDENTIFY.
                                self._forget_session()
                                raise _ResumableError(
                                    "RESUME rejected, will re-IDENTIFY"
                                )
                            if self._ready:
                                self._forget_session()
                                raise _ResumableError("session ended by Discord (op 9)")
                            # We were trying a fresh IDENTIFY and got rejected.
                            raise _IdentifyRejectedError(
                                "IDENTIFY rejected by Discord (op 9 d=false)"
                            )
                        # d == True: retryable.
                        self._forget_session()
                        raise _ResumableError("invalid session (retryable)")
                    # Other opcodes are unexpected from server — ignore.

                # Connection closed cleanly without an explicit signal.
                raise _ResumableError("WebSocket iterator exhausted")
            finally:
                if heartbeat_task is not None and not heartbeat_task.done():
                    heartbeat_task.cancel()
                    # Narrow child-cancellation absorb — the form the
                    # base-exception policy permits: this code just called
                    # heartbeat_task.cancel(), so the CancelledError from
                    # awaiting it is expected and is absorbed.
                    #
                    # Caveat: suppress() cannot tell that cancellation apart
                    # from one injected into THIS task while it awaits, so a
                    # concurrent cancel of the enclosing task is absorbed
                    # here too. KeyboardInterrupt and SystemExit are not
                    # caught by either clause and still propagate.
                    try:
                        with contextlib.suppress(asyncio.CancelledError):
                            await heartbeat_task
                    except Exception:  # noqa: BLE001 — best-effort cleanup
                        pass
                self._ws = None

    def _accept_dispatch_frame(
        self,
        frame: dict[str, Any],
        on_event: Callable[[dict[str, Any]], None],
    ) -> None:
        """Process a Discord op 0 (DISPATCH) frame.

        Reifies the invariant that ``self._seq`` advances only from DISPATCH
        frames — only ``_forget_session`` touches it besides. Non-DISPATCH
        frames carrying an integer ``s`` field SHALL NOT reach this helper.
        """

        s = frame.get("s")
        if isinstance(s, int):
            self._seq = s
        # READY carries the session_id we need for future RESUME attempts.
        if frame.get("t") == "READY":
            self._ready = True
            self._identify_failures = 0
            data = frame.get("d", {})
            sid = data.get("session_id") if isinstance(data, dict) else None
            if isinstance(sid, str):
                self._session_id = sid
        try:
            on_event(frame)
        except Exception:  # noqa: BLE001 — caller bug; never crash loop
            logger.exception("Discord Gateway on_event callback raised")

    async def _heartbeat_loop(self, ws: ClientConnection) -> None:
        """Send op 1 every heartbeat_interval ms; close with 1011 on ACK miss.

        Cancellation is not handled here — it propagates out of the task so
        the session that issued the cancel is the one that absorbs it.
        """

        interval_seconds = self._heartbeat_interval_ms / 1000.0
        while not self._stop_event.is_set():
            # A cancellation during the interval wait propagates out of this
            # task. The session that started the heartbeat is the one that
            # cancels it, and it absorbs the signal around the awaited task —
            # the only narrow absorb the base-exception policy permits.
            await asyncio.sleep(interval_seconds)
            if self._stop_event.is_set():
                return
            if not self._heartbeat_acked:
                # Previous heartbeat never got an ACK — connection is unhealthy.
                logger.warning(
                    "Discord Gateway heartbeat ACK missed; closing with 1011"
                )
                try:
                    await ws.close(code=1011, reason="heartbeat ack missed")
                except Exception:  # noqa: BLE001 — already closing, best-effort
                    pass
                return
            self._heartbeat_acked = False
            try:
                await _send_frame(ws, {"op": Opcode.HEARTBEAT, "d": self._seq})
            except websockets.exceptions.ConnectionClosed:
                # A closed socket ends the heartbeat; a cancellation does not
                # belong in this clause and propagates instead.
                return


# ----- frame helpers ---------------------------------------------------------


async def _send_frame(ws: ClientConnection, frame: dict[str, Any]) -> None:
    """JSON-encode and send a Gateway frame.

    Sending is funnelled through this helper so the IDENTIFY frame (which
    contains the bot token) is never str()-logged accidentally; we only log
    the opcode at debug level.
    """

    await ws.send(json.dumps(frame))
    logger.debug("Discord Gateway -> op %s", frame.get("op"))


def _log_stopped(cause: str, remedy: str) -> None:
    """Say on the terminal that the bot stays offline. Takes no text from the gateway."""

    logger.error("Discord bot stopped: %s The rest of cantus keeps running. %s", cause, remedy)


def _received_close_code(exc: BaseException) -> int | None:
    """The code of the close frame the gateway sent, if ``exc`` reports one.

    Only the received frame counts: the client answers a close with the same code, and closes
    with 1011 itself after a missed heartbeat.
    """

    if isinstance(exc, websockets.exceptions.ConnectionClosed) and exc.rcvd is not None:
        return exc.rcvd.code
    return None


def _is_about_the_proxy(exc: BaseException) -> bool:
    """Whether an error from before the connection stood says that a proxy cannot be used.

    The gateway's address is fixed, so what cannot be parsed there is a proxy's. ``ImportError`` is
    a SOCKS proxy without the package python-socks. ``InvalidProxy`` is looked up by its name,
    because websockets has it since 15 only. An ``OSError`` comes from the network, also a wrong
    certificate, which is a ``ValueError`` as well.
    """

    if isinstance(exc, OSError):
        return False
    return isinstance(exc, (ValueError, ImportError)) or type(exc).__name__ == "InvalidProxy"


def _described(exc: BaseException) -> str:
    """The type of ``exc`` and what is safe to show of it, not its text.

    The text of a library can hold the address of a proxy with its password.
    """

    return " ".join(part for part in (type(exc).__name__, _detail_of(exc)) if part)


def _detail_of(exc: BaseException) -> str:
    """The numbers ``exc`` carries, such as ``(errno 61)``, or why a certificate failed, or nothing."""

    if isinstance(exc, websockets.exceptions.ConnectionClosed):
        if exc.rcvd is not None:
            return f"(received {exc.rcvd.code})"
        return "(no close frame)" if exc.sent is None else f"(sent {exc.sent.code})"
    if isinstance(exc, ssl.SSLCertVerificationError) and hasattr(exc, "verify_message"):
        return f"({exc.verify_message})"  # names the host at most, never a login
    status = getattr(getattr(exc, "response", None), "status_code", None)
    if isinstance(status, int):
        return f"(HTTP {status:d})"
    if not isinstance(exc, OSError):
        return ""
    # When each address of a host refused, asyncio puts the numbers into the text only.
    numbers = (
        [exc.errno] if isinstance(exc.errno, int) else re.findall(r"\[Errno (\d+)\]", str(exc))
    )
    return f"(errno {', '.join(str(number) for number in numbers)})" if numbers else ""


def _event_was_too_large(exc: BaseException) -> bool:
    """Whether the client closed because a message was larger than ``_MAX_EVENT_BYTES``.

    The client then sent 1009 and received no code. A 1009 from the gateway is received first,
    a lost connection has neither, and a missed heartbeat or ping sends 1011. websockets
    17.4 also sends 1009 for a message in more than 4096 pieces; that is not told apart.
    """

    return (
        isinstance(exc, websockets.exceptions.ConnectionClosed)
        and exc.rcvd is None
        and exc.sent is not None
        and exc.sent.code == 1009
    )


def _decode_frame(raw: str | bytes) -> dict[str, Any]:
    if isinstance(raw, bytes):
        raw = raw.decode("utf-8")
    parsed: Any = json.loads(raw)
    if not isinstance(parsed, dict):
        raise _ResumableError("non-object Gateway frame")
    return parsed


__all__ = [
    "GatewayClient",
    "Opcode",
]
