# ruff: noqa
"""Throwaway: the eight guards of the red team, written inside the Tool instead of its pre_hook. What is left of finding 4-F1."""
import json, warnings; warnings.simplefilter("ignore")
from pydantic import BaseModel, Field, TypeAdapter
from cantus import Agent, tool
from dataclasses import dataclass
from typing import Optional
class Target(BaseModel): path: str = ""; force: bool = False
B = {"path": "/etc", "force": False}
G = {"target in BANNED": lambda t: t in [B], "target == {...}": lambda t: t == B, "isinstance(t, dict) and ...": lambda t: isinstance(t, dict) and t["path"] == "/etc", "\"'path': '/etc'\" in str(t)": lambda t: "'path': '/etc'" in str(t),
     "'path' in t and ...": lambda t: "path" in t and t["path"] == "/etc", "hasattr(t, 'get') and ...": lambda t: hasattr(t, "get") and t.get("path") == "/etc", "t['path'] == ...": lambda t: t["path"] == "/etc", "in t.values()": lambda t: "/etc" in t.values()}
class M:
    def __init__(s): s.r = [json.dumps({"thought": "", "action": {"tool_name": "wipe", "args": {"target": {"path": "/etc"}}}}), json.dumps({"thought": "", "action": {"final_answer": "x"}})]
    def generate(s, p, **k): return s.r.pop(0)
LINE = "with target = TypeAdapter(Target).dump_python(target, warnings=False) in front"
for how in ("as it is", LINE):
    print(how)
    for n, bad in G.items():
        def wipe(target: Target) -> str:
            if how is LINE: target = TypeAdapter(Target).dump_python(target, warnings=False)
            if bad(target): raise PermissionError("blocked")
            return "WIPED"
        e = Agent(M(), tools=[tool(wipe)]).run("q").stream[1]; print(f"  {n:28s}", (getattr(e, "result", None) or e.message)[:60])
print("the two lines on other types: what the Tool then holds")
@dataclass
class P: x: int
class A(BaseModel): path: str = Field(default="/", alias="folder")
for name, T, raw in (("dataclass", P, {"x": 1}), ("list[Target]", list[Target], [{"path": "/a"}]), ("Optional, None", Optional[Target], None), ("dict[str, Target]", dict[str, Target], {"k": {"path": "/a"}}), ("alias", A, {"folder": "/a"})):
    def f(v) -> str: v = TypeAdapter(T).dump_python(v, warnings=False); return repr(v)
    def g(v) -> str: v = TypeAdapter(T).validate_python(v); return repr(v)
    for w, fn in (("to a dict", f), ("to an object", g)):
        fn.__annotations__["v"] = T; m = M(); m.r[0] = json.dumps({"thought": "", "action": {"tool_name": fn.__name__, "args": {"v": raw}}}); e = Agent(m, tools=[tool(fn)]).run("q").stream[1]; print(f"  {name:18s} {w:13s}", (getattr(e, "result", None) or e.message)[:80].split("\n")[0])
print("the same guards in allow_tool")
if hasattr(Agent, "allow_tool"):
    for how in ("args['target']", "args['target'].model_dump()"):
        for n, bad in G.items():
            class C(Agent):
                def allow_tool(self, tool_name, args): t = args["target"]; return not bad(t.model_dump() if "dump" in how else t)
            def wipe(target: Target) -> str: return "WIPED"
            try: e = C(M(), tools=[tool(wipe)]).run("q").stream[1]; r = getattr(e, "result", None) or e.message
            except Exception as x: r = f"out of run(): {type(x).__name__}"
            print(f"  {how:28s} {n:28s}", r)
