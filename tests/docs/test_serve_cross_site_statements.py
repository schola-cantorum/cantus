"""Statements T-0039 makes false are gone from the pages and their zh-tw mirrors (C2-20, V2-F17).

Exact quotes, not paraphrases: each one said a page in the browser can still send requests that
reach a loopback server. And every documented `curl` that sends a body to a Tool route carries
`Content-Type: application/json`, which the server now requires (TR-66, `curl` part).
"""

from __future__ import annotations

import re
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[2]

STALE = [
    (
        page,
        "keeps other machines out, but not web pages: a page open in your own browser can send "
        "requests to a server on loopback",
    )
    for page in ("docs/site/quickstart-desktop.md", "docs/quickstart-desktop.md")
] + [
    ("docs/site/zh-tw/quickstart-desktop.md", "擋得住其他電腦，擋不住網頁"),
    ("docs/site/protocols/serve.md", "it does not stop a page from sending"),
    ("docs/site/protocols/serve.md", "a page can still send a cross-site request to a loopback server"),
    ("docs/site/zh-tw/protocols/serve.md", "它擋不住網頁送出請求"),
    ("docs/site/zh-tw/protocols/serve.md", "網頁仍然可以對 loopback 上的伺服器送出跨站請求"),
]

CURL_PAGES = sorted(
    str(path.relative_to(ROOT))
    for path in [
        *(ROOT / "docs" / "site").rglob("*.md"),
        ROOT / "docs" / "quickstart-desktop.md",
        ROOT / "README.md",
        ROOT / "README.zhTW.md",
    ]
)
_TOOL_ROUTE = re.compile(r"/(?:tools|skills)/[A-Za-z0-9_{<$-]")
_CURL = re.compile(r"\s*(?:[$>]\s+)?curl\s")
# A short option may follow others that take no value in one word: `-sd`, `-sSd`.
_SENDS_BODY = re.compile(
    r"\s(?:-[fgGiIjJkLlMnNOqRsSvZ#0-9]*[dF]|--data(?:-raw|-binary|-urlencode)?|--json|--form)(?=[\s'\"=@{])"
)
_JSON_HEADER = re.compile(r"content-type:\s*application/json", re.IGNORECASE)


def curl_commands(text: str) -> list[str]:
    """Each `curl` command of a page, with its continuation lines joined."""
    commands: list[str] = []
    lines = iter(text.splitlines())
    for line in lines:
        if not _CURL.match(line):
            continue
        command = line
        while command.rstrip().endswith("\\"):
            command = command.rstrip()[:-1] + " " + next(lines, "")
        commands.append(command)
    return commands


def needs_json_header(command: str) -> bool:
    """True for a `curl` that sends a body to a Tool route without saying it is JSON."""
    if not (_TOOL_ROUTE.search(command) and _SENDS_BODY.search(command)):
        return False
    return " --json " not in command and not _JSON_HEADER.search(command)


@pytest.mark.parametrize(("page", "quote"), STALE, ids=[f"{p}:{q[:30]}" for p, q in STALE])
def test_the_stale_statement_is_gone(page, quote):
    assert quote not in (ROOT / page).read_text(encoding="utf-8")


@pytest.mark.parametrize("page", CURL_PAGES)
def test_every_curl_to_a_tool_route_sends_the_json_content_type(page):
    text = (ROOT / page).read_text(encoding="utf-8")

    assert [c for c in curl_commands(text) if needs_json_header(c)] == []


def test_the_curl_scan_finds_a_body_sent_without_the_header():
    page = "curl http://localhost:8765/tools/add \\\n  -d '{}'\ncurl http://localhost:8765/tools\n"

    assert [needs_json_header(c) for c in curl_commands(page)] == [True, False]
    assert needs_json_header(curl_commands("$ curl x/tools/add -d'{}'")[0])
    assert needs_json_header(curl_commands("curl x/tools/add -F a=1")[0])
    assert needs_json_header("curl -sd '{}' x/tools/add")
    assert needs_json_header("curl -sSd '{}' x/tools/add")
    assert needs_json_header("curl -sOd '{}' x/tools/add")
    assert not needs_json_header("curl -sS -H 'X-Id: d' x/tools/add")
    assert not needs_json_header('curl x/tools/add -H "Content-Type: application/json" -d "{}"')
