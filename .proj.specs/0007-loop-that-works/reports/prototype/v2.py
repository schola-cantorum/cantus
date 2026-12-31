# ruff: noqa
"""Row V2 on 0.7.3 and on the prototype: the values that a Tool receives, with their types. Same output wanted."""
import json, datetime
from enum import Enum
from typing import Any, Literal, NamedTuple, Optional, TypedDict
from cantus.core.agent import Agent; from cantus.protocols.tool import tool
class C(Enum): R = 1
class TD(TypedDict): a: int
got = {}
@tool
def t(s: str, i: int, f: float, b: bool, e: C, li: Literal["a"], an: Any, x, l: list[int], tu: tuple[int, str], se: set[int], fs: frozenset[int], d: dict[str, list[C]], u: int | str, o: Optional[int], dt: datetime.date, td: TD, by: bytes, le: list[C] = [C.R], dd: dict = {"k": [1]}) -> str: got.update(locals()); return "x"
a = dict(s="s", i="3", f=1, b="true", e=1, li="a", an={"k": [1]}, x=[1], l=["1"], tu=[1, "b"], se=[1, 1], fs=[2], d={"k": [1]}, u="7", o=None, dt="2026-12-31", td={"a": "1"}, by="hi")
class M:
    i = 0
    def generate(s, p, **k): s.i += 1; return json.dumps({"thought": "", "action": {"tool_name": "t", "args": a} if s.i == 1 else {"final_answer": "x"}})
print(type(Agent(M(), tools=[t]).run("q").stream[1]).__name__); [print(k, type(v).__name__, repr(v)) for k, v in got.items()]
