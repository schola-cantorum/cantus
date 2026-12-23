"""The lists of migration guides, and the CHANGELOG section of 0.7.1 (T-0042, TR-69, D46, D50)."""

from __future__ import annotations

import re

import pytest

from tests.docs.guide import anchors, without_fences
from tests.docs.pages import ROOT, parse_page

MIGRATIONS = ROOT / "docs/migrations"
GUIDE = MIGRATIONS / "MIGRATION_v0.7.0_to_v0.7.1.md"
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


def test_the_docs_index_names_the_newest_guide_as_most_recent() -> None:
    text = (ROOT / "docs/README.md").read_text(encoding="utf-8")
    [most_recent] = re.findall(r"Most recent:\s+\[[^\]]+\]\(migrations/([^)]+)\)", text)
    guides = _guides()

    assert most_recent == max(guides, key=lambda name: guides[name])


# --- the CHANGELOG section that links the guide -----------------------------------------


def _section() -> str:
    """The CHANGELOG section that links the 0.7.1 guide: `[Unreleased]`, later `[0.7.1]`."""
    text = (ROOT / "CHANGELOG.md").read_text(encoding="utf-8")
    sections = re.split(r"^(?=## )", text, flags=re.MULTILINE)
    found = [s for s in sections if s.startswith("## ") and f"docs/migrations/{GUIDE.name}" in s]
    assert len(found) == 1, f"{len(found)} CHANGELOG sections link {GUIDE.name}"
    assert re.match(r"## .*\[(Unreleased|0\.7\.1)\]", found[0]), found[0].splitlines()[0]
    return found[0]


def test_the_changelog_links_into_guides_that_exist_at_headings_that_exist() -> None:
    links = re.findall(r"\]\((docs/migrations/[^)#]+)(?:#([^)]+))?\)", _section())

    assert links
    for target, anchor in links:
        guide = ROOT / target
        assert guide.is_file(), f"{target} does not exist"
        if anchor:
            known = anchors(guide.read_text(encoding="utf-8"))
            assert anchor in known, f"{target} has no heading #{anchor}"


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
