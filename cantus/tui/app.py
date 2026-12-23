"""cantus.tui.app — the Textual application that composes the tabbed dashboard.

``CantusTUI`` organizes its panes into a :class:`~textual.widgets.TabbedContent`
shell with five tabs (Dashboard / Tools / Permissions / Dataflow / Inspector),
switchable with the number keys 1-5. The Dashboard tab carries the Sessions
master list plus the Queue and Health panes; the Inspector tab follows the
Sessions row cursor. The app polls the injected
:class:`~cantus.tui.client.IntrospectionClient` on a fixed interval. The client
is injectable so the app can be driven headlessly in tests with canned responses.

The server is not trusted. When ``/introspection`` fails, the panes it feeds keep their last
good data and the Health pane says what happened; the Inspector says why a run has no trace.
Whatever goes wrong while one pane is updated stays in that pane.
"""

from __future__ import annotations

from collections.abc import Callable
from typing import Any, Protocol

from textual.app import App, ComposeResult
from textual.containers import Horizontal, Vertical
from textual.widgets import DataTable, Footer, Header, TabbedContent, TabPane

from cantus.tui._text import MALFORMED
from cantus.tui.client import (
    COMPRESSED,
    INVALID_RUN_ID,
    TIMED_OUT,
    TOO_LARGE,
    FetchResult,
    IntrospectionClient,
)
from cantus.tui.widgets import (
    DataflowPane,
    HealthPane,
    InspectorPane,
    PermissionsPane,
    QueuePane,
    SessionsPane,
    ToolsPane,
    active_tool_names,
)


class _IntrospectionClient(Protocol):
    """Structural type of the data source the app polls (real or test fake)."""

    async def snapshot(self) -> FetchResult: ...

    async def health(self) -> FetchResult: ...

    async def workflow(self, run_id: str) -> FetchResult: ...

    async def aclose(self) -> None: ...


def _reached(result: FetchResult) -> bool:
    """Whether the request got an answer, or was sent and waited for one until its deadline."""
    return result.ok or result.status is not None or result.error == TIMED_OUT


def _problem(path: str, result: FetchResult) -> str | None:
    """What to say about a fetch that gave no JSON object, or None when it gave one."""
    if result.ok and isinstance(result.data, dict):
        return None
    if result.error == TIMED_OUT:
        return f"{path} {TIMED_OUT}"
    if result.error == TOO_LARGE:
        return f"{path} sent a response that is too large"
    if result.error == COMPRESSED:
        return f"{path} sent a compressed response"
    if result.ok or result.status == 200:
        return f"{path} sent an invalid response"
    return f"{path} unreachable" if result.status is None else f"{path} answered {result.error}"


def _trace_problem(result: FetchResult) -> str | None:
    """What the Inspector says in place of a trace.

    An unreachable server gets the same placeholder as a run without a trace; the Health pane
    is the one that reports liveness.
    """
    if result.ok and result.status == 200 and result.data is None:
        return MALFORMED  # a body of ``null``; without a trace the server answers 404
    if result.error in (TIMED_OUT, TOO_LARGE, COMPRESSED):
        return result.error
    if result.ok or (result.status is None and result.error != INVALID_RUN_ID):
        return None
    return MALFORMED if result.status in (None, 200) else result.error


class _Pane(Protocol):
    """What every pane offers besides its own update method."""

    def mark_malformed(self) -> None: ...


class CantusTUI(App[None]):
    """A tabbed terminal dashboard for a running cantus serve instance."""

    TITLE = "cantus tui"

    CSS = """
    #sessions { width: 38%; border: round $accent; }
    #right { width: 1fr; }
    #queue { height: 1fr; border: round $accent; }
    #health { height: 7; border: round $accent; }
    """

    BINDINGS = [
        ("1", "show_tab('dashboard')", "Dashboard"),
        ("2", "show_tab('tools')", "Tools"),
        ("3", "show_tab('permissions')", "Permissions"),
        ("4", "show_tab('dataflow')", "Dataflow"),
        ("5", "show_tab('inspector')", "Inspector"),
        ("r", "refresh", "Refresh"),
        ("p", "toggle_pause", "Pause/Resume"),
        ("q", "quit", "Quit"),
    ]

    def __init__(
        self,
        *,
        url: str = "http://127.0.0.1:8765",
        auth_mode: str = "none",
        poll_interval: float = 2.0,
        client: _IntrospectionClient | None = None,
    ) -> None:
        super().__init__()
        self._url = url
        self._auth_mode = auth_mode
        self._poll_interval = poll_interval
        self._client: _IntrospectionClient | None = client
        self.paused = False

    def compose(self) -> ComposeResult:
        yield Header()
        with TabbedContent(initial="dashboard"):
            with TabPane("Dashboard", id="dashboard"):
                yield Horizontal(
                    SessionsPane(id="sessions"),
                    Vertical(
                        QueuePane(id="queue"),
                        HealthPane(id="health"),
                        id="right",
                    ),
                )
            with TabPane("Tools", id="tools"):
                yield ToolsPane(id="skills-table")  # legacy-alias
            with TabPane("Permissions", id="permissions"):
                yield PermissionsPane(id="permissions-body")
            with TabPane("Dataflow", id="dataflow"):
                yield DataflowPane(id="dataflow-body")
            with TabPane("Inspector", id="inspector"):
                yield InspectorPane(id="inspector-body")
        yield Footer()

    async def on_mount(self) -> None:
        if self._client is None:
            self._client = IntrospectionClient(self._url, auth_mode=self._auth_mode)
        self._sessions = self.query_one(SessionsPane)
        self._tools = self.query_one(ToolsPane)
        self._permissions = self.query_one(PermissionsPane)
        self._dataflow = self.query_one(DataflowPane)
        self._inspector = self.query_one(InspectorPane)
        self._queue = self.query_one(QueuePane)
        self._health = self.query_one(HealthPane)
        self._set_status()
        await self._fetch()
        self.set_interval(self._poll_interval, self._tick)

    def _set_status(self) -> None:
        self.sub_title = "PAUSED" if self.paused else f"polling every {self._poll_interval:g}s"

    async def _tick(self) -> None:
        """Automatic refresh; skipped while paused."""
        if self.paused:
            return
        await self._fetch()

    async def _fetch(self) -> None:
        """Fetch the roll-up + health and update the panes (no pause check)."""
        assert self._client is not None  # set in on_mount before any fetch
        snap = await self._client.snapshot()
        health = await self._client.health()
        # Only repaint from a snapshot that arrived whole, so an outage, or a body that is not
        # an object at all, retains the most recently fetched rows instead of blanking them.
        snapshot = snap.data if snap.ok and isinstance(snap.data, dict) else None
        if snapshot is not None:
            sessions = snapshot.get("sessions", [])
            tools: Any = snapshot.get("tools")
            if tools is None:
                tools = snapshot.get("skills", snapshot.get("tools", []))  # legacy-alias
            self._draw(self._sessions, lambda: self._sessions.update_sessions(sessions))
            self._draw(
                self._tools, lambda: self._tools.update_tools(tools, active_tool_names(sessions))
            )
            permissions = snapshot.get("permissions")
            self._draw(
                self._permissions,
                lambda: self._permissions.update_permissions(
                    {} if permissions is None else permissions
                ),
            )
            dataflow = snapshot.get("dataflow")
            self._draw(
                self._dataflow,
                lambda: self._dataflow.update_dataflow({} if dataflow is None else dataflow),
            )
            self._draw(self._queue, lambda: self._queue.update_queues(snapshot.get("queues", [])))
        self._draw(
            self._health,
            lambda: self._health.update_health(
                reachable=_reached(snap) or _reached(health),
                snapshot=snapshot,
                health=health.data if health.ok else None,
                snapshot_problem=_problem("/introspection", snap),
                health_problem=_problem("/health", health),
            ),
        )
        await self._refresh_inspector()

    def _draw(self, pane: _Pane, update: Callable[[], None]) -> None:
        """Run one pane's update; whatever it raises stays in that pane.

        The panes already show data of the wrong shape as ``?``. This is for a shape nobody
        foresaw: the server must not be able to end the dashboard.
        """
        try:
            update()
        except Exception as exc:
            self.log.error(f"{type(pane).__name__}: {exc!r}")
            pane.mark_malformed()

    async def _refresh_inspector(self) -> None:
        assert self._client is not None  # set in on_mount before any fetch
        if not self._sessions.has_selection():
            self._draw(self._inspector, lambda: self._inspector.show_run(None, None, None))
            return
        run_id = self._sessions.current_run_id()
        session = self._sessions.current_session()
        trace: Any = None
        problem: str | None = MALFORMED  # an id that cannot be asked about
        if run_id is not None:
            result = await self._client.workflow(run_id)
            trace, problem = result.data, _trace_problem(result)
        shown_id = MALFORMED if run_id is None else run_id
        self._draw(
            self._inspector,
            lambda: self._inspector.show_run(shown_id, session, trace, problem),
        )

    async def on_data_table_row_highlighted(
        self, event: DataTable.RowHighlighted
    ) -> None:
        if event.data_table is self._sessions:
            await self._refresh_inspector()

    async def on_data_table_row_selected(
        self, event: DataTable.RowSelected
    ) -> None:
        # Selecting a Sessions row (Enter) jumps to the Inspector tab so the
        # "select → inspect" path is one keystroke; Sessions stays the single
        # source of the currently selected run.
        if event.data_table is self._sessions:
            self.query_one(TabbedContent).active = "inspector"
            await self._refresh_inspector()

    def action_show_tab(self, tab: str) -> None:
        """Switch the active dashboard tab (driven by the number-key bindings)."""
        self.query_one(TabbedContent).active = tab

    async def action_refresh(self) -> None:
        """Manual refresh — fetches once regardless of the poll timer or pause."""
        await self._fetch()

    def action_toggle_pause(self) -> None:
        self.paused = not self.paused
        self._set_status()

    async def on_unmount(self) -> None:
        if self._client is not None:
            await self._client.aclose()


__all__ = ["CantusTUI"]
