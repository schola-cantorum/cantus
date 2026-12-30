"""cantus.tui._text — turn values a server sent into text that is safe to draw.

A string from the server may come from anyone who can reach it: a Tool's name, an argument
key in a recorded run, a refusal's ``detail``. Nothing in it may act on the terminal or on the
TUI, so characters that move the cursor, write the clipboard, reorder or hide text are
replaced by a visible escape. The token of the client, which it can send back, is replaced by
``***`` in the panes of the app, in the ``error`` of a result and in the report of a crash
(:class:`Mask`). Markup is the panes' part: they draw rich ``Text`` and Textual
``Content`` objects, which are not parsed.

An answer can also be so long that drawing it would stop the keys. A pane therefore makes its
text through a :class:`Bounded`, which cuts and leaves out, and remembers that it did.
"""

from __future__ import annotations

import unicodedata
from collections.abc import Callable, Collection, Iterable
from itertools import islice
from typing import Any, TypeVar
from urllib.parse import quote

# Shown in place of a value whose shape is not the expected one.
MALFORMED = "?"

# Stands in place of the client's token, which a server can send back.
MASK = "***"

# Follows a value that was cut, and a list on one line that goes on.
CUT = "…"

# What one pane draws at most; the sizes count characters as shown. Without PANE_LIMIT an answer
# within the size limit can hold the keys for more than a second: measuring the width of text that
# is not all ASCII is slow.
ROW_LIMIT = 1000  # rows of a table, or lines
PANE_LIMIT = 50_000  # the rows or lines of one pane together
VALUE_LIMIT = 500  # one value; scrolling a table sideways takes time by the square of its cells' length
LINE_LIMIT = 80  # a value that many lines can repeat, or that stands above a trace
HEALTH_LIMIT = 24  # a value in Health, which has five lines of 48 columns on a small terminal

Part = TypeVar("Part")

# Unicode categories with no visible glyph of their own: controls (C0, DEL, C1), format
# characters (bidi overrides, zero-width), lone surrogates, line and paragraph separators.
_INVISIBLE = frozenset({"Cc", "Cf", "Cs", "Zl", "Zp"})

# A shorter token is not masked: it could be any word on the screen.
_SHORTEST = 8


class Mask:
    """Puts ``***`` where the token of a client stands. Nothing that prints this object shows the token.

    The spaces that a token begins with do not count. One of fewer than 8 characters is not masked, nor is one that a
    server has split, shortened or encoded in a way of its own.
    """

    __slots__ = ("everywhere", "start")

    def __init__(self, token: str = "") -> None:
        known = token.lstrip()
        if len(known) < _SHORTEST:
            known = ""
        doubled, coded = known.replace("\\", "\\\\"), quote(known, safe="")
        written = {known, doubled, doubled.replace("'", "\\'")}
        written |= {coded, coded.replace(".", "%2E"), quote(known)}
        # The longest first: one form can hold another.
        forms = sorted(filter(None, written), key=len, reverse=True)

        def start(text: str, limit: int) -> str:
            """The first ``limit`` characters of the masked text or some more, or all of it. For a value that is drawn.

            It looks at no more of ``text`` than that needs: a server can send a megabyte that nearly is the token, again
            and again, in a value that many lines repeat.
            """
            if not known:
                return text
            shown: list[str] = []
            size = at = 0
            while at < len(text) and size < limit:
                end = at + limit - size
                hit = text.find(known, at, end + len(known) - 1)
                piece = text[at : end if hit < 0 else hit]
                shown.append(piece)
                size, at = size + len(piece), at + len(piece)
                if hit >= 0:
                    shown.append(MASK)
                    size, at = size + len(MASK), at + len(known)
            return "".join(shown)

        def everywhere(text: str) -> str:
            """The whole text. For a message, which can hold the token as it is, as in a ``repr`` and as in a URL."""
            for form in forms:
                text = text.replace(form, MASK)
            return text

        # Functions, because their ``repr`` shows nothing of what they know.
        self.start: Callable[[str, int], str] = start
        self.everywhere: Callable[[str], str] = everywhere


NO_MASK = Mask()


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

    ``hidden`` counts whole rows, lines or routes; ``cut`` says that a value ended early. A value is masked first,
    then escaped and cut.
    """

    def __init__(self, mask: Mask = NO_MASK) -> None:
        self.mask = mask
        self.hidden = 0
        self.cut = False

    def text(self, value: Any, limit: int | None = VALUE_LIMIT) -> str:
        """:func:`as_text`, cut to ``limit`` characters and then marked with ``…``."""
        if value is None:
            return ""
        if isinstance(value, bool) or not isinstance(value, (str, int, float)):
            return MALFORMED
        text = str(value)
        shown, cut = _escape(self.mask.start(text, len(text) if limit is None else limit + 1), limit)
        if cut:
            self.cut = True
            shown += CUT
        return shown

    def count(self, value: Any, limit: int = VALUE_LIMIT) -> str:
        """A whole number, cut like a text: it can have thousands of digits.

        JSON ``true`` and ``3.0`` are not whole numbers.
        """
        return self.text(value, limit) if is_count(value) else MALFORMED

    def rows(self, rows: Iterable[tuple[str, ...]], total: int) -> list[tuple[str, ...]]:
        """The first of ``total`` rows, each the texts of its cells."""
        fitting = _fitting(islice(rows, ROW_LIMIT), lambda row: sum(map(len, row)), PANE_LIMIT)
        self.hidden = total - len(fitting)
        return fitting

    def lines(self, lines: Iterable[str], total: int) -> str:
        """The first of ``total`` lines, and how many more there are.

        Takes no more from ``lines`` than it needs to know that the next one does not fit.
        """
        fitting = _fitting(islice(lines, ROW_LIMIT), len, PANE_LIMIT, separator=1)
        self.hidden = total - len(fitting)
        if self.hidden:
            fitting.append(f"{CUT} {self.hidden} more not shown")
        return "\n".join(fitting)

    def listed(self, values: Collection[Any], limit: int) -> tuple[str, int]:
        """Whole values in one line, ending in ``, …`` when some are left out, and how many are."""
        fitting = _fitting((self.text(value) for value in values), len, limit, separator=2)
        left_out = len(values) - len(fitting)
        return ", ".join([*fitting, CUT] if left_out else fitting), left_out


def _fitting(
    parts: Iterable[Part], size_of: Callable[[Part], int], limit: int, separator: int = 0
) -> list[Part]:
    """The parts, from the first on, that have ``limit`` characters with their separators.

    The first one is always taken: alone it is over a limit by the ``…`` of its values at most.
    """
    fitting: list[Part] = []
    size = -separator
    for part in parts:
        size += separator + size_of(part)
        if fitting and size > limit:
            break
        fitting.append(part)
    return fitting


def as_flag(value: Any) -> str:
    """A true-or-false field."""
    return str(value) if isinstance(value, bool) else MALFORMED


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
