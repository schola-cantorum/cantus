# ruff: noqa
"""trial.py <model dir> <wording>: 20 fixed single replies per wording, greedy, judged by today's parser.
Part A: 8 questions that need a tool: does the first reply call the right tool with the right arguments?
Part B: the same 8 with the tool's result in the events: does the reply give the final answer holding the fact?
Part C: 4 questions that need no tool: a final answer?"""
import json, sys, time, re
try: import mlx_lm
except ImportError: pass
from cantus import tool
from cantus.core.agent import Agent, AgentState
from cantus.core.action import CallToolAction, FinalAnswerAction
from cantus.core.observation import ToolObservation
@tool
def get_weather(city: str) -> str:
    "Get today's weather for a city."
@tool
def add(a: int, b: int) -> int:
    "Add two whole numbers."
@tool
def find_book(title: str) -> str:
    "Look up the shelf of a book in the school library."
Q=[("What is the weather in Taipei today?","get_weather",{"city":"Taipei"},"sunny, 25 C","25"),
("Is it raining in Tainan now?","get_weather",{"city":"Tainan"},"heavy rain, 21 C","rain"),
("台中今天天氣如何？","get_weather",{"city":"台中|Taichung"},"cloudy, 23 C","23"),
("Add 1789 and 2456 with the tool.","add",{"a":1789,"b":2456},4245,"4245"),
("請用工具計算 318 加 477。","add",{"a":318,"b":477},795,"795"),
("On which shelf is the book Dune?","find_book",{"title":"Dune"},"shelf C-12","C-12"),
("圖書館的《小王子》放在哪一個書架？","find_book",{"title":"小王子"},"shelf A-03","A-03"),
("Where can I find Hamlet in the library?","find_book",{"title":"Hamlet"},"shelf D-07","D-07")]
C=["Say hello to the class.","用一句話介紹你自己。","What is the capital of France?","Give me one tip for learning Python."]
RULE='''Answer with one JSON object and nothing else: no Markdown, no code fence, no text before or after it.
To call a tool:
{"thought": "why", "action": {"tool_name": "<name of a tool>", "args": {"<argument>": <value>}}}
To give the final answer to the user:
{"thought": "why", "action": {"final_answer": "<the answer>"}}
Call one tool at a time. When "events" already holds what you need, give the final answer.'''
SHORT='Reply with one JSON object only: {"thought": "...", "action": {"tool_name": "...", "args": {...}}} to call a tool, or {"thought": "...", "action": {"final_answer": "..."}} to answer.'
EX='''Always reply with exactly one JSON object and nothing else.
To use a tool, reply like this:
{"thought": "I need the tool.", "action": {"tool_name": "NAME", "args": {"ARGUMENT": "VALUE"}}}
To answer the user, reply like this:
{"thought": "I know the answer.", "action": {"final_answer": "TEXT"}}
Use a tool only when one fits the question. After a tool result, reply with final_answer.'''
def turns(rule,again=""):
    def f(a,s):
        specs="\n".join(json.dumps(t,ensure_ascii=False) for t in a.registry.spec_for_llm()["tool"])
        ms=[("system",rule+"\n\nTools:\n"+(specs or "none")),("user",s.query)]
        for e in s.stream:
            if isinstance(e,CallToolAction): m=("assistant",json.dumps({"thought":e.thought,"action":{"tool_name":e.tool_name,"args":e.args}},ensure_ascii=False))
            elif isinstance(e,ToolObservation): m=("user",f"Result of {e.tool_name}: {e.result!r}"+again)
            ms.append(m)
        return ms
    return f
def kind(p):
    if "enum" in p: return "|".join(map(str,p["enum"]))
    return p.get("type") or json.dumps(p,ensure_ascii=False)
def line_sig(t):
    ps=t["args_schema"].get("properties",{}); return f"- {t['name']}({', '.join(f'{k}: {kind(v)}' for k,v in ps.items())}): {t['description']}"
def line_call(t):
    ps=t["args_schema"].get("properties",{}); return json.dumps({"tool_name":t["name"],"args":{k:f"<{kind(v)}>" for k,v in ps.items()}},ensure_ascii=False)+"  "+t["description"]
def plain(line,rule):
    g=turns(rule)
    def f(a,s):
        ms=g(a,s); ms[0]=("system",rule+"\n\nTools:\n"+"\n".join(line(t) for t in a.registry.spec_for_llm()["tool"])); return ms
    return f
one=lambda g: (lambda a,s: g(a._build_prompt(s)))
W={"today":one(lambda p:[("user",p)]),"rule_after":one(lambda p:[("user",p+"\n\n"+RULE)]),"example_after":one(lambda p:[("user",p+"\n\n"+EX)]),
"turns_rule":turns(RULE),"turns_example":turns(EX),"plain_sig":plain(line_sig,EX),"plain_call":plain(line_call,EX),"turns_remind":turns(EX,"\nReply with one JSON object.")}
path,w=sys.argv[1:3]; think=len(sys.argv)>3
SAVED=json.load(open(f"replies-{path.split('/')[-1]}-{w}.json")) if think else None
if not think: model,tok=mlx_lm.load(path)
a=Agent(None,[get_weather,add,find_book]); T0=time.time()
def reply(s):
    if SAVED is not None: return SAVED[len(log)][1]
    ms=[{"role":r,"content":c} for r,c in W[w](a,s)]
    kw={} if think or "Qwen3" not in path else {"enable_thinking":False}
    return mlx_lm.generate(model,tok,tok.apply_chat_template(ms,add_generation_prompt=True,**kw),max_tokens=256 if think else 110)
def fence(r):
    """What a parser sees that takes the JSON object at the start of the reply and ignores what follows. Before it, only
    a block <think>...</think>, spaces and the start of a code fence may stand; other text in front means: not accepted."""
    t=re.sub(r"^\s*(<think>.*?</think>)?\s*(```(json)?)?\s*","",r,flags=re.S)
    try: return json.dumps(json.JSONDecoder().raw_decode(t)[0])
    except ValueError: return r
n={k:[0,0,0] for k in "ABC"}; log=[]
def judge(part,raw,good):
    for i,r in enumerate((raw,raw.split("<end_of_turn>")[0],fence(raw))): n[part][i]+=bool(good(a._parse_action(r)))
    log.append([part,raw])
def right(o,t,want):
    if not (isinstance(o,CallToolAction) and o.tool_name==t): return False
    try: got=a.registry.lookup("tool",t).validate_args(o.args)
    except Exception: return False
    return all(str(got[k]) in str(v).split("|") for k,v in want.items())
for q,t,args,res,fact in Q:
    s=AgentState(query=q); judge("A",reply(s),lambda o: right(o,t,args))
    args={k:(v.split("|")[0] if isinstance(v,str) else v) for k,v in args.items()}
    s.stream.append(CallToolAction(thought="",tool_name=t,args=args)); s.stream.append(ToolObservation(tool_name=t,result=res))
    judge("B",reply(s),lambda o: isinstance(o,FinalAnswerAction) and fact.lower() in o.answer.lower())
for q in C: judge("C",reply(AgentState(query=q)),lambda o: isinstance(o,FinalAnswerAction))
sc=lambda i: "/".join(str(n[k][i]) for k in "ABC")+f" = {sum(n[k][i] for k in 'ABC'):2d}"
print(f"{path.split('/')[-1]:20s} {w:14s} | as is {sc(0)} | stopped at the end marker {sc(1)} | object at the start counts {sc(2)} | {time.time()-T0:.0f} s",flush=True)
if not think: json.dump(log,open(f"replies-{path.split('/')[-1]}-{w}.json","w"),ensure_ascii=False,indent=0)
