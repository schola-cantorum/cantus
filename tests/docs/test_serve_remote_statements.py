"""Statements T-0037 makes false are gone from the pages and their zh-tw mirrors (C2-20, V2-F17).

Exact quotes, not paraphrases: each one described the server before it refused remote requests.
"""

from __future__ import annotations

from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[2]

STALE = [
    ("docs/site/protocols/serve.md", "`cantus serve` does not check this for you"),
    ("docs/site/protocols/serve.md", "A future tunnel helper is expected to act as a second line of defense"),
    ("docs/site/zh-tw/protocols/serve.md", "`cantus serve` 不會替你檢查這件事"),
    ("docs/site/zh-tw/protocols/serve.md", "未來的 tunnel helper 預期會擔任第二道防線"),
    *[
        (f"docs/site/channels/{page}.md", "without it, anyone who learns the URL can call every tool through `POST /tools/<name>`")
        for page in ("line", "telegram", "discord")
    ],
    *[
        (f"docs/site/zh-tw/channels/{page}.md", "少了它，任何拿到 URL 的人都能透過 `POST /tools/<name>` 呼叫每一個 tool")
        for page in ("line", "telegram", "discord")
    ],
    ("docs/site/quickstart-desktop.md", "are just as reachable over the tunnel"),
    ("docs/quickstart-desktop.md", "are equally reachable over the tunnel"),
    ("docs/site/zh-tw/quickstart-desktop.md", "從 tunnel 一樣打得到"),
    ("docs/site/tui.md", "(either a local address or one exposed through a tunnel) |"),
    ("docs/site/zh-tw/tui.md", "（本機位址、或經由 tunnel 對外曝光的位址都行） |"),
]


@pytest.mark.parametrize(("page", "quote"), STALE, ids=[f"{p}:{q[:30]}" for p, q in STALE])
def test_the_stale_statement_is_gone(page, quote):
    assert quote not in (ROOT / page).read_text(encoding="utf-8")
