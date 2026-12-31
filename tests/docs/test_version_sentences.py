"""The pages name the release that brought a change, not "the one after 0.7.1" (T-0057, row 9) or 0.7.2 (T-0089)."""

from __future__ import annotations

import re

import pytest

from tests.docs.pages import SITE

_OLD = re.compile(r"release after( version)? 0\.7\.1|0\.7\.1 的下一版|0\.7\.1 之後的版本"
                  r"|[Aa]fter (version )?0\.7\.2|0\.7\.2 之後的版本")

# How the line begins that says what came with 0.7.2, for each place on a page.
_PLACES = {
    "tui.md": [
        "| `--poll-interval` |", "The lines in the table, the report", "The keys keep working", "`(loading…)`, a header",
        "The Health pane says", "So that the keys keep working", "> ⚠️ **Tokens are credentials.**",
    ],
    "zh-tw/tui.md": [
        "| `--poll-interval` |", "表格裡的訊息、不含原本訊息的報告", "TUI 等待 server 回應時", "`(loading…)`、第一行",
        "Health pane 會說明", "為了讓按鍵一直有反應", "> ⚠️ **token 就是憑證。**",
    ],
    "channels/discord.md": ["- **You run cantus 0.7.1 or earlier"],
    "zh-tw/channels/discord.md": ["- **你用的是 0.7.1（含）以前的版本"],
}


def test_no_page_speaks_of_the_release_after_0_7_1() -> None:
    pages = [path for path in SITE.rglob("*.md") if ".vitepress" not in path.parts]

    assert len(pages) > 50
    assert [str(p.relative_to(SITE)) for p in pages if _OLD.search(p.read_text(encoding="utf-8"))] == []


@pytest.mark.parametrize(("page", "place"), [(page, place) for page in _PLACES for place in _PLACES[page]])
def test_the_place_says_that_it_came_with_0_7_2(page: str, place: str) -> None:
    lines = [line for line in (SITE / page).read_text(encoding="utf-8").splitlines() if line.startswith(place)]

    assert len(lines) == 1, f"{page} has {len(lines)} lines that begin so"
    assert re.search(r"0\.7\.2 起" if page.startswith("zh-tw/") else r"version 0\.7\.2(?!\.?\d)", lines[0])
