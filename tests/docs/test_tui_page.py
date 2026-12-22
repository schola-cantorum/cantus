"""The tui page quotes the lines `cantus tui` shows when an answer fails (T-0041, C2-20)."""

from __future__ import annotations

from pathlib import Path

import pytest

pytest.importorskip("textual")

from cantus.tui._text import escape  # noqa: E402
from cantus.tui.app import _problem  # noqa: E402
from cantus.tui.client import FetchResult  # noqa: E402

_ROOT = Path(__file__).resolve().parents[2]
_PAGES = ("docs/site/tui.md", "docs/site/zh-tw/tui.md")

# What the Health pane says for a failed fetch, written out by hand and checked against the code.
_QUOTED = {
    "/introspection answered HTTP 401: Authentication required": (
        "/introspection",
        FetchResult(ok=False, error="HTTP 401: Authentication required", status=401),
    ),
    "/introspection sent an invalid response": (
        "/introspection",
        FetchResult(ok=False, error="invalid JSON", status=200),
    ),
    "/health unreachable": ("/health", FetchResult(ok=False, error="ConnectError: x")),
}


@pytest.mark.parametrize("page", _PAGES)
def test_the_page_quotes_what_the_health_pane_shows(page: str) -> None:
    text = (_ROOT / page).read_text(encoding="utf-8")

    for line, (path, result) in _QUOTED.items():
        assert _problem(path, result) == line
        assert f"`{line}`" in text, line
    assert "`— down (server unreachable)`" in text


@pytest.mark.parametrize("page", _PAGES)
def test_the_page_explains_the_question_mark_and_the_escapes(page: str) -> None:
    text = (_ROOT / page).read_text(encoding="utf-8")

    assert escape("\x1b") == r"\x1b"
    assert escape("\u202e") == r"\u202e"
    for shown in ("`?`", r"`\x1b`", r"`\u202e`"):
        assert shown in text, shown


@pytest.mark.parametrize(
    ("page", "old"),
    [
        (_PAGES[0], "Health (whether the server is reachable, plus `cantus_version`)"),
        (_PAGES[1], "Health（server 是否連得上，外加 `cantus_version`）"),
    ],
)
def test_the_page_no_longer_says_health_shows_reachability_only(page: str, old: str) -> None:
    assert old not in (_ROOT / page).read_text(encoding="utf-8")
