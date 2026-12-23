"""cantus.tui.widgets — the dashboard panes and their formatting helpers.

Each pane is a thin Textual widget over a small pure-formatting helper so the
data→display mapping can be unit-tested without driving the full app:

- :class:`SessionsPane` — master list of recent runs (the focus target).
- :class:`ToolsPane` — registered tools with an active-run marker.
- :class:`PermissionsPane` — effective auth posture (never a token).
- :class:`DataflowPane` — component topology as a textual adjacency listing.
- :class:`QueuePane` — per-channel queue depth.
- :class:`InspectorPane` — the selected run's full workflow trace.
- :class:`HealthPane` — synthesized server-status summary.

Values come from a server that may be broken or hostile. They are drawn as plain text, and one
whose shape is not the expected one is drawn as ``?`` (``cantus.tui._text``).
"""

from __future__ import annotations

from collections.abc import Callable
from typing import Any

from rich.text import Text
from textual.content import Content
from textual.widgets import DataTable, Static

from cantus._deprecation import warn_legacy
from cantus.tui._text import (
    MALFORMED,
    as_count,
    as_flag,
    as_object,
    as_text,
    escape,
    is_count,
    is_id,
    objects_in,
)

PLACEHOLDER = "—"
NO_TRACE_TEXT = "(no recorded steps for this run)"
NO_SELECTION_TEXT = "(no session selected)"
NO_DATAFLOW_TEXT = "(no components to display)"


def short_id(value: Any, width: int = 8) -> str:
    """Trim a long run id to a stable short prefix for display.

    Cut first and escaped after, so that an escape is never cut in half.
    """
    cuttable = isinstance(value, (str, int, float)) and not isinstance(value, bool)
    return as_text(str(value)[:width] if cuttable else value)


def _or_unknown(value: Any) -> str:
    """A text field that shows ``?`` when it is missing."""
    return MALFORMED if value is None else as_text(value)


def session_counts(sessions: list[dict[str, Any]]) -> dict[str, int]:
    """Tally total runs and per-status counts from a sessions slice."""
    total = len(sessions) if isinstance(sessions, list) else 0
    counts = {"total": total, "running": 0, "completed": 0, "error": 0}
    for s in objects_in(sessions):
        status = s.get("status")
        if isinstance(status, str) and status in ("running", "completed", "error"):
            counts[status] += 1
    return counts


def max_queue_depth(queues: list[dict[str, Any]]) -> int | None:
    """Return the largest observable channel depth, or None if none observable."""
    depths = [q["depth"] for q in objects_in(queues) if is_count(q.get("depth"))]
    return max(depths) if depths else None


def format_step(step: dict[str, Any]) -> str:
    """Render one workflow step as a single display line."""
    if not isinstance(step, dict):
        return MALFORMED
    index = _or_unknown(step.get("index"))
    kind = as_text(step.get("kind"))
    type_ = as_text(step.get("type"))
    summary = as_text(step.get("summary"))
    return f"[{index}] {kind} :: {type_} :: {summary}"


def active_tool_names(sessions: list[dict[str, Any]]) -> set[str]:
    """Tool names with at least one currently-running session.

    Derived entirely client-side from the sessions slice (no extra request):
    a session counts as active iff its ``status`` is ``"running"`` and its
    ``source`` is a ``tool:<name>`` identifier (the legacy prefix a v0.6 server
    sends is accepted too). Other sources (e.g. a channel) are skipped rather
    than raising, so a mixed sessions list is safe.
    """
    names: set[str] = set()
    for s in objects_in(sessions):
        if s.get("status") != "running":
            continue
        source = s.get("source", "")
        if isinstance(source, str) and source.startswith(("tool:", "skill:")):  # legacy-alias
            name = source.split(":", 1)[1]
            if name:
                names.add(name)
    return names


def format_dataflow(graph: dict[str, Any]) -> str:
    """Render a dataflow graph as a source-grouped textual adjacency listing.

    Each node prints a ``label [kind]`` header (label falling back to the id
    when absent), followed by one indented ``--<label>--> <target label>`` line
    per outgoing edge. Nodes are listed in input order so the rendering is
    stable; an isolated node still prints its header. A graph without
    nodes returns :data:`NO_DATAFLOW_TEXT`; one that is not a graph returns ``?``.
    """
    if not isinstance(graph, dict):
        return MALFORMED
    nodes = graph.get("nodes")
    edges = graph.get("edges")
    if not isinstance(nodes, (list, type(None))) or not isinstance(edges, (list, type(None))):
        return MALFORMED
    if not nodes:
        return NO_DATAFLOW_TEXT
    label_by_id = {n["id"]: _node_label(n) for n in objects_in(nodes) if is_id(n.get("id"))}
    edges_by_source: dict[Any, list[dict[str, Any]]] = {}
    for e in objects_in(edges):
        if is_id(e.get("source")):
            edges_by_source.setdefault(e["source"], []).append(e)
    lines: list[str] = []
    for n in nodes:
        if not isinstance(n, dict):
            lines.append(MALFORMED)
            continue
        lines.append(f"{_node_label(n)} [{as_text(n.get('kind'))}]")
        node_id = n.get("id")
        for e in edges_by_source.get(node_id, []) if is_id(node_id) else []:
            target = e.get("target")
            target_label = label_by_id.get(target) if is_id(target) else None
            if target_label is None:
                target_label = as_text(target)
            lines.append(f"  --{as_text(e.get('label'))}--> {target_label}")
    return "\n".join(lines)


def _node_label(node: dict[str, Any]) -> str:
    """A node's label, falling back to its id."""
    label, node_id = node.get("label"), node.get("id")
    if label is None or label == "":
        return as_text(node_id) if is_id(node_id) else MALFORMED
    return as_text(label)


def format_replay(steps: list[dict[str, Any]]) -> str:
    """Render workflow steps in execution order with full, untruncated summaries."""
    if not isinstance(steps, list):
        return MALFORMED
    return "\n".join(format_step(s) for s in steps)


def format_inspector_header(run_id: str, session: dict[str, Any] | None) -> str:
    """Build a one-line header identifying the run shown in the Inspector.

    With a matching session, reads its source/status for context (e.g.
    ``run a1b2c3d4 · tool:echo · completed``); without one, just the short id.
    """
    parts = [f"run {short_id(run_id)}"]
    if isinstance(session, dict):
        source = as_text(session.get("source"))
        status = as_text(session.get("status"))
        if source:
            parts.append(source)
        if status:
            parts.append(status)
    return " · ".join(parts)


def _add_cells(table: DataTable[Text], *cells: str) -> None:
    """Add a row whose cells are drawn as they are: Textual parses a ``str`` as markup.

    Rich ``Text``, not Textual ``Content``: a table cannot measure a ``Content``, and would cut
    every value to the width of its column's header.
    """
    table.add_row(*(Text(cell, no_wrap=True, end="") for cell in cells))


def _malformed_row(table: DataTable[Text]) -> None:
    _add_cells(table, *[MALFORMED] * len(table.columns))


def _fill(
    table: DataTable[Text], items: Any, cells: Callable[[dict[str, Any]], tuple[str, ...]]
) -> None:
    """Add one row per item; an item, or a list, of the wrong shape is a row of ``?``."""
    if not isinstance(items, list):
        _malformed_row(table)
        return
    for item in items:
        if isinstance(item, dict):
            _add_cells(table, *cells(item))
        else:
            _malformed_row(table)


class _TextPane(Static):
    """A pane of plain lines; ``body`` is the text on screen."""

    body: str

    def _show(self, text: str) -> None:
        self.body = text
        self.update(Content(text))

    def mark_malformed(self) -> None:
        """Show ``?`` in place of the pane's lines."""
        self._show(MALFORMED)


class SessionsPane(DataTable[Text]):
    """Master list of recent runs; the row cursor drives the Inspector pane."""

    def on_mount(self) -> None:
        self.cursor_type = "row"
        self.zebra_stripes = True
        self.border_title = "Sessions"
        self.add_columns("run", "source", "status", "started", "events")
        self._rows: list[Any] = []

    def update_sessions(self, sessions: list[dict[str, Any]]) -> None:
        """Rebuild the rows, preserving the selected run when it still exists.

        Rows have no key of their own from the server: its ids may repeat or be empty.
        """
        previous = self.current_run_id()
        self.clear()
        self._rows = list(sessions) if isinstance(sessions, list) else []
        _fill(self, sessions, self._cells)
        if previous is not None:
            ids = [_run_id(session) for session in self._rows]
            if previous in ids:
                self.move_cursor(row=ids.index(previous))

    def mark_malformed(self) -> None:
        """Show one row of ``?`` in place of the sessions."""
        self.clear()
        self._rows = []
        _malformed_row(self)

    @staticmethod
    def _cells(session: dict[str, Any]) -> tuple[str, ...]:
        return (
            short_id(session.get("id")),
            as_text(session.get("source")),
            as_text(session.get("status")),
            as_text(session.get("started_at")),
            as_count(session.get("event_count", 0)),
        )

    def has_selection(self) -> bool:
        """Whether the cursor is on a session, even one whose id cannot be used."""
        return 0 <= self.cursor_row < len(self._rows)

    def current_run_id(self) -> str | None:
        """The selected session's id; None without a selection or without a usable id."""
        return _run_id(self._rows[self.cursor_row]) if self.has_selection() else None

    def current_session(self) -> dict[str, Any] | None:
        """The full session dict for the selected run (for the Inspector header)."""
        session = self._rows[self.cursor_row] if self.has_selection() else None
        return session if isinstance(session, dict) else None


def _run_id(session: Any) -> str | None:
    """The id to ask the server about, or None when the row has none that could be one."""
    run_id = as_object(session).get("id")
    return str(run_id) if is_id(run_id) else None


class ToolsPane(DataTable[Text]):
    """Registered tools with an argument summary and an active-run marker."""

    def on_mount(self) -> None:
        self.cursor_type = "none"
        self.border_title = "Tools"
        self.add_columns("tool", "description", "args", "active")

    def update_tools(self, tools: list[dict[str, Any]], active: set[str]) -> None:
        """Rebuild the rows; ``active`` is the set of currently-running tool names."""
        self.clear()
        _fill(self, tools, lambda tool: self._cells(tool, active))

    def mark_malformed(self) -> None:
        """Show one row of ``?`` in place of the tools."""
        self.clear()
        _malformed_row(self)

    @staticmethod
    def _cells(tool: dict[str, Any], active: set[str]) -> tuple[str, ...]:
        name = tool.get("name")
        return (
            as_text(name),
            as_text(tool.get("description")),
            _args_summary(tool.get("args_schema")),
            "active" if isinstance(name, str) and name in active else "",
        )

    def update_skills(self, skills: list[dict[str, Any]], active: set[str]) -> None:  # legacy-alias
        """Deprecated name of :meth:`update_tools`."""
        warn_legacy("W17")
        self.update_tools(skills, active)


def _args_summary(schema: Any) -> str:
    properties = schema.get("properties") if isinstance(schema, dict) else schema
    if properties is None:
        return PLACEHOLDER
    if not isinstance(properties, dict):
        return MALFORMED
    return ", ".join(as_text(name) for name in properties) or PLACEHOLDER


class QueuePane(DataTable[Text]):
    """Per-channel queue depth; display-only (no row cursor)."""

    def on_mount(self) -> None:
        self.cursor_type = "none"
        self.border_title = "Queue"
        self.add_columns("channel", "kind", "depth")

    def update_queues(self, queues: list[dict[str, Any]]) -> None:
        """Rebuild the rows; a channel that reports no depth shows a dash."""
        self.clear()
        _fill(self, queues, self._cells)

    def mark_malformed(self) -> None:
        """Show one row of ``?`` in place of the queues."""
        self.clear()
        _malformed_row(self)

    @staticmethod
    def _cells(queue: dict[str, Any]) -> tuple[str, ...]:
        depth = queue.get("depth")
        return (
            as_text(queue.get("channel")),
            as_text(queue.get("kind")),
            PLACEHOLDER if depth is None else as_count(depth),
        )


class InspectorPane(_TextPane):
    """The selected run's full workflow trace, headed by a one-line run header."""

    def on_mount(self) -> None:
        self.border_title = "Inspector"
        self._show(NO_SELECTION_TEXT)

    def show_run(
        self,
        run_id: str | None,
        session: dict[str, Any] | None,
        data: dict[str, Any] | None,
        problem: str | None = None,
    ) -> None:
        """Render the full trace of ``data`` (a WorkflowTrace) for ``run_id``.

        ``run_id is None`` means nothing is selected (placeholder, no header);
        ``data is None`` means the run has no recorded trace (server 404 or an
        unreachable workflow fetch) — the header is still shown above the
        placeholder. Otherwise the steps are rendered in execution order with
        full, untruncated summaries, or ``?`` when ``data`` is not a trace.
        ``problem`` stands in place of the trace when the server gave none.
        """
        if run_id is None:
            self._show(NO_SELECTION_TEXT)
            return
        header = format_inspector_header(run_id, session)
        if problem is not None:
            trace = escape(problem)
        elif data is None:
            trace = NO_TRACE_TEXT
        elif not isinstance(data, dict):
            trace = MALFORMED
        else:
            steps = data.get("steps")
            trace = NO_TRACE_TEXT if steps is None or steps == [] else format_replay(steps)
        self._show(f"{header}\n\n{trace}")


class PermissionsPane(_TextPane):
    """Effective auth posture; renders only known keys, never a token/secret."""

    def on_mount(self) -> None:
        self.border_title = "Permissions"
        self._show("(connecting…)")

    def update_permissions(self, permissions: dict[str, Any]) -> None:
        """Render the four known auth-posture keys.

        Only the explicit, safe keys are read — the payload is never echoed
        wholesale — so no token or unexpected field can leak through this pane.
        """
        posture = as_object(permissions)
        auth_mode = _or_unknown(posture.get("auth_mode"))
        dashboard = as_flag(posture.get("dashboard_requires_auth"))
        introspection = as_flag(posture.get("introspection_requires_auth"))
        routes = posture.get("gated_routes")
        if isinstance(permissions, dict) and not routes and isinstance(routes, (list, type(None))):
            routes_text = PLACEHOLDER
        elif isinstance(routes, list):
            routes_text = ", ".join(as_text(route) for route in routes)
        else:
            routes_text = MALFORMED
        self._show(
            f"auth_mode: {auth_mode}\n"
            f"dashboard_requires_auth: {dashboard}\n"
            f"introspection_requires_auth: {introspection}\n"
            f"gated_routes: {routes_text}"
        )


class DataflowPane(_TextPane):
    """Component topology rendered as a textual adjacency listing."""

    def on_mount(self) -> None:
        self.border_title = "Dataflow"
        self._show(NO_DATAFLOW_TEXT)

    def update_dataflow(self, graph: dict[str, Any]) -> None:
        self._show(format_dataflow(graph))


class HealthPane(_TextPane):
    """Synthesized server-status summary; never contains a token or secret."""

    def on_mount(self) -> None:
        self.border_title = "Health"
        self._show("(connecting…)")

    def update_health(
        self,
        *,
        reachable: bool,
        snapshot: dict[str, Any] | None,
        health: dict[str, Any] | None,
        snapshot_problem: str | None = None,
        health_problem: str | None = None,
    ) -> None:
        """Summarise the last poll.

        ``reachable=False`` means that both requests were unreachable: the connection was not
        made, it broke, or what came was not proper HTTP or was refused for its framing. Otherwise
        ``health_problem`` or ``snapshot_problem`` says what went wrong with an endpoint, in place
        of the lines that endpoint feeds.
        """
        if not reachable:
            self._show(f"{PLACEHOLDER} down (server unreachable)")
            return
        if health_problem is None:
            first = f"up · cantus {_or_unknown(as_object(health).get('cantus_version'))}"
        else:
            first = f"{PLACEHOLDER} {escape(health_problem)}"
        rest = _activity(snapshot) if snapshot_problem is None else escape(snapshot_problem)
        self._show(f"{first}\n{rest}")


def _activity(snapshot: dict[str, Any] | None) -> str:
    """The Health pane's lines about runs, queues and auth."""
    data = as_object(snapshot)
    counts = session_counts(data.get("sessions", []))
    depth = max_queue_depth(data.get("queues", []))
    auth_mode = _or_unknown(as_object(data.get("permissions")).get("auth_mode"))
    return (
        f"runs {counts['total']} · "
        f"running {counts['running']} · "
        f"completed {counts['completed']} · "
        f"error {counts['error']}\n"
        f"max queue depth {PLACEHOLDER if depth is None else depth} · auth {auth_mode}"
    )


def __getattr__(name: str) -> Any:
    """Serve the legacy names as their Tool counterparts, with a deprecation warning."""
    if name == "SkillsPane":  # legacy-alias
        warn_legacy("W14")
        return ToolsPane
    if name == "active_skill_names":  # legacy-alias
        warn_legacy("W15")
        return active_tool_names
    raise AttributeError(f"module {__name__!r} has no attribute {name!r}")


__all__ = [
    "SessionsPane",
    "ToolsPane",
    "PermissionsPane",
    "DataflowPane",
    "QueuePane",
    "InspectorPane",
    "HealthPane",
    "PLACEHOLDER",
    "NO_TRACE_TEXT",
    "NO_SELECTION_TEXT",
    "NO_DATAFLOW_TEXT",
    "short_id",
    "session_counts",
    "max_queue_depth",
    "format_step",
    "active_tool_names",
    "format_dataflow",
    "format_replay",
    "format_inspector_header",
]
