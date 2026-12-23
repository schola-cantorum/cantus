"""The tui page quotes the lines `cantus tui` shows when an answer fails (T-0041, C2-20)."""

from __future__ import annotations

from pathlib import Path
from typing import Any

import pytest

pytest.importorskip("textual")

from cantus.tui._text import escape  # noqa: E402
from cantus.tui.client import COMPRESSED, TIMED_OUT, TOO_LARGE, FetchResult  # noqa: E402
from cantus.tui.widgets import HealthPane, InspectorPane  # noqa: E402
from tests.tui.test_failed_answers import OK, SwitchableClient  # noqa: E402
from tests.tui.test_server_values import _app  # noqa: E402

_ROOT = Path(__file__).resolve().parents[2]
_PAGES = ("docs/site/tui.md", "docs/site/zh-tw/tui.md")

_DOWN = FetchResult(ok=False, error="ConnectError: x")
_LATE = FetchResult(ok=False, error=TIMED_OUT)
_NOT_JSON = FetchResult(ok=False, error="invalid JSON", status=200)
_REFUSED = FetchResult(ok=False, error="HTTP 401: Authentication required", status=401)
_TOO_LARGE = FetchResult(ok=False, error=TOO_LARGE, status=200)
_COMPRESSED = FetchResult(ok=False, error=COMPRESSED, status=200)
_REDIRECT = FetchResult(ok=False, error="HTTP 302", status=302)

# A line the page quotes, and the answers of /health and /introspection that produce it.
_QUOTED = {
    "— down (server unreachable)": (_DOWN, _DOWN),
    "/introspection answered HTTP 401: Authentication required": (OK, _REFUSED),
    "/introspection sent an invalid response": (OK, _NOT_JSON),
    "— /health unreachable": (_DOWN, OK),
    "/introspection timed out": (OK, _LATE),
    "/introspection sent a response that is too large": (OK, _TOO_LARGE),
    "/introspection sent a compressed response": (OK, _COMPRESSED),
    "/introspection answered HTTP 302": (OK, _REDIRECT),
}


@pytest.mark.anyio("asyncio")
@pytest.mark.parametrize("line", list(_QUOTED))
async def test_the_page_quotes_a_line_the_health_pane_draws(line: str) -> None:
    client = SwitchableClient()
    health, snapshot = _QUOTED[line]
    client.answers["health"] = health or client.answers["health"]
    client.answers["snapshot"] = snapshot or client.answers["snapshot"]
    app: Any = _app(client)  # type: ignore[arg-type]
    async with app.run_test(size=(160, 50)) as pilot:
        await pilot.pause()
        assert line in app.query_one(HealthPane).visual.plain.splitlines()

    for page in _PAGES:
        assert f"| `{line}` |" in (_ROOT / page).read_text(encoding="utf-8"), page


@pytest.mark.anyio("asyncio")
@pytest.mark.parametrize(
    ("answer", "shown"), [(_REFUSED, "HTTP 401: Authentication required"), (_LATE, "timed out"), (_TOO_LARGE, TOO_LARGE), (_COMPRESSED, COMPRESSED)]
)
async def test_the_page_quotes_what_the_inspector_shows_in_place_of_a_trace(
    answer: FetchResult, shown: str
) -> None:
    client = SwitchableClient()
    client.answers["workflow"] = answer
    app: Any = _app(client)  # type: ignore[arg-type]
    async with app.run_test(size=(160, 50)) as pilot:
        await pilot.pause()
        line = app.query_one(InspectorPane).visual.plain.splitlines()[-1]

    assert line == shown
    for page in _PAGES:
        assert f"`{line}`" in (_ROOT / page).read_text(encoding="utf-8"), page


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


@pytest.mark.parametrize("page", _PAGES)
def test_the_page_states_the_most_that_an_answer_can_have(page: str) -> None:
    from cantus.tui.client import _BODY_LIMIT

    row = next(line for line in (_ROOT / page).read_text(encoding="utf-8").splitlines() if "too large` |" in line)
    assert "1 MiB" in row and f"{_BODY_LIMIT:,}" in row
