"""Statements T-0040 makes false are gone from the pages and their zh-tw mirrors (C2-20, V2-F17).

Exact quotes, not paraphrases: each one said the documentation routes answer without a
credential while auth is on. And the serve page shows how to read the schema with the token.

The section those pages point at keeps its anchor on both serve pages, every page that links
to it still does, and `docs/quickstart-desktop.md`, which names the section by its title,
quotes the current one.
"""

from __future__ import annotations

from pathlib import Path

import pytest

from tests.docs.test_serve_cross_site_statements import curl_commands

ROOT = Path(__file__).resolve().parents[2]

_SERVE = "docs/site/protocols/serve.md"
_SERVE_ZH = "docs/site/zh-tw/protocols/serve.md"
_QUICKSTARTS = ("docs/site/quickstart-desktop.md", "docs/quickstart-desktop.md")
_QUICKSTART_ZH = "docs/site/zh-tw/quickstart-desktop.md"
_CHANNELS = ("line", "telegram", "discord")

STALE = (
    [
        (_SERVE, "Documentation routes stay public"),
        (_SERVE, "are not behind the auth dependency"),
        (_SERVE, "the documentation routes, every route under the opt-out"),
        (_SERVE_ZH, "文件路由仍然公開"),
        (_SERVE_ZH, "沒有套用 auth dependency"),
        (_SERVE_ZH, "文件路由、設了 opt-out"),
        ("docs/quickstart-desktop.md", '"Documentation routes stay public" section'),
        (_QUICKSTART_ZH, "這三個路由仍然公開"),
        (_QUICKSTART_ZH, "仍然不受 bearer auth 管：本機請求不帶 token 就讀得到"),
    ]
    + [
        (page, quote)
        for page in _QUICKSTARTS
        for quote in (
            "they stay public and list every tool's name",
            "are not behind bearer auth: a local request reads them without a token",
        )
    ]
    + [
        (f"docs/site/channels/{name}.md", "are not behind bearer auth and list every tool")
        for name in _CHANNELS
    ]
    + [
        (f"docs/site/zh-tw/channels/{name}.md", "也不受 bearer auth 管，而且會列出每一個 tool")
        for name in _CHANNELS
    ]
)

_ANCHOR = "{#documentation-routes}"
# Every page that sends its reader to the section, with the link it uses.
LINKING = (
    [(f"docs/site/{root}channels/{name}.md", "../protocols/serve.md#documentation-routes")
     for root in ("", "zh-tw/") for name in _CHANNELS]
    + [(f"docs/site/{root}quickstart-desktop.md", "./protocols/serve.md#documentation-routes")
       for root in ("", "zh-tw/")]
    + [(page, "(#documentation-routes)") for page in (_SERVE, _SERVE_ZH)]
)


@pytest.mark.parametrize(("page", "quote"), STALE, ids=[f"{p}:{q[:30]}" for p, q in STALE])
def test_the_stale_statement_is_gone(page, quote):
    assert quote not in (ROOT / page).read_text(encoding="utf-8")


@pytest.mark.parametrize("page", [_SERVE, _SERVE_ZH])
def test_the_serve_page_reads_the_schema_with_curl_and_the_token(page):
    commands = curl_commands((ROOT / page).read_text(encoding="utf-8"))

    assert any(
        "/openapi.json" in command and "Authorization: Bearer" in command for command in commands
    )


@pytest.mark.parametrize("page", [_SERVE, _SERVE_ZH])
def test_the_documentation_routes_section_keeps_its_anchor(page):
    headings = [
        line for line in (ROOT / page).read_text(encoding="utf-8").splitlines()
        if line.startswith("#") and line.endswith(_ANCHOR)
    ]

    assert len(headings) == 1


@pytest.mark.parametrize(("page", "link"), LINKING, ids=[page for page, _ in LINKING])
def test_the_pages_that_point_at_the_section_link_to_its_anchor(page, link):
    assert link in (ROOT / page).read_text(encoding="utf-8")


def test_the_plain_quickstart_names_the_section_by_its_current_title():
    heading = next(
        line for line in (ROOT / _SERVE).read_text(encoding="utf-8").splitlines()
        if line.endswith(_ANCHOR)
    )
    title = heading.removeprefix("### ").removesuffix(_ANCHOR).strip()

    assert f'The "{title}" section of' in (ROOT / "docs/quickstart-desktop.md").read_text(
        encoding="utf-8"
    )
