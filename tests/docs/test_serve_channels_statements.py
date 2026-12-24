"""The pages say which routes under `/channels/` skip the checks: the ones declared there (T-0060).

The old sentences are exact quotes. Each spoke of every path under `/channels/`, which is false
for a route such as `/{agent}/run` that also answers there, and for a path no route serves.
"""

from __future__ import annotations

from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[2]
SERVE = "docs/site/protocols/serve.md"
SERVE_ZH = "docs/site/zh-tw/protocols/serve.md"
GUIDE = "docs/migrations/MIGRATION_v0.7.0_to_v0.7.1.md"
CHANNEL_PAGES = ("line", "telegram", "discord")

STALE = [
    (SERVE, "Paths under `/channels/` meet none of them"),
    (SERVE, "**Paths under `/channels/`** are not checked"),
    (SERVE, "every path except those under `/channels/`"),
    (SERVE, "Requests to paths under `/channels/` skip"),
    (SERVE, "can also answer under `/channels/`"),
    (SERVE, "under `/channels/`; nothing checks them"),
    (SERVE_ZH, "`/channels/` 底下的路徑完全不做這些檢查"),
    (SERVE_ZH, "**`/channels/` 底下的路徑**不做這些檢查"),
    (SERVE_ZH, "除了 `/channels/` 底下的路徑"),
    (SERVE_ZH, "`/channels/` 底下，那裡沒有任何檢查"),
    (SERVE_ZH, "送到 `/channels/` 底下路徑的請求不經過遠端閘門"),
    (GUIDE, "Paths under `/channels/` skip the checks"),
    (GUIDE, "Under `/channels/` no check runs"),
    (GUIDE, "The checks skip every path under `/channels/`"),
    ("docs/site/quickstart-desktop.md", "except those under `/channels/*`"),
    ("docs/quickstart-desktop.md", "except those under `/channels/*`"),
    ("docs/site/zh-tw/quickstart-desktop.md", "只有 `/channels/*` 例外"),
    *[(f"docs/site/channels/{p}.md", ". `/channels/` stays reachable") for p in CHANNEL_PAGES],
    *[(f"docs/site/zh-tw/channels/{p}.md", "。`/channels/` 不論哪種情況") for p in CHANNEL_PAGES],
]

# The rule itself, and the example the reader has to recognise.
CURRENT = [
    (SERVE, "**Routes declared under `/channels/`** are not checked"),
    (SERVE, "a route of yours such as `/{agent}/run`"),
    (SERVE_ZH, "**宣告在 `/channels/` 底下的路由**不做這些檢查"),
    (SERVE_ZH, "你自己的 `/{agent}/run`"),
    (GUIDE, "Only routes declared under `/channels/` are not checked"),
    (GUIDE, "`/{agent}/run`"),
]


def _text(page):
    # The guide wraps its lines, so a quote may span two of them.
    return " ".join((ROOT / page).read_text(encoding="utf-8").split())


@pytest.mark.parametrize(("page", "quote"), STALE, ids=[f"{p}:{q[:30]}" for p, q in STALE])
def test_the_stale_statement_is_gone(page, quote):
    assert quote not in _text(page)


@pytest.mark.parametrize(("page", "quote"), CURRENT, ids=[f"{p}:{q[:30]}" for p, q in CURRENT])
def test_the_rule_is_stated_by_route(page, quote):
    assert quote in _text(page)
