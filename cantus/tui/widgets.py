"""cantus.tui.widgets — the dashboard panes and their formatting helpers.

Each pane is a thin Textual widget over a small pure-formatting helper so the
data→display mapping can be unit-tested without driving the full app:

- :class:`SessionsPane` — master list of recent runs (the focus target).
- :class:`ToolsPane` — registered tools with an active-run marker.
- :class:`PermissionsPane` — effective auth posture (its known keys only).
- :class:`DataflowPane` — component topology as a textual adjacency listing.
- :class:`QueuePane` — per-channel queue depth.
- :class:`InspectorPane` — the selected run's workflow trace.
- :class:`HealthPane` — synthesized server-status summary.

Values come from a server that may be broken or hostile. They are drawn as plain text, and one
whose shape is not the expected one is drawn as ``?`` (``cantus.tui._text``).

They may also be very long. A pane draws its first 1000 rows or lines, or fewer when those have more
than 50,000 characters together, and a value ends with ``…`` where it was cut. The pane's title, in its top
border, then says ``· N hidden`` or ``· long text cut``: each pane sets its ``border_title`` itself,
from its class's ``BORDER_TITLE``.
"""

from __future__ import annotations

from collections.abc import Callable, Iterator
from contextlib import contextmanager, suppress
from typing import TYPE_CHECKING, Any

from rich.text import Text
from textual.content import Content
from textual.widget import Widget
from textual.widgets import DataTable, Static

from cantus._deprecation import warn_legacy
from cantus.tui._text import (
    HEALTH_LIMIT,
    LINE_LIMIT,
    MALFORMED,
    NO_MASK,
    PANE_LIMIT,
    VALUE_LIMIT,
    Bounded,
    Mask,
    as_flag,
    as_object,
    as_text,
    escape,
    is_count,
    is_id,
    objects_in,
)

if TYPE_CHECKING:
    from textual.coordinate import Coordinate
    from textual.css.styles import RulesMap
    from textual.selection import Selection
    from textual.strip import Strip
    from textual.style import Style
    from textual.visual import RenderOptions

PLACEHOLDER = "—"
NO_TRACE_TEXT = "(no recorded steps for this run)"
NO_SELECTION_TEXT = "(no session selected)"
LOADING_TEXT = "(loading…)"
NO_DATAFLOW_TEXT = "(no components to display)"


def short_id(value: Any, width: int = 8) -> str:
    """Trim a long run id to a stable short prefix for display.

    Cut first and escaped after, so that an escape is never cut in half.
    """
    return _short(value, NO_MASK, width)


def _short(value: Any, mask: Mask, width: int = 8) -> str:
    """:func:`short_id`, masked before it is cut."""
    cuttable = isinstance(value, (str, int, float)) and not isinstance(value, bool)
    return as_text(mask.start(str(value), width)[:width] if cuttable else value)


def _or_unknown(value: Any, bounded: Bounded, limit: int = VALUE_LIMIT) -> str:
    """A text field that shows ``?`` when it is missing."""
    return MALFORMED if value is None else bounded.text(value, limit)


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
    """Render one workflow step as a single display line; each value has a limit."""
    return _step(step, Bounded())


def _step(step: Any, bounded: Bounded) -> str:
    if not isinstance(step, dict):
        return MALFORMED
    index = _or_unknown(step.get("index"), bounded)
    kind = bounded.text(step.get("kind"))
    type_ = bounded.text(step.get("type"))
    summary = bounded.text(step.get("summary"))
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

    The first 1000 lines are shown, as far as 50,000 characters reach, and a last line
    ``… N more not shown`` counts the rest. The two values of an edge are cut to 80 characters,
    because a long label could be repeated on every line.
    """
    return _dataflow(graph, Bounded())


def _dataflow(graph: Any, bounded: Bounded) -> str:
    if not isinstance(graph, dict):
        return MALFORMED
    nodes = graph.get("nodes")
    edges = graph.get("edges")
    if not isinstance(nodes, (list, type(None))) or not isinstance(edges, (list, type(None))):
        return MALFORMED
    if not nodes:
        return NO_DATAFLOW_TEXT
    node_by_id = {_key(n["id"]): n for n in objects_in(nodes) if is_id(n.get("id"))}
    outgoing: dict[tuple[bool, str] | None, list[dict[str, Any]]] = {}
    for e in objects_in(edges):
        if is_id(e.get("source")):
            outgoing.setdefault(_key(e["source"]), []).append(e)

    def edges_of(node: Any) -> list[dict[str, Any]]:
        return outgoing.get(_key(as_object(node).get("id")), [])

    def lines() -> Iterator[str]:
        for n in nodes:
            if not isinstance(n, dict):
                yield MALFORMED
                continue
            yield f"{bounded.text(_node_label(n))} [{bounded.text(n.get('kind'))}]"
            for e in edges_of(n):
                target = e.get("target")
                node = node_by_id.get(_key(target))
                to = bounded.text(target if node is None else _node_label(node), LINE_LIMIT)
                yield f"  --{bounded.text(e.get('label'), LINE_LIMIT)}--> {to}"

    return bounded.lines(lines(), len(nodes) + sum(len(edges_of(n)) for n in nodes))


def _key(value: Any) -> tuple[bool, str] | None:
    """What an id is looked up by, with ``1`` and ``"1"`` apart; None for what is no id.

    Never the integer itself: a server can choose many that Python hashes to one value.
    """
    return (isinstance(value, str), str(value)) if is_id(value) else None


def _node_label(node: dict[str, Any]) -> Any:
    """A node's label, falling back to its id."""
    label, node_id = node.get("label"), node.get("id")
    if label is None or label == "":
        return node_id if is_id(node_id) else MALFORMED
    return label


def format_replay(steps: list[dict[str, Any]]) -> str:
    """Render workflow steps in execution order, one line each.

    The first 1000 are shown, as far as 50,000 characters reach, and a last line
    ``… N more not shown`` counts the rest.
    """
    return _replay(steps, Bounded())


def _replay(steps: Any, bounded: Bounded) -> str:
    if not isinstance(steps, list):
        return MALFORMED
    return bounded.lines((_step(step, bounded) for step in steps), len(steps))


def format_inspector_header(run_id: str, session: dict[str, Any] | None) -> str:
    """Build a one-line header identifying the run shown in the Inspector.

    With a matching session, reads its source/status for context (e.g.
    ``run a1b2c3d4 · tool:echo · completed``), each cut to 80 characters; without
    one, just the short id.
    """
    return _header(run_id, session, Bounded())


def _header_and_cut(run_id: str, session: Any, mask: Mask) -> tuple[str, bool]:
    """The header as it is drawn, and whether a value in it was cut, which the title says."""
    bounded = Bounded(mask)
    return _header(run_id, session, bounded), bounded.cut


def _header(run_id: str, session: Any, bounded: Bounded) -> str:
    parts = [f"run {_short(run_id, bounded.mask)}"]
    if isinstance(session, dict):
        source = bounded.text(session.get("source"), LINE_LIMIT)
        status = bounded.text(session.get("status"), LINE_LIMIT)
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


def _set_title(pane: Widget, bounded: Bounded | None = None) -> None:
    """The pane's title, which says when the pane left something out."""
    title = pane.BORDER_TITLE or ""
    if bounded is not None and bounded.hidden:
        title += f" · {bounded.hidden} hidden"
    elif bounded is not None and bounded.cut:
        title += " · long text cut"
    pane.border_title = title


class _Table(DataTable[Text]):
    """A pane of rows."""

    DEFAULT_CSS = "_Table { border: round $accent; }"

    _mask = NO_MASK  # the app gives the panes that it knows the mask of its client

    def _fill(
        self, items: Any, cells: Callable[[dict[str, Any], Bounded], tuple[str, ...]]
    ) -> list[Any]:
        """Draw the first items, and return those; one of the wrong shape is a row of ``?``."""
        if not isinstance(items, list):
            self.mark_malformed()
            return []
        self.clear()
        bounded = Bounded(self._mask)
        malformed = (MALFORMED,) * len(self.columns)
        rows = (cells(i, bounded) if isinstance(i, dict) else malformed for i in items)
        for row in bounded.rows(rows, len(items)):
            _add_cells(self, *row)
        _set_title(self, bounded)
        return items[: self.row_count]

    def mark_malformed(self) -> None:
        """Show one row of ``?`` in place of the pane's rows."""
        self.clear()
        _malformed_row(self)
        _set_title(self)


class _TextPane(Static):
    """A pane of plain lines; ``body`` is the text on screen."""

    DEFAULT_CSS = "_TextPane { border: round $accent; }"

    _mask = NO_MASK  # as in ``_Table``

    body: str

    def _show(self, text: str | Content, bounded: Bounded | None = None) -> None:
        content = Content(text) if isinstance(text, str) else text
        self.body = content.plain
        self.update(content)
        self._drop_lost_selection()
        _set_title(self, bounded)

    def get_selection(self, selection: Selection) -> tuple[str, str] | None:
        """For Ctrl+C. Textual raises when a selection begins just below the text, as after a drag from
        the border, or when the text got shorter during a drag. That would end the app.
        """
        with suppress(IndexError):
            return super().get_selection(selection)
        return None

    def _drop_lost_selection(self) -> None:
        """Forget what the mouse had selected when the new text has nothing there.

        Otherwise Ctrl+C would empty the clipboard, or raise in Textual and end the app.
        """
        selection = self.text_selection if self.is_attached else None
        if selection is None:
            return
        with suppress(IndexError):  # raised when the selection begins just below the text
            if selection.extract(self.body).strip("\n"):
                return
        others = {pane: kept for pane, kept in self.screen.selections.items() if pane is not self}
        self.screen.selections = others

    def mark_malformed(self) -> None:
        """Show ``?`` in place of the pane's lines."""
        self._show(MALFORMED)


class SessionsPane(_Table):
    """Master list of recent runs; the row cursor drives the Inspector pane."""

    BORDER_TITLE = "Sessions"

    _selections = 0  # moves of the cursor to another row, other than by a rebuild
    _rebuilding = False

    def on_mount(self) -> None:
        self.cursor_type = "row"
        self.zebra_stripes = True
        self.add_columns("run", "source", "status", "started", "events")
        self._rows: list[Any] = []
        # A watcher of its own: a subclass may replace the method ``watch_cursor_coordinate``.
        self.watch(self, "cursor_coordinate", self._count_selection, init=False)

    def _count_selection(self, old: Coordinate, new: Coordinate) -> None:
        if old.row != new.row and not self._rebuilding:
            self._selections += 1

    @contextmanager
    def _rebuild(self) -> Iterator[None]:
        """New rows are not a selection, wherever they leave the cursor."""
        outer, self._rebuilding = self._rebuilding, True
        try:
            with self.prevent(DataTable.RowHighlighted):
                yield
        finally:
            self._rebuilding = outer

    def update_sessions(self, sessions: list[dict[str, Any]]) -> None:
        """Rebuild the rows, and keep the cursor on its run.

        - The row at the same place has the same id, or neither has a usable one: it stays there.
        - Otherwise it goes to the first row with the id that it was on.
        - No row that is drawn has that id, or it was on a row without one: it goes to the first row.

        Rows have no key of their own from the server: its ids may repeat or be empty.
        """
        row, previous = self.cursor_row, self.current_run_id()  # row -1: a key in an empty table
        with self._rebuild():
            self._rows = self._fill(sessions, self._cells)
            ids = [_run_id(session) for session in self._rows]
            if 0 <= row < len(ids) and ids[row] == previous:
                self.move_cursor(row=row)
            elif previous is not None and previous in ids:
                self.move_cursor(row=ids.index(previous))

    def mark_malformed(self) -> None:
        """Show one row of ``?`` in place of the sessions."""
        with self._rebuild():
            super().mark_malformed()
        self._rows = []

    @staticmethod
    def _cells(session: dict[str, Any], bounded: Bounded) -> tuple[str, ...]:
        return (
            _short(session.get("id"), bounded.mask),
            bounded.text(session.get("source")),
            bounded.text(session.get("status")),
            bounded.text(session.get("started_at")),
            bounded.count(session.get("event_count", 0)),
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


class ToolsPane(_Table):
    """Registered tools with an argument summary and an active-run marker."""

    BORDER_TITLE = "Tools"

    def on_mount(self) -> None:
        self.cursor_type = "none"
        self.add_columns("tool", "description", "args", "active")

    def update_tools(self, tools: list[dict[str, Any]], active: set[str]) -> None:
        """Rebuild the rows; ``active`` is the set of currently-running tool names."""
        self._fill(tools, lambda tool, bounded: self._cells(tool, bounded, active))

    @staticmethod
    def _cells(tool: dict[str, Any], bounded: Bounded, active: set[str]) -> tuple[str, ...]:
        name = tool.get("name")
        return (
            bounded.text(name),
            bounded.text(tool.get("description")),
            _args_summary(tool.get("args_schema"), bounded),
            "active" if isinstance(name, str) and name in active else "",
        )

    def update_skills(self, skills: list[dict[str, Any]], active: set[str]) -> None:  # legacy-alias
        """Deprecated name of :meth:`update_tools`."""
        warn_legacy("W17")
        self.update_tools(skills, active)


def _args_summary(schema: Any, bounded: Bounded) -> str:
    """The argument names: whole ones, as far as the limit of one value reaches."""
    properties = schema.get("properties") if isinstance(schema, dict) else schema
    if properties is None:
        return PLACEHOLDER
    if not isinstance(properties, dict):
        return MALFORMED
    names, left_out = bounded.listed(properties, VALUE_LIMIT)
    bounded.cut = bounded.cut or left_out > 0
    return names or PLACEHOLDER


class QueuePane(_Table):
    """Per-channel queue depth; display-only (no row cursor)."""

    BORDER_TITLE = "Queue"

    def on_mount(self) -> None:
        self.cursor_type = "none"
        self.add_columns("channel", "kind", "depth")

    def update_queues(self, queues: list[dict[str, Any]]) -> None:
        """Rebuild the rows; a channel that reports no depth shows a dash."""
        self._fill(queues, self._cells)

    @staticmethod
    def _cells(queue: dict[str, Any], bounded: Bounded) -> tuple[str, ...]:
        depth = queue.get("depth")
        return (
            bounded.text(queue.get("channel")),
            bounded.text(queue.get("kind")),
            PLACEHOLDER if depth is None else bounded.count(depth),
        )


class _Below(Content):
    """The lines below a header, which remember how they were last laid out.

    Line 0 is empty and stands for the header. So the other lines have the numbers that they have in
    the whole text; Textual writes these into what it draws, to find what the mouse selects.
    """

    _kept: tuple[object, list[Strip]] | None = None

    def render_strips(
        self, width: int, height: int | None, style: Style, options: RenderOptions
    ) -> list[Strip]:
        # What the result of ``Content.render_strips`` of Textual 8 depends on, for a text without
        # styles of its own. Not the height: these are all the lines.
        rules = ("text_align", "text_overflow", "text_wrap", "line_pad")
        selected = options.selection, options.selection_style
        depends_on = (
            *(width, style, options.post_style, selected),
            *(options.rules.get(rule) for rule in rules),
        )
        if self._kept is None or self._kept[0] != depends_on:
            self._kept = depends_on, super().render_strips(width, None, style, options)
        return self._kept[1]


class _Headed(Content):
    """One text made of a header and the lines below it. A new header alone is quick to draw.

    Laying out the longest trace takes about 0.2 s, in which no key works.
    """

    def __init__(self, header: str, below: _Below) -> None:
        super().__init__(header + below.plain)
        self._above, self._below = Content(header), below

    def get_height(self, rules: RulesMap, width: int) -> int:
        return self._above.get_height(rules, width) + self._below.get_height(rules, width) - 1

    def render_strips(
        self, width: int, height: int | None, style: Style, options: RenderOptions
    ) -> list[Strip]:
        if not width:  # the tab is hidden: the lines should remember the layout from before
            return []
        above = self._above.render_strips(width, None, style, options)
        return (above + self._below.render_strips(width, None, style, options)[1:])[:height]


class InspectorPane(_TextPane):
    """The selected run's workflow trace, headed by a one-line run header."""

    BORDER_TITLE = "Inspector"

    _below = _Below("")

    def on_mount(self) -> None:
        self._show(NO_SELECTION_TEXT)

    def show_run(
        self,
        run_id: str | None,
        session: dict[str, Any] | None,
        data: dict[str, Any] | None,
        problem: str | None = None,
    ) -> None:
        """Render the trace of ``data`` (a WorkflowTrace) for ``run_id``.

        ``run_id is None`` means nothing is selected (placeholder, no header);
        ``data is None`` means the run has no recorded trace (server 404 or an
        unreachable workflow fetch) — the header is still shown above the
        placeholder. Otherwise the steps are rendered in execution order, as
        :func:`format_replay` does, or ``?`` when ``data`` is not a trace.
        ``problem`` stands in place of the trace when there is none: what went wrong, or
        :data:`LOADING_TEXT` while the answer is on its way.

        Called again with the same ``data`` when only ``session`` has changed: do not modify it.
        """
        if run_id is None:
            self._show(NO_SELECTION_TEXT)
            return
        bounded = Bounded(self._mask)
        header = _header(run_id, session, bounded)
        if problem is not None:
            trace = escape(problem)
        elif data is None:
            trace = NO_TRACE_TEXT
        elif not isinstance(data, dict):
            trace = MALFORMED
        else:
            steps = data.get("steps")
            trace = NO_TRACE_TEXT if steps is None or steps == [] else _replay(steps, bounded)
        below = f"\n\n{trace}"
        if below != self._below.plain:
            self._below = _Below(below)
        self._show(_Headed(header, self._below), bounded)


class PermissionsPane(_TextPane):
    """Effective auth posture; renders only known keys. In a pane of the app the token of its client is ``***``."""

    BORDER_TITLE = "Permissions"

    def on_mount(self) -> None:
        self._show("(connecting…)")

    def update_permissions(self, permissions: dict[str, Any]) -> None:
        """Render the four known auth-posture keys.

        Only the explicit, safe keys are read — the payload is never echoed
        wholesale — so no unexpected field can leak through this pane. What a server puts
        into a known key is drawn.
        """
        bounded = Bounded(self._mask)
        posture = as_object(permissions)
        auth_mode = _or_unknown(posture.get("auth_mode"), bounded)
        dashboard = as_flag(posture.get("dashboard_requires_auth"))
        introspection = as_flag(posture.get("introspection_requires_auth"))
        routes = posture.get("gated_routes")
        if isinstance(permissions, dict) and not routes and isinstance(routes, (list, type(None))):
            routes_text = PLACEHOLDER
        elif isinstance(routes, list):
            routes_text, bounded.hidden = bounded.listed(routes, PANE_LIMIT)
        else:
            routes_text = MALFORMED
        self._show(
            f"auth_mode: {auth_mode}\n"
            f"dashboard_requires_auth: {dashboard}\n"
            f"introspection_requires_auth: {introspection}\n"
            f"gated_routes: {routes_text}",
            bounded,
        )


class DataflowPane(_TextPane):
    """Component topology rendered as a textual adjacency listing."""

    BORDER_TITLE = "Dataflow"

    def on_mount(self) -> None:
        self._show(NO_DATAFLOW_TEXT)

    def update_dataflow(self, graph: dict[str, Any]) -> None:
        bounded = Bounded(self._mask)
        self._show(_dataflow(graph, bounded), bounded)


class HealthPane(_TextPane):
    """Synthesized server-status summary. In a pane of the app the token of its client is ``***``."""

    BORDER_TITLE = "Health"

    def on_mount(self) -> None:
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
        bounded = Bounded(self._mask)
        if health_problem is None:
            version = as_object(health).get("cantus_version")
            first = f"up · cantus {_or_unknown(version, bounded, HEALTH_LIMIT)}"
        else:
            first = f"{PLACEHOLDER} {escape(health_problem)}"
        rest = _activity(snapshot, bounded) if snapshot_problem is None else escape(snapshot_problem)
        self._show(f"{first}\n{rest}", bounded)


def _activity(snapshot: dict[str, Any] | None, bounded: Bounded) -> str:
    """The Health pane's lines about runs, queues and auth."""
    data = as_object(snapshot)
    counts = session_counts(data.get("sessions", []))
    depth = max_queue_depth(data.get("queues", []))
    auth_mode = _or_unknown(
        as_object(data.get("permissions")).get("auth_mode"), bounded, HEALTH_LIMIT
    )
    return (
        f"runs {counts['total']} · "
        f"running {counts['running']} · "
        f"completed {counts['completed']} · "
        f"error {counts['error']}\n"
        f"max queue depth {PLACEHOLDER if depth is None else bounded.count(depth, HEALTH_LIMIT)} · "
        f"auth {auth_mode}"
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
    "LOADING_TEXT",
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
