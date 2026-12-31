"""C2 probe target: a tool whose body leaves a marker file, so a cross-site call is visible."""
from pathlib import Path

from cantus import tool
from cantus.core.registry import Registry

MARKER = Path(__file__).with_name("marker.txt")


@tool
def add(a: int, b: int) -> int:
    """Add two integers and record that the body ran."""
    with MARKER.open("a") as fh:
        fh.write(f"add({a}, {b}) ran\n")
    return a + b


registry = Registry(tools=[add])
