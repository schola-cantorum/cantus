"""What `CantusTUI` prints when it crashes: a report of its own, without variables (T-0085).

The numbers are the rows of ``.proj.specs/0006-token-recipient/reports/T-0085/test-plan.md``. Every case runs in a process
of its own. What fails has the canary, a random word, in a local variable; it is in no source line, so where it is
printed, variables are. The places inside the client are in ``test_crash.py``.
"""

from __future__ import annotations

import io
import os
import re
import secrets
import signal
import subprocess
import sys
import threading
import time
from collections.abc import Callable, Iterator
from concurrent.futures import Future, ThreadPoolExecutor
from dataclasses import dataclass
from pathlib import Path
from typing import Any

import pytest

pytest.importorskip("textual")

from rich.console import Console
from rich.segment import Segments
from rich.text import Text
from rich.traceback import Traceback
from textual.app import App
from textual.css.stylesheet import Stylesheet, StylesheetParseError
from textual.css.tokenizer import TokenError

from cantus.tui import _crash
from cantus.tui.app import CantusTUI
from cantus.tui.client import IntrospectionClient

ROOT = Path(__file__).resolve().parents[2]
LEFT_OUT = "cantus tui: error: the app crashed, and the report was left out because it could show the token"

PROGRAM = r'''
import asyncio, io, os, sys
from rich.console import Console
from functools import partial
from rich.segment import Segments
from rich.text import Text
from rich.traceback import Traceback
from textual.app import App
from textual.widgets import Static
from cantus.tui.app import CantusTUI
from cantus.tui.client import FetchResult

what, where, *more = sys.argv[1:]

class Client:
    async def snapshot(self):
        return FetchResult(ok=True, data={"sessions": [{"id": "r0", "status": "completed"}]}, status=200)
    health = snapshot
    async def workflow(self, run_id):
        return FetchResult(ok=True, data={"steps": []}, status=200)
    async def aclose(self):
        pass

class Drawn(Exception):
    def __rich__(self):
        return "THE DRAWING " + str(self.args[0])

class NoText(Exception):
    def __str__(self):
        raise ZeroDivisionError

def fails():
    seen = os.environ["PROBE_CANARY"]
    if what == "drawn":
        raise Drawn("the message")
    if what == "no text":
        raise NoText
    error = ValueError("the message")
    if what == "a circle":
        error.__cause__ = KeyError("the cause")
        error.__cause__.__cause__ = error
    if what == "bad notes":
        error.__notes__ = 5
    raise error

class Client2(Client):
    async def health(self):
        fails()

class Tried(CantusTUI):
    async def _fetch(self):
        if where == "the refresh":
            fails()
        await super()._fetch()
    async def _fetch_trace(self, *args):
        if where == "the trace":
            fails()
        await super()._fetch_trace(*args)
    def compose(self):
        if where == "compose":
            fails()
        yield from super().compose()

given = {} if "url" in more else {"client": Client2() if where == "its client" else Client()}
app = None

def later(call):
    """Have the app do this once it runs."""
    async def soon(pilot):
        await pilot.pause(0.1)
        app.call_later(call)
        await wait(pilot)
    return soon

async def wait(pilot):
    for _ in range(200):
        if app.return_code or not app.is_running:
            return
        await asyncio.sleep(0.05)
    os.write(1, b"still running\n")
    app.exit(return_code=9)

act = wait
if where == "the app":
    act = later(fails)
if "textual" in more:  # the control: as if we had no report
    for name in ("_fatal_error", "panic"):
        setattr(Tried, name, getattr(App, name))
if "gone" in more:  # our method is there, but Textual calls its own
    CantusTUI._fatal_error = App._fatal_error
if "past" in more:
    def own_report(self, error):
        self._return_code = 1
        self._exit_renderables.append(Segments(self.console.render(Traceback(show_locals=True, width=None), self.console.options)))
        self._close_messages_no_wait()
    Tried._handle_exception = own_report
if "extract" in more:
    from cantus.tui import _crash
    class Broken(Traceback):  # only ours: Textual asks Rich too, for its log, before it calls us
        @classmethod
        def extract(cls, *args, **kwargs):
            raise ZeroDivisionError
    _crash.Traceback = Broken
if "exit" in more:
    Tried.exit = lambda self, *args, **kwargs: None
if "plain console" in more or "textual" in more:
    make = Tried.__init__
    def __init__(self, **kwargs):
        make(self, **kwargs)
        self.error_console = Console(stderr=True, markup=False, highlight=False)
    Tried.__init__ = __init__
if "stderr" in more:
    class Full(io.StringIO):
        def write(self, text):
            raise OSError("no room")
    real = App._print_error_renderables
    def late(self):
        sys.stderr = Full() if "full" in more else io.TextIOWrapper(io.BytesIO(), encoding="ascii", errors="strict")
        real(self)
    App._print_error_renderables = late
if what == "panic":
    things = {"a text": "said by a subclass", "a Rich text": Text("said by a subclass"), "own": None}
    def says():
        seen = os.environ["PROBE_CANARY"]
        try:
            raise KeyError("said by a subclass")
        except KeyError:
            app.panic(things[where] or Traceback(show_locals=True))
        if "then crash" in more:
            fails()
    act = later(says)
    async def from_a_thread():  # a coroutine that hands the bare method to Textual, as a thread worker does
        await asyncio.to_thread(app.call_from_thread, app.panic, things[where])
    if "call_later" in more:
        act = later(lambda: app.call_later(app.panic, things[where]))
    if "a timer" in more:
        act = later(lambda: app.set_timer(0.01, partial(app.panic, things[where])))
    if "a thread" in more:
        act = later(lambda: app.run_worker(from_a_thread()))
if what == "a callback prints":
    async def act(pilot):
        await pilot.pause(0.1)
        printing = partial(app.error_console.print, "said by a subclass")
        if where == "a thread worker":
            await app.run_worker(printing, thread=True).wait()
        else:
            app.call_later(printing)
        await pilot.pause(0.1)
        app.exit()
if "own panic" in more:
    class Overrides(Tried):
        def panic(self, *renderables):
            super().panic(*renderables)
    Tried = Overrides
if what == "exit":
    act = later(lambda: app.exit(return_code=3, message={"a text": "said by a subclass"}.get(where) or Text("said by a subclass")))
if what == "two":
    async def both():
        app.run_worker(crash(), exit_on_error=True)
        app.run_worker(crash(), exit_on_error=True)
    async def crash():
        fails()
    act = later(both)
if what == "css":
    kind, where = where.split(" in ")
    bad = {"property": "colour: red;", "value": "color: 12px;", "brace": "color: red; {"}[kind]
    if where == "CSS":
        Tried.CSS = CantusTUI.CSS + "\nTried {\n    " + bad + "\n}\n"
    elif where == "DEFAULT_CSS":
        class Odd(Static):
            DEFAULT_CSS = "Odd {\n    " + bad + "\n}\n"
        async def mounts():
            seen = os.environ["PROBE_CANARY"]
            await app.mount(Odd("x"))
        act = later(mounts)
    else:
        def styles():
            seen = os.environ["PROBE_CANARY"]
            app.set_styles(bad)
        async def in_a_worker():
            styles()
        act = later(styles if where == "set_styles" else lambda: app.run_worker(in_a_worker()))
if what == "leaves":
    def leaves():
        App.exit(app, "a result")
        fails()
    act = later(leaves)
if what == "a pane":
    from cantus.tui.widgets import QueuePane
    def breaks(self, queues):
        raise ValueError(os.environ["PROBE_CANARY"])
    QueuePane.update_queues = breaks
    act = later(lambda: app.exit())
if what == "interrupt":
    act = None
    import signal
    signal.signal(signal.SIGINT, signal.default_int_handler)  # a shell has its background jobs ignore it, and so their children
    Tried.on_ready = lambda self: os.write(1, b"ready\n")  # Textual keeps what is printed while it runs
if what == "direct":
    class Prints(Tried):
        def on_unmount(self):
            show("on_unmount")
    def show(when):
        if when != where:
            return
        seen = os.environ["PROBE_CANARY"]
        app.error_console.print("a text of the program")
        app.error_console.print(Text("a Rich text"))
        try:
            raise KeyError
        except KeyError:
            app.error_console.print(Traceback(show_locals=True))
    Tried = Prints
    async def act(pilot):
        await pilot.pause(0.1)
        show("while it runs")
        app.exit()

if "plain app" in more:
    class Tried(App):
        on_ready = Tried.on_ready
        def __init__(self, **kwargs):
            super().__init__()
app = Tried(url="http://server.invalid/" + os.environ["PROBE_CANARY"], poll_interval=60, **given)
if what == "direct":
    show("before")
try:
    app.run(headless=True, auto_pilot=act)
    print("status", app.return_code, *([app.return_value] if what == "leaves" else []))
except BaseException as exc:
    print("left run():", type(exc).__name__, app.return_code)
if what == "direct":
    show("after")
if "again" in more:
    Tried.on_mount = lambda self: print("mounted again", file=sys.__stdout__)
    app.run(headless=True)
    print("status", app.return_code)
'''


@dataclass
class Ended:
    out: str
    err: str
    canary: str

    @property
    def words(self) -> str:
        """Without boxes and line breaks."""
        return " ".join(re.sub(r"[\u2500-\u257f]", " ", self.err).split())

    def is_a_report(self, *words: str) -> None:
        assert self.out == "status 1\n", self.err[-1500:]
        assert "Traceback" in self.err and self.canary not in self.err and LEFT_OUT not in self.err
        for word in words:
            assert word in self.words

    def is_left_out(self) -> None:
        assert (self.out, self.err.strip()) == ("status 1\n", LEFT_OUT)


def environment(canary: str, **more: str) -> dict[str, str]:
    clean = {k: v for k, v in os.environ.items() if not k.lower().endswith("_proxy") and not k.startswith(("CANTUS_", "TEXTUAL", "FORCE_COLOR", "TTY_"))}
    return {**clean, "PROBE_CANARY": canary, "COLUMNS": "200", **more}


def run(*arguments: str, limit: float = 60, **more: str) -> Ended:
    canary = "c4n" + secrets.token_hex(6)
    done = subprocess.run(
        [sys.executable, "-c", PROGRAM, *arguments],
        cwd=ROOT, capture_output=True, text=True, timeout=limit, env=environment(canary, **more),
    )  # fmt: skip
    return Ended(done.stdout, done.stderr, canary)


Case = tuple[str, ...]


class Cases:
    """Runs a case when a test asks for it, or all at once before; a test takes its own."""

    def __init__(self, pool: ThreadPoolExecutor, before: list[Case]) -> None:
        self.pool, self.runs = pool, dict[Case, "Future[Ended]"]()
        for case in before:
            self.start(case)

    def start(self, case: Case) -> Future[Ended]:
        if case not in self.runs:
            self.runs[case] = self.pool.submit(run, *case)
        return self.runs[case]

    def __call__(self, *case: str) -> Ended:
        return self.start(case).result()


PLACES = ["the app", "the refresh", "the trace"]
UNTOUCHED = [("message", place, how) for place in ("the app", "the trace") for how in ("gone", "past")]
UNMADE = [(what, place, *how) for place in ("the app", "the trace") for what, how in (("message", ("extract",)), ("bad notes", ()))]
CSS = [f"{kind} in {place}" for kind in ("property", "value", "brace") for place in ("CSS", "DEFAULT_CSS", "set_styles", "a worker")]
CALLBACKS = [("panic", "a text", how) for how in ("call_later", "a timer", "a thread")]
SAID = [*CALLBACKS, ("panic", "a text"), ("panic", "a Rich text"), ("panic", "own"), ("exit", "a text"), ("exit", "a Rich text")]
STDERR = [("message", place, "stderr", how) for place in ("the app", "the refresh") for how in ("full", "ascii")]
BY_TEXTUAL = ["call_later", "a thread worker"]
DIRECT = ["before", "while it runs", "on_unmount", "after"]
ALL: list[Case] = [
    *(("message", place) for place in [*PLACES, "compose"]),
    *(("message", place, "textual") for place in [*PLACES, "compose"]),
    ("message", "compose", "url"),
    *UNTOUCHED, *UNMADE, *SAID, *STDERR,
    *(("no text", place) for place in PLACES),
    *(("message", place, "exit") for place in PLACES),
    *(("drawn", place) for place in PLACES), ("drawn", "the app", "own panic"), *(("a callback prints", how) for how in BY_TEXTUAL),
    ("message", "the app", "again"), ("message", "its client"), ("message", "its client", "textual"),
    *(("css", place) for place in CSS),
    ("leaves", "-"), ("two", "both"), ("panic", "a text", "then crash"),
    *(("message", place, "plain console") for place in ("the app", "the trace")),
    *(("direct", when) for when in DIRECT),
]  # fmt: skip


@pytest.fixture(scope="module")
def cases(request: pytest.FixtureRequest) -> Iterator[Cases]:
    whole = sum(item.fspath == request.fspath for item in request.session.items) > 20
    with ThreadPoolExecutor(min(os.cpu_count() or 4, 8)) as pool:
        yield Cases(pool, ALL if whole else [])


@pytest.mark.parametrize("place", [*PLACES, "compose", "its client"])
def test_the_report_has_the_type_the_place_and_no_variable(place: str, cases: Cases) -> None:
    """Rows 9, 15 and 16, for the code of the app with a client of one's own."""
    cases("message", place).is_a_report("ValueError: the message", "in fails")
    control = cases("message", place, "textual")
    assert control.canary in control.err and "in fails" in control.words, "without our report"


def test_a_crash_before_the_app_has_a_client(cases: Cases) -> None:
    """Row 16: the URL has the canary too."""
    cases("message", "compose", "url").is_a_report("ValueError: the message", "in fails")


@pytest.mark.parametrize("case", UNTOUCHED, ids="-".join)
def test_a_report_that_textual_makes_is_left_out(case: Case, cases: Cases) -> None:
    """Row 11."""
    cases(*case).is_left_out()


def test_the_line_in_its_place_is_one_line_at_80_columns() -> None:
    run(*UNTOUCHED[0], COLUMNS="80").is_left_out()


@pytest.mark.parametrize("case", UNMADE, ids="-".join)
def test_a_report_that_cannot_be_made_is_left_out(case: Case, cases: Cases) -> None:
    """Row 12: notes that are no list fail when the report is drawn."""
    cases(*case).is_left_out()


@pytest.mark.parametrize("place", PLACES)
def test_an_exception_that_has_no_text_has_a_report(place: str, cases: Cases) -> None:
    """Row 12: Rich copes with it."""
    cases("no text", place).is_a_report("NoText", "in fails")


@pytest.mark.parametrize("place", PLACES)
def test_a_subclass_that_overrides_exit_still_has_its_report(place: str, cases: Cases) -> None:
    """Row 12b."""
    cases("message", place, "exit").is_a_report("ValueError: the message", "in fails")


@pytest.mark.parametrize("place", PLACES)
def test_an_exception_that_draws_itself_has_our_report(place: str, cases: Cases) -> None:
    """Row 13."""
    ended = cases("drawn", place)
    ended.is_a_report("Drawn: the message", "in fails")
    assert "THE DRAWING" not in ended.err


def test_so_has_one_that_passes_a_panic_of_the_subclass(cases: Cases) -> None:
    """Row 13, stage 6: Textual hands the exception to the subclass, which hands it on."""
    ended = cases("drawn", "the app", "own panic")
    ended.is_a_report("Drawn: the message", "in fails")
    assert "THE DRAWING" not in ended.err


@pytest.mark.parametrize("place", CSS)
def test_a_mistake_in_css_says_what_is_wrong_and_where(place: str, cases: Cases) -> None:
    """Row 14. A mistake in ``set_styles()`` that has no drawing is told by its message."""
    ended = cases("css", place)
    kind, where = place.split(" in ")
    line, column, sentence = {
        "property": ("colour: red;", 5, "Invalid CSS property 'colour'. Did you mean 'color'?"),
        "value": ("color: 12px;", 12, "Invalid value ('12') for the"),
        "brace": ("color: red; {", 17, "(found '{"),
    }[kind]
    ended.is_a_report(sentence)
    if where in ("CSS", "DEFAULT_CSS"):
        ended.is_a_report(f"{'Tried.CSS:8' if where == 'CSS' else 'Odd.DEFAULT_CSS:2'}:{column}", line)
    elif kind == "brace":
        ended.is_a_report("set_styles:1:13", line)
    assert "object at 0x" not in ended.err


@pytest.mark.parametrize("case", SAID, ids="-".join)
def test_what_a_subclass_says_at_the_end_is_printed(case: Case, cases: Cases) -> None:
    """Row 17: a traceback of its own even with its variables."""
    ended = cases(*case)
    assert "said by a subclass" in ended.err and LEFT_OUT not in ended.err
    assert (ended.canary in ended.err) is (case[1] == "own")
    assert ended.out == ("status 3\n" if case[0] == "exit" else "status None\n")


@pytest.mark.parametrize("how", BY_TEXTUAL)
def test_what_a_callback_of_textual_prints_there_is_printed(how: str, cases: Cases) -> None:
    """Row 17b, stage 6: Textual calls the method, but the program has asked for it."""
    ended = cases("a callback prints", how)
    assert (ended.out, ended.err) == ("status 0\n", "said by a subclass\n")


@pytest.mark.parametrize("how", ["print", "print_exception", "log"])
def test_no_method_of_the_console_lets_textual_show_variables(how: str, capsys: pytest.CaptureFixture[str]) -> None:
    """Row 11, stage 7: what a later Textual might call. The same call by a program is let through."""
    source = """
def show(console, canary):
    try:
        raise KeyError
    except KeyError:
        if how == "log":
            console.log("x", log_locals=True)
        elif how == "print":
            console.print(Traceback(show_locals=True))
        else:
            console.print_exception(show_locals=True)
"""
    for module, seen in (("textual.app", False), ("a_program", True)):
        names = {"__name__": module, "how": how, "Traceback": Traceback}
        exec(source, names)  # noqa: S102 - the module of the caller is what counts
        names["show"](_crash.LastWords(), "c4n4ry")
        err = capsys.readouterr().err
        assert ("c4n4ry" in err) is seen and (LEFT_OUT in err) is not seen


@pytest.mark.parametrize("note", ["NOTE: 1 of 2 errors shown: c4n4ry errors shown.", "NOTE: c4n4ry errors shown above."])
def test_only_the_numbers_of_a_note_are_taken(note: str, capsys: pytest.CaptureFixture[str]) -> None:
    """Row 18, stage 7."""
    names = {"__name__": "textual.app"}
    exec("def show(console, note): console.print(note, markup=True)", names)  # noqa: S102
    names["show"](_crash.LastWords(), note)  # type: ignore[operator]
    assert "c4n4ry" not in capsys.readouterr().err


def test_a_panic_without_words_claims_nothing(monkeypatch: pytest.MonkeyPatch) -> None:
    """Row 17, stage 7: what Textual has put in line before stays a stranger."""
    app = CantusTUI()
    monkeypatch.setattr(app, "_exit_renderables", ["of Textual"], raising=False)
    monkeypatch.setattr(app, "_close_messages_no_wait", lambda: None)
    app.panic()
    assert isinstance(app.error_console, _crash.LastWords) and "of Textual" not in app.error_console.allowed


def test_an_exception_that_a_program_shows_is_no_crash(monkeypatch: pytest.MonkeyPatch) -> None:
    """Row 17, review of the fixes: also when the app is ending with a status of its own."""
    app = CantusTUI()
    monkeypatch.setattr(app, "_return_code", 2)
    monkeypatch.setattr(app, "_close_messages_no_wait", lambda: None)
    drawn = type("Drawn", (Exception,), {"__rich__": lambda self: "a drawing"})
    app.panic(drawn())
    [said] = app.error_console.allowed  # type: ignore[attr-defined]
    assert app.return_code == 2 and app._exit_renderables == [said]
    assert isinstance(said, Segments) and "a drawing" in "".join(part.text for part in said.segments)


@pytest.mark.parametrize("more", [{}, {"_stack_offset": 2}])
def test_the_log_of_a_program_names_its_own_line(
    more: dict[str, int], capsys: pytest.CaptureFixture[str], monkeypatch: pytest.MonkeyPatch
) -> None:
    """Row 17b, review of the fixes: or the line of its caller, as Rich does."""
    monkeypatch.setenv("COLUMNS", "200")

    def says() -> None:
        _crash.LastWords().log("x", **more)

    says()  # this line, with the offset
    line = says.__code__.co_firstlineno + (3 if more else 1)
    err = re.sub(r"\x1b\][^\x1b]*\x1b\\|\x1b\[[\d;]*m", "", capsys.readouterr().err)
    assert f"test_crash_report.py:{line}" in err


def test_the_line_in_place_of_a_log_does_not_need_stderr(monkeypatch: pytest.MonkeyPatch) -> None:
    """Row 21, review of the fixes."""

    class Full(io.StringIO):
        def write(self, text: str) -> int:
            raise OSError("no room")

    monkeypatch.setattr(sys, "stderr", Full())
    names = {"__name__": "textual.app"}
    exec("def show(console): console.log('x')", names)  # noqa: S102
    names["show"](_crash.LastWords())  # type: ignore[operator]


def test_an_app_that_has_crashed_does_not_start_again(cases: Cases) -> None:
    """Contract list, 10."""
    ended = cases("message", "the app", "again")
    assert ended.out == "status 1\nstatus 1\n" and ended.err.count("Traceback") == 1


def test_a_result_from_before_the_crash_stays(cases: Cases) -> None:
    """Row 22."""
    ended = cases("leaves", "-")
    assert ended.out == "status 1 a result\n" and "ValueError: the message" in ended.err


@pytest.mark.parametrize("when", DIRECT)
def test_what_a_program_prints_there_itself_is_printed(when: str, cases: Cases) -> None:
    """Row 17b."""
    ended = cases("direct", when)
    assert "a text of the program" in ended.err and "a Rich text" in ended.err
    assert "KeyError" in ended.err and ended.canary in ended.err and LEFT_OUT not in ended.err


def test_more_errors_than_one_are_counted(cases: Cases) -> None:
    """Row 18."""
    two, text = cases("two", "both"), cases("panic", "a text", "then crash")
    two.is_a_report("ValueError: the message", "NOTE: 1 of 2 errors shown.")
    assert "said by a subclass" in text.err and "NOTE: 1 of 2 errors shown." in text.err and text.out == "status 1\n"
    for ended in (two, text):
        assert "textual run" not in ended.err and ended.canary not in ended.err


def test_with_debug_every_report_is_ours() -> None:
    """Row 18."""
    ended = run("two", "both", TEXTUAL="debug")
    ended.is_a_report()
    assert ended.err.count("ValueError: the message") == 2 and "NOTE: 2 errors shown above." in ended.err


@pytest.mark.skipif(sys.platform == "win32", reason="POSIX signals")
def test_an_interrupt_from_outside_ends_as_with_a_plain_app() -> None:
    """Row 19: whatever that is on this Python."""

    def interrupted(*more: str) -> tuple[int, str, str]:
        canary = "c4n" + secrets.token_hex(6)
        program = subprocess.Popen(
            [sys.executable, "-c", PROGRAM, "interrupt", "-", *more],
            cwd=ROOT, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True, env=environment(canary),
        )  # fmt: skip
        limit = threading.Timer(60, program.kill)  # else ``readline()`` could wait for ever
        limit.start()
        try:
            assert program.stdout is not None and program.stdout.readline() == "ready\n"
            time.sleep(0.1)
            program.send_signal(signal.SIGINT)
            out, err = program.communicate(timeout=30)
        finally:
            limit.cancel()
            program.kill()
        assert canary not in err
        return program.returncode, out, err

    ours, theirs = interrupted(), interrupted("plain app")
    assert ours[:2] == theirs[:2] and bool(ours[2]) is bool(theirs[2])


@pytest.mark.parametrize("place", ["the app", "the trace"])
def test_a_plain_console_gets_the_same_report(place: str, cases: Cases) -> None:
    """Row 20."""
    cases("message", place, "plain console").is_a_report("ValueError: the message", "in fails")


@pytest.mark.parametrize("case", STDERR, ids="-".join)
def test_a_stderr_that_takes_nothing_does_not_change_the_end(case: Case, cases: Cases) -> None:
    """Row 21."""
    assert cases(*case).out == "status 1\n"


@pytest.mark.skipif(sys.platform == "win32", reason="POSIX pipes")
def test_a_stderr_that_nobody_reads_any_more_does_not_change_the_end() -> None:
    """Row 21, stage 7: Rich answers a broken pipe with ``SystemExit``.

    That is about ``run()``. Python itself ends with status 120 when it cannot empty stderr at its end, as before.
    """
    ours, theirs = os.pipe()
    os.close(ours)
    try:
        command = [sys.executable, "-c", PROGRAM, "message", "the app"]
        done = subprocess.run(command, cwd=ROOT, stdout=subprocess.PIPE, stderr=theirs, text=True, timeout=60, env=environment("c4n"))  # fmt: skip
    finally:
        os.close(theirs)
    assert done.stdout == "status 1\n"


@pytest.mark.skipif(sys.platform == "win32", reason="POSIX shell")
def test_a_closed_stderr_does_not_change_the_end() -> None:
    """Row 21, a guard."""
    watch = "import faulthandler, os\nos.dup2(1, 50)\nfaulthandler.dump_traceback_later(20, file=50, exit=True)\n"
    command = [sys.executable, "-c", watch + PROGRAM, "message", "the app"]
    done = subprocess.run(["/bin/sh", "-c", 'exec "$@" 2>&-', "sh", *command], cwd=ROOT, stdout=subprocess.PIPE, text=True, timeout=60, env=environment("c4n"))  # fmt: skip
    assert done.stdout == "status 1\n"


def test_the_log_has_the_type_of_a_panes_failure_only(tmp_path: Path) -> None:
    """Row 23."""
    log = tmp_path / "log"
    ended = run("a pane", "-", TEXTUAL_LOG=str(log))
    assert ended.out == "status 0\n", ended.err
    written = log.read_text(encoding="utf-8")
    assert "QueuePane: ValueError" in written and ended.canary not in written


# --- T-0088: what a message may hold and how long it may be -----------------------------------
#
# The numbers are the rows of ``.proj.specs/0006-token-recipient/reports/T-0088/test-plan.md`` from here on. These
# reports are made by the method that Textual calls, of an app that does not run: it has a client, and no ``on_mount``.

GROUPS = sys.version_info >= (3, 11)  # Rich draws no members of a group before
LETTERS = "\u03b1\u03b2\u03b3\u03b4\u03b5\u03b6"  # in no line of source that a report shows
Report = Callable[..., str]


@pytest.fixture
def token(monkeypatch: pytest.MonkeyPatch) -> str:
    made = "t" + secrets.token_hex(12)
    monkeypatch.setenv("CANTUS_SERVE_BEARER_TOKEN", made)
    return made


@pytest.fixture
def report(monkeypatch: pytest.MonkeyPatch) -> Report:
    """Makes the report of an exception; ``known``: whether the client has a token."""

    def made(error: BaseException, width: int = 100, known: bool = True, itself: bool = False) -> str:
        app = CantusTUI(client=IntrospectionClient("http://127.0.0.1:9", auth_mode="bearer" if known else "none"))
        app.console = Console(file=io.StringIO(), width=width, force_terminal=True)
        monkeypatch.setattr(App, "exit", lambda *_: None)
        try:
            if itself:
                raise error from error
            raise error
        except BaseException:
            app._fatal_error()
        [said] = app.error_console.allowed  # type: ignore[attr-defined]
        return said if isinstance(said, str) else "".join(part.text for part in said.segments)  # type: ignore[attr-defined]

    return made


def caused(error: BaseException, cause: BaseException) -> BaseException:
    error.__cause__ = cause
    return error


def in_context(error: BaseException, context: BaseException) -> BaseException:
    error.__context__ = context
    return error


def noted(*notes: str) -> BaseException:
    error = RuntimeError("the message")
    error.__notes__ = list(notes)  # type: ignore[attr-defined]
    return error


def group(*members: BaseException) -> BaseException:
    return ExceptionGroup("the group", members) if GROUPS else RuntimeError("no groups")  # type: ignore[name-defined, no-any-return]  # noqa: F821


def syntax(line: Any, offset: int = 1, message: Any = "the message") -> SyntaxError:
    return SyntaxError(message, ("nowhere.py", 1, offset, line, 1, offset + 1))


def style(text: str) -> BaseException:
    """Textual's error for CSS that it cannot read."""
    try:
        App().set_styles(text)
    except TokenError as exc:
        return exc.with_traceback(None)
    raise AssertionError("no mistake")


def sheet(*values: str, name: str = "Odd.CSS", more: str = "") -> BaseException:
    """Textual's other error, which holds every wrong value of a sheet."""
    styles = Stylesheet()
    styles.add_source(more + "\n".join(f".a {{ color: {value}; }}" for value in values), read_from=("some.py", name))
    try:
        styles.parse()
    except (StylesheetParseError, TokenError) as exc:
        return exc.with_traceback(None)
    raise AssertionError("no mistake")


class DrawsItself(Exception):
    def __rich__(self) -> str:
        return f"THE DRAWING {self.args[0]}"


WHERE: dict[str, Callable[[str], BaseException]] = {
    "message": lambda text: RuntimeError(text),
    "note": lambda text: noted("a note", text),
    "cause": lambda text: caused(RuntimeError("outer"), RuntimeError(text)),
    "context": lambda text: in_context(RuntimeError("outer"), RuntimeError(text)),
    "message of a SyntaxError": lambda text: SyntaxError(text),
    "line of a SyntaxError": lambda text: syntax(text),
    "one that draws itself": lambda text: DrawsItself(text),
    "a style": lambda text: style("color: red; { " + text),
    "a sheet": lambda text: sheet(text + " z"),
}
IN_GROUPS: dict[str, Callable[[str], BaseException]] = {
    "member": lambda text: group(RuntimeError("one"), RuntimeError(text)),
    "member of a member": lambda text: group(group(RuntimeError(text))),
    "line in a member": lambda text: group(syntax(text)),
    "note of a member": lambda text: group(noted(text)),
}
if GROUPS:
    WHERE |= IN_GROUPS


def in_one(said: str) -> str:
    """Without boxes, spaces and line breaks."""
    return re.sub(r"[\s\u2500-\u257f]", "", said)


def pieces(token: str, said: str) -> list[str]:
    """What is left of the token, also over two lines of a box."""
    text = in_one(said)
    return [token[at : at + 6] for at in range(len(token) - 5) if token[at : at + 6] in text]


@pytest.mark.parametrize("where", WHERE)
def test_a_report_has_the_mask_and_no_piece_of_the_token(where: str, token: str, report: Report) -> None:
    """Row 12."""
    said = report(WHERE[where](f"a {token} b"))
    assert "***" in said and not pieces(token, said) and LEFT_OUT not in said and "THE DRAWING" not in said
    # The control of AC-06: a client that has no token hides nothing.
    assert token in in_one(report(WHERE[where](f"a {token} b"), known=False))


@pytest.mark.parametrize("before", [0, 9, 40])
def test_the_arrow_of_a_syntax_error_stays_under_its_character(before: int, token: str, report: Report) -> None:
    """Row 12: the mask is shorter than the token."""
    line = "x" * before + f" {token} \u03b1 y"
    said = report(syntax(line, line.index("\u03b1") + 1), width=200).splitlines()
    [at] = [number for number, text in enumerate(said) if "\u03b1" in text]
    assert said[at].index("\u03b1") == said[at + 1].index("\u25b2") and "***" in said[at]


def test_a_message_is_escaped_as_on_the_screen(token: str, report: Report) -> None:
    """Row 12: a sequence for the terminal around the token and in it, where the pieces show; line breaks and tabs."""
    said = report(caused(noted(f"\x1b[31m{token}\x07"), RuntimeError(f"{token[:9]}\x1b[0m{token[9:]}\none\n\ntwo\tthree")))
    lines = [line.rstrip() for line in said.splitlines()]
    assert "[NOTE] \\x1b[31m***\\x07" in lines and f"RuntimeError: {token[:9]}\\x1b[0m{token[9:]}" in lines
    at = lines.index("one")
    assert lines[at : at + 3] == ["one", "", "two     three"] and "\x1b" not in said and "\x07" not in said


@pytest.mark.parametrize("known", ["Traceback", "dashboard", "on_mount"])
def test_the_words_of_a_report_are_not_masked(known: str, report: Report, tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    """Row 13: file names, names of functions and lines of source stay. In a message the word is masked."""
    monkeypatch.setenv("CANTUS_SERVE_BEARER_TOKEN", known)
    file = tmp_path / "dashboard.py"
    file.write_text("def on_mount():\n    # Traceback dashboard\n    raise RuntimeError(why)\n", encoding="utf-8")
    names: dict[str, Any] = {"why": f"<{known}>"}
    exec(compile(file.read_text(encoding="utf-8"), str(file), "exec"), names)  # noqa: S102
    with pytest.raises(RuntimeError) as caught:
        names["on_mount"]()
    said = report(caught.value, width=300)
    assert "RuntimeError: <***>" in said and f"<{known}>" not in said
    assert "Traceback (most recent call last)" in said and "dashboard.py:3 in on_mount" in said and "# Traceback dashboard" in said


COLOURED: dict[str, Callable[[str], BaseException]] = {
    name: make for name, make in WHERE.items() if name in ("message", "note", "cause", "message of a SyntaxError", "line of a SyntaxError", "a style", "member", "line in a member")
}


@pytest.mark.parametrize("where", COLOURED)
def test_rich_does_not_look_for_colours_in_a_message(where: str, report: Report, monkeypatch: pytest.MonkeyPatch) -> None:
    """Row 14: that can take very long for a short text. In the rest of the report it does look."""
    looked, real = [], Text.highlight_regex

    def highlight_regex(self: Text, *args: Any, **more: Any) -> int:
        looked.append(self.plain)
        return real(self, *args, **more)

    monkeypatch.setattr(Text, "highlight_regex", highlight_regex)
    assert "\u03b1 123" in report(COLOURED[where]("\u03b1 123"))
    assert looked and not [text for text in looked if "\u03b1" in text or "the message" in text]


@pytest.mark.parametrize(
    ("message", "letters", "cut"),
    [
        ("\u03b1" * 10_000, 10_000, False),
        ("\u03b1" * 10_001, 10_000, True),
        ("\u03b1\n" * 5000, 5000, False),
        ("\u03b1\n" * 5000 + "\u03b1", 5000, True),
        ("\u03b1" * 10_000 + "\n", 10_000, True),
        ("\u03b1" * 9998 + "\x1b" * 9, 9998, True),
        ("\u03b1" * 9996 + "\x1b", 9996, False),
    ],
    ids=["10,000", "10,001", "lines", "one more", "a last line break", "in an escape", "an escape that fits"],
)
def test_a_message_has_10000_characters_at_most(message: str, letters: int, cut: bool, report: Report) -> None:
    """Row 14: an escape is whole or left out."""
    said = report(RuntimeError(message))
    assert said.count("\u03b1") == letters and said.count("\u2026") == cut
    assert said.count("\\x1b") == (message.count("\x1b") if not cut else 0) and "\\x1" not in said.replace("\\x1b", "")


def test_the_notes_of_an_exception_have_10000_characters_together(report: Report) -> None:
    """Row 14: also with a short second one, and with ten thousand. Their line breaks stay."""
    said = report(noted("\u03b1" * 9998, "\u03b2" * 200, "\u03b3"))
    assert said.count("\u03b1") == 9998 and 0 < said.count("\u03b2") <= 2 and "\u03b3" not in said and "\u2026" in said
    said = report(noted(*["\u03b1" * 100] * 10_000))
    assert 9000 < said.count("\u03b1") <= 10_000 and said.count("[NOTE]") < 200 and "\u2026" in said
    lines = [line.rstrip() for line in report(noted("first\n\n    more", "second")).splitlines()]
    assert lines[-4:] == ["[NOTE] first", "", "    more", "[NOTE] second"]


def test_empty_notes_count_too(report: Report) -> None:
    """Stage 6, F-05, and stage 7, C-02: a list of a server can have hundreds of thousands of empty texts."""
    said = report(noted(*[""] * 300_000))
    assert 9000 < said.count("[NOTE]") <= 10_001 and "\u2026" in said


def test_the_notes_of_the_first_exception_are_drawn_once_and_leave_room_for_the_others(report: Report) -> None:
    """Stage 6, F-06: Rich shows them again under each error that led to it, and they used up the limit of the report."""
    error: BaseException = RuntimeError("\u03b2" * 9000)
    for _ in range(5):
        error = caused(RuntimeError("between"), error)
    error.__notes__ = ["\u03b1" * 10_000]  # type: ignore[attr-defined]
    said = report(error)
    assert (said.count("\u03b1"), said.count("\u03b2")) == (10_000, 9000)


def test_what_comes_after_50000_characters_has_80_for_each_message(report: Report) -> None:
    """Row 14: the outermost come first. Without the limit many long messages would add up."""
    error: BaseException | None = None
    for letter in reversed(LETTERS):
        one = RuntimeError(letter * 20_000)
        error = one if error is None else caused(one, error)
    assert error is not None
    said = report(error)
    assert [said.count(letter) for letter in LETTERS] == [10_000] * 5 + [80] and said.count("\u2026") == 6


@pytest.mark.parametrize("offset", [3, 450, 5000])
def test_the_line_of_a_syntax_error_has_500_characters(offset: int, report: Report) -> None:
    """Row 14: with the arrow behind the cut too."""
    said = report(syntax("\u03b1" * (offset - 1) + "\u03b2" + "\u03b1" * 10_000, offset), width=700).splitlines()
    [at] = [number for number, text in enumerate(said) if "\u03b1" in text]
    assert len(re.findall("[\u03b1\u03b2]", said[at])) == 500 and "\u03b1\u2026" in said[at]
    assert said[at + 1].index("\u25b2") - said[at].index("\u03b1") == min(offset - 1, 501)


@pytest.mark.parametrize("where", ["message", "note", "message of a SyntaxError", "line of a SyntaxError", "a style", "a sheet"])
def test_the_token_across_a_cut_leaves_no_piece(where: str, token: str, report: Report) -> None:
    """Rows 14 and 18: at every third distance around the limits, also on a narrow terminal."""
    limits = [500] if "line" in where or "a s" in where else [500, 10_000]
    for before in [at for limit in limits for at in range(limit - 60, limit + 5, 3)]:
        for width in (80, 1000):
            said = report(WHERE[where]("x" * before + token + "y" * 50), width=width)
            assert LEFT_OUT not in said and not pieces(token, said), (before, width)


SHAPES = {
    "<": "<", "letters": "a", "digits": "1", "line breaks": "\n", "tabs": "\t", "quotes": "'", "words": "ab ",
    "escapes": "\x1b", "wide": "\u754c", "combining": "e\u0301", "emoji": "\U0001f469\u200d\U0001f4bb", "a URL": "a.", "markup": "[b]", "a path": "/a",
}  # fmt: skip


def in_time(report: Report, error: BaseException, where: str) -> str:
    """The report, if one of three tries takes less than 2 s of the processor: a crowded computer slows that too."""
    took = []
    for _ in range(3):
        begun = time.process_time()
        said = report(error)
        took.append(time.process_time() - begun)
        if took[-1] < 2:
            return said
        if took[-1] > 10:
            break
    pytest.fail(f"the report is slow, {where}: {took}", pytrace=False)


@pytest.mark.parametrize("shape", [*SHAPES, "the token"])
def test_no_text_makes_a_report_slow(shape: str, token: str, report: Report) -> None:
    """Row 14: 1 MB of it. Seconds of the processor, on Linux and macOS with Python 3.10 to 3.15; most take less than 0.2.
    It is not run on Windows."""
    part = SHAPES.get(shape, token)
    text = ("http://" if shape == "a URL" else "") + part * (1_000_000 // len(part))
    makes = {name: WHERE[name] for name in ("message", "message of a SyntaxError", "line of a SyntaxError")}
    # CSS of 1 MB takes Textual itself long to read.
    makes |= {"notes": lambda text: noted(text, text, text), "a style": lambda text: WHERE["a style"](text[:200_000])}
    for name, make in makes.items():
        said = in_time(report, make(text), name)
        assert LEFT_OUT not in said and token not in said, name


# --- a circle (row 15) ---

CIRCLES = r'''
import io, sys
from rich.console import Console
from cantus.tui import _crash
which, link = sys.argv[1:]
def drawn(error):
    try:
        raise error
    except BaseException:
        made = _crash.report(Console(file=io.StringIO(), width=100))
    return made if isinstance(made, str) else "".join(part.text for part in made.segments)
class Refuses(RuntimeError):
    def __setattr__(self, name, value):
        raise AttributeError(name)
def links(errors):
    return [(id(e.__cause__), id(e.__context__), e.__suppress_context__) for e in errors]
names = ["first one", "second one", "third one"]
errors = [(Refuses if which == "refuses" else RuntimeError)(name) for name in names]
def join(error, other):
    BaseException.__setattr__(error, "__" + link + "__", other)
if which == "two":
    errors.pop()
if which == "behind the first":
    join(errors[0], errors[1]); join(errors[1], errors[2]); join(errors[2], errors[1])
elif which == "a group":
    del errors[2]
    join(errors[0], errors[1]); join(errors[1], errors[0])
else:
    for number, error in enumerate(errors):
        join(error, errors[(number + 1) % len(errors)])
if which == "not suppressed":
    for error in errors:
        BaseException.__setattr__(error, "__suppress_context__", False)
if which == "fails":
    real = _crash.Traceback.extract
    def extract(*args, **more):
        real(*args, **more)
        raise ZeroDivisionError
    _crash.Traceback.extract = extract
before = links(errors)
said = drawn(ExceptionGroup("the group", errors) if which == "a group" else errors[0])
print([said.count(": " + str(error)) for error in errors], links(errors) == before, said == _crash.LEFT_OUT)
'''


@pytest.mark.parametrize("link", ["cause", "context"])
@pytest.mark.parametrize("which", ["two", "three", "behind the first", "refuses", "not suppressed", "fails", "a group"])
def test_exceptions_that_lead_back_to_themselves_are_drawn_once(which: str, link: str) -> None:
    """Row 15: and they are as before, also when the report fails. The members of a group are a guard."""
    if which == "a group" and not GROUPS:
        pytest.skip("Rich draws no members")
    try:
        done = subprocess.run([sys.executable, "-c", CIRCLES, which, link], cwd=ROOT, capture_output=True, text=True, timeout=30)
    except subprocess.TimeoutExpired:
        pytest.fail("the report has no end", pytrace=False)
    number = 2 if which in ("two", "a group") else 3
    assert done.stdout.strip() == f"{[int(which != 'fails')] * number} True {which == 'fails'}", done.stderr[-800:]


@pytest.mark.parametrize("place", ["the app", "compose"])
def test_a_circle_in_the_running_app_has_its_report(place: str) -> None:
    """Row 15. Not in a worker: Textual itself follows the links there, before it calls the app."""
    try:
        run("a circle", place, limit=20).is_a_report("ValueError: the message", "KeyError: 'the cause'", "in fails")
    except subprocess.TimeoutExpired:
        pytest.fail("the app has no end", pytrace=False)


def test_a_chain_without_a_circle_is_whole(report: Report) -> None:
    """Row 15: with ``raise e from e``, which Rich handles, as a guard."""
    error: BaseException = RuntimeError("number 0.")
    for number in range(1, 40):
        error = (caused if number % 2 else in_context)(RuntimeError(f"number {number}."), error)
    said = report(error)
    assert all(said.count(f": number {number}.") == 1 for number in range(40))
    assert report(RuntimeError("alone"), itself=True).count(": alone") == 1


# --- three guards of T-0085 (row 16) ---


def test_every_word_of_a_panic_is_printed(monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]) -> None:
    """Where Textual prints more than the first one."""
    app = CantusTUI()
    app.features = frozenset({"debug"})
    monkeypatch.setattr(app, "_close_messages_no_wait", lambda: None)
    app.panic("the first", "the second", "the third")
    app._print_error_renderables()
    err = capsys.readouterr().err
    assert all(word in err for word in ("the first", "the second", "the third")) and LEFT_OUT not in err


def test_brackets_in_a_message_at_the_end_are_printed_as_they_are(capsys: pytest.CaptureFixture[str]) -> None:
    app = CantusTUI()
    app.exit(message="a [bold]message[/bold] of a [program]")
    app._print_error_renderables()
    assert "a [bold]message[/bold] of a [program]" in capsys.readouterr().err


def test_the_terminal_rings_at_a_crash(report: Report, monkeypatch: pytest.MonkeyPatch) -> None:
    rung = []
    monkeypatch.setattr(CantusTUI, "bell", lambda self: rung.append(self))
    report(RuntimeError("the message"))
    assert len(rung) == 1


# --- mistakes in CSS (row 18) and a SyntaxError without words (row 19) ---


def mistakes(said: str, name: str = "Odd.CSS") -> list[str]:
    lines = [line.strip() for line in said.splitlines()]
    return lines[next(at for at, line in enumerate(lines) if name in line) :]


def test_a_mistake_in_css_has_three_lines(report: Report) -> None:
    """Row 18: the place, what is wrong, and the line."""
    [place, sentence, code] = mistakes(report(sheet("12px"), width=300))
    assert (place, code) == ("some.py in Odd.CSS:1:13", ".a { color: 12px; }")
    assert sentence.startswith("Invalid value ('12')") and "[" not in sentence
    said = report(style("color: red; {"), width=300)
    assert "object at 0x" not in said and said.rstrip().splitlines()[-1].strip() == "color: red; {"


@pytest.mark.parametrize(("end", "at"), [("", "3:1"), ("    ", "4:1"), ("\n\n", "5:1"), ("/* a */\r/* b */\r", "5:1")], ids=["", "indented quotes", "empty lines", "a line break of another kind"])
def test_a_brace_that_is_missing_at_the_end_shows_the_last_line(end: str, at: str, report: Report) -> None:
    """Stage 6, F-03 and E-01: Textual names the line behind the last one, and that is often blank."""
    [place, sentence, code] = mistakes(report(sheet(more="Screen {\n  color: red;\n" + end), width=300))
    assert (place, code) == (f"some.py in Odd.CSS:{at}", "/* b */" if "*" in end else "color: red;") and "forget a '}'" in sentence


def test_a_mistake_in_a_variable_names_the_place_that_uses_it(report: Report) -> None:
    """Row 18."""
    [place, _, code] = mistakes(report(sheet("$odd", more="$odd: 12px;\n"), width=300))
    assert (place, code) == ("some.py in Odd.CSS:2:13", ".a { color: $odd; }")


@pytest.mark.parametrize(("number", "pad"), [(10, 0), (11, 0), (11, 480), (300, 480), (3, 480)])
def test_ten_whole_mistakes_are_listed_and_the_others_counted(number: int, pad: int, report: Report) -> None:
    """Row 18."""
    lines = mistakes(report(sheet(*(f"{'x' * pad}{at}q" for at in range(number))), width=2000))
    places = [line for line in lines if "Odd.CSS:" in line]
    whole = len(places)
    assert (whole == min(number, 10)) if not pad or number < 10 else (1 < whole < 10)
    assert lines[3 * whole :] == ([f"and {number - whole} more"] if number > whole else [])
    for at in range(whole):
        place, sentence, code = lines[3 * at : 3 * at + 3]
        assert place == f"some.py in Odd.CSS:{at + 1}:13" and sentence.startswith("Invalid value")
        assert code.startswith(".a { color: x" if pad else f".a {{ color: {at}q; }}")


@pytest.mark.parametrize("link", [caused, in_context])
def test_a_mistake_in_css_that_led_to_another_error_is_told_too(link: Any, report: Report) -> None:
    """Row 18: its message would be the address of an object."""
    said = report(link(RuntimeError("outer"), sheet("12px")), width=300)
    assert "some.py in Odd.CSS:1:13" in said and "object at 0x" not in said and "RuntimeError: outer" in said


@pytest.mark.parametrize("tag", ["[b]", "[/]", "[]", "[i]", "[/i]"])
def test_a_tag_of_markup_inside_the_token_does_not_put_it_together(tag: str, token: str, report: Report) -> None:
    """Row 18: the tags are taken out of what Textual says."""
    split = token[:8] + tag + token[8:]
    for error in (sheet(f'"{split}"'), style("color: red; { " + split), style(f"{split}: red;")):
        assert token not in in_one(report(error, width=2000))


@pytest.mark.parametrize(("token_in", "make"), [("line", lambda t: style("color: red; { " + t + ";")), ("sentence", lambda t: sheet("red", more=f".b {{ {t}: red; }}\n")), ("place", lambda t: sheet("12px", name=t))])
def test_the_token_is_masked_in_each_part_of_a_mistake(token_in: str, make: Any, token: str, report: Report) -> None:
    """Row 18, with a ``;`` behind it too."""
    said = report(make(token), width=300)
    assert "***" in said and not pieces(token, said), token_in


def test_a_token_with_a_tag_in_it_is_masked_before_the_tags_go(report: Report, monkeypatch: pytest.MonkeyPatch) -> None:
    """T-0089, row 18b: without the tag it is not the token any more, and nothing would find it."""
    monkeypatch.setenv("CANTUS_SERVE_BEARER_TOKEN", "tok[b]0123456789abc")
    [_, sentence, code] = mistakes(report(sheet("red", more=".b { tok[b]0123456789abc: red; }\n"), width=300))
    said = report(sheet('"tok[b]0123456789abc"'), width=300)
    for text in (sentence, code, said):
        assert "***" in text and "tok" not in text and "0123456789abc" not in text


def test_the_place_of_a_mistake_is_masked_and_then_cut(token: str, report: Report) -> None:
    """T-0089, row 18c: the token lies across character 500 of the place, which begins with ``some.py in ``."""
    name = "X" * 479 + token + "Y" * 600
    [place, _, _] = mistakes(report(sheet("12px", name=name), width=2000), "XXX")
    assert place == "some.py in " + "X" * 479 + "***" + "Y" * 7 + "\u2026:1:13"


def test_a_megabyte_of_css_has_a_report_in_time(report: Report) -> None:
    """Row 18: seconds of the processor, as above."""
    error = sheet("12px", more=".b { color: red; }\n" * 5000 + ".c { color: " + "x" * 900_000 + "; }\n")
    said = in_time(report, error, "a sheet")
    assert "Odd.CSS:5001:13" in said


@pytest.mark.parametrize("error", [SyntaxError(), SyntaxError(5), syntax(b"some bytes"), syntax(None), syntax("a line", message=None)], ids=["empty", "a number", "bytes", "no line", "no message"])
def test_a_syntax_error_without_words_has_a_report(error: SyntaxError, report: Report) -> None:
    """Row 19."""
    said = report(error)
    assert LEFT_OUT not in said and "SyntaxError" in said and "Traceback" in said
