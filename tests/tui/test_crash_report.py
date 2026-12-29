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
from collections.abc import Iterator
from concurrent.futures import Future, ThreadPoolExecutor
from dataclasses import dataclass
from pathlib import Path

import pytest

pytest.importorskip("textual")

from rich.segment import Segments
from rich.traceback import Traceback
from textual.app import App
from textual.css.tokenizer import TokenError

from cantus.tui import _crash
from cantus.tui.app import CantusTUI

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


def run(*arguments: str, **more: str) -> Ended:
    canary = "c4n" + secrets.token_hex(6)
    done = subprocess.run(
        [sys.executable, "-c", PROGRAM, *arguments],
        cwd=ROOT, capture_output=True, text=True, timeout=60, env=environment(canary, **more),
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


def test_the_drawing_of_a_css_mistake_has_no_colour_code(monkeypatch: pytest.MonkeyPatch) -> None:
    """Row 14: not even where Rich is told to use colours."""
    monkeypatch.setenv("FORCE_COLOR", "1")
    monkeypatch.setenv("TERM", "xterm-256color")
    with pytest.raises(TokenError) as caught:
        App().set_styles("color: red; {")
    drawn = _crash._drawing(caught.value)
    assert "color: red; {" in drawn and "\x1b" not in drawn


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
