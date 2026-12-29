"""cantus.tui._crash — what the app prints when it crashes: a traceback without variables.

Textual's own report shows the variables of every frame, and those can hold the token, the login of the URL and
what a server sent. ``CantusTUI`` makes this one in its place. The method that Textual calls for it is private, so
a later Textual may stop calling it: then :class:`LastWords`, where Textual prints at the end, prints
:data:`LEFT_OUT` in place of Textual's report.
"""

from __future__ import annotations

import re
import sys
from contextlib import suppress
from typing import Any

import rich
from rich.console import Console
from rich.segment import Segments
from rich.traceback import Traceback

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


def report(console: Console) -> Segments | str:
    """The report of the exception that is being handled, as it will be printed; :data:`LEFT_OUT` if there can be none.

    It is drawn here and not at the end, where a failure would leave the app without any.
    """
    with suppress(Exception):
        kind, error, frames = sys.exc_info()
        assert kind is not None and error is not None
        trace = Traceback.extract(kind, error, frames, show_locals=False)
        if kind.__module__.startswith("textual.") and hasattr(error, "__rich__"):
            trace.stacks[0].exc_value = _drawing(error)
        shown = Traceback(trace, width=None, suppress=[rich])
        return Segments(list(console.render(shown, console.options)))
    return LEFT_OUT


def _drawing(error: BaseException) -> str:
    """What one of Textual's errors draws of itself, as text without boxes.

    Only that says where a mistake in the CSS of a subclass is: the message can be the address of an object.
    """
    wide = Console(width=1000, color_system=None, legacy_windows=False)
    with wide.capture() as drawn:
        wide.print(error)
    lines = (re.sub(r"[\u2500-\u257f]", "", line).strip() for line in drawn.get().splitlines())
    return "\n".join(line for line in lines if line)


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
