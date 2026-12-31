"""Every pane draws a bounded amount and says when it left something out (T-0056).

The rows are those of ``reports/T-0056/test-plan.md`` in the epic's folder.
"""

from __future__ import annotations

import subprocess
import sys
from pathlib import Path
from typing import Any

import pytest

pytest.importorskip("textual")

from textual.app import App, ComposeResult  # noqa: E402

from cantus.tui.app import CantusTUI  # noqa: E402
from cantus.tui.client import COMPRESSED, TIMED_OUT, TOO_LARGE, FetchResult  # noqa: E402
from cantus.tui.widgets import (  # noqa: E402
    NO_TRACE_TEXT,
    DataflowPane,
    HealthPane,
    InspectorPane,
    PermissionsPane,
    QueuePane,
    SessionsPane,
    ToolsPane,
    format_dataflow,
    format_inspector_header,
    format_replay,
    format_step,
)
from tests.tui.test_server_values import StubClient, _app, _drawn_rows, _drawn_text  # noqa: E402

pytestmark = pytest.mark.filterwarnings("error::cantus.CantusDeprecationWarning")
asynchronous = pytest.mark.anyio("asyncio")

ROWS, VALUE, PANE, LINE, HEALTH = 1000, 500, 50_000, 80, 24
TABS = {
    SessionsPane: "1", QueuePane: "1", HealthPane: "1", ToolsPane: "2", PermissionsPane: "3",
    DataflowPane: "4", InspectorPane: "5",
}
TITLES = {pane: pane.__name__.removesuffix("Pane") for pane in TABS}
SIZES = pytest.mark.parametrize("size", [(140, 40), (80, 24)], ids=["140x40", "80x24"])


def client(*, steps: Any = None, version: str = "0", **snapshot: Any) -> StubClient:
    """A healthy server with one session, of which the arguments replace a part."""
    base: dict[str, Any] = {"sessions": [{"id": "r1"}], "tools": [], "queues": [], "permissions": {}, "dataflow": {}}
    return StubClient({**base, **snapshot}, {"cantus_version": version}, {"steps": steps})


def nodes(count: int) -> dict[str, Any]:
    return {"nodes": [{"id": f"n{i}", "kind": "k"} for i in range(count)], "edges": []}


def titles(app: CantusTUI) -> dict[type, Any]:
    return {pane: app.query_one(pane).border_title for pane in TABS}


def screen(app: App[Any]) -> str:
    """What the terminal shows now."""
    return "\n".join("".join(part.text for part in line) for line in app.screen._compositor.render_strips())


# Rows 1 to 4: tables.


@asynchronous
@pytest.mark.parametrize("count", [999, 1000, 1001])
async def test_a_table_draws_the_first_thousand_items_and_counts_the_rest(count: int) -> None:
    items = {
        "sessions": [{"id": f"r{i}"} for i in range(count)],
        "tools": [{"name": f"r{i}"} for i in range(count)],
        "queues": [{"channel": f"r{i}"} for i in range(count)],
    }
    notice = " · 1 hidden" if count == 1001 else ""
    app = _app(client(**items))
    async with app.run_test(size=(140, 40)) as pilot:
        await pilot.pause()
        for pane in (SessionsPane, ToolsPane, QueuePane):
            table = app.query_one(pane)
            assert [str(row[0]) for row in _drawn_rows(table)] == [f"r{i}" for i in range(min(count, ROWS))]
            assert table.border_title == TITLES[pane] + notice


@asynchronous
async def test_the_cursor_and_the_selected_run_stay_within_the_drawn_rows() -> None:
    server = client(sessions=[{"id": f"r{i}"} for i in range(1001)])
    app = _app(server)
    async with app.run_test(size=(140, 40)) as pilot:
        await pilot.pause()
        sessions = app.query_one(SessionsPane)
        sessions.move_cursor(row=5000)
        await pilot.pause()
        assert (sessions.cursor_row, sessions.current_run_id()) == (999, "r999")

        # The selected run moves to the first place that is not drawn.
        server.results["snapshot"]["sessions"].insert(0, {"id": "new"})
        await app.action_refresh()
        await pilot.pause()
        assert sessions.row_count == ROWS
        assert (sessions.cursor_row, sessions.current_run_id()) == (0, "new")


@asynchronous
async def test_a_selected_run_that_the_text_limit_hides_is_given_up() -> None:
    """Every run is still there, in the same place; only the others' texts have grown (TR-36, as read in the plan)."""
    server = client(sessions=[{"id": f"r{i}", "source": "s" * 40} for i in range(200)])
    app = _app(server)
    async with app.run_test(size=(140, 40)) as pilot:
        await pilot.pause()
        sessions = app.query_one(SessionsPane)
        sessions.move_cursor(row=150)
        await pilot.pause()
        assert sessions.current_run_id() == "r150"

        for session in server.results["snapshot"]["sessions"]:
            if session["id"] != "r150":
                session["source"] = "s" * VALUE
        await app.action_refresh()
        await pilot.pause()
        assert sessions.row_count < 100
        assert (sessions.cursor_row, sessions.current_run_id()) == (0, "r0")


@asynchronous
async def test_items_that_are_no_objects_count_and_the_whole_list_is_used_elsewhere() -> None:
    running = {"id": "last", "source": "tool:add", "status": "running"}
    app = _app(client(sessions=[0] * 1000 + ["x", running], tools=[{"name": "add"}]))
    async with app.run_test(size=(140, 40)) as pilot:
        await pilot.pause()
        sessions = app.query_one(SessionsPane)
        assert _drawn_rows(sessions) == [["?"] * 5] * ROWS
        assert sessions.border_title == "Sessions · 2 hidden"
        assert "runs 1002 · running 1 ·" in _drawn_text(app.query_one(HealthPane))
        assert _drawn_rows(app.query_one(ToolsPane)) == [["add", "", "—", "active"]]


# Rows 5 to 7: the notice.

LONG = "x" * 5000
HIDING: dict[type, dict[str, Any]] = {
    SessionsPane: {"sessions": [{"id": "r1"}] * 1001},
    ToolsPane: {"tools": [{}] * 1001},
    QueuePane: {"queues": [{}] * 1001},
    PermissionsPane: {"permissions": {"gated_routes": ["r" * 98] * 501}},
    DataflowPane: {"dataflow": nodes(1001)},
    InspectorPane: {"steps": [{}] * 1001},
}
CUTTING: dict[type, dict[str, Any]] = {
    SessionsPane: {"sessions": [{"id": "r1", "started_at": LONG}]},
    ToolsPane: {"tools": [{"name": LONG}]},
    QueuePane: {"queues": [{"kind": LONG}]},
    PermissionsPane: {"permissions": {"auth_mode": LONG}},
    DataflowPane: {"dataflow": {"nodes": [{"id": LONG}]}},
    InspectorPane: {"steps": [{"summary": LONG}]},
    HealthPane: {"version": LONG},
}


@asynchronous
async def test_the_plain_title_comes_back_when_the_reason_is_gone() -> None:
    # Health shows the auth mode too, so its title follows the Permissions of CUTTING as well.
    full, plain = client(), dict(TITLES)
    for wrong in (HIDING, CUTTING):
        reasons: dict[str, Any] = {k: v for case in wrong.values() for k, v in case.items()}
        noticed = {p: f"{TITLES[p]} · {'1 hidden' if wrong is HIDING else 'long text cut'}" for p in wrong}
        for after in (
            {},
            {"dataflow": {"nodes": [], "edges": []}, "sessions": [], "tools": [], "queues": []},
            {"dataflow": 0, "sessions": 0, "tools": 0, "queues": 0, "permissions": 0},
        ):
            app = _app(full)
            full.results = client(**reasons).results
            async with app.run_test(size=(140, 40)) as pilot:
                await pilot.pause()
                assert {**plain, **noticed} == titles(app)
                full.results = client(**after).results
                await app.action_refresh()
                await pilot.pause()
                assert titles(app) == plain, after


def _fails_with_a_reason(pane: Any, bounded: Any = None) -> None:
    if bounded is not None:
        raise RuntimeError
    pane.border_title = pane.BORDER_TITLE


@asynchronous
async def test_a_number_goes_before_a_cut() -> None:
    app = _app(client(tools=[{"name": LONG}] * 1001))
    async with app.run_test(size=(140, 40)) as pilot:
        await pilot.pause()
        tools = app.query_one(ToolsPane)
        assert tools.border_title == f"Tools · {1001 - tools.row_count} hidden"


@asynchronous
async def test_the_same_in_panes_of_lines() -> None:
    routes = [LONG, *(f"/{i:097}" for i in range(510))]
    nodes, steps = [{"id": LONG}] + [{}] * 1000, [{"summary": LONG}] + [{}] * 1000
    app = _app(client(permissions={"gated_routes": routes}, dataflow={"nodes": nodes}, steps=steps))
    async with app.run_test(size=(140, 40)) as pilot:
        await pilot.pause()
        assert app.query_one(DataflowPane).border_title == "Dataflow · 1 hidden"
        assert app.query_one(InspectorPane).border_title == "Inspector · 1 hidden"
        assert app.query_one(PermissionsPane).border_title == f"Permissions · {511 - 1 - (PANE - VALUE - 3) // 100} hidden"


@asynchronous
@pytest.mark.parametrize("key", ["source", "status"])
@pytest.mark.parametrize("traced", [True, False], ids=["steps", "no trace"])
async def test_a_cut_in_the_header_of_the_inspector_is_told(key: str, traced: bool) -> None:
    server = client(sessions=[{"id": "r1", key: "s" * (LINE + 1)}], steps=[{}])

    async def not_found(run_id: str) -> FetchResult:
        return FetchResult(ok=True, data=None, status=404)

    if not traced:
        server.workflow = not_found  # type: ignore[method-assign]
    app = _app(server)
    async with app.run_test(size=(140, 40)) as pilot:
        await pilot.pause()
        assert (NO_TRACE_TEXT in _drawn_text(app.query_one(InspectorPane))) is not traced
        assert app.query_one(InspectorPane).border_title == "Inspector · long text cut"


@asynchronous
async def test_steps_that_are_no_list_leave_the_plain_title() -> None:
    server = client(steps=[{}] * 1001)
    app = _app(server)
    async with app.run_test(size=(140, 40)) as pilot:
        await pilot.pause()
        assert app.query_one(InspectorPane).border_title == "Inspector · 1 hidden"
        server.results["workflow"] = {"steps": 0}
        await app.action_refresh()
        await pilot.pause()
        assert _drawn_text(app.query_one(InspectorPane)).endswith("\n?")
        assert app.query_one(InspectorPane).border_title == "Inspector"


@asynchronous
async def test_a_failing_update_leaves_the_plain_title(monkeypatch: pytest.MonkeyPatch) -> None:
    app = _app(client(**{k: v for case in HIDING.values() for k, v in case.items()}))
    async with app.run_test(size=(140, 40)) as pilot:
        await pilot.pause()
        assert titles(app) != TITLES

        # The last thing an update does before it sets the title.
        monkeypatch.setattr("cantus.tui.widgets._set_title", _fails_with_a_reason)
        await app.action_refresh()
        await pilot.pause()
        assert titles(app) == TITLES


@asynchronous
@SIZES
@pytest.mark.parametrize("why", ["hidden", "cut"])
async def test_the_notice_is_on_the_screen_without_scrolling(why: str, size: tuple[int, int]) -> None:
    for pane, case in (HIDING if why == "hidden" else CUTTING).items():
        app = _app(client(**case))
        async with app.run_test(size=size) as pilot:
            await pilot.pause()
            await pilot.press(TABS[pane])
            await pilot.pause()
            notice = "1 hidden" if why == "hidden" else "long text cut"
            assert f" {TITLES[pane]} · {notice} " in screen(app)


@asynchronous
@SIZES
async def test_a_large_count_fits_into_the_title(size: tuple[int, int]) -> None:
    many = [0] * 500_000
    app = _app(client(tools=many, queues=many, dataflow={"nodes": many}, steps=many))
    async with app.run_test(size=size) as pilot:
        await pilot.pause()
        for pane in (QueuePane, ToolsPane, DataflowPane, InspectorPane):
            await pilot.press(TABS[pane])
            await pilot.pause()
            assert f" {TITLES[pane]} · 499000 hidden " in screen(app)
        app.query_one(SessionsPane).update_sessions(many)
        await pilot.press("1")
        await pilot.pause()
        assert " Sessions · 499000 hidden " in screen(app)


@asynchronous
async def test_a_pane_in_another_app_draws_its_border_and_keeps_its_own_title() -> None:
    class Mine(ToolsPane):
        BORDER_TITLE = "My tools"

    class Other(App[None]):
        def compose(self) -> ComposeResult:
            yield from (Mine(), *(pane() for pane in TABS if pane is not ToolsPane))

    app = Other()
    async with app.run_test(size=(80, 60)) as pilot:
        app.query_one(Mine).update_tools([{"name": f"t{i}"} for i in range(3)], set())
        app.query_one(DataflowPane).update_dataflow({"nodes": [{"id": LONG}]})
        await pilot.pause()
        assert "╭─ My tools ─" in screen(app)
        assert app.query_one(DataflowPane).border_title == "Dataflow · long text cut"
        app.query_one(Mine).update_tools([{}] * 1001, set())
        assert app.query_one(Mine).border_title == "My tools · 1 hidden"
        assert [t for t in TITLES.values() if f"╭─ {t} " not in screen(app)] == ["Tools"]


@asynchronous
@pytest.mark.parametrize(
    ("error", "status", "health"),
    [("ConnectError: x", None, "unreachable"), (TIMED_OUT, None, "timed out"), (TOO_LARGE, 200, "sent a response that is too large"), (COMPRESSED, 200, "sent a compressed response")],
)
async def test_a_failed_refresh_leaves_the_notices(error: str, status: int | None, health: str) -> None:
    server = client(**{k: v for case in HIDING.values() for k, v in case.items()})
    app = _app(server)
    async with app.run_test(size=(140, 40)) as pilot:
        await pilot.pause()
        before = titles(app)

        async def fails() -> FetchResult:
            return FetchResult(ok=False, error=error, status=status)

        server.snapshot = fails  # type: ignore[method-assign]
        await app.action_refresh()
        await pilot.pause()
        assert titles(app) == before == {**{p: f"{t} · 1 hidden" for p, t in TITLES.items()}, HealthPane: "Health"}
        assert _drawn_text(app.query_one(HealthPane)).endswith(f"/introspection {health}")


# Rows 8 to 14: the two helpers that make lines.


@pytest.mark.parametrize("count", [0, 1000, 1001])
def test_a_replay_has_a_thousand_lines_at_most(count: int) -> None:
    steps = [{"index": i, "kind": "k", "type": "t", "summary": f"s{i}"} for i in range(count)]
    lines = format_replay(steps).splitlines()

    assert lines[:ROWS] == [f"[{i}] k :: t :: s{i}" for i in range(min(count, ROWS))]
    assert lines[ROWS:] == (["… 1 more not shown"] if count == 1001 else [])


@pytest.mark.parametrize(("extra", "last"), [(0, []), (1, ["… 1 more not shown"]), (7, ["… 7 more not shown"])])
def test_a_graph_counts_nodes_and_edges_together(extra: int, last: list[str]) -> None:
    graph = nodes(600)
    graph["edges"] = [{"source": "n599", "target": f"n{i}", "label": "e"} for i in range(400 + extra)]
    lines = format_dataflow(graph).splitlines()

    assert lines[:600] == [f"n{i} [k]" for i in range(600)]
    assert lines[600:ROWS] == [f"  --e--> n{i}" for i in range(400)]
    assert lines[ROWS:] == last


def test_hidden_edges_of_hidden_nodes_count() -> None:
    graph = nodes(1002)
    graph["edges"] = [{"source": "n1001", "target": "n0"}] * 5 + [{"source": "no such node"}]

    assert format_dataflow(graph).splitlines()[ROWS:] == ["… 7 more not shown"]


def test_repeated_values_do_not_multiply() -> None:
    long = "L" * 900_000
    one_target = {"nodes": [{"id": "a", "label": long}], "edges": [{"source": "a", "target": "a"}] * 999}
    one_edge = {"nodes": [{"id": "a"}] * 500, "edges": [{"source": "a", "target": long, "label": long}]}

    for graph in (one_target, one_edge):
        *shown, last = format_dataflow(graph).splitlines()
        assert PANE - 200 < len("\n".join(shown)) <= PANE
        assert last == f"… {ROWS - len(shown)} more not shown"


@pytest.mark.parametrize(
    ("raw", "shown"),
    [
        ("x" * 79, "x" * 79),
        ("x" * 80, "x" * 80),
        ("x" * 81, "x" * 80 + "…"),
        ("x" * 76 + "\x7f", "x" * 76 + r"\x7f"),
        ("x" * 77 + "\x7f", "x" * 77 + "…"),
    ],
    ids=["79", "80", "81", "escape that fits", "escape at the cut"],
)
def test_the_two_values_of_an_edge_line_are_cut(raw: str, shown: str) -> None:
    targets = {"label": {"id": "b", "label": raw}, "id": {"id": raw}, "no node": None}
    for what, target in targets.items():
        to = "b" if what == "label" else raw
        graph = {"nodes": [{"id": "a"}, *([target] if target else [])], "edges": [{"source": "a", "target": to, "label": raw}]}
        lines = format_dataflow(graph).splitlines()
        assert lines[1] == f"  --{shown}--> {shown}", what
        whole = raw.replace("\x7f", r"\x7f")  # a node's own line shows its label in full
        assert lines[2:] == ([] if what == "no node" else [f"{whole} []"])


def test_an_integer_id_and_its_text_stay_apart() -> None:
    graph = {
        "nodes": [{"id": 1, "label": "number"}, {"id": "1", "label": "text"}],
        "edges": [{"source": 1, "target": "1"}, {"source": "1", "target": 1}],
    }
    assert format_dataflow(graph) == "number []\n  ----> text\ntext []\n  ----> number"


# Rows 10, 13 and 15: time, and what is not made at all.

SPEED = """
import sys, time
from cantus.tui.widgets import format_dataflow, format_replay
M = 2**61 - 1
CASES = {
    "product": lambda: format_dataflow({"nodes": [{"id": "a"}] * 1000, "edges": [{"source": "a", "target": "a"}] * 1000}),
    "nodes": lambda: format_dataflow({"nodes": [{"id": M * i} for i in range(32_000)], "edges": []}),
    "source": lambda: format_dataflow({"nodes": [{"id": 1}], "edges": [{"source": M * i} for i in range(30_000)]}),
    "target": lambda: format_dataflow({"nodes": [{"id": M * i} for i in range(30_000)],
                                       "edges": [{"source": 0, "target": M * i} for i in range(30_000)]}),
    "zero steps": lambda: format_replay([0] * 500_000),
    "zero nodes": lambda: format_dataflow({"nodes": [0] * 500_000, "edges": []}),
    "zero edges": lambda: format_dataflow({"nodes": [{"id": "a"}], "edges": [0] * 500_000}),
}
for name, call in CASES.items():
    best = 9.0
    for _ in range(3):
        start = time.process_time(); text = call(); best = min(best, time.process_time() - start)
        if best < 1: break
    lines = text.splitlines()
    print(name, len(lines), lines[-1], best < 1, sep="|", flush=True)
"""


def test_the_worst_graphs_and_traces_take_less_than_a_second() -> None:
    """Of the processor, so that a busy machine counts less, and in an interpreter without the suite's coverage."""
    root = Path(__file__).resolve().parents[2]
    done = subprocess.run([sys.executable, "-c", SPEED], cwd=root, capture_output=True, text=True, timeout=120)

    assert done.stdout.splitlines() == [
        "product|1001|… 1000000 more not shown|True",
        "nodes|1001|… 31000 more not shown|True",
        "source|1|1 []|True",
        "target|1001|… 59000 more not shown|True",
        "zero steps|1001|… 499000 more not shown|True",
        "zero nodes|1001|… 499000 more not shown|True",
        "zero edges|1|a []|True",
    ], done.stderr


class Unread(dict[str, Any]):
    """An entry whose text must not be read, because it is hidden."""

    def get(self, key: str, default: Any = None) -> Any:
        assert key in ("id", "source"), f"{key} of a hidden entry was read"
        return super().get(key, default)


def test_nothing_is_made_of_a_hidden_entry() -> None:
    hidden = [Unread(id="a", source="a", label="x")] * 3

    assert format_replay([{}] * 1000 + hidden).endswith("\n… 3 more not shown")
    assert format_dataflow({"nodes": [{"id": "a"}, *hidden], "edges": [{"source": "a"}] * 999 + hidden}).endswith(
        "\n… 3012 more not shown"
    )


@asynchronous
async def test_nothing_is_made_of_a_hidden_row() -> None:
    app = _app(client(tools=[{}] * 1000 + [Unread(name="x")]))
    async with app.run_test() as pilot:
        await pilot.pause()
        assert app.query_one(ToolsPane).border_title == "Tools · 1 hidden"


# Rows 16 to 20: text.


CUTS = pytest.mark.parametrize(
    ("raw", "shown"),
    [
        ("x" * VALUE, "x" * VALUE),
        ("x" * VALUE + "y", "x" * VALUE + "…"),
        ("\x7f" * 125, r"\x7f" * 125),
        ("x" + "\x7f" * 125, "x" + r"\x7f" * 124 + "…"),
    ],
    ids=["500", "501", "125 escapes", "limit inside an escape"],
)


@CUTS
def test_the_values_of_a_line_are_cut(raw: str, shown: str) -> None:
    step = {"index": raw, "kind": raw, "type": raw, "summary": raw}

    assert format_step(step) == format_replay([step]) == f"[{shown}] {shown} :: {shown} :: {shown}"
    assert format_dataflow({"nodes": [{"label": raw, "kind": raw}]}) == f"{shown} [{shown}]"
    assert format_dataflow({"nodes": [{"id": raw}]}) == f"{shown} []"


@pytest.mark.parametrize(
    ("raw", "shown"),
    [
        ("e" + "\u0301" * 600, "e" + "\u0301" * (VALUE - 1) + "…"),
        ("e" + "\u20dd" * 600, "e" + "\u20dd" * (VALUE - 1) + "…"),
        ("\u200d" * 600, r"\u200d" * (VALUE // 6) + "…"),
    ],
    ids=["marks", "enclosing marks", "zero-width joiners"],
)
def test_what_takes_no_width_counts_as_well(raw: str, shown: str) -> None:
    """Marks pile up on one letter, and a table full of them took seconds to scroll sideways (security review, S-02)."""
    assert format_step({"index": 0, "summary": raw}) == f"[0]  ::  :: {shown}"


@asynchronous
@pytest.mark.parametrize("value", ["e" + "\u0301" * 499, "e" + "\u20dd" * 499, "ee" + "\u200d" * 83], ids=["marks", "enclosing", "joiners"])
async def test_what_takes_no_width_counts_to_the_limit_of_a_pane(value: str) -> None:
    steps, tools = [{"index": 0, "summary": value}] * 200, [{"name": value}] * 200
    app = _app(client(tools=tools, steps=steps, permissions={"gated_routes": [value] * 200}))
    async with app.run_test(size=(140, 40)) as pilot:
        await pilot.pause()
        assert app.query_one(ToolsPane).row_count == PANE // (VALUE + 1)  # and the dash for its arguments
        assert app.query_one(InspectorPane).border_title == f"Inspector · {200 - PANE // (VALUE + 12)} hidden"
        assert app.query_one(PermissionsPane).border_title == f"Permissions · {200 - (PANE + 2) // (VALUE + 2)} hidden"


@asynchronous
async def test_marks_count_in_the_names_of_arguments() -> None:
    names = ["e" + "\u0301" * 98 + str(i) for i in range(6)]  # five of 100 and the ", " between them are over 500
    app = _app(client(tools=[{"name": "t", "args_schema": {"properties": dict.fromkeys(names)}}]))
    async with app.run_test(size=(140, 40)) as pilot:
        await pilot.pause()
        assert _drawn_rows(app.query_one(ToolsPane))[0][2] == ", ".join(names[:4]) + ", …"


@asynchronous
@CUTS
async def test_the_values_of_a_cell_and_a_route_are_cut(raw: str, shown: str) -> None:
    notice = " · long text cut" if shown.endswith("…") else ""
    app = _app(
        client(
            sessions=[{"id": "r1", "source": raw, "status": raw, "started_at": raw}],
            tools=[{"name": raw, "description": raw, "args_schema": {"properties": {raw: {}}}}],
            queues=[{"channel": raw, "kind": raw}, {"depth": 10**499}, {"depth": 10**500}],
            permissions={"gated_routes": [raw, raw]},
        )
    )
    async with app.run_test(size=(140, 40)) as pilot:
        await pilot.pause()
        assert _drawn_rows(app.query_one(SessionsPane)) == [["r1", shown, shown, shown, "0"]]
        assert _drawn_rows(app.query_one(ToolsPane)) == [[shown, shown, shown, ""]]
        ten = "1" + "0" * 499
        assert _drawn_rows(app.query_one(QueuePane)) == [[shown, shown, "—"], ["", "", ten], ["", "", ten + "…"]]
        app.query_one(SessionsPane).update_sessions([{"event_count": 10**500}])
        assert _drawn_rows(app.query_one(SessionsPane))[0][-1] == ten + "…"
        app.query_one(SessionsPane).update_sessions(app._client.results["snapshot"]["sessions"])  # type: ignore[union-attr]
        assert _drawn_text(app.query_one(PermissionsPane)).endswith(f"gated_routes: {shown}, {shown}")
        for pane in (SessionsPane, ToolsPane, PermissionsPane):
            assert app.query_one(pane).border_title == TITLES[pane] + notice
        assert app.query_one(QueuePane).border_title == "Queue · long text cut"  # the last depth


@asynchronous
async def test_argument_names_are_cut_by_whole_names() -> None:
    fits = [f"{i:08}" for i in range(50)]  # with ", " between them 498 characters
    names = {"fits": fits, "one more": [*fits, "a"], "exactly": [*fits[:-1], "x" * 10]}
    schemas = [{"name": n, "args_schema": {"properties": dict.fromkeys(keys)}} for n, keys in names.items()]
    app = _app(client(tools=schemas))
    async with app.run_test(size=(140, 40)) as pilot:
        await pilot.pause()
        shown = {row[0]: row[2] for row in _drawn_rows(app.query_one(ToolsPane))}
        assert app.query_one(ToolsPane).border_title == "Tools · long text cut"

    assert shown["fits"] == ", ".join(fits)
    assert shown["one more"] == ", ".join(fits) + ", …"
    assert shown["exactly"] == ", ".join(names["exactly"]) and len(shown["exactly"]) == VALUE


def step_of(length: int) -> dict[str, Any]:
    """A step whose line has ``length`` characters."""
    empty = len("[0]  ::  :: ")
    first = min(length - empty, VALUE)
    second = min(length - empty - first, VALUE)
    return {"index": 0, "summary": "x" * first, "kind": "x" * second, "type": "x" * (length - empty - first - second)}


@asynchronous
@pytest.mark.parametrize(
    ("lengths", "drawn"),
    [
        ([999] * 50, 50),  # with the 49 breaks 49,999
        ([999] * 49 + [1000], 50),  # exactly 50,000
        ([999] * 49 + [1001], 49),
        ([999] * 49 + [1500, 12, 12], 49),  # the short ones after it stay hidden
    ],
    ids=["below", "exactly", "one over", "a long line and then short ones"],
)
async def test_a_pane_of_lines_stops_at_its_limit(lengths: list[int], drawn: int) -> None:
    steps, left = [step_of(length) for length in lengths], len(lengths) - drawn
    text = format_replay(steps)
    lines = text.splitlines()
    assert [len(line) for line in lines[:drawn]] == lengths[:drawn]
    assert lines[drawn:] == ([f"… {left} more not shown"] if left else [])

    app = _app(client(steps=steps))
    async with app.run_test(size=(140, 40)) as pilot:
        await pilot.pause()
        pane = app.query_one(InspectorPane)
        assert _drawn_text(pane) == f"run r1\n\n{text}"
        assert pane.border_title == ("Inspector" if not left else f"Inspector · {left} hidden")


@asynchronous
async def test_the_graph_stops_at_the_same_limit() -> None:
    graph = {"nodes": [{"id": "x" * 500, "kind": "k" * 496}] * 51}  # with " []" and a break 1000 characters each
    assert format_dataflow(graph).splitlines()[49:] == ["x" * 500 + f" [{'k' * 496}]", "… 1 more not shown"]

    app = _app(client(dataflow=graph))
    async with app.run_test(size=(140, 40)) as pilot:
        await pilot.pause()
        assert app.query_one(DataflowPane).border_title == "Dataflow · 1 hidden"


@asynchronous
@pytest.mark.parametrize(("last", "hidden"), [(2, 0), (3, 1)], ids=["exactly", "one over"])
async def test_a_table_stops_at_the_same_limit(last: int, hidden: int) -> None:
    # 49 rows of 1000 characters, one of 998 and ``last``, and a short one when there is no room for that.
    texts = ["x" * 1000] * 49 + ["x" * 998 + "y" * last]
    more = [{}] if hidden else []
    app = _app(
        client(
            sessions=[{"id": "r1", "source": t[:500], "status": t[500:-3], "event_count": 1} for t in texts] + more,
            tools=[{"name": t[:500], "description": t[500:-1]} for t in texts] + more,
            queues=[{"channel": t[:500], "kind": t[500:-1]} for t in texts] + more,
        )
    )
    async with app.run_test(size=(140, 40)) as pilot:
        await pilot.pause()
        for pane in (SessionsPane, ToolsPane, QueuePane):
            table = app.query_one(pane)
            size = sum(len(cell) for row in _drawn_rows(table) for cell in row)
            assert table.row_count == (50 if not hidden else 49), pane
            assert size == (PANE if not hidden else 49_000), pane
            assert table.border_title == TITLES[pane] + (" · 2 hidden" if hidden else "")
        sessions = app.query_one(SessionsPane)
        sessions.move_cursor(row=500)
        await pilot.pause()
        assert sessions.cursor_row == table.row_count - 1 and sessions.current_session() is not None


@asynchronous
async def test_routes_are_left_out_whole_and_counted() -> None:
    routes = [f"/{i:097}" for i in range(500)]  # 98 characters and ", ": 49,998 in all
    app = _app(client(permissions={"gated_routes": routes}))
    async with app.run_test(size=(140, 40)) as pilot:
        await pilot.pause()
        pane = app.query_one(PermissionsPane)
        assert _drawn_text(pane).endswith("gated_routes: " + ", ".join(routes))
        assert pane.border_title == "Permissions"

        pane.update_permissions({"gated_routes": [*routes, "/a", "/b"]})
        assert _drawn_text(pane).endswith(", ".join(routes) + ", …")
        assert pane.border_title == "Permissions · 2 hidden"


def test_the_header_of_the_inspector_is_cut() -> None:
    for source, status in (("s" * 81, "t" * 80), ("s" * 80, "t" * 81)):
        shown = [v if len(v) == LINE else v[:LINE] + "…" for v in (source, status)]
        header = format_inspector_header("r1", {"source": source, "status": status})
        assert header == f"run r1 · {shown[0]} · {shown[1]}"


@asynchronous
async def test_long_values_leave_the_lines_below_in_view() -> None:
    app = _app(
        client(
            version=LONG,
            sessions=[{"id": "r1", "source": LONG, "status": LONG}] + [{"status": "completed"}] * 99_999,
            queues=[{"depth": int("9" * 4000)}],
            permissions={"auth_mode": LONG, "gated_routes": ["/last"]},
            steps=[{"index": "first step"}],
        )
    )
    async with app.run_test(size=(80, 24)) as pilot:
        await pilot.pause()
        x, nine = "x" * HEALTH + "…", "9" * HEALTH + "…"
        assert _drawn_text(app.query_one(HealthPane)) == (
            f"up · cantus {x}\nruns 100000 · running 0 · completed 99999 · error 0\nmax queue depth {nine} · auth {x}"
        )
        assert app.query_one(HealthPane).border_title == "Health · long text cut"
        assert f"{x} " in screen(app).split("max queue depth")[1]
        await pilot.press("3")
        await pilot.pause()
        assert _drawn_text(app.query_one(PermissionsPane)).startswith(f"auth_mode: {'x' * VALUE}…\n")
        assert "gated_routes: /last" in screen(app)
        await pilot.press("5")
        await pilot.pause()
        assert "[first step]" in screen(app)


@asynchronous
@pytest.mark.parametrize("key", ["one value", "many values"])
async def test_a_million_characters_give_textual_a_bounded_amount(key: str) -> None:
    """Counts characters, so that it does not depend on the machine."""
    body = "\x7f" * 1_000_000
    values = [body] if key == "one value" else [body[:900]] * 1100
    session = [{"id": "r1", "source": v, "status": v} for v in values]
    app = _app(
        client(
            version=body,
            sessions=session,
            tools=[{"name": v, "args_schema": {"properties": {v: {}, "b": {}}}} for v in values],
            queues=[{"channel": v} for v in values],
            permissions={"auth_mode": body, "gated_routes": values},
            dataflow={"nodes": [{"id": v, "kind": v} for v in values]},
            steps=[{"summary": v} for v in values],
        )
    )
    async with app.run_test(size=(140, 40)) as pilot:
        await pilot.pause()
        for pane in (SessionsPane, ToolsPane, QueuePane):
            table = app.query_one(pane)
            cells = [len(str(cell)) for i in range(table.row_count) for cell in table.get_row_at(i)]
            assert max(cells) in (VALUE + 1, VALUE + 4)  # "…" and, after an argument name, ", …"
            assert sum(cells) <= PANE
        for text in (PermissionsPane, DataflowPane, InspectorPane):
            assert len(app.query_one(text).visual.plain) <= PANE + 600, text  # and the lines above it
        assert len(app.query_one(HealthPane).visual.plain) < 48 * 5
