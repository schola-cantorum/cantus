# ruff: noqa
"""prompts.py <model>: which wording of the default prompt gets JSON that today's parser accepts. Greedy."""
import sys, json, time
import mlx_lm
from cantus import tool
from cantus.core.agent import Agent, AgentState
from cantus.core.action import CallToolAction, FinalAnswerAction
from cantus.core.observation import ToolObservation
from cantus.model.chat import Message
@tool
def weather(city: str) -> str:
    "Get today's weather for a city."
    return "sunny, 25 C"
@tool
def add(a: int, b: int) -> int:
    "Add two whole numbers."
    return a+b
RULE='''Answer with one JSON object and nothing else: no Markdown, no code fence, no text before or after it.
To call a tool:
{"thought": "why", "action": {"tool_name": "<name of a tool>", "args": {"<argument>": <value>}}}
To give the final answer to the user:
{"thought": "why", "action": {"final_answer": "<the answer>"}}
Call one tool at a time. When "events" already holds what you need, give the final answer.'''
def today(a,s): return [Message("user",a._build_prompt(s))]
def rule_after(a,s): return [Message("user",a._build_prompt(s)+"\n\n"+RULE)]
def rule_system(a,s): return [Message("system",RULE),Message("user",a._build_prompt(s))]
model,tok=mlx_lm.load(sys.argv[1]); a=Agent(None,[weather,add])
qs=[("What is the weather in Taipei?","weather"),("Use the tool to add 17 and 25.","add"),("Say hello to the class.",None)]
def gen(ms):
    p=tok.apply_chat_template([{"role":m.role,"content":m.content} for m in ms],add_generation_prompt=True,**({"enable_thinking":False} if "Qwen3" in sys.argv[1] else {}))
    return mlx_lm.generate(model,tok,p,max_tokens=160)
for f in (today,rule_after,rule_system):
    ok=first=0; ex=[]
    for q,want in qs:
        s=AgentState(query=q); done=False
        for turn in range(4):
            raw=gen(f(a,s)); o=a._parse_action(raw); ex.append(raw[:110])
            if turn==0: first+= isinstance(o,(CallToolAction,FinalAnswerAction))
            s.stream.append(o)
            if isinstance(o,FinalAnswerAction): done=True; break
            if isinstance(o,CallToolAction): s.stream.append(a._dispatch_tool(o))
        used=[e.tool_name for e in s.stream if isinstance(e,ToolObservation)]
        ok+= done and (want is None or want in used)
    print(f"{f.__name__:12s} first reply parses {first}/3, run ends as wanted {ok}/3; first raw: {ex[0]!r}",flush=True)
