# ruff: noqa
"""Does the trial of 2026-12-31 speak for this prototype? Its reader and its messages against the prototype's, on every saved reply. carry.py <folder of the trial>"""
import json, pathlib, re, sys
from cantus.grammar.tool_call import _read_reply
from cantus.core.prompt import DefaultPromptAssembler, PromptContext, _joined
D = pathlib.Path(sys.argv[1]); src = (D/"trial.py").read_text(); src = re.sub(r"^from cantus.model.providers.mlx.*$", "", src, flags=re.M); ns = {}
sys.argv = ["x"] * 6; exec(src[:src.index("path,kind,a,b,out=")], ns)
from cantus import Agent, AgentState, CallToolAction, FinalAnswerAction
def mine(r):
    try: return _read_reply(r)
    except ValueError: return None
def old(r):
    try: return json.loads(ns["read"](r))
    except ValueError: return None
n = same = got = 0; msgs = eq = 0; tools = [ns["get_weather"], ns["add"], ns["find_book"]]
for f in ("replies-new-256", "replies-new-1024", "replies-control"):
    for run in json.loads((D/f"{f}.json").read_text()):
        ag = Agent(None, tools=tools); st = AgentState(query=run["question"])
        for r in run["replies"]:
            n += 1; same += mine(r) == old(r); got += mine(r) is not None
            if "control" in f: continue
            a = ns["assemble"](st, ag.registry); b = _joined(DefaultPromptAssembler().assemble(PromptContext(st, ag.registry))); msgs += 1; eq += [(m.role, m.content) for m in a] == [(m.role, m.content) for m in b]
            o = ag._parse_action(r); st.stream.append(o)
            if isinstance(o, CallToolAction): st.stream.append(ag._dispatch_tool(o))
print("replies of whole runs:", n, "read the same:", same, "with an object:", got); print("prompts in them:", msgs, "the same, letter by letter:", eq)
