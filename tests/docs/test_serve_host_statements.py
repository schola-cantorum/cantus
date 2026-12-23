"""Statements T-0038 makes false are gone from the pages and their zh-tw mirrors (C2-20, V2-F17).

Exact quotes, not paraphrases: each one described the server before a request through a relay
that marks itself had to name an allowed host on routes that demand no credential.
"""

from __future__ import annotations

from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[2]
CHANNEL_PAGES = ("line", "telegram", "discord")

STALE = [
    ("docs/site/protocols/serve.md", "answer remote requests without a credential"),
    ("docs/site/protocols/serve.md", "a remote request is stopped only by each route's own auth dependency"),
    ("docs/site/zh-tw/protocols/serve.md", "不帶憑證也會回應遠端請求"),
    ("docs/site/zh-tw/protocols/serve.md", "擋住遠端請求的只有各路由自己的 auth dependency"),
    ("docs/site/quickstart-desktop.md", "answer over the tunnel without a token"),
    ("docs/quickstart-desktop.md", "answer over the tunnel without a token"),
    ("docs/site/zh-tw/quickstart-desktop.md", "不帶 token 也能從 tunnel 打得到"),
    *[
        (f"docs/site/channels/{page}.md", "`/docs`, `/openapi.json` and `/redoc` stay public and list every tool")
        for page in CHANNEL_PAGES
    ],
    *[
        (f"docs/site/zh-tw/channels/{page}.md", "`/docs`、`/openapi.json` 和 `/redoc` 仍然公開，而且會列出每一個 tool")
        for page in CHANNEL_PAGES
    ],
]


@pytest.mark.parametrize(("page", "quote"), STALE, ids=[f"{p}:{q[:30]}" for p, q in STALE])
def test_the_stale_statement_is_gone(page, quote):
    assert quote not in (ROOT / page).read_text(encoding="utf-8")
