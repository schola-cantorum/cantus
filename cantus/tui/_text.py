"""cantus.tui._text — turn values a server sent into text that is safe to draw.

A string from the server may come from anyone who can reach it: a Tool's name, an argument
key in a recorded run, a refusal's ``detail``. Nothing in it may act on the terminal or on the
TUI, so characters that move the cursor, write the clipboard, reorder or hide text are
replaced by a visible escape. Markup is the panes' part: they draw rich ``Text`` and Textual
``Content`` objects, which are not parsed.
"""

from __future__ import annotations

import unicodedata
from typing import Any

# Shown in place of a value whose shape is not the expected one.
MALFORMED = "?"

# Unicode categories with no visible glyph of their own: controls (C0, DEL, C1), format
# characters (bidi overrides, zero-width), lone surrogates, line and paragraph separators.
_INVISIBLE = frozenset({"Cc", "Cf", "Cs", "Zl", "Zp"})


def escape(text: str, limit: int | None = None) -> str:
    r"""Show each invisible character of ``text`` as ``\xNN``, ``\uNNNN`` or ``\UNNNNNNNN``.

    A newline is escaped too: a pane draws one value per line, and a value that could start a
    line of its own could pass for another. A backslash stays as it is. The result is cut to
    ``limit`` characters, never inside an escape.
    """
    shown, length = [], 0
    for character in text:
        part = _shown(character)
        length += len(part)
        if limit is not None and length > limit:
            break
        shown.append(part)
    return "".join(shown)


def _shown(character: str) -> str:
    category = unicodedata.category(character)
    if category not in _INVISIBLE:
        return character
    point = ord(character)
    if category == "Cc":
        return f"\\x{point:02x}"
    return f"\\u{point:04x}" if point < 0x10000 else f"\\U{point:08x}"


def as_text(value: Any) -> str:
    """A text field: a string, or a number as written; null or missing as nothing."""
    if value is None:
        return ""
    if isinstance(value, bool) or not isinstance(value, (str, int, float)):
        return MALFORMED
    return escape(str(value))


def as_flag(value: Any) -> str:
    """A true-or-false field."""
    return str(value) if isinstance(value, bool) else MALFORMED


def as_count(value: Any) -> str:
    """A whole number. JSON ``true`` and ``3.0`` are not whole numbers."""
    return str(value) if is_count(value) else MALFORMED


def is_count(value: Any) -> bool:
    """Whether ``value`` is a JSON integer (``bool`` is an ``int`` in Python, not in JSON)."""
    return isinstance(value, int) and not isinstance(value, bool)


def is_id(value: Any) -> bool:
    """Whether ``value`` can identify something: a string or a whole number."""
    return isinstance(value, str) or is_count(value)


def as_object(value: Any) -> dict[str, Any]:
    """``value`` if it is a JSON object, else an empty one."""
    return value if isinstance(value, dict) else {}


def objects_in(value: Any) -> list[dict[str, Any]]:
    """The JSON objects in ``value`` if it is a list, else none."""
    return [item for item in value if isinstance(item, dict)] if isinstance(value, list) else []
