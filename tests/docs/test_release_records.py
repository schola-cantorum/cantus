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
    links = re.findall(r"\[([^\]]*)\]\([^)]*MIGRATION_v([\d.]+)_to_v([\d.]+)\.md[^)]*\)", text)

    assert links
    assert [link for link in links if link[0] != f"v{link[1]} → v{link[2]}"] == []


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
        assert anchor or not re.fullmatch(r"[A-Z]+\d+", text), f"[{text}] goes to no heading"
        if anchor:
            known = anchors(path.read_text(encoding="utf-8"))
            assert anchor in known, f"{target} has no heading #{anchor}"
            assert anchor.endswith(f"-{text.lower()}"), f"[{text}] goes to #{anchor}"


def test_every_pull_request_the_changelog_names_has_its_address() -> None:
    """In the sections since 0.7.0. Those of 0.5.0 and 0.6.0 were released without the addresses."""
    text = (ROOT / "CHANGELOG.md").read_text(encoding="utf-8")
    recent = text.split("[0.6.0] - ")[0]
    defined = re.findall(r"^\[#(\d+)\]: https://github\.com/schola-cantorum/cantus/pull/(\d+)$", text, re.MULTILINE)

    assert [pair for pair in defined if pair[0] != pair[1]] == []
    assert set(re.findall(r"\[#(\d+)\](?!:)", recent)) - {number for number, _ in defined} == set()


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


# TR-61: the twelve items of epic 0005's spec, "Contract surface", and what came to them later. With one of an
# item's own sentences (CHANGELOG) or entries (guide) gone, at least one of its tokens is gone too:
# reports/T-0057/mutations.py takes out each of them. Naming only, as above.
_BOTH = {
    "S1 new values of error": ["`timed out`", "`TIMED_OUT`", "`TOO_LARGE`", "`COMPRESSED`"],
    "S2 timeout": ["IntrospectionClient(timeout=", "httpx.Timeout"],
    "S5 no event for a rebuild": ["RowHighlighted"],
    "S7 workers of the app": ["on_worker_state_changed", "cancel_all()"],
    "S12 the extra": ["rich>=14.2", "anyio>=4.16,<5", "httpcore>=1.0.9,<2"],
    "asyncio": ["asyncio", "Trio"],
}
ITEMS_0_7_2 = {
    "CHANGELOG.md": {
        **_BOTH,
        "S3 what the client asks for and refuses": [
            "Accept-Encoding: identity", "每個回應最多 1 MiB", "不收壓縮過的回應", "不保留 cookie", "token 一律丟出 `ValueError`",
        ],
        "S1 no status": ["`status` 仍是 `None`"],
        "S1 a 404 that is an error": ["`404`"],
        "S4 the refresh runs in the background": ["action_refresh()", "wait_for_complete()"],
        "S5 move_cursor": ["`move_cursor()` 仍會"],
        "S5 one request": ["最多只向 server 要一次步驟"],
        "S6 the selected run": ["`(loading…)`", "移到第一列", "留在原本那一列"],
        "S8 texts": ["LOADING_TEXT", "reachable=False", "show_run()"],
        "S9 limits": ["最多顯示 1000 列或行、50,000 個字元", "最多回傳 1000 行、50,000 個字元", "format_replay()", "format_dataflow()", "有些地方是 80 個"],
        "S10 border and title": ["BORDER_TITLE", "圓角外框", "· 12 hidden"],
        "S11 exit status": ["結束代碼是 1", "SystemExit(1)"],
        "poll interval": ["--poll-interval", "0.01 秒", "1e9", "結束代碼是 2"],
        "Python in v0.8.0": ["v0.8.0 預計需要 Python 3.12 以上", "升級到 Python 3.12 以上"],
        "how to stay on 0.7.1": ['`pip install "cantus-agent[tui]==0.7.1"`', '`uv pip install "cantus-agent[tui]==0.7.1"`', "0.7.1 當掉時可能印出 token"],
        "clients in one process": ["共用同一個環境變數"],
        "known issue: a proxy": ["**proxy 可能收到 token**", "`NO_PROXY`"],
        "known issue: another program": ["**別的程式可能收到 token**", "`[::1]`"],
        "known issue: what a server sends": ["**server 送回來的內容會直接顯示**"],
        "known issue: SOCKS": ["**使用 SOCKS proxy 時"],
    },
    GUIDE_0_7_2.name: {
        **_BOTH,
        "S1 no status": ["`status` is `None`"],
        "S1 a 404 that is an error": ["an error for a `404` that is late"],
        "S5 no event for a rebuild": ["without posting `RowHighlighted`"],  # the index has the bare name
        "S3 what the client asks for and refuses": [
            "Accept-Encoding: identity", "1 MiB (1,048,576 bytes)", "no cookie", "| token | `ValueError`", "`__cause__` and attributes",
        ],
        "S4 the refresh runs in the background": ["app.action_refresh()", "wait_for_complete()"],
        "S5 move_cursor": ["`move_cursor()` still posts the event"],
        "S5 one request": ["asks for the steps of the selected run once at most"],
        "S6 the selected run": ["`(loading…)` until", "no longer shown, the highlight goes to the first row"],
        "S8 texts": ["LOADING_TEXT", "reachable=False"],
        "S9 limits": ["1000 rows, and 50,000 characters", "at most 1000 lines and 50,000 characters", "cuts each value after 500 characters", "edge line after 80"],
        "S10 border and title": ["BORDER_TITLE", "bring a round border", "· 12 hidden"],
        "S11 exit status": ["exit status is 1", "| `cantus tui` in a shell | status 0 | status 1 |", "| returns `None` | raises `SystemExit(1)` |"],
        "poll interval": ["`--poll-interval` takes", "at least 0.01", "1e9", "exits with status 2"],
        "Python in v0.8.0": ["v0.8.0 is expected to need Python 3.12 or later", "the move to Python 3.12 or later"],
        "how to stay on 0.7.1": ['`pip install "cantus-agent[tui]==0.7.1"`', '`uv pip install "cantus-agent[tui]==0.7.1"`', "0.7.1 can print your token"],
        "clients in one process": ["share the environment"],
        "known issue: a proxy": ["system settings name can receive your token", "set `NO_PROXY`"],
        "known issue: another program": ["Another program can receive the token"],
        "known issue: what a server sends": ["What a server sends back is shown"],
        "known issue: SOCKS": ["With a SOCKS proxy, the dashboard can still crash"],
    },
}


@pytest.mark.parametrize(
    ("record", "item"), [(record, item) for record, items in ITEMS_0_7_2.items() for item in items]
)
def test_the_record_names_every_item_of_tr_61(record: str, item: str) -> None:
    whole = _section(GUIDE_0_7_2) if record == "CHANGELOG.md" else GUIDE_0_7_2.read_text(encoding="utf-8")
    shown = re.sub(r"\s+", " ", re.sub(r"<!--.*?-->|^> ", "", whole, flags=re.DOTALL | re.MULTILINE))

    assert [token for token in ITEMS_0_7_2[record][item] if token not in shown] == []
