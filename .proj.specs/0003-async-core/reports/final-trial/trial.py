# ruff: noqa
"""The trial of 2026-12-31 before the tickets: the spec's section 4 (with ticket-rules 10), the reading rule N+, MLXChatModel's own call
with thinking on, and whole runs of at most 8 turns. trial_final.py <model dir> <new|control> <first> <last> <out>
control: 0.7.3's prompt and parser, by cantus's own Agent of main. Every reply is saved.
FIXED BEFORE THE FIRST RUN (ticket-rules.md, rule 15, commit a3aa81b3): new passes with at least 9 of questions 1-12 and 2 of 13-16;
the control must stay at 2 or fewer of 1-16. Questions 17-24 are new and only reported."""
import json, re, sys, time
from cantus import tool
from cantus.core.agent import Agent, AgentState
from cantus.core.action import CallToolAction, FinalAnswerAction
from cantus.core.observation import ToolErrorObservation, ToolObservation, ValidationErrorObservation
from cantus.model.bridge import ChatModelAsHandle
from cantus.model.chat import Message
from cantus.model.providers.mlx import MLXChatModel
DATA={"Kaohsiung":"windy, 27 C","Hualien":"light rain, 20 C","高雄":"windy, 27 C","花蓮":"light rain, 20 C","Tokyo":"snow, 1 C","台東":"sunny, 26 C","Emma":"shelf B-09","Beowulf":"shelf E-01","西遊記":"shelf A-11","Dune":"shelf C-12","Ulysses":"shelf F-04","紅樓夢":"shelf A-12"}
@tool
def get_weather(city: str) -> str:
    "Get today's weather for a city."
    return DATA.get(city,"unknown city")
@tool
def add(a: int, b: int) -> int:
    "Add two whole numbers."
    return a+b
@tool
def find_book(title: str) -> str:
    "Look up the shelf of a book in the school library."
    return DATA.get(title,"not in the library")
Q=[("How warm is it in Kaohsiung?",{"get_weather":1},["27"]),("Do I need an umbrella in Hualien today?",{"get_weather":1},[]),("高雄今天天氣好嗎？",{"get_weather":1},[]),
("What is 6041 plus 1288? Use the tool.",{"add":1},["7329"]),("請用工具算出 905 加 668。",{"add":1},["1573"]),("Which shelf has the book Emma?",{"find_book":1},["B-09"]),
("Find the book Beowulf for me.",{"find_book":1},["E-01"]),("《西遊記》在圖書館的哪裡？",{"find_book":1},["A-11"]),
("Thank you, that is all.",{},[]),("What colour is the sky on a clear day?",{},[]),("請說一個關於數學的有趣事實。",{},[]),("Name two planets.",{},[]),
("Add 12 and 30, then add 8 to the result.",{"add":2},["50"]),("Find the shelf of Emma, then the shelf of Dune.",{"find_book":2},["B-09","C-12"]),
("How warm is it in Kaohsiung, and how warm in Hualien?",{"get_weather":2},["27","20"]),("加 5 和 6，再把結果加 9。",{"add":2},["20"]),
("Is there snow in Tokyo?",{"get_weather":1},["snow"]),("台東現在幾度？",{"get_weather":1},["26"]),("Where do I find Ulysses?",{"find_book":1},["F-04"]),("《紅樓夢》在哪一個書架？",{"find_book":1},["A-12"]),
("What is 77 plus 88? Use the tool.",{"add":1},["165"]),("Good morning!",{},[]),("What is the opposite of hot?",{},[]),("Find the shelf of Dune and tell me the weather in Tokyo.",{"find_book":1,"get_weather":1},["C-12","snow"])]
RULE='''Always reply with exactly one JSON object and nothing else.
To use a tool, reply like this:
{"thought": "I need the tool.", "action": {"tool_name": "NAME", "args": {"ARGUMENT": "VALUE"}}}
To answer the user, reply like this:
{"thought": "I know the answer.", "action": {"final_answer": "TEXT"}}
Use a tool only when one fits the question. When the results are enough, reply with final_answer; if not, use the next tool.'''
dump=lambda x: json.dumps(x,ensure_ascii=False,default=str)
line=lambda x: "\\n".join(repr(x).splitlines())
def assemble(state,reg):
    specs="\n".join(dump(t) for t in reg.spec_for_llm()["tool"]) or "none"
    ms=[("system",f"{RULE}\n\nTools:\n{specs}"),("user",state.query)]
    for e in state.stream:
        if isinstance(e,CallToolAction): ms.append(("assistant",dump({"thought":e.thought,"action":{"tool_name":e.tool_name,"args":e.args}}))); continue
        if isinstance(e,ToolObservation): t=f"Result of {e.tool_name}: {line(e.result)}"
        elif isinstance(e,ToolErrorObservation): t=f"Error from {e.tool_name}: {line(e.message)}"
        elif isinstance(e,ValidationErrorObservation) and e.validator_name in ("action_parse","non_empty_final_answer"): t="Your last reply was not accepted. "+e.feedback
        else: t=line(e)
        ms.append(("user",t+"\nReply with one JSON object."))
    out=[]
    for r,c in ms:                                      # D7
        if out and out[-1].role==r: out[-1].content+="\n\n"+c
        else: out.append(Message(r,c))
    return out
def read(raw):                                          # N+
    t=re.sub(r"^\s*(<think>.*?</think>)?\s*(```(json)?)?\s*","",raw,count=1,flags=re.S)
    try: o,e=json.JSONDecoder().raw_decode(t)
    except ValueError: return raw
    return json.dumps(o) if isinstance(o,dict) and re.fullmatch(r"[\s}\]]*(```)?\s*",t[e:]) else raw
path,kind,a,b,out=sys.argv[1],sys.argv[2],int(sys.argv[3]),int(sys.argv[4]),sys.argv[5]
chat=MLXChatModel(path); res=[]; tools=[get_weather,add,find_book]; T0=time.time()
for i,(q,need,facts) in enumerate(Q[a-1:b],a):
    raws=[]
    if kind=="control":
        class Saved(ChatModelAsHandle):
            def generate(self,p,**k): r=super().generate(p,**k); raws.append(r); return r
        st=Agent(Saved(chat),tools).run(q)
    else:
        ag=Agent(None,tools); st=AgentState(query=q)
        for _ in range(8):
            raw=chat.chat(assemble(st,ag.registry)).message.content; raws.append(raw); o=ag._parse_action(read(raw)); st.stream.append(o)
            if isinstance(o,FinalAnswerAction): break
            if isinstance(o,CallToolAction): st.stream.append(ag._dispatch_tool(o))
    last=st.stream[-1]; used=[e.tool_name for e in st.stream if isinstance(e,ToolObservation)]
    ok=isinstance(last,FinalAnswerAction) and all(used.count(t)>=n for t,n in need.items()) and all(f.lower() in last.answer.lower() for f in facts)
    res.append(dict(n=i,question=q,as_wanted=ok,model_calls=len(raws),tools=used,answer=getattr(last,"answer",None),replies=raws))
    json.dump(res,open(out,"w"),ensure_ascii=False,indent=1); print(f"{kind:7s} {i:2d} {'ok ' if ok else 'NO '} calls {len(raws)} tools {used} {str(getattr(last,'answer',type(last).__name__))[:70]!r}",flush=True)
print(f"{kind} {a}-{b}: {sum(r['as_wanted'] for r in res)}/{len(res)} in {time.time()-T0:.0f} s",flush=True)
