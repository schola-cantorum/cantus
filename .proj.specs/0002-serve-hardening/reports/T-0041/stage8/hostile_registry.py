"""Stage-8 registry (T-0041): Tools whose name, description and argument names are hostile."""

from cantus import tool
from cantus.core.registry import Registry

BEL, ST = "\x1b]52;c;aGk=\x07", "\x1b]52;c;aGk=\x1b\\"


@tool
def first(a: int = 0) -> int:
    """x"""
    return a


@tool
def second(a: int = 0) -> int:
    """x"""
    return a


first.name, first.description = "N1" + BEL, "D1][@click=app.quit]x[bold]" + ST
second.name, second.description = "N2]x[/]\u202e", "D2\x1b[2J\r\x9b\n."
registry = Registry()
registry.register("tool", first)
registry.register("tool", second)
