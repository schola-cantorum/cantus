"""The lists of migration guides, and the CHANGELOG sections of 0.7.1 and 0.7.2.

0.7.1: T-0042, TR-69, D46, D50. 0.7.2: T-0057, TR-61 of epic 0005.
"""

from __future__ import annotations

import re
from pathlib import Path

import pytest

from tests.docs.guide import anchors, without_fences
from tests.docs.pages import ROOT, parse_page

MIGRATIONS = ROOT / "docs/migrations"
GUIDE = MIGRATIONS / "MIGRATION_v0.7.0_to_v0.7.1.md"
GUIDE_0_7_2 = MIGRATIONS / "MIGRATION_v0.7.1_to_v0.7.2.md"
_GUIDE_NAME = re.compile(r"MIGRATION_v[\d.]+_to_v(?P<target>\d+(?:\.\d+)+)\.md")


def _guides() -> dict[str, tuple[int, ...]]:
    """Every guide's file name and target version, compared as numbers."""
    names = [path.name for path in MIGRATIONS.glob("*.md")]
    targets = {name: _GUIDE_NAME.fullmatch(name) for name in names}
    assert all(targets.values()), f"unexpected file in docs/migrations: {names}"
    return {name: tuple(map(int, m["target"].split("."))) for name, m in targets.items() if m}


@pytest.mark.parametrize("readme", ["README.md", "README.zhTW.md"])
def test_every_migration_guide_is_linked_from_the_readme(readme: str) -> None:
    text = (ROOT / readme).read_text(encoding="utf-8")
    linked = set(re.findall(r"\]\((?:\./)?docs/migrations/([^)#]+)\)", text))

    assert set(_guides()) - linked == set()


@pytest.mark.parametrize("page", ["README.md", "README.zhTW.md", "docs/README.md"])
def test_a_link_to_a_guide_shows_the_versions_of_that_guide(page: str) -> None:
    text = (ROOT / page).read_text(encoding="utf-8")
    links = re.findall(r"\[v([\d.]+) → v([\d.]+)\]\([^)]*MIGRATION_v([\d.]+)_to_v([\d.]+)\.md\)", text)

    assert links
    assert [link for link in links if link[:2] != link[2:]] == []


def test_the_docs_index_names_the_newest_guide_as_most_recent() -> None:
    text = (ROOT / "docs/README.md").read_text(encoding="utf-8")
    [most_recent] = re.findall(r"Most recent:\s+\[[^\]]+\]\(migrations/([^)]+)\)", text)
    guides = _guides()

    assert most_recent == max(guides, key=lambda name: guides[name])


# --- the CHANGELOG section that links the guide -----------------------------------------


def _section(guide: Path = GUIDE) -> str:
    """The one CHANGELOG section that links this guide: `[Unreleased]`, later that of its version."""
    target = _GUIDE_NAME.fullmatch(guide.name)
    assert target is not None
    text = (ROOT / "CHANGELOG.md").read_text(encoding="utf-8")
    sections = re.split(r"^(?=## )", text, flags=re.MULTILINE)
    found = [s for s in sections if s.startswith("## ") and f"docs/migrations/{guide.name}" in s]
    assert len(found) == 1, f"{len(found)} CHANGELOG sections link {guide.name}"
    title = found[0].splitlines()[0]
    assert re.match(rf"## .*\[(Unreleased|{re.escape(target['target'])})\]", title), title
    return found[0]


@pytest.mark.parametrize("guide", [GUIDE, GUIDE_0_7_2], ids=["0.7.1", "0.7.2"])
def test_the_changelog_links_into_guides_that_exist_at_headings_that_exist(guide: Path) -> None:
    links = re.findall(r"\[([^\]]+)\]\((docs/migrations/[^)#]+)(?:#([^)]+))?\)", _section(guide))

    assert links
    for text, target, anchor in links:
        path = ROOT / target
        assert path.is_file(), f"{target} does not exist"
        if anchor:
            known = anchors(path.read_text(encoding="utf-8"))
            assert anchor in known, f"{target} has no heading #{anchor}"
            assert anchor.endswith(f"-{text.lower()}"), f"[{text}] goes to #{anchor}"


# TR-69 and the ticket's AC-13. A token shows that an item is named, not that it is described
# correctly: that is judged in review.
TOKENS = [
    "allow_unauthenticated_remote",
    "allowed_hosts",
    "allowed_origins",
    "--allow-unauthenticated-remote",
    "is not a loopback address and auth_mode is none",
    "Forwarded",
    "X-Forwarded-For",
    "X-Real-IP",
    "CF-Connecting-IP",
    "Via",
    "X-Forwarded-Host",
    "X-Forwarded-Proto",
    "Remote access requires authentication",
    "Host not allowed",
    "Origin not allowed",
    "Content-Type must be application/json",
    "/docs",
    "/openapi.json",
    "/redoc",
    'uv pip install "cantus-agent[',
    "testserver",
    "Content-Type: application/json",
    "1008",
    "refused remote:",
    "WebhookChannel",
    "FetchResult.error",
    ".body",
]


def _code(text: str) -> list[str]:
    """Every code span of a Markdown text, and every line of its fences."""
    spans = re.findall(r"`([^`]+)`", without_fences(text))
    in_fences = [line for fence in parse_page(text).fences for line in fence.lines]
    return [re.sub(r"\s+", " ", span) for span in spans] + in_fences


def _names(token: str, code: list[str]) -> bool:
    """Whether a piece of code holds the token, not as part of a longer name."""
    whole = re.compile(rf"(?<![\w-]){re.escape(token)}(?![\w-])" if token[-1].isalnum()
                       else re.escape(token))
    return any(whole.search(piece) for piece in code)


@pytest.mark.parametrize("record", ["CHANGELOG.md", GUIDE.name])
def test_the_record_names_every_item_of_tr_69(record: str) -> None:
    text = _section() if record == "CHANGELOG.md" else GUIDE.read_text(encoding="utf-8")
    code = _code(text)

    assert [token for token in TOKENS if not _names(token, code)] == []


# TR-61: the twelve items of epic 0005's spec, "Contract surface", and what came to them later. Each
# item has a token for every part that could be left out alone. As above, a token shows naming only.
ITEMS_0_7_2 = {
    "S1 new values of error": ["timed out", "TIMED_OUT", "TOO_LARGE", "COMPRESSED"],
    "S2 timeout": ["IntrospectionClient(timeout=", "httpx.Timeout"],
    "S3 what the client asks for and refuses": ["Accept-Encoding: identity", "1 MiB", "cookie", "ValueError"],
    "S4 the refresh runs in the background": ["action_refresh()", "wait_for_complete()"],
    "S5 no event for a rebuild": ["RowHighlighted"],
    "S7 workers of the app": ["on_worker_state_changed", "cancel_all()"],
    "S8 texts": ["(loading…)", "LOADING_TEXT", "reachable=False"],
    "S9 limits of the panes and helpers": ["1000", "50,000", "500", "format_replay()", "format_dataflow()", "80"],
    "S10 border and title": ["BORDER_TITLE", "hidden"],
    "S11 exit status": ["SystemExit(1)", "run_tui("],
    "S12 the extra": ["rich>=14.2", "anyio>=4.16,<5", "httpcore>=1.0.9,<2"],
    "asyncio": ["asyncio", "Trio"],
    "poll interval": ["--poll-interval", "0.01", "1e9"],
}
ONLY_IN = {
    "CHANGELOG.md": {"S6 the selected run is gone": ["第一列"], "exit status": ["結束代碼是 1", "結束代碼是 2"],
        "Python in v0.8.0": ["v0.8.0 預計需要 Python 3.12 以上"],
    },
    GUIDE_0_7_2.name: {
        "S1 no status": ["`status` is `None`"],
        "S3 exceptions": ["`__cause__`"],
        "S5 move_cursor": ["`move_cursor()`"],
        "S6 the selected run is gone": ["no longer shown, the highlight goes to the first row"],
        "exit status": ["exit status is 1", "exits with status 2"],
        "Python in v0.8.0": ["v0.8.0 is expected to need Python 3.12 or later"],
    },
}


def _record_0_7_2(record: str) -> str:
    return _section(GUIDE_0_7_2) if record == "CHANGELOG.md" else GUIDE_0_7_2.read_text(encoding="utf-8")


@pytest.mark.parametrize(
    ("record", "item"), [(record, item) for record in ONLY_IN for item in {**ITEMS_0_7_2, **ONLY_IN[record]}]
)
def test_the_record_names_every_item_of_tr_61(record: str, item: str) -> None:
    text = re.sub(r"<!--.*?-->", "", _record_0_7_2(record), flags=re.DOTALL)
    shown = re.sub(r"\s+", " ", text)

    assert [token for token in {**ITEMS_0_7_2, **ONLY_IN[record]}[item] if token not in shown] == []


@pytest.mark.parametrize("record", ONLY_IN)
def test_no_place_of_the_record_was_left_open(record: str) -> None:
    assert "T-0068" not in _record_0_7_2(record)
