"""Which keys reach the run, by where the focus is. Headless; run it at the root of the checkout: `PYTHONPATH=$PWD <python> <this file>`.

Each step prints: the key, the widget that has the focus after it, the tab, and how many requests for steps it caused.
"""

import asyncio

from textual.widgets import TabbedContent

from tests.tui.held import HeldClient, tui

ROWS = [{"id": f"r{i}", "source": "tool:add", "status": "completed"} for i in range(3)]


async def one(label, keys):
    client = HeldClient(*ROWS)
    app, out = tui(client), []
    async with app.run_test(size=(120, 30)) as pilot:
        await pilot.pause()
        for key in keys.split():
            before = len(client.traces())
            await (pilot.click("#sessions", offset=(5, 3)) if key == "click" else pilot.press(key))
            await pilot.pause()
            focus = type(app.focused).__name__ if app.focused else "nothing"
            out.append(f"{key}: {focus}, {app.query_one(TabbedContent).active}, +{len(client.traces()) - before}")
    print(label, *out, sep="\n    ")


async def main():
    await one("Enter at the start", "enter")
    await one("the way to the Inspector and back", "tab enter enter 1 enter")
    await one("back with Tab", "tab enter 1 tab tab enter")
    await one("the Inspector by its number", "5 enter")
    await one("the mouse", "click click")


asyncio.run(main())
