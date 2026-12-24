"""Keys work while requests run, and an answer that is no longer wanted is not drawn (T-0049).

The rows are those of ``reports/T-0049/test-plan.md`` in the epic's folder.
"""

from __future__ import annotations

import asyncio
import subprocess
import sys
import time
from pathlib import Path
from typing import Any

import pytest

pytest.importorskip("textual")

from textual.widgets import DataTable, TabbedContent  # noqa: E402
from textual.worker import Worker, WorkerFailed, WorkerState  # noqa: E402

from cantus.tui.client import FetchResult  # noqa: E402
from cantus.tui.widgets import (  # noqa: E402
    DataflowPane,
    HealthPane,
    InspectorPane,
    PermissionsPane,
    QueuePane,
    SessionsPane,
    ToolsPane,
)
from tests.tui.held import HEALTH, ByHand, HeldClient, NoRepr, answer, limited, roll_up, sessions, shown, trace, tui, use_tasks  # noqa: E402

pytestmark = pytest.mark.filterwarnings("error::cantus.CantusDeprecationWarning")
EAGER = pytest.mark.parametrize("tasks", ["plain", "eager"])
NOBODY = {"id": None, "source": "bad", "status": "done"}  # a row without a usable id


BEFORE = {  # what each pane has before the first answer: rows, or text
    SessionsPane: 0,
    ToolsPane: 0,
    QueuePane: 0,
    HealthPane: "(connecting…)",
    PermissionsPane: "(connecting…)",
    DataflowPane: "(no components to display)",
    InspectorPane: "(no session selected)",
}


def _screen(app: Any) -> dict[Any, Any]:
    panes = {pane: app.query_one(pane) for pane in BEFORE}
    return {kind: pane.row_count if isinstance(pane, DataTable) else str(pane.visual.plain) for kind, pane in panes.items()}


async def _keys_work(app: Any, pilot: Any) -> None:
    for key, tab in zip("23451", ("tools", "permissions", "dataflow", "inspector", "dashboard"), strict=True):
        await pilot.press(key)
        assert app.query_one(TabbedContent).active == tab
    paused = app.paused
    await pilot.press("p")
    assert app.paused is not paused
    await pilot.press("p")


async def _down_works(app: Any, pilot: Any) -> None:
    sessions(app).focus()
    row = sessions(app).cursor_row
    await pilot.press("down")
    assert sessions(app).cursor_row == row + 1


# Rows 1 to 3: the keys.


@limited
@pytest.mark.parametrize("held", ["snapshot", "health"])
async def test_the_keys_work_during_the_first_refresh(held: str) -> None:
    app = tui(HeldClient(hold=held))
    async with app.run_test() as pilot:
        await pilot.pause()
        assert _screen(app) == BEFORE
        await _keys_work(app, pilot)
        await pilot.press("q")
    assert app.return_code == 0


@limited
@pytest.mark.parametrize("held", ["snapshot", "health"])
async def test_the_keys_work_during_a_refresh(held: str) -> None:
    client = HeldClient()
    app = tui(client)
    async with app.run_test() as pilot:
        await pilot.pause()
        client.hold = {held}
        await pilot.press("r")
        assert client.last(held).open
        await _keys_work(app, pilot)
        await _down_works(app, pilot)
        assert client.last(held).open
        await pilot.press("q")
    assert app.return_code == 0


@limited
@pytest.mark.parametrize("key", ["down", "enter"])
async def test_the_keys_work_while_a_trace_is_on_its_way(key: str) -> None:
    client = HeldClient()
    app = tui(client)
    async with app.run_test() as pilot:
        await pilot.pause()
        sessions(app).focus()
        client.hold = {"trace"}
        await pilot.press(key)
        assert client.last("trace").open
        if key == "down":
            await _down_works(app, pilot)
        await _keys_work(app, pilot)
        assert client.last("trace").open
        await pilot.press("q")
    assert app.return_code == 0


# Row 4.


@limited
async def test_without_a_first_answer_no_trace_is_asked_for() -> None:
    client = HeldClient()
    good, client.roll_up = client.roll_up, FetchResult(ok=False, error="ConnectError: x")
    app = tui(client)
    async with app.run_test() as pilot:
        await pilot.pause()
        assert _screen(app) == {**BEFORE, HealthPane: "up · cantus 9.9\n/introspection unreachable"}
        assert client.traces() == []
        client.roll_up = good
        await pilot.press("r")
        filled = _screen(app)
        assert [pane for pane in BEFORE if filled[pane] == BEFORE[pane]] == [ToolsPane, QueuePane, DataflowPane], "are empty"
        assert "steps of r0" in shown(app)


# Rows 5 and 6: one refresh at a time.


@limited
@EAGER
@pytest.mark.parametrize("by", ["startup", "r", "tick"])
async def test_what_comes_during_a_refresh_is_dropped(by: str, tasks: str) -> None:
    use_tasks(tasks)
    client = HeldClient(hold="snapshot" if by == "startup" else "")
    app = tui(client)
    async with app.run_test() as pilot:
        await pilot.pause()
        if by != "startup":
            client.hold = {"snapshot"}
            app.tick() if by == "tick" else app.simulate_key("r")
            await pilot.pause()
        held, asked = client.last("snapshot"), len(client.of("snapshot"))
        assert held.open
        app.tick()
        app.tick()
        app.simulate_key("r")
        await pilot.pause()
        assert len(client.of("snapshot")) == asked, "a second one beside it"
        client.hold = set()
        held.let(client.roll_up)
        await pilot.pause()
        await pilot.pause()
        assert sessions(app).row_count == 4
        assert len(client.of("snapshot")) == asked, "made up for afterwards"
        app.tick()
        await pilot.pause()
        assert len(client.of("snapshot")) == asked + 1


@limited
@pytest.mark.parametrize("ok", [True, False])
async def test_after_a_refresh_the_next_one_asks(ok: bool) -> None:
    client = HeldClient()
    if not ok:
        client.roll_up = FetchResult(ok=False, error="timed out")
    app = tui(client)
    async with app.run_test() as pilot:
        await pilot.pause()
        for number, by in enumerate(("r", "tick", "r"), start=2):
            app.tick() if by == "tick" else await pilot.press("r")
            await pilot.pause()
            assert len(client.of("snapshot")) == len(client.of("health")) == number


class Again(ByHand):
    """Cancels what runs and refreshes, in one handler."""

    BINDINGS = [("x", "again", "")]

    async def action_again(self) -> None:
        self.workers.cancel_all()
        await self.action_refresh()


@limited
@EAGER
@pytest.mark.parametrize("held", ["snapshot", "health"])
async def test_after_a_cancelled_refresh_the_next_one_asks(held: str, tasks: str) -> None:
    use_tasks(tasks)
    client = HeldClient(hold=held)
    app = tui(client)
    async with app.run_test() as pilot:
        await pilot.pause()
        app.workers.cancel_all()
        await pilot.pause()
        assert client.last(held).cancelled == 1
        await pilot.press("r")
        assert len(client.of("snapshot")) == 2
        client.last(held).let(client.roll_up if held == "snapshot" else HEALTH)
        await pilot.pause()
        assert sessions(app).row_count == 4


@limited
@EAGER
async def test_a_refresh_in_the_handler_that_cancels(tasks: str) -> None:
    use_tasks(tasks)
    client = HeldClient(hold="snapshot", slow=0.3)
    app = tui(client, Again)
    async with app.run_test() as pilot:
        await pilot.pause()
        await pilot.press("x")
        assert [call.open for call in client.of("snapshot")] == [False, True]


@limited
@EAGER
async def test_a_refresh_that_is_cancelled_before_it_begins_blocks_nothing(tasks: str) -> None:
    use_tasks(tasks)
    client = HeldClient()
    app = tui(client)
    async with app.run_test() as pilot:
        await pilot.pause()
        client.hold = {"snapshot"}
        await app.action_refresh()
        app.workers.cancel_all()
        sent = len(client.of("snapshot"))
        assert sent == (2 if tasks == "eager" else 1), "an eager task has begun by then"
        await pilot.pause()
        await pilot.press("r")
        assert len(client.of("snapshot")) == sent + 1


@limited
@EAGER
@pytest.mark.parametrize("replaced", [False, True])
async def test_a_cancelled_refresh_that_is_answered_does_nothing_more(replaced: bool, tasks: str) -> None:
    use_tasks(tasks)
    client = HeldClient(hold="snapshot", stubborn=True)
    app = tui(client)
    async with app.run_test() as pilot:
        await pilot.pause()
        app.workers.cancel_all()
        await pilot.pause()
        old = client.last("snapshot")
        if replaced:
            await pilot.press("r")
            client.last("snapshot").let(roll_up("new"))
            await pilot.pause()
        sent = len(client.calls)
        old.let(roll_up("old", "older"))
        await pilot.pause()
        assert sessions(app).current_run_id() == ("new" if replaced else None)
        assert len(client.calls) == sent


@limited
@EAGER
@pytest.mark.parametrize("replaced", [False, True])
async def test_a_cancelled_refresh_whose_health_is_answered_draws_nothing(replaced: bool, tasks: str) -> None:
    use_tasks(tasks)
    client = HeldClient("old", hold="health", stubborn=True)
    app = tui(client)
    async with app.run_test() as pilot:
        await pilot.pause()
        app.workers.cancel_all()
        await pilot.pause()
        old = client.last("health")
        client.hold, client.roll_up = set(), roll_up("new")
        if replaced:
            await pilot.press("r")
        old.let(HEALTH)
        await pilot.pause()
        assert client.traces() == (["new"] if replaced else [])
        assert sessions(app).current_run_id() == ("new" if replaced else None)


# Rows 7 to 10: the two beside each other, the timer, the pause.


class WithWork(ByHand):
    """Has work of its own that wants to be alone in the default group."""

    async def _work(self) -> None:
        await asyncio.sleep(0)

    def work(self) -> None:
        self.run_worker(self._work, exclusive=True)


@limited
async def test_the_work_of_a_subclass_disturbs_neither() -> None:
    client = HeldClient()
    app = tui(client, WithWork)
    async with app.run_test() as pilot:
        await pilot.pause()
        sessions(app).focus()
        client.hold = {"snapshot", "trace"}
        await pilot.press("down", "r")
        app.work()
        await pilot.pause()
        held = client.last("trace"), client.last("snapshot")
        assert [call.open for call in held] == [True, True]
        held[0].let(trace("mine"))
        await pilot.pause()
        assert "mine" in shown(app)
        client.hold = set()
        held[1].let(roll_up("r1", "new"))
        await pilot.pause()
        assert sessions(app).row_count == 2


@limited
async def test_a_slow_trace_does_not_stop_the_refreshes() -> None:
    client = HeldClient(hold="trace")
    app = tui(client, every=0.1)
    async with app.run_test():
        until = time.monotonic() + 15
        while len(client.of("snapshot")) < 3 and time.monotonic() < until:
            await asyncio.sleep(0.02)
        assert len(client.of("snapshot")) >= 3
        assert client.traces() == ["r0"]


class RefreshesItsOwnWay(ByHand):
    async def action_refresh(self) -> None:
        raise AssertionError("the timer has nothing to do with the key")


@limited
async def test_the_timer_does_not_call_the_action_of_the_key() -> None:
    client = HeldClient()
    app = tui(client, RefreshesItsOwnWay)
    async with app.run_test() as pilot:
        await pilot.pause()
        app.tick()
        await pilot.pause()
    assert len(client.of("snapshot")) == 2


@limited
async def test_the_timer_does_not_wait_for_the_first_refresh() -> None:
    client = HeldClient(hold="snapshot")
    app = tui(client)
    async with app.run_test() as pilot:
        await pilot.pause()
        app.workers.cancel_all()
        await pilot.pause()
        app.tick()
        await pilot.pause()
        assert len(client.of("snapshot")) == 2


@limited
async def test_a_pause_during_a_refresh() -> None:
    client = HeldClient(hold="snapshot")
    app = tui(client)
    async with app.run_test() as pilot:
        await pilot.pause()
        await pilot.press("p")
        client.hold = set()
        client.last("snapshot").let(client.roll_up)
        await pilot.pause()
        assert sessions(app).row_count == 4, "the refresh in flight still draws"
        app.tick()
        app.tick()
        await pilot.pause()
        await pilot.pause()
        assert len(client.of("snapshot")) == 1
        await pilot.press("r")
        assert len(client.of("snapshot")) == 2
        sessions(app).focus()
        await pilot.press("down")
        assert client.traces()[-1] == "r1"


@limited
@EAGER
async def test_never_more_than_one_of_each(tasks: str) -> None:
    use_tasks(tasks)
    client = HeldClient()
    app = tui(client)
    async with app.run_test() as pilot:
        await pilot.pause()
        sessions(app).focus()
        client.hold = {"snapshot", "trace"}
        refreshes, traces = len(client.of("snapshot")), len(client.traces())
        for step in ("down", "r", "tick", "down", "enter", "r", "tick", "1", "focus", "up"):
            if step == "tick":
                app.tick()
            elif step == "focus":
                sessions(app).focus()
            else:
                await pilot.press(step)
            await pilot.pause()
            for kind in ("snapshot", "trace"):
                assert sum(call.open for call in client.of(kind)) <= 1, (step, kind)
        assert len(client.of("snapshot")) == refreshes + 1
        assert client.traces()[traces:] == ["r1", "r2", "r2", "r1"]


# Row 11: selections.


@limited
async def test_the_answer_to_an_earlier_selection_is_not_drawn() -> None:
    client = HeldClient(hold="trace", stubborn=True)
    app = tui(client)
    async with app.run_test() as pilot:
        await pilot.pause()
        sessions(app).focus()
        first = client.last("trace")
        await pilot.press("down")
        second = client.last("trace")
        assert (first.run_id, first.cancelled, second.run_id, second.open) == ("r0", 1, "r1", True)
        second.let(trace("second"))
        await pilot.pause()
        assert shown(app).startswith("run r1 · from-r1") and "second" in shown(app)
        first.let(trace("first"))
        await pilot.pause()
        assert "second" in shown(app)


@limited
async def test_two_rows_with_one_id_are_two_selections() -> None:
    client = HeldClient({"id": "x", "source": "one"}, {"id": "x", "source": "two"}, hold="trace", stubborn=True)
    app = tui(client)
    async with app.run_test() as pilot:
        await pilot.pause()
        sessions(app).focus()
        first = client.last("trace")
        await pilot.press("down")
        assert client.traces() == ["x", "x"]
        first.let(trace("first"))
        await pilot.pause()
        assert "first" not in shown(app)
        client.last("trace").let(trace("second"))
        await pilot.pause()
        assert shown(app).startswith("run x · two") and "second" in shown(app)


@limited
async def test_an_answer_between_the_cursor_and_its_event_is_not_drawn() -> None:
    client = HeldClient(hold="trace")
    app = tui(client)
    async with app.run_test() as pilot:
        await pilot.pause()
        before = shown(app)
        sessions(app).move_cursor(row=1)
        client.last("trace").let(trace("of r0"))
        for _ in range(20):
            await asyncio.sleep(0)
            assert "of r0" not in shown(app)
        await pilot.pause()
        assert client.traces() == ["r0", "r1"]
        assert before != shown(app) == "run r1 · from-r1 · running\n\n(loading…)"


@limited
async def test_enter_on_the_row_that_is_shown_asks_again() -> None:
    client = HeldClient(hold="trace")
    app = tui(client)
    async with app.run_test() as pilot:
        await pilot.pause()
        sessions(app).focus()
        await pilot.press("enter")
        assert app.query_one(TabbedContent).active == "inspector"
        assert [(call.run_id, call.open) for call in client.of("trace")] == [("r0", False), ("r0", True)]


# Rows 12 and 13: after a refresh.


class Counting(ByHand):
    """Counts the highlight events of the Sessions table."""

    events = 0

    def on_data_table_row_highlighted(self, event: DataTable.RowHighlighted) -> None:
        self.events += isinstance(event.data_table, SessionsPane)


def _fails(*_: Any) -> None:
    raise RuntimeError("a pane that fails")


@limited
@pytest.mark.parametrize(
    ("runs", "row", "after", "asked"),
    [
        (("r0", "r1"), 0, ("r0", "r1"), "r0"),
        (("r0", "r1", "r2", "r3"), 3, ("r0", "r1", "r2", "r3"), "r3"),
        (("a", "b", "b"), 2, ("a", "b", "b"), "b"),
        (("r0", "r1"), 1, ("new", "r0", "r1"), "r1"),
    ],
    ids=["first row", "fourth row", "repeated id", "a new run above"],
)
async def test_a_refresh_asks_once_for_the_run_under_the_cursor(
    runs: tuple[str, ...], row: int, after: tuple[str, ...], asked: str
) -> None:
    client = HeldClient(*runs)
    app = tui(client, Counting)
    async with app.run_test() as pilot:
        await pilot.pause()
        sessions(app).focus()
        for _ in range(row):
            await pilot.press("down")
        app.events, before = 0, len(client.traces())
        client.roll_up = roll_up(*after)
        await pilot.press("r")
        assert client.traces()[before:] == [asked]
        assert app.events == 0
        assert shown(app).startswith(f"run {asked} · from-{asked}")
        await pilot.press("down" if sessions(app).cursor_row == 0 else "up")
        assert app.events == 1, "a key still is a selection"


class Turns(ByHand):
    """Notes when a refresh has its last answer, when it asks for the trace, and when others get a turn."""

    def __init__(self, **options: Any) -> None:
        super().__init__(**options)
        self.order: list[str] = []

    def run_worker(self, *args: Any, **options: Any) -> Any:
        self.order.append("worker")
        return super().run_worker(*args, **options)


class Noting(HeldClient):
    app: Turns

    async def health(self) -> FetchResult:
        result = await super().health()
        self.app.order.append("health")
        asyncio.get_running_loop().call_soon(self.app.order.append, "others")
        return result


@limited
async def test_nobody_sees_half_a_refresh() -> None:
    """From the last answer to the request for the trace nothing else gets a turn: no key and no selection."""
    client = Noting()
    client.app = app = tui(client, Turns)
    async with app.run_test() as pilot:
        await pilot.pause()
        app.order.clear()
        await pilot.press("r")
    assert app.order == ["worker", "health", "worker", "others"]


@limited
@pytest.mark.parametrize(("tab", "table"), [("2", ToolsPane), ("1", QueuePane)])
async def test_only_the_sessions_table_selects_a_run(tab: str, table: Any) -> None:
    """The other tables have no cursor, until a subclass gives them one."""
    client = HeldClient()
    client.roll_up = answer(
        {
            "sessions": [{"id": "r0"}, {"id": "r1"}],
            "tools": [{"name": "a"}, {"name": "b"}],
            "queues": [{"channel": "a", "kind": "q", "depth": 1}, {"channel": "b", "kind": "q", "depth": 1}],
        }
    )
    app = tui(client)
    async with app.run_test() as pilot:
        await pilot.pause()
        await pilot.press(tab)
        app.query_one(table).cursor_type = "row"
        app.query_one(table).focus()
        await pilot.pause()
        await pilot.press("down", "enter")
        assert app.query_one(table).cursor_row == 1
        assert client.traces() == ["r0"], "from the refresh"


@limited
async def test_a_sessions_pane_that_fails_posts_no_event(monkeypatch: pytest.MonkeyPatch) -> None:
    client = HeldClient()
    app = tui(client, Counting)
    async with app.run_test() as pilot:
        await pilot.pause()
        sessions(app).focus()
        await pilot.press("down")
        app.events, before = 0, len(client.traces())
        monkeypatch.setattr(SessionsPane, "update_sessions", _fails)
        await pilot.press("r")
        assert (app.events, len(client.traces())) == (0, before)
        assert shown(app) == "(no session selected)"


@limited
async def test_refreshes_leave_the_trace_on_its_way_alone() -> None:
    client = HeldClient(hold="trace")
    app = tui(client)
    async with app.run_test() as pilot:
        await pilot.pause()
        for status in ("running", "running", "completed"):
            client.roll_up = roll_up({"id": "r0", "source": "s", "status": status})
            await pilot.press("r")
        assert (len(client.of("snapshot")), client.traces()) == (4, ["r0"])
        client.last("trace").let(trace("mine"))
        await pilot.pause()
        assert shown(app).startswith("run r0 · s · completed") and "mine" in shown(app)


@limited
async def test_the_selected_run_goes_while_its_trace_is_on_its_way() -> None:
    client = HeldClient(hold="trace", stubborn=True)
    app = tui(client)
    async with app.run_test() as pilot:
        await pilot.pause()
        gone = client.last("trace")
        client.roll_up = roll_up("n0", "n1")
        await pilot.press("r")
        assert (gone.cancelled, client.traces()) == (1, ["r0", "n0"])
        gone.let(trace("gone"))
        await pilot.pause()
        assert "gone" not in shown(app)
        client.last("trace").let(trace("new"))
        await pilot.pause()
        assert shown(app).startswith("run n0 · from-n0") and "new" in shown(app)


# Row 14: nothing to ask for.


@limited
@pytest.mark.parametrize("stubborn", [False, True])
@pytest.mark.parametrize("case", ["empty", "no list", "a pane that fails", "no id", "no object", "no id, selected"])
async def test_nothing_to_ask_for(case: str, stubborn: bool, monkeypatch: pytest.MonkeyPatch) -> None:
    client = HeldClient("r0", NOBODY, stubborn=stubborn)
    app = tui(client)
    async with app.run_test() as pilot:
        await pilot.pause()
        sessions(app).focus()
        assert "steps of r0" in shown(app)
        client.hold = {"trace"}
        await pilot.press("r")
        held, sent = client.last("trace"), len(client.traces())
        assert held.open
        if case == "no id, selected":
            await pilot.press("down")
        else:
            if case == "a pane that fails":
                monkeypatch.setattr(SessionsPane, "update_sessions", _fails)
            client.roll_up = {"empty": roll_up(), "no list": answer({"sessions": 5}), "no id": roll_up(NOBODY), "no object": answer({"sessions": [5]})}.get(case, client.roll_up)
            await pilot.press("r")
        expected = {"no id": "run ? · bad · done\n\n?", "no object": "run ?\n\n?"}.get(case.split(",")[0], "(no session selected)")
        assert shown(app) == expected
        assert held.cancelled == 1
        held.let(trace("late"))
        await pilot.pause()
        assert (shown(app), len(client.traces())) == (expected, sent)


# Row 15: a trace that a subclass cancelled.


@limited
@pytest.mark.parametrize("then", ["r", "tick", "enter"])
async def test_after_a_cancelled_trace_the_next_one_asks(then: str) -> None:
    client = HeldClient(hold="trace")
    app = tui(client)
    async with app.run_test() as pilot:
        await pilot.pause()
        sessions(app).focus()
        app.workers.cancel_all()
        await pilot.pause()
        app.tick() if then == "tick" else await pilot.press(then)
        await pilot.pause()
        assert client.traces() == ["r0", "r0"]
        client.last("trace").let(trace("mine"))
        await pilot.pause()
        assert "mine" in shown(app)


class CancelsAtOnce(ByHand):
    """Cancels a worker in the step that starts it, once ``armed``."""

    armed = False

    def run_worker(self, *args: Any, **options: Any) -> Any:
        worker = super().run_worker(*args, **options)
        if self.armed:
            worker.cancel()
        return worker


@limited
@EAGER
async def test_a_trace_that_is_cancelled_before_it_begins_blocks_nothing(tasks: str) -> None:
    use_tasks(tasks)
    client = HeldClient()
    app = tui(client, CancelsAtOnce)
    async with app.run_test() as pilot:
        await pilot.pause()
        client.hold, app.armed = {"trace"}, True
        sessions(app).move_cursor(row=1)
        await pilot.pause()
        app.armed = False
        assert client.traces() == ["r0"] + ["r1"] * (tasks == "eager")
        client.hold = set()
        await pilot.press("r")
        assert client.traces()[-1] == "r1" and "steps of r1" in shown(app)


@limited
async def test_a_cancelled_trace_that_is_answered_is_not_drawn() -> None:
    client = HeldClient(hold="trace", stubborn=True)
    app = tui(client)
    async with app.run_test() as pilot:
        await pilot.pause()
        app.workers.cancel_all()
        await pilot.pause()
        client.last("trace").let(trace("late"))
        await pilot.pause()
        assert "late" not in shown(app)


# Row 16: leaving.


async def _hold(app: Any, pilot: Any, client: HeldClient, what: str) -> int:
    """Has a refresh, a trace or both on their way, and says how many calls there have been."""
    sessions(app).focus()
    client.hold = {"snapshot", "trace"} if what == "both" else {what}
    if what != "snapshot":
        await pilot.press("down")
    if what != "trace":
        await pilot.press("r")
    client.log.clear()
    return len(client.calls)


@limited
@pytest.mark.parametrize("how", ["q", "ctrl+q", "leave"])
@pytest.mark.parametrize("held", ["snapshot", "trace", "both", "both, eager"])
@pytest.mark.parametrize("slow", [0.0, 0.3])
async def test_leaving_with_work_on_its_way(how: str, held: str, slow: float) -> None:
    use_tasks("eager" if "eager" in held else "plain")
    client = HeldClient(slow=slow)
    app = tui(client)
    async with app.run_test() as pilot:
        await pilot.pause()
        sent = await _hold(app, pilot, client, held.split(",")[0])
        if how != "leave":
            await pilot.press(how)
    calls = 2 if "both" in held else 1
    assert app.return_code == (None if how == "leave" else 0)
    assert sorted(client.log[:-1]) == ["cancelled"] * calls + ["ended"] * calls
    assert client.log[-1] == "aclose"
    assert len(client.calls) == sent


@limited
@pytest.mark.parametrize("how", ["q", "leave"])
async def test_a_replaced_request_is_waited_for_as_well(how: str) -> None:
    client = HeldClient(slow=0.3)
    app = tui(client)
    async with app.run_test() as pilot:
        await pilot.pause()
        sessions(app).focus()
        client.hold = {"trace"}
        await pilot.press("down")
        client.hold = set()
        sessions(app).move_cursor(row=2)
        while not client.last("trace").ended or client.traces()[-1] != "r2":
            await asyncio.sleep(0)
        assert client.log == ["cancelled"], "the one before has not ended yet"
        if how == "q":
            await pilot.press("q")
    assert client.log == ["cancelled", "ended", "aclose"]


@limited
@pytest.mark.parametrize("how", ["q", "leave"])
@pytest.mark.parametrize("held", ["snapshot", "health"])
@pytest.mark.parametrize("after", [0.1, 0.8])
async def test_nothing_is_sent_after_leaving(how: str, held: str, after: float) -> None:
    client = HeldClient(stubborn=True)
    app = tui(client)
    async with app.run_test() as pilot:
        await pilot.pause()
        client.hold = {held}
        await pilot.press("r")
        late, sent = client.last(held), len(client.calls)
        assert late.open
        asyncio.get_running_loop().call_later(after, late.let, client.roll_up if held == "snapshot" else HEALTH)
        if how == "q":
            await pilot.press("q")
    while not late.ended:
        await asyncio.sleep(0.02)
    await asyncio.sleep(0.1)
    assert [(call.kind, call.run_id) for call in client.calls[sent:]] == []
    assert client.log.count("aclose") == 1


@limited
@pytest.mark.parametrize("how", ["q", "leave"])
async def test_a_client_that_does_not_stop_cannot_hold_the_app(how: str) -> None:
    client = HeldClient(stubborn=True)
    app = tui(client)
    async with app.run_test() as pilot:
        await pilot.pause()
        await _hold(app, pilot, client, "both")
        begun = time.monotonic()
        if how == "q":
            await pilot.press("q")
    assert time.monotonic() - begun < 2.5, "it waits for half a second"
    assert client.log == ["cancelled", "cancelled", "aclose"], "each call is cancelled once"


@limited
@pytest.mark.parametrize("how", ["q", "leave"])
@pytest.mark.parametrize("held", ["snapshot", "health", "trace", "both", "both, eager"])
@pytest.mark.parametrize("slow", [0.0, 0.8])
async def test_a_client_that_fails_when_the_user_leaves_changes_nothing(
    how: str, held: str, slow: float, capsys: pytest.CaptureFixture[str], tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """It is written to Textual's log. After 0.8 s the app no longer waits for the call."""
    log = tmp_path / "log"
    monkeypatch.setattr("textual.constants.LOG_FILE", str(log))
    use_tasks("eager" if "eager" in held else "plain")
    client = HeldClient(slow=slow)
    client.breaks = dict.fromkeys(["snapshot", "health", "trace"], NoRepr("broken client"))
    app = tui(client)
    async with app.run_test() as pilot:
        await pilot.pause()
        await _hold(app, pilot, client, held.split(",")[0])
        if how != "leave":
            await pilot.press(how)
    while not all(call.ended for call in client.calls):
        await asyncio.sleep(0.02)
    await asyncio.sleep(0.05)
    assert app.return_code == (None if how == "leave" else 0)
    assert client.log.count("aclose") == 1
    logged = log.read_text(encoding="utf-8")
    assert logged.count("while leaving: NoRepr") == (2 if "both" in held else 1)
    assert "broken client" not in logged
    said = capsys.readouterr()
    assert "broken client" not in said.out + said.err


@limited
async def test_a_client_that_fails_when_another_run_is_selected_ends_the_app() -> None:
    """Everywhere else the exception counts, also when the app itself has cancelled the call."""
    client = HeldClient()
    raised = RuntimeError("broken client")
    client.breaks = {"trace": raised}
    app = tui(client)
    with pytest.raises(WorkerFailed) as failed:
        async with app.run_test() as pilot:
            await pilot.pause()
            await _hold(app, pilot, client, "trace")
            await pilot.press("down")
    assert failed.value.error is raised
    assert app.return_code == 1


@limited
async def test_what_a_crash_cancels_does_not_replace_the_crash() -> None:
    """The crash cancels the refresh, whose own exception neither replaces the first nor makes it harmless."""
    client = HeldClient()
    raised = MemoryError("the first")
    client.breaks = {"snapshot": RuntimeError("the second")}
    app = tui(client)
    with pytest.raises(WorkerFailed) as failed:
        async with app.run_test() as pilot:
            await pilot.pause()
            await _hold(app, pilot, client, "snapshot")
            client.raises = {"trace": raised}
            await pilot.press("down")
    assert failed.value.error is raised
    assert app.return_code == 1


class LeavesAfterACrash(ByHand):
    """Asks to leave between a crash and the end of the app, like a ``q`` that was already waiting."""

    how: tuple[Any, ...] = ()

    def on_worker_state_changed(self, event: Worker.StateChanged) -> None:
        if event.state is WorkerState.ERROR:
            self.exit(*self.how)


@limited
@pytest.mark.parametrize(
    ("kind", "how", "code"),
    [("snapshot", (), 1), ("health", (), 1), ("trace", (), 1), ("trace", ("a result", 3, "a message"), 3)],
)
async def test_leaving_after_a_crash_is_still_a_crash(
    kind: str, how: tuple[Any, ...], code: int, capsys: pytest.CaptureFixture[str]
) -> None:
    client = HeldClient()
    raised = MemoryError("broken client")
    app = tui(client, LeavesAfterACrash)
    app.how = how
    with pytest.raises(WorkerFailed) as failed:
        async with app.run_test() as pilot:
            await pilot.pause()
            client.raises = {kind: raised}
            await pilot.press("r")
    assert failed.value.error is raised
    assert app.return_code == code
    assert app.return_value == (how[0] if how else None)
    assert ("1 of 2 errors shown" in capsys.readouterr().err) is bool(how), "Textual counts the message"


REAL = """
import sys
from tests.tui.held import HeldClient, tui
client = HeldClient(slow=float(sys.argv[1]))
if sys.argv[2] == "breaks":
    client.breaks = dict.fromkeys(["snapshot", "trace"], RuntimeError("broken client"))
app = tui(client)
async def leave(pilot):
    await pilot.pause()
    client.hold = {"snapshot", "trace"}
    await app.action_refresh()
    app.query_one("#sessions").move_cursor(row=1)
    await pilot.pause()
    await pilot.press("q")
app.run(headless=True, auto_pilot=leave)
print(app.return_code, *client.log)
"""


@pytest.mark.parametrize("ends", ["cancelled", "breaks"])
@pytest.mark.parametrize("slow", ["0", "0.3"])
def test_leaving_prints_nothing(slow: str, ends: str) -> None:
    """Through ``app.run()``, in a process of its own: with eager tasks where Python has them."""
    root = Path(__file__).resolve().parents[2]
    done = subprocess.run([sys.executable, "-c", REAL, slow, ends], cwd=root, capture_output=True, text=True, timeout=60)

    said = done.stdout.split()
    assert (said[:1], said[-1:], sorted(said[1:-1])) == (["0"], ["aclose"], ["cancelled"] * 2 + ["ended"] * 2), done.stderr
    assert done.stderr == ""


CRASH = """
import sys
from tests.tui.held import HeldClient, NoRepr, tui
client = HeldClient()
app = tui(client)
async def crash(pilot):
    await pilot.pause()
    client.raises = {"snapshot": {"plain": RuntimeError, "no repr": NoRepr}[sys.argv[1]]("broken client")}
    await app.action_refresh()
    await pilot.pause()
app.run(headless=True, auto_pilot=crash)
print(app.return_code, *client.log)
"""


@pytest.mark.parametrize("error", ["plain", "no repr"])
def test_the_program_ends_after_a_crash(error: str) -> None:
    """By itself, also when the exception has no ``repr``: Textual asks for it, and would drop the crash."""
    root = Path(__file__).resolve().parents[2]
    done = subprocess.run([sys.executable, "-c", CRASH, error], cwd=root, capture_output=True, text=True, timeout=30)

    assert done.stdout.split() == ["1", "aclose"], done.stderr
    assert "RuntimeError: broken client" in done.stderr or error == "no repr"
    assert "Traceback" in done.stderr and "NoRepr" in done.stderr or error == "plain"


@limited
@pytest.mark.parametrize("kind", ["snapshot", "health", "trace"])
async def test_an_exception_without_a_repr_ends_the_app_as_well(kind: str) -> None:
    client = HeldClient()
    raised = NoRepr("broken client")
    app = tui(client)
    with pytest.raises(WorkerFailed) as failed:
        async with app.run_test() as pilot:
            await pilot.pause()
            client.raises = {kind: raised}
            await pilot.press("r")
    assert failed.value.error.__cause__ is raised
    assert app.return_code == 1


class WorksOn(ByHand):
    """A subclass whose own worker fails, and whose handler goes on after ``exit()``."""

    BINDINGS = [("f", "fail", ""), ("e", "leave", "")]
    client: HeldClient

    def action_fail(self) -> None:
        async def fail() -> None:
            raise RuntimeError("not a request")

        self.run_worker(fail())

    def on_worker_state_changed(self, event: Worker.StateChanged) -> None:
        if event.state is WorkerState.ERROR:
            self.exit()

    async def action_leave(self) -> None:
        self.exit()
        for call in self.client.calls:
            call.let(self.client.roll_up if call.kind == "snapshot" else HEALTH if call.kind == "health" else trace("late"))
        await asyncio.sleep(0.1)
        self.seen = shown(self)


@limited
async def test_leaving_after_any_crash_is_still_a_crash() -> None:
    app = tui(HeldClient(), WorksOn)
    with pytest.raises(WorkerFailed):
        async with app.run_test() as pilot:
            await pilot.pause()
            await pilot.press("f")
    assert app.return_code == 1


@limited
@pytest.mark.parametrize("held", ["snapshot", "health", "trace"])
async def test_an_answer_after_exit_does_nothing_more(held: str) -> None:
    """Textual cancels the workers only when it comes to the end of the handler that called ``exit()``."""
    client = HeldClient()
    app = tui(client, WorksOn)
    app.client = client
    async with app.run_test() as pilot:
        await pilot.pause()
        sent = await _hold(app, pilot, client, held)
        before = shown(app)
        await pilot.press("e")
    assert [(call.kind, call.run_id) for call in client.calls[sent:]] == []
    assert app.seen == before


class Unmounts(ByHand):
    unmounting = False

    def on_unmount(self) -> None:
        self.unmounting = True  # Textual calls the handler of the base class next


@limited
@pytest.mark.parametrize("crash", [False, True])
async def test_the_client_is_closed_when_the_wait_is_cancelled(crash: bool, capsys: pytest.CaptureFixture[str]) -> None:
    """As by Ctrl+C at the shell right after ``q``: ``asyncio.run`` then cancels every task that is left.
    After a crash the traceback still has to come."""
    client = HeldClient(stubborn=True)
    others = asyncio.all_tasks()
    app = tui(client, Unmounts)
    running = asyncio.ensure_future(app.run_async(headless=True))
    while not client.of("trace"):
        await asyncio.sleep(0.01)
    client.hold = {"snapshot"}
    app.tick()
    while len(client.of("snapshot")) < 2:
        await asyncio.sleep(0.01)
    if crash:
        client.raises = {"trace": RuntimeError("broken client")}
        app.call_later(sessions(app).move_cursor, row=1)
    else:
        app.exit()
    while not app.unmounting:
        await asyncio.sleep(0.01)
    await asyncio.sleep(0.05)
    left = asyncio.all_tasks() - others
    for task in left:
        task.cancel()
    await asyncio.wait(left, timeout=1)  # the client's call does not end
    assert running.done()
    assert client.log.count("aclose") == 1
    assert ("RuntimeError: broken client" in capsys.readouterr().err) is crash


# Rows 17 and 18.

FAILURES = pytest.mark.parametrize(
    ("kind", "error"), [(kind, error) for kind in ("snapshot", "health", "trace") for error in (MemoryError, RuntimeError)]
)


@limited
@FAILURES
async def test_an_exception_in_the_client_ends_the_app(
    kind: str, error: type[Exception], capsys: pytest.CaptureFixture[str]
) -> None:
    client = HeldClient()
    app = tui(client)
    raised = error("broken client")
    with pytest.raises(WorkerFailed) as failed:
        async with app.run_test() as pilot:
            await pilot.pause()
            client.raises = {kind: raised}
            await pilot.press("r")
    assert failed.value.error is raised
    assert app.return_code == 1
    assert client.log == ["aclose"]
    said = capsys.readouterr().err
    assert "Traceback" in said and f"{error.__name__}: broken client" in said


@limited
async def test_a_trace_that_fails_during_a_refresh_ends_the_app_as_well() -> None:
    client = HeldClient()
    app = tui(client)
    with pytest.raises(WorkerFailed):
        async with app.run_test() as pilot:
            await pilot.pause()
            sessions(app).focus()
            client.hold = {"snapshot"}
            await pilot.press("r")
            client.raises = {"trace": RuntimeError("broken client")}
            await pilot.press("down")
    assert app.return_code == 1
    assert client.log == ["cancelled", "ended", "aclose"]


class Watching(ByHand):
    """Hears of every worker."""

    def __init__(self, **options: Any) -> None:
        super().__init__(**options)
        self.heard: set[tuple[str, str]] = set()
        self.said: set[str] = set()

    def on_worker_state_changed(self, event: Worker.StateChanged) -> None:
        self.heard.add((event.worker.group, event.state.name))
        self.said.add(event.worker.description)


@limited
async def test_a_subclass_hears_of_the_two_workers() -> None:
    app = tui(HeldClient(), Watching)
    async with app.run_test() as pilot:
        await pilot.pause()
        groups = {group for group, state in app.heard if state == "SUCCESS"}
    assert len(groups - {"default"}) == 2, app.heard
    assert not any("r0" in text for text in app.said), "Textual logs it, and the server chose the id"


