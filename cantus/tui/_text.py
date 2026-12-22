"""cantus.tui._text — turn values a server sent into text that is safe to draw.

A string from the server may come from anyone who can reach it: a Tool's name, an argument
key in a recorded run, a refusal's ``detail``. Nothing in it may act on the terminal or on the
TUI, so characters that move the cursor, write the clipboard, reorder or hide text are
replaced by a visible escape. Markup is the panes' part: they draw :class:`Content` objects,
which Textual does not parse.
"""

from __future__ import annotations

import unicodedata
from typing import Any

# Unicode categories with no visible glyph of their own: controls (C0, DEL, C1), format
# characters (bidi overrides, zero-width), lone surrogates, line and paragraph separators.
_INVISIBLE = frozenset({"Cc", "Cf", "Cs", "Zl", "Zp"})


def escape(text: str) -> str:
    r"""Show each invisible character of ``text`` as ``\xNN``, ``\uNNNN`` or ``\UNNNNNNNN``.

    A newline is escaped too: a pane draws one value per line, and a value that could start a
    line of its own could pass for another. A backslash stays as it is.
    """
    return "".join(
        _code(ord(character)) if unicodedata.category(character) in _INVISIBLE else character
        for character in text
    )


def _code(point: int) -> str:
    if point < 0x100:
        return f"\\x{point:02x}"
    if point < 0x10000:
        return f"\\u{point:04x}"
    return f"\\U{point:08x}"


def display(value: Any) -> str:
    """The text a pane shows for a value the server sent."""
    return escape(str(value))
