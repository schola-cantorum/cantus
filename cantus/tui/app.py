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

import asyncio
import sys
from collections.abc import Awaitable, Callable
from contextlib import suppress
from functools import partial
from typing import Any, NamedTuple, Protocol

from rich.console import RenderableType
from textual.actions import SkipAction
from textual.app import App, ComposeResult
from textual.binding import Binding
from textual.containers import Horizontal, Vertical
from textual.widgets import DataTable, Footer, Header, TabbedContent, TabPane
from textual.worker import Worker, WorkerError, get_current_worker

from cantus.tui import _check_interval, _crash
from cantus.tui._text import MALFORMED, NO_MASK, Mask
from cantus.tui.client import (
    COMPRESSED,
    INVALID_RUN_ID,
    TIMED_OUT,
    TOO_LARGE,
    FetchResult,
    IntrospectionClient,
    _Credential,
)
from cantus.tui.widgets import (
    LOADING_TEXT,
    DataflowPane,
    HealthPane,
    InspectorPane,
    PermissionsPane,
    QueuePane,
    SessionsPane,
    ToolsPane,
    _header_and_cut,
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


def _ended(session: dict[str, Any] | None) -> bool:
    """Whether the row says that its run is over, so that its steps no longer change."""
    return session is not None and session.get("status") in ("completed", "error")


# What the Inspector says when refreshes no longer ask. The steps of an ended run stay too large, so that
# text names no key.
_NOT_ASKED_AGAIN = {
    TIMED_OUT: f"{TIMED_OUT}; not asked again. Press Enter to try again.",
    TOO_LARGE: f"{TOO_LARGE}; cannot be shown, and is not asked for again.",
}

# Groups of their own, so that an exclusive worker of a subclass leaves these two alone.
_REFRESH, _TRACE = "cantus-refresh", "cantus-trace"


def _over(worker: Worker[None] | None) -> bool:
    """Whether nothing is to be expected of ``worker``.

    ``is_finished`` alone stays false for ever when a worker was cancelled before it began.
    """
    return worker is None or worker.is_cancelled or worker.is_finished


async def _wait_until_ended(worker: Worker[Any]) -> None:
    """Whether it ended well, failed or was cancelled: Textual has dealt with that."""
    with suppress(WorkerError):
        await worker.wait()


class _Kept:
    """An answer that has to wait for the next one, without a ``repr`` that shows it.

    For whatever prints the variables of a frame: a server can nest its answer so deeply that this fails. The
    app's own report prints none.
    """

    def __init__(self, result: FetchResult) -> None:
        self.result = result


class _Selection(NamedTuple):
    """What is under the cursor of the Sessions table, in a form that tells one selection from the next.

    Two are equal when nobody, and no code, has moved the cursor to another row in between, and its
    row has the same id. A refresh that puts the run on another row is no move.
    """

    moves: int
    run_id: str | None


class _Pane(Protocol):
    """What every pane offers besides its own update method."""

    def mark_malformed(self) -> None: ...


class CantusTUI(App[None]):
    """A tabbed terminal dashboard for a running cantus serve instance.

    Without ``client`` it makes its own when it starts to run, and that one reads the token then: two apps that are
    made one after the other and then run both use the token of the moment they run.

    When it crashes, also because the client that it makes cannot be made, ``run()`` raises nothing: the app prints a
    report with the kind of the error, its message and notes, the errors that led to it and the places in the code, but
    no variables, and ends with status 1. Messages are printed without colours and cut when they are very long. To see a
    value, catch the exception and print it. When there can be no report one line says so. After a crash make a new app; the old one does not start again.

    The token of an ``IntrospectionClient`` is drawn as ``***`` in the app's own panes and in the messages of that report,
    if it has 8 characters or more and a server sends it back whole; a library can shorten it before. It is not hidden in widgets of your own, in what you
    hand to ``panic()`` or ``exit(message=...)``, nor with another client.

    ``error_console`` prints that report; put another console there and it gets the same one, but a later version of
    Textual may then print variables. ``run_test()`` raises the first exception, or a ``WorkerFailed`` that has it as
    ``error``, with its message.
    """

    TITLE = "cantus tui"

    CSS = """
    #sessions { width: 38%; }
    #right { width: 1fr; }
    #queue { height: 1fr; }
    #health { height: 7; }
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
        Binding("enter", "cantus_ask_for_steps_again", "Ask again", show=False),
    ]

    def __init__(
        self,
        *,
        url: str = "http://127.0.0.1:8765",
        auth_mode: str = "none",
        poll_interval: float = 2.0,
        client: _IntrospectionClient | None = None,
        allow_token_over_http: bool = False,
    ) -> None:
        """``ValueError`` when ``poll_interval`` is not a finite ``int`` or ``float``, no ``bool``, at least 0.01.

        ``allow_token_over_http=True`` also sends the token over ``http`` to another computer, where others on the way
        can read it. Beside ``client`` neither it nor ``url`` nor ``auth_mode`` is looked at. Without one, the client is
        made when the app starts to run: what ``IntrospectionClient`` refuses ends the app with status 1 and a report.
        """
        _check_interval(poll_interval)
        super().__init__()
        self.error_console = _crash.LastWords()
        self._url = url
        self._auth_mode = auth_mode
        self._allow_token_over_http = allow_token_over_http
        self._poll_interval = poll_interval
        self._client: _IntrospectionClient | None = client
        self.paused = False
        self._refreshing: Worker[None] | None = None
        self._tracing: Worker[None] | None = None
        # What the Inspector was last told to show; None before that.
        self._shown: _Selection | None = None
        # What it has below the header of that run: ``data`` and ``problem`` of ``show_run``.
        self._below: tuple[Any, str | None] = (None, LOADING_TEXT)
        # Whether that is the steps of a run that had ended when they were asked for: they do not change.
        self._final = False
        # Whether the last answer for that run was too large or late: then a refresh without a list does not
        # ask again; and whether the run had ended when it was asked: then no refresh does. Each try can
        # hold the server for seconds.
        self._costly = self._stopped = False
        # The header it was last given, and whether a value in it was cut; None when it failed to draw that.
        self._header: tuple[str, bool] | None = None
        self._leaving = False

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
            self._client = IntrospectionClient(
                self._url, auth_mode=self._auth_mode, allow_token_over_http=self._allow_token_over_http
            )
        self._sessions = self.query_one(SessionsPane)
        self._tools = self.query_one(ToolsPane)
        self._permissions = self.query_one(PermissionsPane)
        self._dataflow = self.query_one(DataflowPane)
        self._inspector = self.query_one(InspectorPane)
        self._queue = self.query_one(QueuePane)
        self._health = self.query_one(HealthPane)
        mask = self._mask()
        # In two steps, because the checker of types has no common type for both kinds of pane.
        self._sessions._mask = self._tools._mask = self._queue._mask = mask
        for pane in (self._permissions, self._dataflow, self._inspector, self._health):
            pane._mask = mask
        self._set_status()
        self._start_refresh()
        self.set_interval(self._poll_interval, self._tick)

    def _mask(self) -> Mask:
        """What hides the token of the client; nothing where no token is known, as with a client of one's own."""
        # Not ``self._client._credential``: a subclass may not have called our constructor, or use that name itself.
        kept = getattr(self._client, "__dict__", {}).get("_credential")
        return kept.mask if isinstance(kept, _Credential) else NO_MASK

    def _set_status(self) -> None:
        self.sub_title = "PAUSED" if self.paused else f"polling every {self._poll_interval:g}s"

    def _tick(self) -> None:
        """Automatic refresh; skipped while paused."""
        if not self.paused:
            self._start_refresh()

    def _in_background(self, work: Callable[[], Awaitable[None]], group: str) -> Worker[None]:
        # The description would be the ``repr`` of the call, with an id that the server chose.
        return self.run_worker(partial(self._run, work), group=group, description=group)

    async def _run(self, work: Callable[[], Awaitable[None]]) -> None:
        """An exception, in practice one of the client, ends the app, but not once the user leaves:
        that cancels the calls, and a client that raises then must not turn leaving into a crash.
        """
        try:
            await work()
        except Exception as exc:
            if not self._leaving:
                try:
                    repr(exc)  # Textual asks for it, and would drop the crash if that raised
                except Exception:
                    raise RuntimeError(type(exc).__name__) from exc
                raise
            self.log.error(f"while leaving: {type(exc).__name__}")  # its ``repr`` may raise

    def _unwanted(self) -> bool:
        """Whether the worker that asks was cancelled, or is about to be because the user leaves."""
        return self._leaving or get_current_worker().is_cancelled

    def _start_refresh(self) -> None:
        """Refresh in the background, unless a refresh is on its way."""
        if _over(self._refreshing):
            self._refreshing = self._in_background(self._fetch, _REFRESH)

    async def _fetch(self) -> None:
        """Fetch the roll-up + health and update the panes (no pause check)."""
        assert self._client is not None  # set in on_mount before any fetch
        kept = _Kept(await self._client.snapshot())
        if self._unwanted():
            return
        health = await self._client.health()
        if self._unwanted():
            return
        snap = kept.result
        # No ``await`` from here to the end: neither a key nor a selection may see half a refresh.
        # Only repaint from a snapshot that arrived whole, so an outage, or a body that is not
        # an object at all, retains the most recently fetched rows instead of blanking them.
        snapshot = snap.data if snap.ok and isinstance(snap.data, dict) else None
        if snapshot is not None:
            sessions = snapshot.get("sessions", [])
            tools: Any = snapshot.get("tools")
            if tools is None:
                tools = snapshot.get("skills", snapshot.get("tools", []))  # legacy-alias
            self._rebuild_sessions(sessions)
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
        self._start_trace(rebuilt=True, fresh=snapshot is not None)

    def _rebuild_sessions(self, sessions: Any) -> None:
        """Draw the new rows. That is no selection, even when a subclass moves the cursor meanwhile.

        But the user can have moved it just before, and the app has not handled that event yet: then
        ``_shown`` stays behind, and the run under the cursor still counts as another one.
        """
        before = self._sessions._selections
        self._draw(self._sessions, lambda: self._sessions.update_sessions(sessions))
        if self._shown is not None and self._shown.moves == before:
            self._shown = self._shown._replace(moves=self._sessions._selections)

    def _draw(self, pane: _Pane, update: Callable[[], None]) -> None:
        """Run one pane's update; whatever it raises stays in that pane.

        The panes already show data of the wrong shape as ``?``. This is for a shape nobody
        foresaw: the server must not be able to end the dashboard.
        """
        try:
            update()
        except Exception as exc:
            self.log.error(f"{type(pane).__name__}: {type(exc).__name__}")  # the rest can hold what a server sent
            pane.mark_malformed()

    def _selection(self) -> _Selection:
        """What is under the cursor now. The count is private: it is no part of the pane's interface."""
        return _Selection(self._sessions._selections, self._sessions.current_run_id())

    def _start_trace(self, *, rebuilt: bool = False, fresh: bool = True) -> None:
        """Show the run under the cursor: ask for its trace, in place of any other request for one.

        ``rebuilt``: a refresh calls and nobody selected anything, so a request on its way for the same
        run goes on. ``fresh``: that refresh brought a list. After an answer that was too large or late a
        refresh may ask for nothing. Without a run, or a usable id, there is nothing to ask for.
        """
        selection = self._selection()
        run_id = selection.run_id
        same = selection == self._shown
        self._shown = selection
        # Without a new list nobody knows whether the run has ended, and the request may be what holds the list up.
        leave = rebuilt and same and self._costly and (self._stopped or not fresh)
        # The text is on the screen, or could not be drawn: it is not true any more once a request goes out.
        again = not leave and self._below[1] in _NOT_ASKED_AGAIN.values()
        if not same:
            self._final = False
        if not leave:
            self._costly = self._stopped = False
        if not same or again:
            # Before the request starts: a worker can have its answer in that same step.
            self._below = None, LOADING_TEXT
        if run_id is not None:
            self._draw(self._inspector, lambda: self._show_run(run_id, unless_same_header=same and not again))
        if leave:
            return
        if self._tracing is not None and not _over(self._tracing):
            if rebuilt and same:
                return
            self._tracing.cancel()
        if not self._sessions.has_selection():
            self._draw(self._inspector, lambda: self._inspector.show_run(None, None, None))
        elif run_id is None:
            session = self._sessions.current_session()
            self._draw(
                self._inspector,
                lambda: self._inspector.show_run(MALFORMED, session, None, MALFORMED),
            )
        else:
            ended = _ended(self._sessions.current_session())
            self._tracing = self._in_background(partial(self._fetch_trace, run_id, ended), _TRACE)

    def _show_run(self, run_id: str, *, unless_same_header: bool = False) -> None:
        """Have the Inspector draw the header of the row under the cursor, as it is now, and what it
        has below. ``unless_same_header``: not when the header reads as before.
        """
        session = self._sessions.current_session()
        header = _header_and_cut(run_id, session, self._inspector._mask)
        if unless_same_header and header == self._header:
            return
        self._header = None  # until it is drawn
        self._inspector.show_run(run_id, session, *self._below)
        self._header = header

    async def _fetch_trace(self, run_id: str, ended: bool) -> None:
        assert self._client is not None  # set in on_mount before any fetch
        result = await self._client.workflow(run_id)
        # The table moves its cursor some messages before the app hears of it, and refreshes may have
        # changed the row meanwhile: what is drawn is the run under the cursor as it is now.
        if self._unwanted() or self._selection() != self._shown:
            return

        def update() -> None:
            costly = result.error in _NOT_ASKED_AGAIN
            stopped = costly and ended
            if not (stopped and self._final and self._header is not None and result.error == TIMED_OUT):
                problem = _NOT_ASKED_AGAIN[str(result.error)] if stopped else _trace_problem(result)
                steps = result.data.get("steps") if isinstance(result.data, dict) else None
                self._below = result.data, problem
                shows_steps = result.ok and problem is None and isinstance(steps, list) and bool(steps)
                self._final = ended and shows_steps
                self._show_run(run_id)
            self._costly, self._stopped = costly, stopped  # not reached when drawing failed

        self._draw(self._inspector, update)

    async def on_data_table_row_highlighted(self, event: DataTable.RowHighlighted) -> None:
        # Textual also posts this for another column, and for a cursor that a refresh has moved since.
        if event.data_table is self._sessions and self._selection() != self._shown:
            self._start_trace()

    async def on_data_table_row_selected(self, event: DataTable.RowSelected) -> None:
        # Selecting a Sessions row (Enter) jumps to the Inspector tab so the
        # "select → inspect" path is one keystroke; Sessions stays the single
        # source of the currently selected run.
        if event.data_table is self._sessions:
            self.query_one(TabbedContent).active = "inspector"
            self._start_trace()

    def _action_cantus_ask_for_steps_again(self) -> None:
        """Enter in the Inspector, where no pane has the focus: ask for steps that refreshes leave alone.

        At any other time the key goes on, to the ``key_enter()`` of a subclass for example.
        """
        if not self._stopped or self.query_one(TabbedContent).active != "inspector":
            raise SkipAction()
        self._start_trace()

    def action_show_tab(self, tab: str) -> None:
        """Switch the active dashboard tab (driven by the number-key bindings)."""
        self.query_one(TabbedContent).active = tab

    async def action_refresh(self) -> None:
        """Refresh now, also while paused; does nothing while a refresh is running.

        Returns before the refresh is done. A coroutine all the same, because subclasses await it.
        """
        self._start_refresh()

    def action_toggle_pause(self) -> None:
        self.paused = not self.paused
        self._set_status()

    def _allow(self, *said: object) -> None:
        """Have these printed at the end: they are the app's own words, and no report of Textual's."""
        if isinstance(self.error_console, _crash.LastWords):  # a program may have put another one there
            self.error_console.allowed += [one for one in said if one is not None]

    def _fatal_error(self) -> None:
        """Textual calls this, in the handler of an exception that nobody caught, and would print its variables."""
        self.bell()
        made = _crash.report(self.console, self._mask())
        self._allow(made)
        # Not ``self.exit``: a subclass may have replaced it, and ours is for a user who leaves.
        App.exit(self, self.return_value, 1, made)

    def panic(self, *renderables: RenderableType) -> None:
        """As Textual's, for the words of a program.

        Textual calls it too, after a crash, with an exception that can draw itself; that gets a report like any other.
        """
        crashed = self.return_code and sys.exc_info()[0]  # Textual calls this while it handles the exception
        if crashed and any(isinstance(one, BaseException) for one in renderables):
            self._fatal_error()
            return
        super().panic(*renderables)
        if renderables:
            self._allow(*getattr(self, "_exit_renderables", ())[-len(renderables) :])

    def exit(
        self, result: None = None, return_code: int = 0, message: RenderableType | None = None
    ) -> None:
        """As Textual's, but 0 does not replace another return code, such as that of a crash."""
        self._leaving = True  # before Textual cancels the workers
        self._allow(message)
        super().exit(result, return_code or self.return_code or 0, message)

    async def on_unmount(self) -> None:
        """Close the client when the requests have ended.

        Textual cancels the workers, before this or meanwhile. Requests that were replaced and have
        not ended yet are among them. One that does not stop is waited for half a second at most.
        """
        self._leaving = True  # without ``exit()``, when a test leaves ``run_test()``
        ends = [
            asyncio.ensure_future(_wait_until_ended(worker))
            for worker in self.workers
            if worker.group in (_REFRESH, _TRACE)
        ]
        if ends:
            # Unlike ``wait_for`` this cancels nothing when the time is over, which would reach the
            # client's call a second time. When the wait itself is cancelled, as by Ctrl+C at the
            # shell, the client is still closed, and the report of a crash is still printed.
            with suppress(asyncio.CancelledError):
                await asyncio.wait(ends, timeout=0.5)
        if self._client is not None:
            await self._client.aclose()


__all__ = ["CantusTUI"]
