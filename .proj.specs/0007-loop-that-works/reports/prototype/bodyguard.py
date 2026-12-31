# ruff: noqa
"""Throwaway: the eight guards of the red team, written inside the Tool instead of its pre_hook. What is left of finding 4-F1."""
import json, warnings; warnings.simplefilter("ignore")
from pydantic import BaseModel
from cantus import Agent, tool
class Target(BaseModel): path: str = ""; force: bool = False
B = {"path": "/etc", "force": False}
G = {"target in BANNED": lambda t: t in [B], "target == {...}": lambda t: t == B, "isinstance(t, dict) and ...": lambda t: isinstance(t, dict) and t["path"] == "/etc", "\"'path': '/etc'\" in str(t)": lambda t: "'path': '/etc'" in str(t),
     "'path' in t and ...": lambda t: "path" in t and t["path"] == "/etc", "hasattr(t, 'get') and ...": lambda t: hasattr(t, "get") and t.get("path") == "/etc", "t['path'] == ...": lambda t: t["path"] == "/etc", "in t.values()": lambda t: "/etc" in t.values()}
class M:
    def __init__(s): s.r = [json.dumps({"thought": "", "action": {"tool_name": "wipe", "args": {"target": {"path": "/etc"}}}}), json.dumps({"thought": "", "action": {"final_answer": "x"}})]
    def generate(s, p, **k): return s.r.pop(0)
for how in ("as it is", "with target = Target.model_validate(target).model_dump() in front"):
    print(how)
    for n, bad in G.items():
        def wipe(target: Target) -> str:
            if "model_dump" in how: target = Target.model_validate(target).model_dump()
            if bad(target): raise PermissionError("blocked")
            return "WIPED"
        e = Agent(M(), tools=[tool(wipe)]).run("q").stream[1]; print(f"  {n:28s}", (getattr(e, "result", None) or e.message)[:60])
