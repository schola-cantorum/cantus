"""What the Inspector shows belongs to the row under the cursor, at once and at every refresh (T-0055).

The rows are those of ``reports/T-0055/test-plan.md`` in the epic's folder.
"""

from __future__ import annotations

import asyncio
import re
from typing import Any

import pytest

textual = pytest.importorskip("textual")

from textual.app import App, ComposeResult  # noqa: E402
from textual.content import Content  # noqa: E402
from textual.geometry import Offset  # noqa: E402
from textual.selection import Selection  # noqa: E402
from textual.widgets import DataTable, TabbedContent  # noqa: E402

from cantus.tui import widgets  # noqa: E402
from cantus.tui.client import FetchResult  # noqa: E402
from cantus.tui.widgets import HealthPane, InspectorPane, SessionsPane  # noqa: E402
from tests.tui.held import ByHand, HeldClient, answer, limited, roll_up, sessions, shown, trace, tui, use_tasks  # noqa: E402
from tests.tui.test_background import EAGER, NOBODY, CancelsAtOnce, Counting  # noqa: E402

pytestmark = pytest.mark.filterwarnings("error::cantus.CantusDeprecationWarning")
LOADING = "(loading…)"


def run(name: str, lines: str = LOADING, status: str = "running") -> str:
    """The Inspector's text for a run of ``roll_up``."""
    return f"run {name} · from-{name} · {status}\n\n{lines}"


def steps(text: str) -> str:
    """The lines of ``trace(text)``."""
    return f"[0]  ::  :: {text}"


def row(name: str, status: str = "running") -> dict[str, Any]:
    return {"id": name, "source": f"from-{name}", "status": status}


# Rows 1 to 3, 13b, 13c and 18: another run.


def test_the_text_is_exported() -> None:
    assert "LOADING_TEXT" in widgets.__all__ and widgets.LOADING_TEXT == LOADING


@limited
@EAGER
async def test_the_first_rows_show_a_run_that_is_loading(tasks: str) -> None:
    use_tasks(tasks)
    client = HeldClient(hold="trace")
    app = tui(client)
    async with app.run_test() as pilot:
        await pilot.pause()
        assert shown(app) == run("r0")
        assert client.traces() == ["r0"]
        client.last("trace").let(trace("mine"))
        await pilot.pause()
        assert shown(app) == run("r0", steps("mine"))


@limited
@EAGER
async def test_another_row_shows_its_run_at_once(tasks: str) -> None:
    use_tasks(tasks)
    client = HeldClient()
    app = tui(client)
    async with app.run_test() as pilot:
        await pilot.pause()
        assert shown(app) == run("r0", steps("steps of r0"))
        client.hold = {"trace"}
        sessions(app).focus()
        await pilot.press("down")
        assert shown(app) == run("r1")
        client.hold = set()
        await pilot.press("down")
        assert shown(app) == run("r2", steps("steps of r2")), "not the text that came before the answer"


@limited
async def test_a_second_row_with_the_same_id_is_another_run() -> None:
    client = HeldClient({"id": "x", "source": "one"}, {"id": "x", "source": "two"})
    app = tui(client)
    async with app.run_test() as pilot:
        await pilot.pause()
        client.hold = {"trace"}
        sessions(app).focus()
        await pilot.press("down")
        assert shown(app) == f"run x · two\n\n{LOADING}"


@limited
async def test_the_title_says_nothing_of_the_run_before() -> None:
    client = HeldClient("r0", "r1", {"id": "r2", "source": "s" * 100}, hold="trace")
    app = tui(client)
    async with app.run_test() as pilot:
        await pilot.pause()
        pane = app.query_one(InspectorPane)
        client.last("trace").let(answer({"steps": [{}] * 1001}))
        await pilot.pause()
        assert pane.border_title == "Inspector · 1 hidden"
        sessions(app).focus()
        await pilot.press("down")
        assert (shown(app), pane.border_title) == (run("r1"), "Inspector")
        await pilot.press("down")
        assert pane.border_title == "Inspector · long text cut", "its own header is cut"


@limited
@pytest.mark.parametrize("between", [roll_up(), answer({"sessions": 5}), roll_up(NOBODY), answer({"sessions": [5]})], ids=["empty", "no list", "no id", "no object"])
async def test_a_run_that_comes_back_is_loading_again(between: FetchResult) -> None:
    client = HeldClient()
    app = tui(client)
    async with app.run_test() as pilot:
        await pilot.pause()
        good, client.roll_up = client.roll_up, between
        client.hold = {"trace"}
        await pilot.press("r")
        client.roll_up = good
        await pilot.press("r")
        assert shown(app) == run("r0")
        assert client.traces() == ["r0", "r0"]


@limited
async def test_an_id_that_is_refused_shows_a_question_mark_that_stays() -> None:
    refused = FetchResult(ok=False, error="invalid run id")
    client = HeldClient(hold="trace")
    app = tui(client)
    async with app.run_test() as pilot:
        await pilot.pause()
        assert shown(app) == run("r0")
        client.last("trace").let(refused)
        await pilot.pause()
        assert shown(app) == run("r0", "?")
        await pilot.press("r")
        assert client.last("trace").open and shown(app) == run("r0", "?")


# Rows 4, 5b and 6: the same run.


@limited
@pytest.mark.parametrize("lines", ["trace", "loading", "timed out", "no steps"])
@pytest.mark.parametrize("asked", ["again", "still"])
@pytest.mark.parametrize(
    "to",
    [{"status": "completed"}, {"source": "other"}, {"source": "other", "status": "completed"}, {"status": None}],
    ids=["status", "source", "both", "gone"],
)
async def test_the_header_follows_its_row_before_the_answer(lines: str, asked: str, to: dict[str, Any]) -> None:
    client = HeldClient(hold="trace")
    app = tui(client)
    async with app.run_test() as pilot:
        await pilot.pause()
        below = {"trace": steps("mine"), "loading": LOADING, "timed out": "timed out", "no steps": "(no recorded steps for this run)"}[lines]
        got = {"trace": trace("mine"), "timed out": FetchResult(ok=False, error="timed out"), "no steps": FetchResult(ok=True, data=None, status=404)}
        if lines in got:
            client.last("trace").let(got[lines])
        elif asked == "again":
            app.workers.cancel_all()
        await pilot.pause()
        if asked == "still":  # a refresh has sent the request before, or the first one is on its way
            await pilot.press("r")
        assert shown(app) == run("r0", below)
        sent = len(client.traces())
        new = {**row("r0"), **to}
        client.roll_up = roll_up(new, "r1")
        await pilot.press("r")
        header = " · ".join(["run r0", *(new[key] for key in ("source", "status") if new[key])])
        assert shown(app) == f"{header}\n\n{below}"
        assert len(client.traces()) - sent == (asked == "again")
        client.last("trace").let(trace("newer"))
        await pilot.pause()
        assert shown(app) == f"{header}\n\n{steps('newer')}"


@limited
async def test_enter_keeps_the_answer_for_a_header_that_changes_later() -> None:
    client = HeldClient()
    app = tui(client)
    async with app.run_test() as pilot:
        await pilot.pause()
        sessions(app).focus()
        client.hold = {"trace"}
        await pilot.press("enter")
        client.roll_up = roll_up(row("r0", "completed"))
        await pilot.press("r")
        assert shown(app) == run("r0", steps("steps of r0"), "completed")


@limited
@pytest.mark.parametrize("by", ["down", "rebuild"])
async def test_a_run_that_is_loading_keeps_no_lines_of_another(by: str) -> None:
    client = HeldClient()
    app = tui(client)
    async with app.run_test() as pilot:
        await pilot.pause()
        sessions(app).focus()
        client.hold = {"trace"}
        if by == "down":
            await pilot.press("down")
        else:
            client.roll_up = roll_up("r1")
            await pilot.press("r")
        assert shown(app) == run("r1")
        client.roll_up = roll_up("r0", row("r1", "completed")) if by == "down" else roll_up(row("r1", "completed"))
        await pilot.press("r")
        assert shown(app) == run("r1", status="completed")
        assert client.traces() == ["r0", "r1"]


@limited
async def test_the_title_follows_the_header_and_keeps_what_the_lines_say() -> None:
    client = HeldClient(hold="trace")
    app = tui(client)
    async with app.run_test() as pilot:
        await pilot.pause()
        pane, titles = app.query_one(InspectorPane), []
        for data in ([{}] * 1001, [{}]):
            client.last("trace").let(answer({"steps": data}))
            await pilot.pause()
            for source in ("s" * 100, "s"):
                client.roll_up = roll_up({"id": "r0", "source": source})
                await pilot.press("r")
                titles.append(pane.border_title)
        assert titles == ["Inspector · 1 hidden"] * 2 + ["Inspector · long text cut", "Inspector"]


@limited
async def test_the_title_follows_when_only_the_cut_has_changed() -> None:
    """An escape that no longer fits is left out, so the text can be the same with and without a cut."""
    client = HeldClient({"id": "r0", "source": "s" * 78 + "…"})
    app = tui(client)
    async with app.run_test() as pilot:
        await pilot.pause()
        pane, before = app.query_one(InspectorPane), shown(app)
        assert pane.border_title == "Inspector"
        client.hold, client.roll_up = {"trace"}, roll_up({"id": "r0", "source": "s" * 78 + "\x1b"})
        await pilot.press("r")
        assert (shown(app), pane.border_title) == (before, "Inspector · long text cut")


class Alone(App[None]):
    """The pane by itself."""

    def compose(self) -> ComposeResult:
        yield InspectorPane()


def _new_header(app: App[None], pane: InspectorPane) -> None:
    pane.show_run("r0", {"source": "天 " * 40, "status": "s"}, LONG)


def _shorter_header(app: App[None], pane: InspectorPane) -> None:
    pane.show_run("r0", {"source": "s"}, LONG)


def _new_lines(app: App[None], pane: InspectorPane) -> None:
    pane.show_run("r0", {"source": "s"}, {"steps": [{"summary": "other " * 30}] * 3})


def _narrow(app: App[None], pane: InspectorPane) -> None:
    pane.styles.width = 30


def _wide(app: App[None], pane: InspectorPane) -> None:
    pane.styles.width = "1fr"


def _selection(begin: tuple[int, int] | None, end: tuple[int, int] | None) -> Any:
    def change(app: App[None], pane: InspectorPane) -> None:
        app.screen.selections = {pane: Selection(begin and Offset(*begin), end and Offset(*end))}

    change.__name__ = f"selected from {begin} to {end}"
    return change


def _other_theme(app: App[None], pane: InspectorPane) -> None:
    app.theme = "textual-light"


def _rule(name: str, value: Any) -> Any:
    def change(app: App[None], pane: InspectorPane) -> None:
        setattr(pane.styles, name, value)

    change.__name__ = name
    return change


LONG = {"steps": [{"index": i, "kind": "天地", "summary": "word\t" * i} for i in range(20)]}
SELECTIONS = [
    _selection(*ends)
    for ends in [((1, 0), (4, 0)), ((1, 0), (4, 3)), ((0, 1), (3, 2)), ((2, 3), None), (None, (3, 2)), (None, None), ((1, 2), (90, 99))]
]
CHANGES = [_new_header, _shorter_header, _new_lines, _narrow, _wide, _rule("color", "red"), _rule("background", "blue")]
CHANGES += [_rule("text_align", "right"), _rule("line_pad", 3), _rule("text_wrap", "nowrap"), _rule("text_overflow", "ellipsis"), *SELECTIONS, _other_theme, _new_header]


@limited
@pytest.mark.parametrize("size", [(140, 40), (40, 100)])
async def test_the_pane_draws_what_one_plain_text_would(size: tuple[int, int]) -> None:
    app = Alone()
    async with app.run_test(size=size) as pilot:
        pane = app.query_one(InspectorPane)

        async def same(step: str) -> None:
            pane.refresh(layout=True)  # Textual does not do it for every rule
            await pilot.pause()
            seen, height = [pane.render_line(y) for y in range(pane.size.height)], pane.size.height
            assert pane.visual.plain == pane.body, step
            kept = pane.visual
            pane.update(Content(pane.body))
            await pilot.pause()
            assert (height, seen) == (pane.size.height, [pane.render_line(y) for y in range(pane.size.height)]), step
            pane.update(kept)
            await pilot.pause()

        _shorter_header(app, pane)
        await same("the first")
        for change in CHANGES:
            change(app, pane)
            await same(change.__name__)
        app.screen.selections = {}
        for width in (60, 90):
            await pilot.resize_terminal(width, 50)
            await same(f"{width} columns")


class Drawn(InspectorPane):
    """Notes every drawing, and fails when told."""

    drawn: tuple[tuple[str, str], ...] = ()  # the run, and the summary of its first step or what is in place of it
    fails = False

    def show_run(self, run_id: Any, session: Any, data: Any, problem: str | None = None) -> None:
        self.drawn += ((run_id, problem or data["steps"][0]["summary"]),)
        if self.fails:
            raise RuntimeError("a drawing that fails")
        super().show_run(run_id, session, data, problem)


@pytest.fixture
def drawn(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr("cantus.tui.app.InspectorPane", Drawn)


@limited
async def test_a_subclass_sees_every_drawing_and_none_without_need(drawn: None) -> None:
    client = HeldClient()
    app = tui(client)
    async with app.run_test() as pilot:
        await pilot.pause()
        pane = app.query_one(Drawn)
        assert pane.drawn == (("r0", LOADING), ("r0", "steps of r0"))
        pane.drawn = ()
        await pilot.press("r")
        assert pane.drawn == (("r0", "steps of r0"),), "the answer only"
        client.hold, client.roll_up = {"trace"}, roll_up(row("r0", "completed"))
        await pilot.press("r")
        await pilot.press("r")
        assert pane.drawn == (("r0", "steps of r0"),) * 2, "the new header, once"


@limited
@pytest.mark.parametrize("then", ["answer", "refresh"])
async def test_a_run_whose_drawing_fails_is_still_the_one_that_is_shown(then: str, drawn: None) -> None:
    client = HeldClient()
    app = tui(client)
    async with app.run_test() as pilot:
        await pilot.pause()
        pane = app.query_one(Drawn)
        sessions(app).focus()
        client.hold, pane.fails = {"trace"}, True
        await pilot.press("down")
        assert shown(app) == "?"
        pane.fails = False
        if then == "refresh":
            client.roll_up = roll_up("r0", row("r1", "completed"))
            await pilot.press("r")
            assert shown(app) == run("r1", status="completed")
        assert client.traces() == ["r0", "r1"]
        client.last("trace").let(trace("mine"))
        await pilot.pause()
        assert shown(app) == run("r1", steps("mine"), "completed" if then == "refresh" else "running")


@limited
async def test_an_answer_that_cannot_be_drawn_leaves_nothing_of_another_run(drawn: None) -> None:
    client = HeldClient(hold="trace")
    app = tui(client)
    async with app.run_test() as pilot:
        await pilot.pause()
        pane = app.query_one(Drawn)
        pane.fails = True
        client.last("trace").let(trace("first"))
        await pilot.pause()
        assert shown(app) == "?"
        await pilot.press("r")
        assert shown(app) == "?"
        pane.fails = False
        client.last("trace").let(trace("second"))
        await pilot.pause()
        assert shown(app) == run("r0", steps("second"))


@limited
@pytest.mark.parametrize("how", ["enter", "click"])
@pytest.mark.parametrize("held", [False, True])
@pytest.mark.parametrize("lines", ["trace", "loading", "timed out"])
async def test_the_same_run_again_keeps_the_text(how: str, held: bool, lines: str) -> None:
    client = HeldClient(hold="trace")
    app = tui(client)
    async with app.run_test(size=(140, 40)) as pilot:
        await pilot.pause()
        sessions(app).focus()
        if lines != "loading":
            client.last("trace").let(trace("mine") if lines == "trace" else FetchResult(ok=False, error="timed out"))
        elif not held:
            app.workers.cancel_all()
        await pilot.pause()
        if held and lines != "loading":
            await pilot.press("r")
        before, sent = shown(app), len(client.traces())
        assert before.endswith({"trace": "mine", "loading": LOADING, "timed out": "timed out"}[lines])
        assert client.last("trace").open is held
        await pilot.press("enter") if how == "enter" else await pilot.click(sessions(app), offset=(3, 2))
        assert app.query_one(TabbedContent).active == "inspector"
        assert (shown(app), len(client.traces())) == (before, sent + 1)
        assert [call.open for call in client.of("trace")][-2:] == [False, True]


@limited
@pytest.mark.parametrize(("runs", "at"), [(("r0", "r1"), 0), (("r0", "r1", "r2", "r3"), 3), (("a", "r3", "r3"), 2)], ids=["first", "fourth", "repeated"])
async def test_a_refresh_keeps_the_text_of_its_run(runs: tuple[str, ...], at: int) -> None:
    client = HeldClient(*runs)
    app = tui(client)
    async with app.run_test() as pilot:
        await pilot.pause()
        sessions(app).move_cursor(row=at)
        await pilot.pause()
        client.hold, sent = {"trace"}, len(client.traces())
        for _ in range(2):  # the second one while the request of the first is on its way
            await pilot.press("r")
            assert shown(app) == run(runs[at], steps(f"steps of {runs[at]}"))
        assert client.traces()[sent:] == [runs[at]]


@limited
@pytest.mark.parametrize("answered", [True, False])
async def test_a_late_answer_to_another_run_is_not_kept(answered: bool) -> None:
    client = HeldClient(hold="trace", stubborn=True)
    app = tui(client)
    async with app.run_test() as pilot:
        await pilot.pause()
        sessions(app).focus()
        late = client.last("trace")
        await pilot.press("down")
        if answered:
            client.last("trace").let(trace("mine"))
            await pilot.pause()
        late.let(trace("late"))
        await pilot.pause()
        client.roll_up = roll_up("r0", row("r1", "completed"))
        await pilot.press("r")
        assert shown(app) == run("r1", steps("mine") if answered else LOADING, "completed")


@limited
async def test_up_between_two_rows_with_one_id_is_a_selection() -> None:
    client = HeldClient({"id": "same", "source": "first"}, {"id": "same", "source": "second"})
    app = tui(client)
    async with app.run_test() as pilot:
        await pilot.pause()
        sessions(app).focus()
        await pilot.press("down")
        await pilot.pause()
        client.hold, sent = {"trace"}, len(client.traces())
        await pilot.press("up")
        assert shown(app) == f"run same · first\n\n{LOADING}"
        assert client.traces()[sent:] == ["same"]


# Rows 8 to 12: where a refresh leaves the cursor.

BAD = [NOBODY, {**NOBODY, "source": "worse"}]


@limited
@pytest.mark.parametrize(
    ("before", "at", "after", "header"),
    [
        (["a", "b", {"id": "b", "source": "second"}], 2, ["a", "b", {"id": "b", "source": "second"}], "run b · second"),
        (["a", "x", "b"], 2, ["b", "x", {"id": "b", "source": "second"}], "run b · second"),
        (["a", *BAD], 2, ["a", *BAD], "run ? · worse · done"),
    ],
    ids=["repeated", "an earlier one appears", "no id"],
)
async def test_the_cursor_stays_on_its_row(before: list[Any], at: int, after: list[Any], header: str) -> None:
    client = HeldClient(*before)
    app = tui(client)
    async with app.run_test() as pilot:
        await pilot.pause()
        sessions(app).move_cursor(row=at)
        await pilot.pause()
        client.roll_up = roll_up(*after)
        await pilot.press("r")
        assert sessions(app).cursor_row == at
        assert shown(app).splitlines()[0] == header


@limited
@pytest.mark.parametrize(
    ("after", "at", "status"),
    [
        (["new", "r0", row("r1", "completed")], 2, "completed"),
        (["r1", NOBODY], 0, "running"),
        ([row("r1", "completed")], 0, "completed"),
        (["r1", "x", "r1"], 0, "running"),
    ],
    ids=["another id", "no id", "a shorter list", "twice"],
)
@pytest.mark.parametrize("held", [True, False])
async def test_the_cursor_follows_the_run(after: list[Any], at: int, status: str, held: bool) -> None:
    """Also while its trace is on the way: a full server drops its oldest run, and every row moves up."""
    client = HeldClient()
    app = tui(client)
    async with app.run_test() as pilot:
        await pilot.pause()
        client.hold = {"trace"} if held else set()
        sessions(app).move_cursor(row=1)
        await pilot.pause()
        client.hold = {"trace"}
        client.roll_up = roll_up(*after)
        await pilot.press("r")
        assert sessions(app).cursor_row == at
        assert shown(app) == run("r1", LOADING if held else steps("steps of r1"), status)
        assert client.traces() == ["r0", "r1"] + ["r1"] * (not held)
        client.last("trace").let(trace("mine"))
        await pilot.pause()
        assert shown(app) == run("r1", steps("mine"), status)


@limited
@pytest.mark.parametrize("gone", [False, True])
async def test_rows_that_change_without_a_refresh(gone: bool) -> None:
    client = HeldClient(hold="trace")
    app = tui(client)
    async with app.run_test() as pilot:
        await pilot.pause()
        sessions(app).update_sessions([row("new")] if gone else [row("new"), row("r0")])
        client.last("trace").let(trace("mine"))
        await pilot.pause()
        assert shown(app) == (run("r0") if gone else run("r0", steps("mine")))
        assert client.traces() == ["r0"]


MANY = [{"id": f"r{i}", "source": "s" * 40} for i in range(200)]


@limited
@pytest.mark.parametrize(
    ("before", "at", "after", "text", "asked"),
    [
        (["a", "b"], 1, ["n0", "n1"], run("n0"), ["n0"]),
        ([f"r{i}" for i in range(1000)], 999, ["n0", *(f"r{i}" for i in range(1000))], run("n0"), ["n0"]),
        (MANY, 150, [{**one, "source": "s" * (40 if i == 150 else 500)} for i, one in enumerate(MANY)], f"run r0 · {'s' * 80}…\n\n{LOADING}", ["r0"]),
        (["a", *BAD], 2, ["n0", NOBODY, "n2"], run("n0"), ["n0"]),
        (["a", *BAD], 2, ["n0", NOBODY], run("n0"), ["n0"]),
        (["a", "b"], 1, [NOBODY, "n1"], "run ? · bad · done\n\n?", []),
    ],
    ids=["gone", "past the thousandth", "hidden by the limit of text", "an id in place of none", "none and a shorter list", "a first row without an id"],
)
async def test_the_first_row_takes_the_place_of_a_run_that_is_gone(
    before: list[Any], at: int, after: list[Any], text: str, asked: list[str]
) -> None:
    client = HeldClient(*before)
    app = tui(client)
    async with app.run_test() as pilot:
        await pilot.pause()
        client.hold = {"trace"}
        sessions(app).move_cursor(row=at)
        await pilot.pause()
        old, sent = client.last("trace"), len(client.traces())
        client.roll_up = roll_up(*after)
        await pilot.press("r")
        assert sessions(app).cursor_row == 0
        assert shown(app) == text
        assert client.traces()[sent:] == asked
        assert old.cancelled == (0 if before[at] in BAD else 1), "a row without an id has asked for nothing"


@limited
@pytest.mark.parametrize("at", [0, 2])
async def test_the_header_follows_a_row_without_an_id(at: int) -> None:
    client = HeldClient(NOBODY, "r1", NOBODY)
    app = tui(client)
    async with app.run_test() as pilot:
        await pilot.pause()
        sessions(app).move_cursor(row=at)
        await pilot.pause()
        assert shown(app) == "run ? · bad · done\n\n?"
        sent = len(client.traces())
        client.roll_up = roll_up(BAD[1], "r1", BAD[1])
        await pilot.press("r")
        assert shown(app) == "run ? · worse · done\n\n?"
        sessions(app).move_cursor(row=2 - at)
        await pilot.pause()
        client.roll_up = roll_up(NOBODY, "r1", BAD[1])
        await pilot.press("r")
        assert (shown(app), len(client.traces())) == (f"run ? · {'worse' if at == 0 else 'bad'} · done\n\n?", sent)


@limited
@pytest.mark.parametrize("answered", [False, True])
async def test_a_server_with_new_runs_every_time_that_answers_no_trace(answered: bool) -> None:
    client = HeldClient("a0", "a1", hold="" if answered else "trace")
    app = tui(client)
    async with app.run_test() as pilot:
        await pilot.pause()
        client.hold = {"trace"}
        for number in range(1, 6):
            client.roll_up = roll_up(f"b{number}", f"c{number}")
            await pilot.press("r")
            assert shown(app) == run(f"b{number}")
            assert [call.run_id for call in client.of("trace") if call.open] == [f"b{number}"]
        sessions(app).focus()
        await pilot.press("down")
        client.last("trace").let(trace("mine"))
        await pilot.pause()
        assert shown(app) == run("c5", steps("mine"))


# Rows 7, 14, 14b and 9e: what is a selection.


@limited
@pytest.mark.parametrize("held", [False, True])
@pytest.mark.parametrize("how", ["click", "move_cursor", "header", "cursor off and on"])
async def test_another_column_is_no_selection(how: str, held: bool) -> None:
    client = HeldClient()
    app = tui(client, Counting)
    async with app.run_test(size=(140, 40)) as pilot:
        await pilot.pause()
        table = sessions(app)
        client.hold = {"trace"} if held else set()
        table.move_cursor(row=1)
        await pilot.pause()
        before, app.events = (shown(app), client.traces(), [call.open for call in client.calls]), 0
        if how in ("click", "header"):
            await pilot.click(table, offset=(14, 3 if how == "click" else 1))
        elif how == "move_cursor":
            table.move_cursor(column=2)
        else:
            table.show_cursor = False
            await pilot.pause()
            table.show_cursor = True
        await pilot.pause()
        assert (shown(app), client.traces(), [call.open for call in client.calls]) == before
        assert app.query_one(TabbedContent).active == "dashboard"
        assert app.events == (how != "header"), "a subclass still hears of it"
        assert table.cursor_coordinate == (1, {"click": 1, "move_cursor": 2}.get(how, 0))


@limited
@pytest.mark.parametrize("how", ["click", "row", "row and column"])
async def test_another_row_is_one_selection(how: str) -> None:
    client = HeldClient(hold="trace")
    app = tui(client)
    async with app.run_test(size=(140, 40)) as pilot:
        await pilot.pause()
        if how == "click":
            await pilot.click(sessions(app), offset=(14, 4))
        else:
            sessions(app).move_cursor(row=2, column=None if how == "row" else 3)
        await pilot.pause()
        assert (client.traces(), shown(app)) == (["r0", "r2"], run("r2"))
        assert app.query_one(TabbedContent).active == "dashboard"


class Busy(Counting):
    """Moves the cursor in a handler that then waits, so that the app hears of no move before its end."""

    BINDINGS = [("x", "moves", "")]
    rows: tuple[int, ...]
    until: Any
    heard = 0

    async def action_moves(self) -> None:
        self.events = 0
        for at in self.rows:
            sessions(self).move_cursor(row=at)
            await self.until()
        self.heard = self.events


@limited
@EAGER
@pytest.mark.parametrize(
    ("at", "after", "now"),
    [
        (1, ["r0", "r1"], "r1"),
        (1, ["new", "r0", "r1"], "r1"),
        (3, ["n0", "n1"], "n0"),
        (3, ["r0", "r1"], "r0"),
        (4, ["r0", "r1", "r2", "r3", "r0"], "r0"),
    ],
    ids=["it stays", "it is on another row", "it is gone", "it is gone, and the one before is first", "the same id"],
)
async def test_a_refresh_between_a_move_and_its_event(at: int, after: list[str], now: str, tasks: str) -> None:
    use_tasks(tasks)
    client = HeldClient("r0", "r1", "r2", "r3", "r0")
    app = tui(client, Busy)
    async with app.run_test() as pilot:
        await pilot.pause()
        client.hold = {"snapshot", "trace"}
        sessions(app).focus()
        await pilot.press("enter", "r")
        old, sent = client.last("trace"), len(client.traces())

        async def refreshed() -> None:
            client.last("snapshot").let(roll_up(*after))
            while len(client.traces()) == sent:
                await asyncio.sleep(0)

        app.rows, app.until = (at,), refreshed
        await pilot.press("x")
        assert app.heard == 0 < app.events, "the app heard of the move after the refresh"
        assert shown(app) == run(now)
        assert (old.cancelled, client.traces()[sent:]) == (1, [now])
        client.last("trace").let(trace("mine"))
        await pilot.pause()
        assert shown(app) == run(now, steps("mine"))


@limited
@EAGER
@pytest.mark.parametrize("answered", [None, 0, 1], ids=["not answered", "answered after the first", "answered after both"])
@pytest.mark.parametrize("rows", [(1, 0), (1, 2)], ids=["away and back", "two rows down"])
async def test_several_moves_before_the_first_event(rows: tuple[int, ...], answered: int | None, tasks: str) -> None:
    use_tasks(tasks)
    client = HeldClient(hold="trace")
    app = tui(client, Busy)
    async with app.run_test() as pilot:
        await pilot.pause()
        old = client.last("trace")

        async def ended() -> None:
            if answered is not None and sessions(app).cursor_row == rows[answered]:
                old.let(trace("of r0"))
                for _ in range(20):
                    await asyncio.sleep(0)
                assert old.ended and "of r0" not in shown(app)

        app.rows, app.until = rows, ended
        await pilot.press("x")
        assert app.heard == 0 and app.events == 2, "the app heard of both moves afterwards"
        now = f"r{rows[-1]}"
        assert (shown(app), client.traces()) == (run(now), ["r0", now])
        client.last("trace").let(trace("mine"))
        await pilot.pause()
        assert shown(app) == run(now, steps("mine"))


@limited
@EAGER
async def test_an_answer_between_a_move_to_the_same_id_and_its_event_is_not_drawn(tasks: str) -> None:
    use_tasks(tasks)
    client = HeldClient({"id": "x", "source": "one"}, {"id": "x", "source": "two"}, hold="trace")
    app = tui(client, Busy)
    async with app.run_test() as pilot:
        await pilot.pause()
        old = client.last("trace")

        async def ended() -> None:
            old.let(trace("first"))
            while not old.ended:
                await asyncio.sleep(0)
            for _ in range(20):
                await asyncio.sleep(0)
            assert "first" not in shown(app)

        app.rows, app.until = (1,), ended
        await pilot.press("x")
        assert app.heard == 0 < app.events
        assert (shown(app), client.traces()) == (f"run x · two\n\n{LOADING}", ["x", "x"])


class DrawsTwice(SessionsPane):
    """Rebuilds once more after the base class, and moves the cursor without an event."""

    def update_sessions(self, rows: Any) -> None:
        super().update_sessions(rows)
        at = self.cursor_row
        with self.prevent(DataTable.RowHighlighted):
            self.clear()
            for one in rows:
                self.add_row(*[one["id"]] * 5)
            self.move_cursor(row=len(rows) - 1)
            self.move_cursor(row=at)


@limited
@EAGER
async def test_a_subclass_that_moves_the_cursor_in_every_refresh(tasks: str, monkeypatch: pytest.MonkeyPatch) -> None:
    use_tasks(tasks)
    monkeypatch.setattr("cantus.tui.app.SessionsPane", DrawsTwice)
    client = HeldClient("r0", "r1", {"id": "r1", "source": "second"})
    app = tui(client, Busy)
    async with app.run_test() as pilot:
        await pilot.pause()
        client.hold = {"trace"}
        sessions(app).move_cursor(row=1)
        await pilot.pause()
        for _ in range(4):
            await pilot.press("r")
        assert (client.traces(), client.last("trace").open, shown(app)) == (["r0", "r1"], True, run("r1"))
        client.last("trace").let(trace("mine"))
        await pilot.pause()
        for _ in range(2):
            await pilot.press("r")
            assert shown(app) == run("r1", steps("mine"))

        client.hold = {"snapshot", "trace"}
        client.last("trace").let(trace("mine"))
        await pilot.press("r")
        sent = len(client.traces())

        async def refreshed() -> None:
            client.last("snapshot").let(client.roll_up)
            while len(client.traces()) == sent:
                await asyncio.sleep(0)

        app.rows, app.until = (2,), refreshed
        await pilot.press("x")
        assert app.heard == 0 < app.events
        text = f"run r1 · second\n\n{LOADING}"
        assert (shown(app), client.traces()[sent:]) == (text, ["r1"]), "a move that the app has not heard of"


class Deaf(SessionsPane):
    """A watcher that forgets ``super()``: Textual posts no event any more."""

    def watch_cursor_coordinate(self, old: Any, new: Any) -> None:
        pass


@limited
async def test_a_refresh_notices_a_move_without_an_event(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr("cantus.tui.app.SessionsPane", Deaf)
    client = HeldClient({"id": "x", "source": "one"}, {"id": "x", "source": "two"})
    app = tui(client)
    async with app.run_test() as pilot:
        await pilot.pause()
        client.hold = {"trace"}
        sessions(app).move_cursor(row=1)
        await pilot.press("r")
        assert shown(app) == f"run x · two\n\n{LOADING}"


# Rows 13, 15 and 16.


@limited
@pytest.mark.parametrize("case", ["empty", "no list", "a pane that fails", "no id", "no object", "no id, selected"])
async def test_nothing_to_ask_for_ends_the_loading(case: str, monkeypatch: pytest.MonkeyPatch) -> None:
    client = HeldClient("r0", NOBODY, hold="trace")
    app = tui(client)
    async with app.run_test() as pilot:
        await pilot.pause()
        assert shown(app) == run("r0")
        sessions(app).focus()
        if case == "a pane that fails":

            def fails(*_: Any) -> None:
                raise RuntimeError("a pane that fails")

            monkeypatch.setattr(SessionsPane, "update_sessions", fails)
        client.roll_up = {"empty": roll_up(), "no list": answer({"sessions": 5}), "no id": roll_up(NOBODY), "no object": answer({"sessions": [5]})}.get(case, client.roll_up)
        await pilot.press("down" if case == "no id, selected" else "r")
        text = {"no id": "run ? · bad · done\n\n?", "no object": "run ?\n\n?"}.get(case.split(",")[0], "(no session selected)")
        assert (shown(app), client.last("trace").cancelled) == (text, 1)
        await pilot.press("enter")
        assert (shown(app), client.traces()) == (text, ["r0"])
        assert app.query_one(TabbedContent).active == ("dashboard" if case == "empty" else "inspector")


@limited
async def test_from_one_row_without_an_id_to_another() -> None:
    client = HeldClient(*BAD)
    app = tui(client)
    async with app.run_test() as pilot:
        await pilot.pause()
        sessions(app).focus()
        await pilot.press("down")
        assert (shown(app), client.traces()) == ("run ? · worse · done\n\n?", [])


@limited
@EAGER
@pytest.mark.parametrize("when", ["on its way", "before it began"])
@pytest.mark.parametrize("then", ["r", "tick", "enter"])
async def test_a_cancelled_trace_does_not_stay_loading(then: str, when: str, tasks: str) -> None:
    use_tasks(tasks)
    client = HeldClient(hold="trace")
    app = tui(client, CancelsAtOnce)
    async with app.run_test() as pilot:
        await pilot.pause()
        sessions(app).focus()
        if when == "before it began":
            app.armed = True
            await pilot.press("down")
            app.armed = False
        else:
            app.workers.cancel_all()
        await pilot.pause()
        name, sent = "r0" if when == "on its way" else "r1", client.traces()
        assert (shown(app), client.last("trace").open) == (run(name), False)
        app.tick() if then == "tick" else await pilot.press(then)
        await pilot.pause()
        assert (shown(app), client.traces()) == (run(name), [*sent, name])
        client.last("trace").let(trace("mine"))
        await pilot.pause()
        assert shown(app) == run(name, steps("mine"))


@limited
@pytest.mark.parametrize("held", [False, True])
async def test_a_refresh_that_fails_asks_for_the_trace_all_the_same(held: bool) -> None:
    client = HeldClient()
    app = tui(client)
    async with app.run_test() as pilot:
        await pilot.pause()
        client.hold = {"trace"}
        if held:
            await pilot.press("r")
        client.roll_up = FetchResult(ok=False, error="HTTP 500", status=500)
        await pilot.press("r")
        assert (shown(app), client.traces()) == (run("r0", steps("steps of r0")), ["r0", "r0"])
        assert client.last("trace").open


@limited
async def test_an_answer_that_is_no_result_stays_in_the_inspector() -> None:
    client = HeldClient(hold="trace")
    app = tui(client)
    async with app.run_test() as pilot:
        await pilot.pause()
        client.last("trace").let(None)  # type: ignore[arg-type]
        await pilot.pause()
        assert shown(app) == "?"
        await pilot.press("r")
        client.last("trace").let(trace("mine"))
        await pilot.pause()
        assert shown(app) == run("r0", steps("mine"))


@limited
@pytest.mark.parametrize("key", ["up", "pagedown", "ctrl+end"])
@pytest.mark.parametrize("empty_again", [True, False])
async def test_a_key_in_an_empty_list_changes_nothing(key: str, empty_again: bool) -> None:
    """Textual then says that the cursor is on row -1."""
    client = HeldClient()
    client.roll_up = roll_up()
    app = tui(client)
    async with app.run_test() as pilot:
        await pilot.pause()
        sessions(app).focus()
        await pilot.press(key)
        if empty_again:
            await pilot.press("r")
        assert (sessions(app).row_count, shown(app)) == (0, "(no session selected)")
        client.roll_up = roll_up("r0", NOBODY)
        await pilot.press("r")
        assert (sessions(app).cursor_row, shown(app)) == (0, run("r0", steps("steps of r0")))


class Copies(ByHand):
    """Notes what reaches the clipboard."""

    copied: tuple[str, ...] = ()

    def copy_to_clipboard(self, text: str) -> None:
        self.copied += (text,)


@limited
@pytest.mark.parametrize("by", ["another run", "a refresh"])
@pytest.mark.parametrize(
    ("begin", "end", "copied"),
    [
        ((1, 3), (15, 6), ()),
        ((1, 7), (15, 9), ()),
        ((15, 2), (19, 2), ()),
        ((28, 0), (1, 1), ()),
        ((0, 0), (3, 0), ("run",)),
        ((0, 0), (15, 6), (run("r1"),)),
    ],
    ids=["just below the new text", "further below", "right of it", "right of its header", "in the header", "all"],
)
async def test_the_mouse_selects_nothing_that_is_gone(
    by: str, begin: tuple[int, int], end: tuple[int, int], copied: tuple[str, ...]
) -> None:
    """Else Ctrl+C would empty the clipboard, or end the app."""
    client = HeldClient(row("r0", "running for long"), "r1")
    app = tui(client, Copies)
    async with app.run_test(size=(140, 40)) as pilot:
        await pilot.pause()
        client.hold = {"trace"}
        await pilot.press("5", "r")
        client.last("trace").let(answer({"steps": [{"index": i, "summary": f"a longer step {i}"} for i in range(9)]}))
        await pilot.pause()
        app.screen.selections = {app.query_one(InspectorPane): Selection(Offset(*begin), Offset(*end))}
        await pilot.press("ctrl+c")
        assert any(app.copied), "it was there before"
        app.copied = ()
        if by == "another run":
            sessions(app).move_cursor(row=1)
        else:
            client.roll_up = roll_up("r1")
            await pilot.press("r")
        await pilot.pause()
        assert shown(app) == run("r1")
        await pilot.press("ctrl+c", "p")
        assert (app.copied, app.paused) == (copied, True), "and the app still runs"


@limited
async def test_what_is_selected_in_another_pane_stays() -> None:
    client = HeldClient()
    app = tui(client, Copies)
    async with app.run_test() as pilot:
        await pilot.pause()
        client.hold = {"trace"}
        health = app.query_one(HealthPane)
        below = Selection(Offset(1, 3), None)
        app.screen.selections = {app.query_one(InspectorPane): below, health: Selection(Offset(0, 0), Offset(2, 0))}
        sessions(app).move_cursor(row=1)
        await pilot.pause()
        await pilot.press("ctrl+c")
        assert app.copied == ("up",)


@limited
async def test_the_other_panes_of_text_forget_as_well() -> None:
    client = HeldClient()
    app = tui(client, Copies)
    async with app.run_test() as pilot:
        await pilot.pause()
        app.screen.selections = {app.query_one(HealthPane): Selection(Offset(0, 1), None)}
        await pilot.press("ctrl+c")
        assert any(app.copied)
        app.copied, client.roll_up = (), FetchResult(ok=False, error="ConnectError: x")
        client.health = client.snapshot  # type: ignore[method-assign]
        await pilot.press("r")
        assert "down (server unreachable)" in str(app.query_one(HealthPane).visual)
        await pilot.press("ctrl+c")
        assert app.copied == ()


@limited
async def test_the_text_gets_shorter_while_the_mouse_selects() -> None:
    """The next move of the mouse selects again from where it began, and there is no text any more."""
    client = HeldClient()
    app = tui(client, Copies)
    async with app.run_test(size=(140, 40)) as pilot:
        await pilot.pause()
        client.hold = {"trace"}
        await pilot.press("5", "r")
        client.last("trace").let(answer({"steps": [{"index": i, "summary": f"step {i}"} for i in range(9)]}))
        await pilot.pause()
        pane = app.query_one(InspectorPane)
        await pilot.mouse_down(pane, offset=(3, 4))
        await pilot.hover(pane, offset=(9, 6))
        assert app.screen.selections, "the mouse selects"
        sessions(app).move_cursor(row=1)
        await pilot.pause()
        assert (shown(app), app.screen.selections) == (run("r1"), {})
        await pilot.hover(pane, offset=(9, 7))
        await pilot.mouse_up(pane, offset=(9, 7))
        assert app.screen.selections, "and selects again"
        await pilot.press("ctrl+c", "p")
        assert (app.copied, app.paused) == (("",), True), "the app still runs; Textual copies an empty text"


@limited
async def test_a_drag_from_the_border_below_the_text_does_not_end_the_app() -> None:
    app = tui(HeldClient(), Copies)
    async with app.run_test(size=(140, 40)) as pilot:
        await pilot.pause()
        health = app.query_one(HealthPane)
        await pilot.mouse_down(health, offset=(0, 4))
        await pilot.hover(health, offset=(9, 5))
        await pilot.mouse_up(health, offset=(9, 5))
        selected = app.screen.selections.get(health)
        if tuple(map(int, re.findall(r"\d+", textual.__version__)[:3])) >= (8, 2, 8):  # 8.2.4 selects nothing from a border
            assert selected is not None and selected.start == Offset(0, 3), "below its three lines"
        await pilot.press("ctrl+c", "p")
        assert (app.copied, app.paused) == (() if selected is None else ("",), True)
