# ruff: noqa
"""The committee's points on `book = Book.model_validate(book)`. The same output on 0.7.3 and on the prototype."""
import json, warnings; warnings.simplefilter("ignore")
from dataclasses import dataclass
from typing import Annotated, Optional
from pydantic import AfterValidator, BaseModel, ConfigDict, Field, SecretStr, TypeAdapter, model_validator
from cantus import Agent, tool
class M:
    def __init__(s, n, a): s.r = [json.dumps({"thought": "", "action": {"tool_name": n, "args": a}}), json.dumps({"thought": "", "action": {"final_answer": "x"}})]
    def generate(s, p, **k): return s.r.pop(0)
def go(T, raw, line=None, hook=None):
    def f(book) -> str: got = repr(book); return got if line is None else f"{got} -> {line(book)!r}"
    f.__annotations__["book"] = T; e = Agent(M("f", {"book": raw}), tools=[tool(f, pre_hook=hook)]).run("q").stream[1]
    return " ".join(str(getattr(e, "result", None) or e.message).split())[:170]
class Book(BaseModel): title: str; pages: int = 1
class Cents(BaseModel): price: Annotated[int, AfterValidator(lambda v: v * 100)]
class Alias(BaseModel): path: str = Field(default="/", alias="folder")
class AliasBoth(BaseModel): model_config = ConfigDict(populate_by_name=True); path: str = Field(default="/", alias="folder")
class Hidden(BaseModel): name: str; level: int = Field(default=0, exclude=True)
class HiddenNeeded(BaseModel): name: str; level: int = Field(exclude=True)
class Secret(BaseModel): user: str; key: SecretStr
@dataclass
class P: x: int
print("plain:             ", go(Book, {"title": "Dune", "pages": "7", "colour": "red"}, Book.model_validate))
print("book.title:        ", go(Book, {"title": "Dune"}, lambda b: b.title))
print("with a pre_hook:   ", go(Book, {"title": "Dune"}, Book.model_validate, lambda book: {"book": {**book, "title": "E"}}))
print("1 value changed twice:", go(Cents, {"price": 3}, Cents.model_validate))
print("2 excluded, default:", go(Hidden, {"name": "a", "level": 9}, Hidden.model_validate))
print("2 excluded, needed:", go(HiddenNeeded, {"name": "a", "level": 9}, HiddenNeeded.model_validate))
print("6 alias:           ", go(Alias, {"folder": "/etc"}, Alias.model_validate))
print("6 populate_by_name:", go(AliasBoth, {"folder": "/etc"}, AliasBoth.model_validate))
print("SecretStr:         ", go(Secret, {"user": "u", "key": "k"}, Secret.model_validate))
print("dataclass P(**p):  ", go(P, {"x": 1}, lambda p: P(**p)), "| list:", go(list[Book], [{"title": "A"}], TypeAdapter(list[Book]).validate_python), "| Optional, None:", go(Optional[Book], None, lambda b: Book.model_validate(b) if b is not None else None))
if hasattr(Agent, "allow_tool"):
    class C(Agent):
        def allow_tool(self, tool_name, args): print("3 the model sent {'folder': '/etc', ...}; the check sees", args); return True
    class A2(Alias): quiet: bool = Field(default=False, exclude=True)
    def g(book: A2, n: int = 5) -> str: return "x"
    C(M("g", {"book": {"folder": "/etc", "quiet": True, "x": 1}, "zzz": 1}), tools=[tool(g)]).run("q")
