"""Pages that quote an install hint quote the one cantus prints now (T-0036, TR-66 hint part).

Each case names a page, a phrase that finds the sentence in it (the sentence's neighbourhood,
not its line number), the old text that must be gone from the page, and the new text that the
found line itself must hold. Old texts are copied from the pages as they were at ``3ac4c51``.
"""

from __future__ import annotations

import re
from pathlib import Path

import pytest

_ROOT = Path(__file__).resolve().parents[2]

_SERVE_EN = 'pip install "cantus-agent[serve]"'

# (page, phrase on the rewritten line, old text gone from the page, new text on that line)
_CASES: list[tuple[str, str, str, str]] = [
    (
        "docs/site/protocols/serve.md",
        "`import cantus.serve` raises",
        'ImportError("... pip install cantus[serve]")',
        _SERVE_EN,
    ),
    (
        "docs/site/zh-tw/protocols/serve.md",
        "`import cantus.serve` 會丟出",
        'ImportError("... pip install cantus[serve]")',
        _SERVE_EN,
    ),
    (
        "docs/site/protocols/memory.md",
        "without installing the extras",
        "pip install 'cantus[memory]'",
        'pip install "cantus-agent[memory]"',
    ),
    (
        "docs/site/zh-tw/protocols/memory.md",
        "卻沒裝 extras",
        "pip install 'cantus[memory]'",
        'pip install "cantus-agent[memory]"',
    ),
    (
        "docs/api/protocols/memory.md",
        "without installing the extras",
        "pip install 'cantus[memory]'",
        'pip install "cantus-agent[memory]"',
    ),
    (
        "docs/site/protocols/adapters.md",
        "Without smolagents installed",
        'ImportError("pip install cantus[huggingface]")',
        'uv pip install "cantus-agent[huggingface]"',
    ),
    (
        "docs/site/zh-tw/protocols/adapters.md",
        "沒裝 smolagents 時",
        'ImportError("pip install cantus[huggingface]")',
        'uv pip install "cantus-agent[huggingface]"',
    ),
    (
        "docs/site/tui.md",
        "`cantus tui` requires the `tui` extra",
        "prints a hint to run `pip install cantus-agent[tui]`",
        'pip install "cantus-agent[tui]"',
    ),
    (
        "docs/site/zh-tw/tui.md",
        "`cantus tui` 需要 `tui` extra",
        "提示你跑 `pip install cantus-agent[tui]`",
        'pip install "cantus-agent[tui]"',
    ),
    (
        "docs/quickstart-desktop.md",
        "cantus-agent[mlx]",
        "pip install cantus[mlx]",
        'uv pip install "cantus-agent[mlx]"',
    ),
    (
        "docs/quickstart-desktop.md",
        "cantus-agent[openai]",
        "pip install cantus[openai]",
        'uv pip install "cantus-agent[openai]"',
    ),
    (
        "docs/site/channels/google-chat.md",
        "RS256 plus JWKS",
        "into `cantus[serve]`",
        "into `cantus-agent[serve]`",
    ),
    (
        "docs/site/zh-tw/channels/google-chat.md",
        "RS256 加上 JWKS",
        "拉進 `cantus[serve]`",
        "拉進 `cantus-agent[serve]`",
    ),
]


@pytest.mark.parametrize(
    ("page", "phrase", "old", "new"),
    _CASES,
    ids=[f"{page.removeprefix('docs/')}:{new}" for page, _, _, new in _CASES],
)
def test_a_page_quotes_the_current_install_hint(page: str, phrase: str, old: str, new: str) -> None:
    text = (_ROOT / page).read_text(encoding="utf-8")

    assert old not in text, f"{page} still says {old!r}"
    lines = [line for line in text.splitlines() if phrase in line and new in line]
    assert lines, f"{page}: no line holds both {phrase!r} and {new!r}"
    if new.startswith("uv ") and page.endswith("adapters.md"):
        # D26: the adapters pages give the pip form as well as the uv form.
        pip_form = re.compile(r"(?<!uv )" + re.escape(new.removeprefix("uv ")))
        assert any(pip_form.search(line) for line in lines), f"{page}: no pip form"


_TUI_LINE = (
    "cantus tui: error: the tui extra is not installed. "
    'Run: pip install "cantus-agent[tui]" '
    '(in a uv environment: uv pip install "cantus-agent[tui]")'
)


def test_the_tui_page_quotes_the_line_cantus_tui_prints() -> None:
    """The tui page and its mirror quote the error line of D28 word for word, in code."""
    for page in ("docs/site/tui.md", "docs/site/zh-tw/tui.md"):
        text = (_ROOT / page).read_text(encoding="utf-8")
        assert f"`{_TUI_LINE}`" in text, page
