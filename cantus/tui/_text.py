"""cantus.tui._text — turn values a server sent into text that is safe to draw.

A string from the server may come from anyone who can reach it: a Tool's name, an argument
key in a recorded run, a refusal's ``detail``. Nothing in it may act on the terminal or on the
TUI, so characters that move the cursor, write the clipboard, reorder or hide text are
replaced by a visible escape. Markup is the panes' part: they draw rich ``Text`` and Textual
``Content`` objects, which are not parsed.

An answer can also be so long that drawing it would stop the keys. A pane therefore makes its
text through a :class:`Bounded`, which cuts and leaves out, and remembers that it did.
"""

from __future__ import annotations

import unicodedata
from collections.abc import Iterable
from itertools import islice
from typing import Any

# Shown in place of a value whose shape is not the expected one.
MALFORMED = "?"

# Follows a value that was cut, and a list on one line that goes on.
CUT = "…"

# What one pane draws at most; the sizes count characters as shown. A pane of lines above
# PANE_LIMIT holds the keys for more than a second, if its characters are distinct and wide.
ROW_LIMIT = 1000  # rows of a table, or lines
PANE_LIMIT = 100_000  # a pane of lines
VALUE_LIMIT = 2000  # one value
LINE_LIMIT = 80  # a value that other lines repeat, or that has lines to keep in view below it
HEALTH_LIMIT = 32  # the same in Health, which has five lines of 48 columns on a small terminal

# Unicode categories with no visible glyph of their own: controls (C0, DEL, C1), format
# characters (bidi overrides, zero-width), lone surrogates, line and paragraph separators.
_INVISIBLE = frozenset({"Cc", "Cf", "Cs", "Zl", "Zp"})


def escape(text: str, limit: int | None = None) -> str:
    r"""Show each invisible character of ``text`` as ``\xNN``, ``\uNNNN`` or ``\UNNNNNNNN``.

    A newline is escaped too: a pane draws one value per line, and a value that could start a
    line of its own could pass for another. A backslash stays as it is. The result is cut to
    ``limit`` characters, never inside an escape.
    """
    return _escape(text, limit)[0]


def _escape(text: str, limit: int | None) -> tuple[str, bool]:
    """The escaped text, and whether it was cut."""
    shown: list[str] = []
    length = 0
    for character in text:
        part = _shown(character)
        length += len(part)
        if limit is not None and length > limit:
            return "".join(shown), True
        shown.append(part)
    return "".join(shown), False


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
    return Bounded().text(value, None)


class Bounded:
    """Makes the text of one pane, and keeps what it left out.

    ``hidden`` counts whole rows, lines or routes; ``cut`` says that a value ended early.
    """

    def __init__(self) -> None:
        self.hidden = 0
        self.cut = False

    def text(self, value: Any, limit: int | None = VALUE_LIMIT) -> str:
        """:func:`as_text`, cut to ``limit`` characters."""
        if value is None:
            return ""
        if isinstance(value, bool) or not isinstance(value, (str, int, float)):
            return MALFORMED
        shown, cut = _escape(str(value), limit)
        if cut:
            self.cut = True
            shown += CUT
        return shown

    def rows(self, items: list[Any]) -> list[Any]:
        """The items that become rows of a table."""
        self.hidden = max(0, len(items) - ROW_LIMIT)
        return items[:ROW_LIMIT]

    def lines(self, lines: Iterable[str], total: int) -> str:
        """The first of ``total`` lines, and how many more there are.

        Takes no more from ``lines`` than it needs to know that the next one does not fit.
        """
        fitting = _fitting(islice(lines, ROW_LIMIT), PANE_LIMIT, separator=1)
        self.hidden = total - len(fitting)
        if self.hidden:
            fitting.append(f"{CUT} {self.hidden} more not shown")
        return "\n".join(fitting)

    def listed(self, values: Iterable[Any], limit: int) -> tuple[str, int]:
        """Whole values in one line, separated by commas, and how many of them there are."""
        fitting = _fitting((self.text(value) for value in values), limit, separator=2)
        return ", ".join(fitting), len(fitting)


def _fitting(parts: Iterable[str], limit: int, separator: int) -> list[str]:
    """The parts, from the first on, that have ``limit`` characters with their separators.

    The first one always fits: a value is cut to less than every limit, but for its ``…``.
    """
    fitting: list[str] = []
    size = -separator
    for part in parts:
        size += separator + len(part)
        if fitting and size > limit:
            break
        fitting.append(part)
    return fitting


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
