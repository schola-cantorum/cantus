"""The Discord page says what the gateway client prints and when it stops (T-0066)."""

from __future__ import annotations

import logging
import re
from pathlib import Path

import pytest

pytest.importorskip("websockets")

from tests.serve.channels.test_realtime_reconnect import (  # noqa: E402
    REFUSED,
    RETRY,
    Session,
    _never_discord,  # noqa: F401 — a fixture that is always active
    play,
)

_ROOT = Path(__file__).resolve().parents[2]
_PAGES = ("docs/site/channels/discord.md", "docs/site/zh-tw/channels/discord.md")
# What 0.7.1 and earlier print; those versions do not change any more.
_OLD_LINE = "Discord Gateway unexpected error: received 4004"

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
    ],
    ids=["4004", "4014", "ten refusals", "a login that starts over"],
)
async def test_the_page_quotes_what_the_client_prints(
    caplog: pytest.LogCaptureFixture, page: str, quoted: str, sessions: list[Session]
) -> None:
    await play(sessions)

    last = [record.getMessage() for record in caplog.records if record.levelno >= logging.WARNING][-1]
    assert quoted in last
    assert _point_that_quotes(page, quoted)


@pages
def test_the_page_says_how_to_cure_a_stop(page: str) -> None:
    point = _point_that_quotes(page, "Discord bot stopped")

    for words in ("4004", "Reset Token", "4014", "MESSAGE CONTENT INTENT", "10", "1000"):
        assert words in point
    assert re.search(r"restart cantus|重新啟動 cantus", point)


@pages
def test_the_old_behaviour_stands_only_in_the_point_about_old_versions(page: str) -> None:
    old = _point_that_quotes(page, _OLD_LINE)

    for words in ("0.7.1", "4014", "1025", "IDENTIFY rejected"):
        assert words in old
    for point in _points(page):
        if point != old:
            assert not re.search(r"1025|0\.7\.1 or earlier|once a minute|每分鐘", point)
