"""Data in an unexpected shape degrades one pane, never the app (T-0041; AC-10, TR-63, D36).

Each case replaces one part of a good server's answers, polls, and compares what the affected
pane draws; then the server recovers and every pane shows good data again.
"""

from __future__ import annotations

import copy
from typing import Any

import pytest

pytest.importorskip("textual")

from cantus.tui.widgets import (  # noqa: E402
    DataflowPane,
    HealthPane,
    InspectorPane,
    PermissionsPane,
    QueuePane,
    SessionsPane,
    ToolsPane,
    active_tool_names,
    format_dataflow,
    format_inspector_header,
    format_replay,
    format_step,
    max_queue_depth,
    session_counts,
    short_id,
)
from tests.tui.test_server_values import (  # noqa: E402
    StubClient,
    _app,
    _drawn_rows,
    _drawn_text,
)

# No test in this module may reach a legacy name: a cantus deprecation warning is an error here.
pytestmark = pytest.mark.filterwarnings("error::cantus.CantusDeprecationWarning")

SNAPSHOT: dict[str, Any] = {
    "sessions": [
        {"id": "r1", "source": "tool:add", "status": "running", "started_at": "t1", "event_count": 2}
    ],
    "tools": [
        {"name": "add", "description": "Add", "args_schema": {"properties": {"a": {}, "b": {}}}}
    ],
    "queues": [{"channel": "line", "kind": "webhook", "depth": 3}],
    "permissions": {
        "auth_mode": "none",
        "dashboard_requires_auth": True,
        "introspection_requires_auth": False,
        "gated_routes": ["/tools"],
    },
    "dataflow": {
        "nodes": [
            {"id": "n1", "label": "one", "kind": "tool"},
            {"id": "n2", "label": "two", "kind": "agent"},
        ],
        "edges": [{"source": "n1", "target": "n2", "label": "calls"}],
    },
}
HEALTH = {"status": "ok", "cantus_version": "0.8.0"}
WORKFLOW = {"steps": [{"index": 0, "kind": "action", "type": "Call", "summary": "s"}]}

GOOD: dict[type, Any] = {
    SessionsPane: [["r1", "tool:add", "running", "t1", "2"]],
    ToolsPane: [["add", "Add", "a, b", "active"]],
    QueuePane: [["line", "webhook", "3"]],
    PermissionsPane: (
        "auth_mode: none\ndashboard_requires_auth: True\n"
        "introspection_requires_auth: False\ngated_routes: /tools"
    ),
    DataflowPane: "one [tool]\n  --calls--> two\ntwo [agent]",
    InspectorPane: "run r1 · tool:add · running\n\n[0] action :: Call :: s",
    HealthPane: (
        "up · cantus 0.8.0\nruns 1 · running 1 · completed 0 · error 0\n"
        "max queue depth 3 · auth none"
    ),
}


def _drawn(app: Any) -> dict[type, Any]:
    tables = (SessionsPane, ToolsPane, QueuePane)
    return {
        pane: (_drawn_rows if pane in tables else _drawn_text)(app.query_one(pane))
        for pane in GOOD
    }


def _permissions(auth: str = "none", dash: str = "True", intro: str = "False", routes: str = "/tools") -> str:
    return (
        f"auth_mode: {auth}\ndashboard_requires_auth: {dash}\n"
        f"introspection_requires_auth: {intro}\ngated_routes: {routes}"
    )


def _health(version: str = "0.8.0", runs: str = "1", running: str = "1", depth: str = "3", auth: str = "none") -> str:
    return (
        f"up · cantus {version}\nruns {runs} · running {running} · completed 0 · error 0\n"
        f"max queue depth {depth} · auth {auth}"
    )


NO_SESSION = {InspectorPane: "(no session selected)", ToolsPane: [["add", "Add", "a, b", ""]]}
NO_COUNT = _health(runs="0", running="0")

# case: (path into {"snapshot", "health", "workflow"}, the value put there, what changes on screen)
CASES: dict[str, tuple[str, Any, dict[type, Any]]] = {
    # collections that are not lists
    "sessions-string": ("snapshot.sessions", "abc", {SessionsPane: [["?"] * 5], HealthPane: NO_COUNT, **NO_SESSION}),
    "sessions-object": ("snapshot.sessions", {"id": 1}, {SessionsPane: [["?"] * 5], HealthPane: NO_COUNT, **NO_SESSION}),
    "tools-number": ("snapshot.tools", 5, {ToolsPane: [["?"] * 4]}),
    "queues-string": ("snapshot.queues", "abc", {QueuePane: [["?"] * 3], HealthPane: _health(depth="—")}),
    "nodes-string": ("snapshot.dataflow.nodes", "abc", {DataflowPane: "?"}),
    "nodes-empty-object": ("snapshot.dataflow.nodes", {}, {DataflowPane: "?"}),
    "edges-false": ("snapshot.dataflow.edges", False, {DataflowPane: "?"}),
    "nodes-null": ("snapshot.dataflow.nodes", None, {DataflowPane: "(no components to display)"}),
    "tools-null": ("snapshot.tools", None, {ToolsPane: [["?"] * 4]}),
    "sessions-null": ("snapshot.sessions", None, {SessionsPane: [["?"] * 5], HealthPane: NO_COUNT, **NO_SESSION}),
    "edges-object": ("snapshot.dataflow.edges", {"a": 1}, {DataflowPane: "?"}),
    "steps-string": ("workflow.steps", "abc", {InspectorPane: "run r1 · tool:add · running\n\n?"}),
    "gated-routes-string": ("snapshot.permissions.gated_routes", "/tools", {PermissionsPane: _permissions(routes="?")}),
    # objects that are not objects
    "permissions-string": ("snapshot.permissions", "abc", {PermissionsPane: _permissions("?", "?", "?", "?"), HealthPane: _health(auth="?")}),
    "permissions-list": ("snapshot.permissions", ["a"], {PermissionsPane: _permissions("?", "?", "?", "?"), HealthPane: _health(auth="?")}),
    "dataflow-list": ("snapshot.dataflow", [1], {DataflowPane: "?"}),
    "args-schema-string": ("snapshot.tools.0.args_schema", "abc", {ToolsPane: [["add", "Add", "?", "active"]]}),
    "properties-list": ("snapshot.tools.0.args_schema.properties", ["a"], {ToolsPane: [["add", "Add", "?", "active"]]}),
    "workflow-null": ("workflow", None, {InspectorPane: "run r1 · tool:add · running\n\n?"}),
    "workflow-list": ("workflow", [1], {InspectorPane: "run r1 · tool:add · running\n\n?"}),
    # items that are not objects
    "session-item": ("snapshot.sessions.0", 7, {SessionsPane: [["?"] * 5], HealthPane: _health(running="0"), ToolsPane: NO_SESSION[ToolsPane], InspectorPane: "run ?\n\n?"}),
    "tool-item": ("snapshot.tools.0", None, {ToolsPane: [["?"] * 4]}),
    "queue-item": ("snapshot.queues.0", "x", {QueuePane: [["?"] * 3], HealthPane: _health(depth="—")}),
    "node-item": ("snapshot.dataflow.nodes.0", 7, {DataflowPane: "?\ntwo [agent]"}),
    "edge-item": ("snapshot.dataflow.edges.0", "x", {DataflowPane: "one [tool]\ntwo [agent]"}),
    "step-item": ("workflow.steps.0", "x", {InspectorPane: "run r1 · tool:add · running\n\n?"}),
    # text fields
    "source-list": ("snapshot.sessions.0.source", ["a"], {SessionsPane: [["r1", "?", "running", "t1", "2"]], InspectorPane: "run r1 · ? · running\n\n[0] action :: Call :: s", ToolsPane: NO_SESSION[ToolsPane]}),
    "started-number": ("snapshot.sessions.0.started_at", 1.5, {SessionsPane: [["r1", "tool:add", "running", "1.5", "2"]]}),
    "started-null": ("snapshot.sessions.0.started_at", None, {SessionsPane: [["r1", "tool:add", "running", "", "2"]]}),
    "status-true": ("snapshot.sessions.0.status", True, {SessionsPane: [["r1", "tool:add", "?", "t1", "2"]], InspectorPane: "run r1 · tool:add · ?\n\n[0] action :: Call :: s", HealthPane: _health(running="0"), ToolsPane: NO_SESSION[ToolsPane]}),
    "tool-name-object": ("snapshot.tools.0.name", {}, {ToolsPane: [["?", "Add", "a, b", ""]]}),
    "channel-list": ("snapshot.queues.0.channel", [], {QueuePane: [["?", "webhook", "3"]]}),
    "version-list": ("health.cantus_version", [1], {HealthPane: _health(version="?")}),
    "auth-mode-list": ("snapshot.permissions.auth_mode", [1], {PermissionsPane: _permissions("?"), HealthPane: _health(auth="?")}),
    "route-number": ("snapshot.permissions.gated_routes.0", {}, {PermissionsPane: _permissions(routes="?")}),
    "summary-object": ("workflow.steps.0.summary", {}, {InspectorPane: "run r1 · tool:add · running\n\n[0] action :: Call :: ?"}),
    # flags
    "flag-string": ("snapshot.permissions.dashboard_requires_auth", "yes", {PermissionsPane: _permissions(dash="?")}),
    "flag-one": ("snapshot.permissions.introspection_requires_auth", 1, {PermissionsPane: _permissions(intro="?")}),
    # counts
    "events-true": ("snapshot.sessions.0.event_count", True, {SessionsPane: [["r1", "tool:add", "running", "t1", "?"]]}),
    "events-float": ("snapshot.sessions.0.event_count", 3.0, {SessionsPane: [["r1", "tool:add", "running", "t1", "?"]]}),
    "events-null": ("snapshot.sessions.0.event_count", None, {SessionsPane: [["r1", "tool:add", "running", "t1", "?"]]}),
    "depth-string": ("snapshot.queues.0.depth", "x", {QueuePane: [["line", "webhook", "?"]], HealthPane: _health(depth="—")}),
    "depth-true": ("snapshot.queues.0.depth", True, {QueuePane: [["line", "webhook", "?"]], HealthPane: _health(depth="—")}),
    "depth-mixed": ("snapshot.queues", [{"channel": "a", "kind": "k", "depth": "9"}, {"channel": "b", "kind": "k", "depth": 1}], {QueuePane: [["a", "k", "?"], ["b", "k", "1"]], HealthPane: _health(depth="1")}),
    "index-list": ("workflow.steps.0.index", [1], {InspectorPane: "run r1 · tool:add · running\n\n[?] action :: Call :: s"}),
    "index-null": ("workflow.steps.0.index", None, {InspectorPane: "run r1 · tool:add · running\n\n[?] action :: Call :: s"}),
    # ids
    "session-id-empty": ("snapshot.sessions.0.id", "", {SessionsPane: [["", "tool:add", "running", "t1", "2"]], InspectorPane: "run  · tool:add · running\n\n?"}),
    "session-id-list": ("snapshot.sessions.0.id", [1], {SessionsPane: [["?", "tool:add", "running", "t1", "2"]], InspectorPane: "run ? · tool:add · running\n\n?"}),
    "node-id-list": ("snapshot.dataflow.nodes.0.id", [1], {DataflowPane: "one [tool]\ntwo [agent]"}),
    "node-id-list-no-label": ("snapshot.dataflow.nodes.0", {"id": [1], "kind": "tool"}, {DataflowPane: "? [tool]\ntwo [agent]"}),
    "node-id-float-no-label": ("snapshot.dataflow.nodes.0", {"id": 1.5, "kind": "tool"}, {DataflowPane: "? [tool]\ntwo [agent]"}),
    "node-id-missing-no-label": ("snapshot.dataflow.nodes.0", {"kind": "tool"}, {DataflowPane: "? [tool]\ntwo [agent]"}),
    "node-label-zero": ("snapshot.dataflow.nodes.0.label", 0, {DataflowPane: "0 [tool]\n  --calls--> two\ntwo [agent]"}),
    "node-label-list": ("snapshot.dataflow.nodes.0.label", [], {DataflowPane: "? [tool]\n  --calls--> two\ntwo [agent]"}),
    "node-label-empty": ("snapshot.dataflow.nodes.0.label", "", {DataflowPane: "n1 [tool]\n  --calls--> two\ntwo [agent]"}),
    "edge-source-list": ("snapshot.dataflow.edges.0.source", [1], {DataflowPane: "one [tool]\ntwo [agent]"}),
    "edge-target-list": ("snapshot.dataflow.edges.0.target", [1], {DataflowPane: "one [tool]\n  --calls--> ?\ntwo [agent]"}),
    "edge-target-unknown": ("snapshot.dataflow.edges.0.target", "n9", {DataflowPane: "one [tool]\n  --calls--> n9\ntwo [agent]"}),
    # missing parts are not malformed
    "permissions-null": ("snapshot.permissions", None, {PermissionsPane: _permissions("?", "?", "?", "—"), HealthPane: _health(auth="?")}),
    "properties-null": ("snapshot.tools.0.args_schema", None, {ToolsPane: [["add", "Add", "—", "active"]]}),
    "depth-null": ("snapshot.queues.0.depth", None, {QueuePane: [["line", "webhook", "—"]], HealthPane: _health(depth="—")}),
    # a whole body that is not an object counts as a failed fetch: the last good data stays
    "snapshot-list": ("snapshot", [1], {}),
    "snapshot-string": ("snapshot", "abc", {}),
}


def _answers(path: str, value: Any) -> dict[str, Any]:
    answers = copy.deepcopy({"snapshot": SNAPSHOT, "health": HEALTH, "workflow": WORKFLOW})
    *parents, last = path.split(".")
    target: Any = answers
    for key in parents:
        target = target[int(key) if key.isdigit() else key]
    target[int(last) if last.isdigit() else last] = value
    return answers


@pytest.mark.anyio("asyncio")
@pytest.mark.parametrize(("path", "value", "changed"), list(CASES.values()), ids=list(CASES))
async def test_a_malformed_part_changes_only_what_shows_it(
    path: str, value: Any, changed: dict[type, Any]
) -> None:
    client = StubClient(copy.deepcopy(SNAPSHOT), dict(HEALTH), copy.deepcopy(WORKFLOW))
    app = _app(client)
    async with app.run_test(size=(160, 50)) as pilot:
        await pilot.pause()
        assert _drawn(app) == GOOD

        client.results = _answers(path, value)
        await app.action_refresh()
        await pilot.pause()
        drawn = _drawn(app)
        if path == "snapshot":  # how the Health pane names it: tests/tui/test_failed_answers.py
            assert drawn.pop(HealthPane) != GOOD[HealthPane]
        assert drawn == {p: changed.get(p, GOOD[p]) for p in drawn}

        client.results = _answers("health.status", "ok")
        await app.action_refresh()
        await pilot.pause()
        assert _drawn(app) == GOOD


@pytest.mark.anyio("asyncio")
async def test_sessions_with_the_same_id_are_separate_rows() -> None:
    snapshot = copy.deepcopy(SNAPSHOT)
    first = snapshot["sessions"][0]
    snapshot["sessions"] = [{**first, "id": "a"}, {**first, "id": "b"}, {**first, "id": "b", "source": "x"}, {**first, "id": ""}, {**first, "id": ""}]
    app = _app(StubClient(snapshot, HEALTH, WORKFLOW))
    async with app.run_test(size=(160, 50)) as pilot:
        await pilot.pause()
        sessions = app.query_one(SessionsPane)
        assert [row[0] for row in _drawn_rows(sessions)] == ["a", "b", "b", "", ""]

        sessions.focus()
        await pilot.press("down", "down")
        assert sessions.current_session() == snapshot["sessions"][2]
        await app.action_refresh()
        await pilot.pause()

        assert sessions.cursor_row == 2  # it stays on its row, whose id is the same
        assert sessions.current_run_id() == "b"

        await pilot.press("down", "down", "down")
        assert sessions.current_run_id() == ""
        await app.action_refresh()
        await pilot.pause()

        assert sessions.cursor_row == 4  # an empty id is an id too


@pytest.mark.anyio("asyncio")
async def test_a_poll_keeps_the_cursor_on_the_selected_run() -> None:
    snapshot = copy.deepcopy(SNAPSHOT)
    first = snapshot["sessions"][0]
    snapshot["sessions"] = [{**first, "id": "a"}, {**first, "id": "b"}]
    client = StubClient(snapshot, HEALTH, WORKFLOW)
    app = _app(client)
    async with app.run_test(size=(160, 50)) as pilot:
        await pilot.pause()
        app.query_one(SessionsPane).focus()
        await pilot.press("down")
        snapshot["sessions"].insert(0, {**first, "id": "new"})
        await app.action_refresh()
        await pilot.pause()

        assert app.query_one(SessionsPane).row_count == 3
        assert app.query_one(SessionsPane).current_run_id() == "b"


@pytest.mark.anyio("asyncio")
@pytest.mark.parametrize(
    ("pane", "method", "shown"),
    [
        (SessionsPane, "update_sessions", [["?"] * 5]),
        (ToolsPane, "update_tools", [["?"] * 4]),
        (QueuePane, "update_queues", [["?"] * 3]),
        (PermissionsPane, "update_permissions", "?"),
        (DataflowPane, "update_dataflow", "?"),
        (InspectorPane, "show_run", "?"),
        (HealthPane, "update_health", "?"),
    ],
)
async def test_an_unforeseen_error_stays_in_its_pane(
    monkeypatch: pytest.MonkeyPatch, pane: Any, method: str, shown: Any
) -> None:
    """The backstop: whatever an update raises, the other panes go on and the next poll works."""
    app = _app(StubClient(copy.deepcopy(SNAPSHOT), HEALTH, WORKFLOW))
    async with app.run_test(size=(160, 50)) as pilot:
        await pilot.pause()

        def fail(*args: Any, **kwargs: Any) -> None:
            raise RuntimeError("unforeseen")

        with monkeypatch.context() as patch:
            patch.setattr(pane, method, fail)
            await app.action_refresh()
            await pilot.pause()
            drawn = _drawn(app)
        assert drawn[pane] == shown
        others = [p for p in GOOD if p is not pane and not (pane is SessionsPane and p is InspectorPane)]
        assert {p: drawn[p] for p in others} == {p: GOOD[p] for p in others}

        await app.action_refresh()
        await pilot.pause()
        assert _drawn(app) == GOOD


@pytest.mark.parametrize("junk", [None, 7, "abc", [1], {"a": [1]}, [{"id": [1]}], [None, "x", 3.0]])
def test_the_exported_helpers_never_raise(junk: Any) -> None:
    for helper in (
        short_id, session_counts, max_queue_depth, active_tool_names,
        format_step, format_dataflow, format_replay,
    ):
        helper(junk)
    format_inspector_header(junk, junk)


def test_counts_leave_malformed_entries_out() -> None:
    sessions = [{"status": "running", "source": "tool:a"}, 7, {"status": ["running"]}, {"status": "running", "source": 5}]
    depths = [{"depth": d} for d in ("9", True, 3.0, None, 2, [8])]

    assert session_counts(sessions) == {"total": 4, "running": 2, "completed": 0, "error": 0}  # type: ignore[arg-type]
    assert max_queue_depth([*depths, "x"]) == 2  # type: ignore[list-item]
    assert active_tool_names(sessions) == {"a"}  # type: ignore[arg-type]
    assert max_queue_depth([]) is None
