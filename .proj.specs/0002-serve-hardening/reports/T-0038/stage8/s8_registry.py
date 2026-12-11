"""Stage-8 registry for T-0038: one Tool whose only side effect is a line in ./calls.txt."""
from pathlib import Path

from cantus import Registry, tool


def add(a: int, b: int) -> int:
    """Add two integers and record the call."""
    with Path("calls.txt").open("a") as handle:
        handle.write(f"add {a} {b}\n")
    return a + b


registry = Registry(tools=[tool(add)])
