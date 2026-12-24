"""The Discord page says what the gateway client prints and when it stops (T-0066, T-0067)."""

from __future__ import annotations

import logging
import re
from pathlib import Path

import pytest

pytest.importorskip("fastapi")
pytest.importorskip("websockets")

from tests.serve.channels.test_realtime_reconnect import (  # noqa: E402
    REFUSED,
    RETRY,
    Answer,
    _event_of,
    _never_discord,  # noqa: F401 — a fixture that is always active
    play,
)

_ROOT = Path(__file__).resolve().parents[2]
_PAGES = ("docs/site/channels/discord.md", "docs/site/zh-tw/channels/discord.md")
# What 0.7.1 and earlier print; those versions do not change any more.
_OLD_LINE = "Discord Gateway unexpected error: received 4004"
_LARGE_EVENT = "Discord sent an event larger than 16 MiB"

pages = pytest.mark.parametrize("page", _PAGES)


def _read(page: str) -> str:
    return (_ROOT / page).read_text(encoding="utf-8")


def _points(page: str) -> list[str]:
    return [line for line in _read(page).splitlines() if line.startswith("- **")]


def _point_that_quotes(page: str, quoted: str) -> str:
    found = [point for point in _points(page) if quoted in point.split("**")[1]]
    assert len(found) == 1, f"{page}: {len(found)} points quote {quoted!r} in their heading"
    return found[0]


@pages
def test_the_page_promises_no_line_for_a_connection_that_works(page: str) -> None:
    assert "IDENTIFY → READY" not in _read(page)


@pytest.mark.anyio("asyncio")
@pages
@pytest.mark.parametrize(
    ("quoted", "sessions"),
    [
        ("Discord bot stopped", [[4004]]),
        ("Discord bot stopped", [[4014]]),
        ("Discord bot stopped", [[REFUSED]] * 10),
        ("there is no session to continue, so the bot logs in again", [[RETRY]]),
        (_LARGE_EVENT, [lambda login: [_event_of(17 * 2**20), 4000]]),
    ],
    ids=["4004", "4014", "ten refusals", "a login that starts over", "a large event"],
)
async def test_the_page_quotes_what_the_client_prints(
    caplog: pytest.LogCaptureFixture, page: str, quoted: str, sessions: list[Answer]
) -> None:
    await play(sessions)

    last = [record.getMessage() for record in caplog.records if record.levelno >= logging.WARNING][-1]
    assert quoted in last
    _point_that_quotes(page, quoted)  # fails unless exactly one point does


@pages
def test_the_page_says_how_to_cure_a_stop(page: str) -> None:
    point = _point_that_quotes(page, "Discord bot stopped")

    for words in ("4004", "Reset Token", "4014", "MESSAGE CONTENT INTENT", "1000 "):
        assert words in point
    assert re.search(r"restart cantus|重新啟動 cantus", point)
    assert re.search(r"10 times in a row|連續 10 次", point)


@pages
def test_the_page_explains_a_large_event(page: str) -> None:
    point = _point_that_quotes(page, _LARGE_EVENT)

    assert "`Discord Gateway unexpected error: sent 1009`" in point, "what 0.7.1 prints"
    assert re.search(r"comes with the release after 0\.7\.1|是 0\.7\.1 之後的版本才有的", point)
    # The point about old versions speaks of "the two points above".
    points = _points(page)
    assert points.index(point) > points.index(_point_that_quotes(page, _OLD_LINE))


@pages
def test_the_old_behaviour_stands_only_in_the_point_about_old_versions(page: str) -> None:
    old = _point_that_quotes(page, _OLD_LINE)

    for words in ("4014", "1025", "IDENTIFY rejected"):
        assert words in old
    assert re.search(r"once a minute|每分鐘", old)
    assert re.search(
        r"both lines quoted in the two points above, come with the release after 0\.7\.1"
        r"|上面兩點引用的 log 文字，都是 0\.7\.1 之後的版本才有的",
        old,
    ), "which release brings the new behaviour"
    rest = _read(page).replace(old, "")
    assert not re.search(r"1025|once a minute|每分鐘|10th `IDENTIFY|第 10 次 `IDENTIFY", rest)
    assert not re.search(r"0\.7\.1 or earlier|0\.7\.1（含）以前", rest)
