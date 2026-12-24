"""T-0066 and T-0067, stage 5: the mutations of the test plans. Each runs in a copy, against the tests it names.

Run from the repository root: `.venv/bin/python <this file> <scratch folder> [<start of the names to run>]`.
A folder on PYTHONPATH, for example with another version of websockets, reaches the tests too.
"""

import concurrent.futures as cf
import hashlib
import os
import platform
import re
import shutil
import subprocess
import sys
import time

root = os.getcwd()
D = sys.argv[1]
F = "cantus/serve/channels/_realtime.py"
NOT_STOP = "                if code in _CLOSE_CODES_THAT_STOP:\n"
REFUSE = "            self._identify_failures = 0\n            data ="


def codes_out(c):
    return (
        f"row 1: {c} taken out",
        "forbids_reconnecting",
        NOT_STOP,
        f"                if code in _CLOSE_CODES_THAT_STOP and code != {c}:\n",
    )


LIMIT = "_MAX_EVENT_BYTES: Final[int] = 16 * 2**20\n"
CONNECT = "connect(self._gateway_url, max_size=_MAX_EVENT_BYTES)"
LARGE = "                if _event_was_too_large(exc):\n"
GO_ON = "                    attempts += 1\n                    continue\n"
LINE_ENDS = (
    'the bot misses events.",\n                        _MAX_EVENT_BYTES // 2**20,\n'
)
MORE = 'the bot misses events. %s",\n                        _MAX_EVENT_BYTES // 2**20,\n                        '
LAST_ERROR = "                self.last_error = exc\n                code ="
NOT_RECEIVED = "        and exc.rcvd is None\n"
SENT = "        and exc.sent is not None\n        and exc.sent.code == 1009\n"
TEST_REFUSED, TEST_NAMED = "is_refused_and_the_client", "named_as_the_cause"
T_0067 = [
    (
        "rows 1, 5: no max_size",
        "16_mib_arrives|ready_that_is_too_large",
        CONNECT,
        "connect(self._gateway_url)",
    ),
    (
        "rows 2, 3: max_size=None",
        f"{TEST_REFUSED}|{TEST_NAMED}",
        CONNECT,
        "connect(self._gateway_url, max_size=None)",
    ),
    (
        "rows 1 to 3: no compression",
        f"16_mib_arrives|{TEST_REFUSED}|{TEST_NAMED}",
        CONNECT,
        "connect(self._gateway_url, max_size=_MAX_EVENT_BYTES, compression=None)",
    ),
    (
        "row 1: a limit just below 2 MiB",
        "16_mib_arrives and 2 and MiB",
        LIMIT,
        LIMIT.replace("16 * 2**20", "2 * 2**20 - 1"),
    ),
    (
        "row 1: the limit one byte lower",
        "16_mib_arrives",
        LIMIT,
        LIMIT.replace("2**20", "2**20 - 1"),
    ),
    (
        "rows 2, 3: the limit one byte higher",
        f"{TEST_REFUSED}|{TEST_NAMED}",
        LIMIT,
        LIMIT.replace("2**20", "2**20 + 1"),
    ),
    (
        "row 2: the client stops",
        TEST_REFUSED,
        LARGE,
        LARGE + "                    return\n",
    ),
    (
        "row 2: the session is dropped",
        TEST_REFUSED,
        LARGE,
        LARGE + "                    self._forget_session()\n",
    ),
    (
        "row 2: the wait does not grow",
        TEST_REFUSED,
        GO_ON,
        "                    continue\n",
    ),
    (
        "row 2: the sequence number moves on",
        TEST_REFUSED,
        LARGE,
        LARGE + "                    self._seq = (self._seq or 0) + 1\n",
    ),
    ("row 3: the old line instead", TEST_NAMED, LARGE, "                if False:\n"),
    ("row 3: both lines", TEST_NAMED, GO_ON, ""),
    (
        "row 3: INFO",
        TEST_NAMED,
        LARGE + "                    logger.warning(",
        LARGE + "                    logger.info(",
    ),
    (
        "row 3: the token in the line",
        TEST_NAMED,
        LINE_ENDS,
        MORE + "bot_token,\n",
    ),
    (
        "row 3: the text of the library in the line",
        TEST_NAMED,
        LINE_ENDS,
        MORE + "exc,\n",
    ),
    (
        "row 3: last_error is not set",
        TEST_NAMED,
        LAST_ERROR,
        "                if not _event_was_too_large(exc):\n                    self.last_error = exc\n                code =",
    ),
    (
        "row 4: only the sent code is looked at",
        "another_end_is_not",
        NOT_RECEIVED,
        "",
    ),
    (
        "row 4: any code that was sent",
        "missed_heartbeat_is_not",
        SENT,
        "        and exc.sent is not None\n",
    ),
    (
        "row 4: only that nothing was received",
        "another_end_is_not|missed_heartbeat_is_not",
        SENT,
        "",
    ),
    (
        "row 5: it counts as a refused login",
        "ready_that_is_too_large",
        LARGE,
        LARGE
        + "                    self._identify_failures += 1\n                    if self._identify_failures == 10:\n                        return\n",
    ),
    *[
        (
            f"row 5: at most {seconds} s between two logins",
            "ready_that_is_too_large",
            "_MAX_IDENTIFY_INTERVAL_SECONDS: Final[float] = 120.0",
            f"_MAX_IDENTIFY_INTERVAL_SECONDS: Final[float] = {seconds}.0",
        )
        for seconds in (60, 110)
    ],
    (
        "row 7: the start of the line changed",
        "DOCS",
        "Discord sent an event larger than",
        "Discord sent an event bigger than",
    ),
]


M = [
    *[codes_out(c) for c in (4004, 4010, 4011, 4012, 4013, 4014)],
    (
        "row 2: codes count only before the first READY",
        "at_any_point",
        NOT_STOP,
        "                if code in _CLOSE_CODES_THAT_STOP and not self._can_resume():\n",
    ),
    (
        "row 3: every code from 4000 on stops",
        "every_other_end",
        NOT_STOP,
        "                if (code or 0) >= 4000:\n                    _log_stopped('x', 'y')\n                    return\n"
        + NOT_STOP,
    ),
    (
        "row 3: 4006 stops",
        "every_other_end",
        NOT_STOP,
        "                if code == 4006:\n                    _log_stopped('x', 'y')\n                    return\n"
        + NOT_STOP,
    ),
    (
        "row 3: a missing close frame stops",
        "every_other_end",
        NOT_STOP,
        "                if code is None:\n                    _log_stopped('x', 'y')\n                    return\n"
        + NOT_STOP,
    ),
    (
        "row 3b: the sent code is read",
        "received_close_code",
        "exc.rcvd is not None:\n        return exc.rcvd.code",
        "exc.sent is not None:\n        return exc.sent.code",
    ),
    (
        "row 4: 4004 and 4014 exchanged",
        "cause_and_the_remedy",
        "                    _log_stopped(*_CLOSE_CODES_THAT_STOP[code])\n",
        "                    _log_stopped(*_CLOSE_CODES_THAT_STOP[{4004: 4014, 4014: 4004}.get(code, code)])\n",
    ),
    (
        "row 4: the old line printed as well",
        "cause_and_the_remedy",
        "                    _log_stopped(*_CLOSE_CODES_THAT_STOP[code])\n",
        "                    _log_stopped(*_CLOSE_CODES_THAT_STOP[code])\n                    logger.warning('Discord Gateway unexpected error: %s', exc)\n",
    ),
    (
        "row 5: exponent not bounded",
        "no_number",
        "2 ** min(attempts - 1, _MAX_BACKOFF_EXPONENT)",
        "2 ** (attempts - 1)",
    ),
    (
        "row 5: the wait reset at RESUMED",
        "no_number|over_the_limit",
        "            await self._backoff_sleep(self._reconnect_delay(attempts))",
        "            attempts = 1 if self._resumed else attempts\n                await self._backoff_sleep(self._reconnect_delay(attempts))",
    ),
    (
        "row 5: a wrap to 1 s at the 1024th",
        "no_number",
        "min(attempts - 1, _MAX_BACKOFF_EXPONENT)",
        "min((attempts - 1) % 1023, _MAX_BACKOFF_EXPONENT)",
    ),
    ("row 6: no reset at READY", "in_a_row", REFUSE, "            data ="),
    ("row 6: reset only where op 9 follows READY", "in_a_row", None, None),
    (
        "row 6: a refused RESUME counts",
        "in_a_row",
        'raise _ResumableError(\n                                    "RESUME rejected',
        'raise _IdentifyRejectedError(\n                                    "RESUME rejected',
    ),
    (
        "row 6: stop at 9",
        "in_a_row",
        "_DEFAULT_MAX_IDENTIFY_FAILURES: Final[int] = 10",
        "_DEFAULT_MAX_IDENTIFY_FAILURES: Final[int] = 9",
    ),
    (
        "row 6: stop at 11",
        "in_a_row",
        "_DEFAULT_MAX_IDENTIFY_FAILURES: Final[int] = 10",
        "_DEFAULT_MAX_IDENTIFY_FAILURES: Final[int] = 11",
    ),
    (
        "row 7: op 9 true counts",
        "between_refusals",
        'raise _ResumableError("invalid session (retryable)")',
        'raise _IdentifyRejectedError("invalid session (retryable)")',
    ),
    (
        "row 7: a resumable end resets",
        "between_refusals",
        '                logger.info("Discord Gateway resumable error: %s", exc)\n',
        '                self._identify_failures = 0\n                logger.info("Discord Gateway resumable error: %s", exc)\n',
    ),
    (
        "row 7: another code or a lost connection resets",
        "between_refusals",
        '                logger.warning("Discord Gateway unexpected error: %s", exc)\n',
        '                self._identify_failures = 0\n                logger.warning("Discord Gateway unexpected error: %s", exc)\n',
    ),
    (
        "row 7: a lost connection counts",
        "between_refusals",
        '                logger.warning("Discord Gateway unexpected error: %s", exc)\n',
        '                self._identify_failures += code is None\n                logger.warning("Discord Gateway unexpected error: %s", exc)\n',
    ),
    (
        "row 8: the id is kept",
        "neither_a_refusal",
        "                            if self._ready:\n                                self._forget_session()\n",
        "                            if self._ready:\n",
    ),
    (
        "row 8: it counts as a refusal",
        "neither_a_refusal",
        '                                raise _ResumableError("session ended by Discord (op 9)")',
        '                                self._identify_failures += 1\n                                raise _ResumableError("session ended by Discord (op 9)")',
    ),
    (
        "row 8: INFO instead of WARNING",
        "starts_over",
        '                    logger.warning(\n                        "Discord Gateway: there',
        '                    logger.info(\n                        "Discord Gateway: there',
    ),
    (
        "row 8: the warning also at a stop",
        "normal_stop",
        "if not self._can_resume() and not self._stop_event.is_set():",
        "if not self._can_resume():",
    ),
    (
        "row 9: the id dropped only after a RESUME",
        "asks_for_a_new",
        "if code in _CLOSE_CODES_FOR_A_NEW_SESSION:",
        "if code in _CLOSE_CODES_FOR_A_NEW_SESSION and not self._ready:",
    ),
    (
        "row 10: interval 60",
        "limit_of_a_day|runs_from",
        "SECONDS: Final[float] = 120.0",
        "SECONDS: Final[float] = 60.0",
    ),
    (
        "row 10: interval 80",
        "limit_of_a_day",
        "SECONDS: Final[float] = 120.0",
        "SECONDS: Final[float] = 80.0",
    ),
    (
        "row 10: 120 s from the fourth attempt on",
        "limit_of_a_day",
        "            interval = min(_MAX_IDENTIFY_INTERVAL_SECONDS, growth)",
        "            interval = _MAX_IDENTIFY_INTERVAL_SECONDS if attempts >= 4 else growth",
    ),
    (
        "row 10: the wait reset at READY",
        "limit_of_a_day|over_the_limit",
        "            await self._backoff_sleep(self._reconnect_delay(attempts))",
        "            attempts = 1 if self._ready else attempts\n                await self._backoff_sleep(self._reconnect_delay(attempts))",
    ),
    (
        "row 11b: a plain cap of 120",
        "a_minute",
        "interval - (monotonic() - self._last_identify_at)",
        "interval",
    ),
    (
        "row 11b: a RESUME recorded as a login",
        "a_minute",
        "                resuming = self._can_resume()\n",
        "                resuming = self._can_resume()\n                self._last_identify_at = monotonic()\n",
    ),
    (
        "row 12: a message with the token",
        "the_token",
        '                logger.warning("Discord Gateway unexpected error: %s", exc)\n',
        '                logger.warning("Discord Gateway unexpected error: %s %s", exc, bot_token)\n',
    ),
    (
        "row 13: the wait swallows the cancel",
        "a_cancel_comes",
        "                await self._backoff_sleep(self._reconnect_delay(attempts))\n",
        "                with contextlib.suppress(asyncio.CancelledError):\n                    await self._backoff_sleep(self._reconnect_delay(attempts))\n",
    ),
    (
        "row 14: the stop raises",
        "leaves_the_server",
        "                    _log_stopped(*_CLOSE_CODES_THAT_STOP[code])\n                    return\n",
        "                    _log_stopped(*_CLOSE_CODES_THAT_STOP[code])\n                    raise\n",
    ),
    (
        "row 15: the start of the stop message changed",
        "DOCS",
        '"Discord bot stopped: %s',
        '"The Discord bot has stopped: %s',
    ),
    (
        "row 15: the start of the warning changed",
        "DOCS",
        "there is no session to continue, so the bot logs in ",
        "the session is gone, so the bot logs in ",
    ),
    (
        "row 7: a refusal is lost when the connection ends after it",
        "right_after_it",
        'raise _IdentifyRejectedError(\n                                "IDENTIFY rejected by Discord (op 9 d=false)"\n                            )',
        "continue",
    ),
    (
        "row 8c: the new warning beside the old one",
        "no_second_one",
        '                logger.warning("Discord Gateway unexpected error: %s", exc)\n',
        '                logger.warning("Discord Gateway unexpected error: %s", exc)\n                logger.warning("there is no session to continue")\n',
    ),
    (
        "row 8d: the warning although the session can be resumed",
        "is_no_warning",
        "if not self._can_resume() and not self._stop_event.is_set():",
        "if not self._stop_event.is_set():",
    ),
    (
        "row 11b: the interval also before a RESUME",
        "a_minute",
        "self._last_identify_at is not None and not self._can_resume()",
        "self._last_identify_at is not None",
    ),
    (
        "row 13: a cancel in a session is swallowed",
        "a_cancel_comes",
        "            except asyncio.CancelledError:\n                raise\n",
        "            except asyncio.CancelledError:\n                return\n",
    ),
    (
        "row 13: stop() leaves the connection open",
        "a_stop_ends",
        '                await ws.close(code=1000, reason="cantus shutdown")\n',
        "                pass\n",
    ),
    (
        "row 13: a stop during a wait still connects once more",
        "a_stop_ends",
        "                if self._stop_event.is_set():\n                    return\n\n",
        "",
    ),
    (
        "verification: 4000 drops the session",
        "keeps_the_session",
        "                if code in _CLOSE_CODES_FOR_A_NEW_SESSION:\n",
        "                if code in _CLOSE_CODES_FOR_A_NEW_SESSION or code == 4000:\n",
    ),
    (
        "verification: 4003 drops the session",
        "keeps_the_session",
        "                if code in _CLOSE_CODES_FOR_A_NEW_SESSION:\n",
        "                if code in _CLOSE_CODES_FOR_A_NEW_SESSION or code == 4003:\n",
    ),
    (
        "verification: 4008 drops the session",
        "keeps_the_session",
        "                if code in _CLOSE_CODES_FOR_A_NEW_SESSION:\n",
        "                if code in _CLOSE_CODES_FOR_A_NEW_SESSION or code == 4008:\n",
    ),
    (
        "verification: every close code drops the session",
        "keeps_the_session",
        "                if code in _CLOSE_CODES_FOR_A_NEW_SESSION:\n",
        "                if code is not None:\n",
    ),
    (
        "verification: a code stops only in the first sessions",
        "has_run_for_long",
        "                if code in _CLOSE_CODES_THAT_STOP:\n",
        "                if code in _CLOSE_CODES_THAT_STOP and attempts < 5:\n",
    ),
    (
        "verification: a code does not stop after a refusal",
        "has_run_for_long",
        "                if code in _CLOSE_CODES_THAT_STOP:\n",
        "                if code in _CLOSE_CODES_THAT_STOP and not self._identify_failures:\n",
    ),
    (
        "verification: 4007 and 4009 print a second line",
        "no_second_one",
        '                logger.warning("Discord Gateway unexpected error: %s", exc)\n',
        "                logger.warning(\"Discord Gateway unexpected error: %s\", exc)\n                if code in _CLOSE_CODES_FOR_A_NEW_SESSION:\n                    logger.warning('the bot logs in again')\n",
    ),
    (
        "verification: 4007 and 4009 print nothing",
        "no_second_one",
        '                logger.warning("Discord Gateway unexpected error: %s", exc)\n',
        "                if code not in _CLOSE_CODES_FOR_A_NEW_SESSION:\n                    logger.warning('Discord Gateway unexpected error: %s', exc)\n",
    ),
    (
        "verification: the refusal line is missing",
        "with_its_number",
        '                logger.warning(\n                    "Discord Gateway IDENTIFY rejected',
        '                logger.info(\n                    "Discord Gateway IDENTIFY rejected',
    ),
    (
        "verification: the refusal line counts wrongly",
        "with_its_number",
        '                    "Discord Gateway IDENTIFY rejected (%d/%d)",\n                    self._identify_failures,\n',
        '                    "Discord Gateway IDENTIFY rejected (%d/%d)",\n                    attempts + 1,\n',
    ),
    (
        "verification: the login warning comes in the first two sessions only",
        "every_login_that",
        "if not self._can_resume() and not self._stop_event.is_set():",
        "if not self._can_resume() and not self._stop_event.is_set() and attempts < 2:",
    ),
    (
        "verification: the wall clock",
        "wall_clock",
        "from time import monotonic\n",
        "from time import time as monotonic\n",
    ),
    *[(f"T-0067 {name}", *mutation) for name, *mutation in T_0067],
    ("control, unmutated", "", "", ""),
]
if len(sys.argv) > 2:
    M = [m for m in M if m[0].startswith(sys.argv[2])] + M[-1:]


def one(i):
    name, k, a, b = M[i]
    d = f"{D}/mut/{i}"
    shutil.rmtree(d, ignore_errors=True)
    for x in ("cantus", "tests"):
        shutil.copytree(x, f"{d}/{x}", ignore=shutil.ignore_patterns("__pycache__"))
    shutil.copy("pyproject.toml", d)
    os.symlink(f"{root}/docs", f"{d}/docs")
    subprocess.run(["git", "init", "-q"], cwd=d, check=True)  # tests/docs asks Git
    s = open(f"{d}/{F}").read()

    def r(a, b):
        nonlocal s
        assert s.count(a) == 1, (name, s.count(a))
        s = s.replace(a, b)

    if "only where op 9 follows" in name:
        r(REFUSE, "            data =")
        r(
            "                            if self._ready:\n",
            "                            if self._ready:\n                                self._identify_failures = 0\n",
        )
    elif "reset at RESUMED" in name:
        r(a, b)
        r(
            "        self._ready = False\n\n        async",
            "        self._ready = False\n        self._resumed = False\n\n        async",
        )
        r(
            '        if frame.get("t") == "READY":',
            '        self._resumed = frame.get("t") == "RESUMED" or getattr(self, "_resumed", False)\n        if frame.get("t") == "READY":',
        )
    elif a:
        r(a, b)
    open(f"{d}/{F}", "w").write(s)
    files = (
        ["tests/docs/test_discord_page.py"]
        if k == "DOCS"
        else ["tests/serve/channels/test_realtime_reconnect.py"]
        + (["tests/docs/test_discord_page.py"] if not k else [])
    )
    results = []
    # Every named test must catch the mutation by itself.
    for tests in k.split("|"):
        select = ["-k", tests] if tests not in ("", "DOCS") else []
        out = subprocess.run(
            [
                f"{root}/.venv/bin/python",
                "-m",
                "pytest",
                "-q",
                "--no-cov",
                "-p",
                "no:cacheprovider",
            ]
            + ["-W", "ignore", "--tb=line", *select, *files],
            cwd=d,
            env={
                **os.environ,
                "PYTHONPATH": os.pathsep.join([d, os.environ.get("PYTHONPATH", d)]),
            },
            capture_output=True,
            text=True,
        ).stdout
        if not k:
            results.append(out.strip().splitlines()[-1].strip("= "))
            continue
        failed = re.findall(r"^FAILED \S+?::(.+?)(?: - .*)?$", out, re.M)
        line = (re.findall(r"^E  +(.+)$", out, re.M) or ["?"])[0][:120]
        results.append(
            f"{'KILLED  ' if failed else 'SURVIVED'} by {len(failed)}: {' '.join(failed)[:260]}\n               {line}"
        )
    shutil.rmtree(d)
    old, new = a.splitlines() if a else [], b.splitlines() if b else []
    removed = [x.strip() for x in old if x not in new]
    added = [x.strip() for x in new if x not in old]
    change = (
        f"- {' / '.join(removed)[:150]}\n    + {' / '.join(added)[:150]}"
        if a
        else "see the runner"
    )
    return f"{name}\n    {change}\n    " + "\n    ".join(results)


def timed(i):
    start = time.monotonic()
    text = one(i)
    print(f"{time.monotonic() - start:4.0f} s  {M[i][0]}", file=sys.stderr, flush=True)
    return text


with cf.ThreadPoolExecutor(8) as p:
    res = list(p.map(timed, range(len(M))))
print("\n".join(res))
killed = sum(x.count("KILLED") for x in res)
survived = sum(x.count("SURVIVED") for x in res)
print(
    f"{len(M) - 1} mutations; mutation and test: {killed} killed, {survived} survived"
)
import websockets  # noqa: E402

print(
    f"{platform.platform()}, Python {platform.python_version()}, websockets {websockets.__version__}"
)
for path in (
    F,
    "tests/serve/channels/test_realtime_reconnect.py",
    "tests/docs/test_discord_page.py",
):
    print(path, "sha256", hashlib.sha256(open(path, "rb").read()).hexdigest()[:16])
