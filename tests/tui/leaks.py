"""What a crash would show of a secret, for the tests of T-0054.

The secrets are made at random. Rich prints lines of the source around every frame, so a secret that is
written in a test would be found there.
"""

from __future__ import annotations

import base64
import io
import re
import secrets
from dataclasses import dataclass, field
from types import TracebackType
from typing import Any
from urllib.parse import quote

import pytest
from rich.console import Console
from rich.traceback import Traceback

MODES = ["bearer", "api-key"]
ALL_MODES = [*MODES, "none"]
VARIABLES = {"bearer": "CANTUS_SERVE_BEARER_TOKEN", "api-key": "CANTUS_SERVE_API_KEY"}


def _word(start: str) -> str:
    return start + secrets.token_hex(5)


@dataclass(frozen=True)
class Secrets:
    """A token, and a user name with a password that has a ``/``, which httpx can split it at."""

    token: str = field(default_factory=lambda: _word("tok"))
    user: str = field(default_factory=lambda: _word("usr"))
    halves: tuple[str, str] = field(default_factory=lambda: (_word("pwa"), _word("pwb")))

    @property
    def password(self) -> str:
        return "/".join(self.halves)

    @property
    def login(self) -> str:
        """``user:password`` as it belongs into a URL."""
        return f"{self.user}:{quote(self.password, safe='')}"

    def set(self, monkeypatch: pytest.MonkeyPatch) -> Secrets:
        """Put the token into the environment, for both modes."""
        for variable in VARIABLES.values():
            monkeypatch.setenv(variable, self.token)
        return self

    def found(self, output: str) -> set[str]:
        """Which secrets ``output`` has. A box can break one over two lines, so boxes and spaces do not count."""
        text = re.sub(r"[\s\u2500-\u257f]", "", output)
        basic = [base64.b64encode(f"{self.user}:{end}".encode()).decode() for end in (self.password, "")]
        forms = {"token": [self.token], "user": [self.user], "password": list(self.halves), "login": basic}
        return {name for name, words in forms.items() if any(word in text for word in words)}

    def carried_by(self, error: Exception) -> Exception:
        """``error`` with the secrets in its cause and notes; its arguments are up to the caller."""
        error.__cause__ = RuntimeError(self.token, self.user, self.password)
        error.__notes__ = [self.token, self.user, self.password]  # type: ignore[attr-defined]
        return error


def _from_the_client(trace: TracebackType | None) -> TracebackType | None:
    """The frames of the test itself hold the secrets, so a traceback begins at the client's first."""
    while trace is not None and trace.tb_frame.f_globals.get("__name__") != "cantus.tui.client":
        trace = trace.tb_next
    return trace


def shown(error: BaseException) -> str:
    """More than Textual prints of ``error``: every variable uncut, and what hangs on it and on its chain."""
    every: dict[str, Any] = {"locals_max_length": 10**6, "locals_max_string": 10**6, "max_frames": 0}
    console = Console(file=io.StringIO(), width=10_000)
    trace = _from_the_client(error.__traceback__)
    console.print(Traceback.from_exception(type(error), error, trace, show_locals=True, **every))
    text = console.file.getvalue()  # type: ignore[attr-defined]
    return text + "".join(repr((one.args, vars(one))) for one in linked(error))


def linked(error: BaseException) -> list[BaseException]:
    """``error``, the exceptions that it is chained to, and the members of each that is a group."""
    found: list[BaseException] = []
    todo: list[BaseException | None] = [error]
    while todo:
        one = todo.pop()
        if one is not None and all(one is not other for other in found):
            found.append(one)
            todo += [one.__cause__, one.__context__, *getattr(one, "exceptions", ())]
    return found
