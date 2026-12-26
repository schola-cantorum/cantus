"""What a caller of `CantusTUI(poll_interval=...)` gets today, for values that are not floats, and what argparse says.

usage: callers.py   (with an installed build's python, from outside the checkout)
"""

import asyncio
import contextlib
import io
from decimal import Decimal
from fractions import Fraction

from cantus.cli import main
from cantus.tui.app import CantusTUI


async def start(value: object) -> str:
    try:
        app = CantusTUI(poll_interval=value)  # type: ignore[arg-type]
    except Exception as exc:
        return f"constructor raises {exc!r}"
    try:
        async with app.run_test() as pilot:
            await asyncio.wait_for(pilot.pause(0.2), 3)
            return f"runs, {app.sub_title}"
    except Exception as exc:
        return f"the app ends with {exc!r}"


for value in (2, True, Fraction(1, 2), Decimal("0.5"), 10**400, "2", None):
    shown = repr(value) if value != 10**400 else "10**400"
    print(f"{shown:>18}  {asyncio.run(start(value))}")
for argv in (["--poll-interval=abc"], ["--poll-interval", "-inf"], ["--poll-interval"], ["--auth-mode=basic"]):
    err = io.StringIO()
    with contextlib.redirect_stderr(err):
        try:
            main(["tui", *argv])
        except SystemExit as exc:
            print(argv, "status", exc.code, "|", " // ".join(err.getvalue().splitlines()))
