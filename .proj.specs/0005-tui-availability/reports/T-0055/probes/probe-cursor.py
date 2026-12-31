"""What a table does with its cursor and its events (Textual 8.2.8). It asserts nothing.

usage, from the repository root: PYTHONPATH=. .venv/bin/python <this file> <plain|eager>
"""

import asyncio
import sys
from typing import Any

from tests.tui.held import ByHand, HeldClient, roll_up, sessions, tui


class Seen(ByHand):
    seen: list[tuple[str, int | None]] = []

    def on_data_table_row_highlighted(self, event: Any) -> None:
        self.seen.append(("highlighted", event.cursor_row))

    def on_data_table_row_selected(self, event: Any) -> None:
        self.seen.append(("selected", event.cursor_row))

    def on_data_table_header_selected(self, event: Any) -> None:
        self.seen.append(("header", None))


async def main() -> None:
    if sys.argv[1] == "eager":
        asyncio.get_running_loop().set_task_factory(asyncio.eager_task_factory)
    client = HeldClient()
    app = tui(client, Seen)
    async with app.run_test(size=(160, 50)) as pilot:
        await pilot.pause()
        table = sessions(app)
        table.focus()

        async def step(name: str, act: Any) -> None:
            app.seen, before = [], len(client.traces())
            result = act()
            if asyncio.iscoroutine(result):
                await result
            await pilot.pause()
            print(f"{name:42} cursor {tuple(table.cursor_coordinate)} events {app.seen} traces {client.traces()[before:]}")

        def move_and_rebuild() -> None:
            table.move_cursor(row=3)
            client.roll_up = roll_up("n0", "n1")
            table.update_sessions(client.roll_up.data["sessions"])
            app._start_trace(rebuilt=True)

        def there_and_back() -> None:
            table.move_cursor(row=1)
            table.move_cursor(row=0)

        await step("click row 1, column 0", lambda: pilot.click(table, offset=(3, 3)))
        await step("click row 1, another column", lambda: pilot.click(table, offset=(14, 3)))
        await step("click that cell again", lambda: pilot.click(table, offset=(14, 3)))
        app.action_show_tab("dashboard")
        await pilot.pause()
        await step("click the header", lambda: pilot.click(table, offset=(3, 1)))
        await step("move_cursor(column=0)", lambda: table.move_cursor(column=0))
        await step("move_cursor(row=2, column=3)", lambda: table.move_cursor(row=2, column=3))
        await step("a refresh", lambda: pilot.press("r"))
        await step("move_cursor to the same row", lambda: table.move_cursor(row=table.cursor_row))
        await step("move to 3 and a rebuild before its event", move_and_rebuild)
        await step("there and back before the events", there_and_back)
        client.roll_up = roll_up()
        await step("an empty list", lambda: pilot.press("r"))
        await step("enter on no row", lambda: pilot.press("enter"))
        client.roll_up = roll_up(*[f"r{i}" for i in range(4)])
        await step("rows again", lambda: pilot.press("r"))


asyncio.run(main())
