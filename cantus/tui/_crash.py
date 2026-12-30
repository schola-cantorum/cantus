"""cantus.tui._crash — what the app prints when it crashes: a traceback without variables.

Textual's own report shows the variables of every frame, and those can hold the token, the login of the URL and
what a server sent. ``CantusTUI`` makes this one in its place. A message can hold the token too, and a megabyte: it is
masked, escaped, cut and printed without colours. The method that Textual calls for it is private, so
a later Textual may stop calling it: then :class:`LastWords`, where Textual prints at the end, prints
:data:`LEFT_OUT` in place of Textual's report.
"""

from __future__ import annotations

import os
import re
import sys
from collections.abc import Iterator
from contextlib import contextmanager, suppress
from typing import Any

import rich
from rich.console import Console
from rich.segment import Segments
from rich.text import Text
from rich.traceback import Trace, Traceback
from textual.css.stylesheet import StylesheetParseError
from textual.css.tokenizer import TokenError

from cantus.tui._text import CUT, LINE_LIMIT, NO_MASK, VALUE_LIMIT, Mask, _escape

# The most characters of one message, and of all notes of an exception together; then of all messages of a report. What
# comes after that has LINE_LIMIT each. No key works while a report is made.
MESSAGE_LIMIT = 10_000
REPORT_LIMIT = 50_000

_MISTAKES = 10  # in CSS, that are listed
_TAGS = re.compile(r"\[/?[bi]?\]")  # of markup, in what Textual says about them

LEFT_OUT = "cantus tui: error: the app crashed, and the report was left out because it could show the token"

# Textual's note below a report, in markup. The rest of it names a command that shows the other reports.
_NOTE = re.compile(r"\s*\S*NOTE:\S* ((?:\d+ of )?\d+ errors shown(?: above)?)\.")


def _for_textual() -> bool:
    """Whether Textual wants something printed for itself: it called the console, not a program.

    A callback and the function of a thread worker are called by Textual too, but for the program that asked for it.
    Rich's own frames in between do not count: some methods of a console print through another one.
    """
    frame = sys._getframe(2)
    while frame.f_back is not None and str(frame.f_globals.get("__name__")).split(".")[0] == "rich":
        frame = frame.f_back
    module = str(frame.f_globals.get("__name__"))
    return module.split(".")[0] == "textual" and module not in ("textual._callback", "textual.worker")


def report(console: Console, mask: Mask = NO_MASK) -> Segments | str:
    """The report of the exception that is being handled, as it will be printed; :data:`LEFT_OUT` if there can be none.

    ``mask`` hides the token of the client in every message. The names of files and types and the lines of source stay.

    It is drawn here and not at the end, where a failure would leave the app without any.
    """
    with suppress(Exception):
        kind, error, frames = sys.exc_info()
        assert kind is not None and error is not None
        with _chain(error) as chain:
            trace = Traceback.extract(kind, error, frames, show_locals=False)
        for stack, one in zip(trace.stacks, chain, strict=False):  # Rich follows nobody behind a group
            if isinstance(one, (TokenError, StylesheetParseError)):
                stack.exc_value = _css(one, mask)
        _Cleaner(mask).clean(trace)
        shown = Traceback(trace, width=None, suppress=[rich])
        return Segments(list(console.render(shown, console.options)))
    return LEFT_OUT


@contextmanager
def _chain(error: BaseException) -> Iterator[list[BaseException]]:
    """The exceptions that Rich follows from this one, in the order of its stacks.

    When a link leads back to one of them, it is missing until the end of this block, or Rich would follow it for ever.
    Whoever looks at the exceptions meanwhile, another thread or the ``__str__`` of one, does not see it either.
    """
    chain, seen = [error], {id(error)}
    while True:
        at = chain[-1]
        if at.__cause__ is not None and at.__cause__ is not at:
            link, following = "__cause__", at.__cause__
        elif at.__context__ is not None and not at.__suppress_context__:
            link, following = "__context__", at.__context__
        else:
            yield chain
            return
        if id(following) in seen:
            break
        chain.append(following)
        seen.add(id(following))
    change = BaseException.__setattr__  # the class of the exception can refuse
    suppressed = at.__suppress_context__
    try:
        change(at, link, None)
        change(at, "__suppress_context__", True)
        yield chain
    finally:
        change(at, link, following)
        change(at, "__suppress_context__", suppressed)


class _Plain(Text):
    """A message as Rich shall print it: without colours. Looking for them can take very long, for a short text too.

    Rich takes this where it expects a string. When a later one no longer does, there are colours again or no report.
    """

    def copy(self) -> _Plain:
        return _Plain(self.plain, no_wrap=self.no_wrap)

    def highlight_regex(self, *_: Any, **__: Any) -> int:
        return 0

    def rstrip(self) -> _Plain:  # type: ignore[override]
        """Rich does this to the line of a ``SyntaxError``, which it takes for a string."""
        return self


def _clean(message: object, mask: Mask, limit: int) -> str:
    """``message`` masked, then escaped as on the screen, then cut to ``limit`` characters and marked with ``…``.

    Line breaks stay, and a tab becomes spaces.
    """
    shown: list[str] = []
    left = limit
    for line in mask.everywhere(str(message))[: limit + 1].expandtabs().split("\n"):
        if shown:  # the line break in front
            if left == 0:
                return "\n".join(shown) + CUT
            left -= 1
        part, cut = _escape(line, left)
        shown.append(part)
        left -= len(part)
        if cut:
            return "\n".join(shown) + CUT
    return "\n".join(shown)


class _Cleaner:
    """Cleans every message of one report, the outermost exception first."""

    def __init__(self, mask: Mask) -> None:
        self.mask, self.left = mask, REPORT_LIMIT

    def text(self, message: object, limit: int = MESSAGE_LIMIT) -> _Plain:
        limit = min(limit, max(self.left, LINE_LIMIT))
        shown = _clean(message, self.mask, limit)
        self.left -= min(len(shown), limit)  # the ``…`` does not count
        return _Plain(shown)

    def clean(self, trace: Trace) -> None:
        """Every place of a report where a message stands. Rich's types say ``str`` there."""
        theirs: object = None
        for stack in trace.stacks:
            if (wrong := stack.syntax_error) is None:
                stack.exc_value = self.text(stack.exc_value)  # type: ignore[assignment]
            else:
                # The arrow stands under the character with that number, counted from 1.
                line = _clean(wrong.line.rstrip(), self.mask, VALUE_LIMIT)
                before = _clean(wrong.line[: max(0, wrong.offset - 1)], self.mask, VALUE_LIMIT)
                wrong.offset = len(os.path.commonprefix([line, before])) + 1
                wrong.line, wrong.msg = _Plain(line), self.text(wrong.msg)  # type: ignore[assignment]
            if stack.notes is theirs:  # Rich hands the notes of the first exception to those that led to it as well
                stack.notes = []
            theirs = stack.notes or theirs
            notes: list[Any] = []
            left = MESSAGE_LIMIT
            for note in stack.notes:
                if left <= 0:
                    notes.append(_Plain(CUT))
                    break
                notes.append(self.text(note, left))
                left -= len(notes[-1]) + 1  # its line break: there can be any number of empty ones
            stack.notes = notes
            for member in stack.exceptions:
                self.clean(member)


def _css(error: TokenError | StylesheetParseError, mask: Mask) -> str:
    """Where the mistakes in CSS are and what is wrong, in three lines each; whole ones only, and ten at most.

    Textual's drawing of them has no limit, and cuts lines before the token could be masked. The message of such an
    exception can be the address of an object.
    """
    if isinstance(error, TokenError):
        found = [(error.read_from, error.start, str(error), error.code)]
    else:
        found = []
        # Each once: a rule with two selectors has the same mistake twice.
        for token, message in dict.fromkeys(one for rule in error.errors.rules for one in rule.errors):
            at = token.referenced_by or token  # a mistake in a variable is told where that is used
            found.append((token.read_from, (at.location[0] + 1, at.location[1] + 1), str(message), at.code))
    shown, whole = "", 0
    for (path, variable), (line, column), message, code in found[:_MISTAKES]:
        place = f"{path} in {variable}" if path and variable else path or variable or "<unknown>"
        # Masked with the tags of markup and again without them: one can stand inside the token.
        said = _TAGS.sub("", mask.everywhere(message))
        lines = [f"{_clean(place, mask, VALUE_LIMIT)}:{line}:{column}", _clean(said, mask, VALUE_LIMIT)]
        source = [one.strip() for one in code.splitlines()]
        # When something is missing at the end, Textual names the line behind the last one.
        wrong = "".join(source[line - 1 : line]) or next(filter(None, reversed(source)), "")
        lines.append(_clean(wrong, mask, VALUE_LIMIT))
        mistake = "\n" + "\n".join(lines)
        if len(shown) + len(mistake) > MESSAGE_LIMIT - LINE_LIMIT:  # which leaves room for the last line
            break
        shown += mistake
        whole += 1
    return shown if whole == len(found) else f"{shown}\nand {len(found) - whole} more"


class LastWords(Console):
    """The ``error_console`` of the app. When Textual prints here, only what is in ``allowed`` comes out, and its note.

    That is told by identity: a drawing that Textual made can hold variables and cannot be told by its type. What a
    program prints here itself is printed as with any console.
    """

    def __init__(self) -> None:
        super().__init__(markup=False, highlight=False, stderr=True)  # as Textual's
        self.allowed: list[object] = []

    def print(self, *objects: Any, **options: Any) -> None:
        if not _for_textual():
            super().print(*objects, **options)
            return
        with suppress(Exception):  # stderr may be full or closed; the exit status has to arrive
            for one in objects:
                note = _NOTE.match(one) if isinstance(one, str) else None
                if any(one is mine for mine in self.allowed):
                    super().print(one, soft_wrap=one is LEFT_OUT)
                elif note:
                    super().print(f"\nNOTE: {note[1]}.", soft_wrap=True)
                else:
                    super().print(LEFT_OUT, soft_wrap=True)

    def log(self, *objects: Any, **options: Any) -> None:
        """It can show variables too, and does not go through :meth:`print`."""
        if not _for_textual():
            super().log(*objects, **{**options, "_stack_offset": options.get("_stack_offset", 1) + 1})
            return
        with suppress(Exception):
            super().print(LEFT_OUT, soft_wrap=True)

    def on_broken_pipe(self) -> None:
        """Nobody reads stderr any more. Rich would raise ``SystemExit`` and close stdout too."""
        self.quiet = True
