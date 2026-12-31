# ruff: noqa
"""Option C on 0.7.3: what the one line book = Book(**book) does. Runs on 0.7.3 (base) and on the prototype (option A)."""
import json, warnings; warnings.simplefilter("ignore")
from dataclasses import dataclass
from typing import Optional
from pydantic import BaseModel, Field, TypeAdapter
from cantus import Agent, tool
class Author(BaseModel): name: str
class Book(BaseModel): title: str; author: Optional[Author] = None
@dataclass
class P: x: int
class Al(BaseModel): path: str = Field(default="/", alias="folder")
class M:
    def __init__(s, n, a): s.r = [json.dumps({"thought": "", "action": {"tool_name": n, "args": a}}), json.dumps({"thought": "", "action": {"final_answer": "x"}})]
    def generate(s, p, **k): return s.r.pop(0)
def go(f, h=None, **a): e = Agent(M(f.__name__, a), tools=[tool(f, pre_hook=h)]).run("q").stream[1]; return repr(getattr(e, "result", None) or e.message)[:120]
def title(book: Book) -> str: return book.title
def fix(book: Book) -> str: book = Book(**book); return repr(book)
def data(p: P) -> str: p = P(**p); return repr(p)
def al(a: Al) -> str: a = Al(**a); return repr(a)
def many(l: list[Book]) -> str: l = [Book(**b) for b in l]; return repr(l)
b = {"title": "Dune", "author": {"name": "Herbert"}}
print("book.title, nothing added:", go(title, book=b)); print("  the same with a pre_hook:", go(title, lambda book: {"book": book}, book=b))
for f, a in ((fix, dict(book=b)), (data, dict(p={"x": 1})), (many, dict(l=[b])), (al, dict(a={"folder": "/etc"}))): print(f.__name__, "with (**...):", go(f, **a))
