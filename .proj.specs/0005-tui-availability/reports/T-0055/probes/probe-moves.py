"""Whether counting the moves of the cursor tells a selection from a rebuild (Textual 8.2.8). A probe, no product code.

usage, from the repository root: PYTHONPATH=. .venv/bin/python <this file> <plain|eager>
"""

import asyncio
import sys
from typing import Any

from textual.coordinate import Coordinate

import cantus.tui.app as app_module
from cantus.tui.widgets import SessionsPane
from tests.tui.held import ByHand, HeldClient, roll_up, sessions, tui


class Counting(SessionsPane):
    moves = 0
    rebuilding = False

    def watch_cursor_coordinate(self, old_coordinate: Coordinate, new_coordinate: Coordinate) -> None:
        self.moves += old_coordinate.row != new_coordinate.row and not self.rebuilding
        super().watch_cursor_coordinate(old_coordinate, new_coordinate)

    def update_sessions(self, rows: Any) -> None:
        self.rebuilding = True
        try:
            super().update_sessions(rows)
        finally:
            self.rebuilding = False


class Seen(ByHand):
    seen: list[int] = []

    def on_data_table_row_highlighted(self, event: Any) -> None:
        self.seen.append(sessions(self).moves)  # type: ignore[attr-defined]


async def main() -> None:
    if sys.argv[1] == "eager":
        asyncio.get_running_loop().set_task_factory(asyncio.eager_task_factory)
    app_module.SessionsPane = Counting  # type: ignore[misc]
    client = HeldClient()
    app = tui(client, Seen)
    async with app.run_test(size=(160, 50)) as pilot:
        await pilot.pause()
        table: Any = sessions(app)
        table.focus()

        async def step(name: str, act: Any) -> None:
            app.seen, before = [], table.moves
            result = act()
            at_once = table.moves - before
            if asyncio.iscoroutine(result):
                await result
            await pilot.pause()
            print(f"{name:34} row {table.cursor_row} moves +{table.moves - before} (+{at_once} at once), at each event +{[m - before for m in app.seen]}")

        def again(*rows: int) -> Any:
            return lambda: [table.move_cursor(row=row) for row in rows]

        def rebuilt(*runs: str) -> Any:
            return lambda: table.update_sessions(roll_up(*runs).data["sessions"])

        await step("down", lambda: pilot.press("down"))
        await step("move_cursor(row=2)", again(2))
        await step("another column", lambda: table.move_cursor(column=3))
        await step("click another row", lambda: pilot.click(table, offset=(3, 5)))
        await step("past the last row", again(5000))
        await step("a refresh", lambda: pilot.press("r"))
        await step("rows shifted by one", rebuilt("new", "r0", "r1", "r2", "r3"))
        await step("the run is gone", rebuilt("n0", "n1"))
        await step("away and back", again(1, 0))
        await step("move, then a rebuild", lambda: (table.move_cursor(row=1), table.update_sessions(roll_up("z").data["sessions"])))


asyncio.run(main())
