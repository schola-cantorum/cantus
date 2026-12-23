"""How much of an honest answer fits into 50,000 characters; usage, from the repository root: .venv/bin/python <this file>"""

import os
import sys

sys.path.insert(0, os.getcwd())

from cantus.tui._text import Bounded  # noqa: E402
from cantus.tui.widgets import format_replay  # noqa: E402

for length in (80, 120):
    step = {"index": 0, "kind": "action", "type": "ToolCall"}
    step["summary"] = "x" * (length - len(format_replay([step])))
    drawn = [line for line in format_replay([step] * 1000).splitlines() if not line.startswith("…")]
    print(f"1000 steps, lines of {len(drawn[0])} characters: {len(drawn)} drawn")
for length in (80, 200, 500):
    row = ("tool_0001", "x" * length, "text, limit")
    print(f"1000 tools, a name of 9, a description of {length} and 11 characters of arguments: {len(Bounded().rows([row] * 1000, 1000))} drawn")
