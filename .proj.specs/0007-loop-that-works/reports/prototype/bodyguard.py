# ruff: noqa
"""Throwaway: the eight guards of the red team in a pre_hook, inside the Tool and in the check. Row V1."""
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
for where in ("pre_hook", "Tool") + (("allow_tool",) if hasattr(Agent, "allow_tool") else ()):
    print(where)
    for n, bad in G.items():
        def wipe(target: Target) -> str:
            if where == "Tool" and bad(target): raise PermissionError("blocked")
            return "WIPED"
        def guard(target):
            if bad(target): raise PermissionError("blocked")
            return {"target": target}
        class C(Agent):
            if where == "allow_tool":
                def allow_tool(self, tool_name, args): return not bad(args["target"])
        e = C(M(), tools=[tool(wipe, pre_hook=guard if where == "pre_hook" else None)]).run("q").stream[1]; print(f"  {n:28s}", (getattr(e, "result", None) or e.message)[:60])
