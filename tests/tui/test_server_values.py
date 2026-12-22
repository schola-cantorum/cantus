"""The TUI shows every value a server sends as plain text (T-0041; AC-10, TR-58 to TR-62).

A server, or anyone who can call one of its Tools, chooses these strings. None may be read as
Textual markup, and no control or format character may reach the terminal. Cells are read
through ``default_cell_formatter`` and ``Static`` panes through ``visual``, because those are what
Textual draws; the value a pane was given says nothing about that.
"""

from __future__ import annotations

from typing import Any

import pytest

pytest.importorskip("textual")

from textual.widgets._data_table import default_cell_formatter  # noqa: E402

from cantus.tui.app import CantusTUI  # noqa: E402
from cantus.tui.client import FetchResult  # noqa: E402
from cantus.tui.widgets import (  # noqa: E402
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
    short_id,
)

# (the string a server sends, the text on screen), both written out by hand.
CRAFTED = {
    "stray-close-tag": ("]x[/]", "]x[/]"),
    "click-action": ("][@click=app.quit]x", "][@click=app.quit]x"),
    "bold": ("[bold]b[/bold]", "[bold]b[/bold]"),
    "osc52-bel": ("\x1b]52;c;aGk=\x07", r"\x1b]52;c;aGk=\x07"),
    "osc52-st": ("\x1b]52;c;aGk=\x1b\\", "\\x1b]52;c;aGk=\\x1b\\"),
    "clear-screen": ("\x1b[2J", r"\x1b[2J"),
    "nul": ("a\x00b", r"a\x00b"),
    "tab": ("a\tb", r"a\x09b"),
    "newline": ("a\nb", r"a\x0ab"),
    "carriage-return": ("a\rb", r"a\x0db"),
    "del": ("a\x7fb", r"a\x7fb"),
    "c1-csi": ("a\x9bb", r"a\x9bb"),
    "bidi-override": ("a\u202eb", r"a\u202eb"),
    "zero-width-space": ("a\u200bb", r"a\u200bb"),
    "line-separator": ("a\u2028b", r"a\u2028b"),
    "paragraph-separator": ("a\u2029b", r"a\u2029b"),
    "byte-order-mark": ("a\ufeffb", r"a\ufeffb"),
    "tag-character": ("a\U000e0041b", r"a\U000e0041b"),
    "lone-surrogate": ("a\ud800b", r"a\ud800b"),
    "backslash": (r"C:\new\x1b", r"C:\new\x1b"),
    "chinese": ("查詢天氣 🌦", "查詢天氣 🌦"),
}
each_crafted = pytest.mark.parametrize(
    ("raw", "shown"), list(CRAFTED.values()), ids=list(CRAFTED)
)


class StubClient:
    """Answers every poll with the results it holds."""

    def __init__(self, snapshot: Any, health: Any, workflow: Any) -> None:
        self.results = {"snapshot": snapshot, "health": health, "workflow": workflow}

    async def snapshot(self) -> FetchResult:
        return FetchResult(ok=True, data=self.results["snapshot"])

    async def health(self) -> FetchResult:
        return FetchResult(ok=True, data=self.results["health"])

    async def workflow(self, run_id: str) -> FetchResult:
        return FetchResult(ok=True, data=self.results["workflow"])

    async def aclose(self) -> None:
        return None


def _everywhere(raw: str) -> StubClient:
    """A server whose every text field is ``raw``."""
    session = {"id": raw, "source": raw, "status": raw, "started_at": raw, "event_count": 1}
    node = {"id": raw, "label": raw, "kind": raw}
    return StubClient(
        snapshot={
            "sessions": [session],
            "tools": [
                {"name": raw, "description": raw, "args_schema": {"properties": {raw: {}}}}
            ],
            "queues": [{"channel": raw, "kind": raw, "depth": 1}],
            "permissions": {
                "auth_mode": raw,
                "dashboard_requires_auth": True,
                "introspection_requires_auth": False,
                "gated_routes": [raw],
            },
            "dataflow": {
                "nodes": [node, {"id": "n2", "kind": raw}],
                "edges": [
                    {"source": raw, "target": raw, "label": raw},
                    {"source": "n2", "target": raw + "?", "label": ""},
                ],
            },
        },
        health={"status": "ok", "cantus_version": raw},
        workflow={"steps": [{"index": 0, "kind": raw, "type": raw, "summary": raw}]},
    )


def _app(client: StubClient) -> CantusTUI:
    # A long interval: the tests poll by calling the refresh action.
    return CantusTUI(url="http://x", client=client, poll_interval=999)


def _drawn_rows(pane: Any) -> list[list[str]]:
    """The text of each cell as drawn; fails if a cell carries a style or an action."""
    rows = []
    for index in range(pane.row_count):
        drawn = [default_cell_formatter(cell) for cell in pane.get_row_at(index)]
        assert [cell.spans for cell in drawn] == [[]] * len(drawn), drawn
        rows.append([cell.plain for cell in drawn])
    return rows


def _drawn_text(pane: Any) -> str:
    """The text of a ``Static`` pane as drawn; fails if it carries a style or an action."""
    assert pane.visual.spans == [], pane.visual
    return str(pane.visual.plain)


@pytest.mark.anyio("asyncio")
@each_crafted
async def test_every_pane_shows_a_server_string_as_plain_text(raw: str, shown: str) -> None:
    # The run column holds the first eight characters of the id, cut before escaping.
    run = "".join({c: s for c, s in zip(raw, _shown_per_character(raw, shown))}[c] for c in raw[:8])
    app = _app(_everywhere(raw))
    async with app.run_test(size=(160, 50)) as pilot:
        await pilot.pause()

        assert _drawn_rows(app.query_one(SessionsPane)) == [[run, shown, shown, shown, "1"]]
        assert _drawn_rows(app.query_one(ToolsPane)) == [[shown, shown, shown, ""]]
        assert _drawn_rows(app.query_one(QueuePane)) == [[shown, shown, "1"]]
        assert _drawn_text(app.query_one(PermissionsPane)) == (
            f"auth_mode: {shown}\n"
            "dashboard_requires_auth: True\n"
            "introspection_requires_auth: False\n"
            f"gated_routes: {shown}"
        )
        assert _drawn_text(app.query_one(DataflowPane)) == (
            f"{shown} [{shown}]\n"
            f"  --{shown}--> {shown}\n"
            f"n2 [{shown}]\n"
            f"  ----> {shown}?"
        )
        assert _drawn_text(app.query_one(InspectorPane)) == (
            f"run {run} · {shown} · {shown}\n\n[0] {shown} :: {shown} :: {shown}"
        )
        assert _drawn_text(app.query_one(HealthPane)) == (
            f"up · cantus {shown}\n"
            "runs 1 · running 0 · completed 0 · error 0\n"
            f"max queue depth 1 · auth {shown}"
        )


def _shown_per_character(raw: str, shown: str) -> list[str]:
    """Split ``shown`` along the characters of ``raw``: an escape stands for one character."""
    parts, rest = [], shown
    for character in raw:
        if rest.startswith(character):
            size = 1
        else:
            size = {"x": 4, "u": 6, "U": 10}[rest[1]]
        parts.append(rest[:size])
        rest = rest[size:]
    assert rest == ""
    return parts


@pytest.mark.anyio("asyncio")
@pytest.mark.parametrize(
    ("key", "pane"),
    [("1", HealthPane), ("3", PermissionsPane), ("4", DataflowPane), ("5", InspectorPane)],
    ids=["health", "permissions", "dataflow", "inspector"],
)
async def test_clicking_a_pane_does_not_run_an_action_a_server_wrote(key: str, pane: Any) -> None:
    """Text panes only: Textual never ran an action written in a table cell."""
    quits = "][@click=app.quit]xxxxxxxx"
    client = _everywhere("plain")
    data = client.results["snapshot"]
    client.results["health"]["cantus_version"] = quits
    data["permissions"]["auth_mode"] = quits
    data["dataflow"]["nodes"][0]["label"] = quits
    data["sessions"][0]["source"] = quits
    app = _app(client)
    async with app.run_test(size=(200, 50)) as pilot:
        await pilot.press(key)
        await pilot.pause()

        lines = str(app.query_one(pane).visual.plain).splitlines()
        row = next(n for n, line in enumerate(lines) if "xxxxxxxx" in line)
        column = lines[row].index("xxxxxxxx") + 4
        region = app.query_one(pane).content_region
        await pilot.click(offset=(region.x + column, region.y + row))
        await pilot.pause()

        assert app._exit is False  # what `app.quit` sets; `is_running` stays true in a pilot


@each_crafted
def test_the_formatting_helpers_return_plain_escaped_strings(raw: str, shown: str) -> None:
    step = {"index": 0, "kind": raw, "type": raw, "summary": raw}
    line = f"[0] {shown} :: {shown} :: {shown}"
    graph = {"nodes": [{"id": raw, "kind": raw}], "edges": []}
    header = format_inspector_header("r1", {"source": raw, "status": raw})

    assert format_step(step) == line
    assert format_replay([step, step]) == f"{line}\n{line}"
    assert format_dataflow(graph) == f"{shown} [{shown}]"
    assert header == f"run r1 · {shown} · {shown}"
    assert {type(s) for s in (format_step(step), format_dataflow(graph), header)} == {str}


def test_a_run_id_is_cut_before_it_is_escaped() -> None:
    """Cutting after escaping could leave half an escape, such as ``\\x1``."""
    assert short_id("\x1b" * 9) == r"\x1b" * 8
    assert format_inspector_header("\x1b" * 9, None) == "run " + r"\x1b" * 8
