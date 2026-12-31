# ruff: noqa
"""loop.py <model dir> <strict|first> <wording>: 12 whole runs on questions that no wording was tuned on, through cantus's MLXChatModel as it is (its limit of
256 tokens, Qwen's thinking on). <first>: the parser takes the first JSON object of the reply and ignores the rest."""
import json, sys, time
sys.argv,ARG=[sys.argv[0],sys.argv[1],sys.argv[3] if len(sys.argv)>3 else "turns_remind"],sys.argv[1:]
W_=sys.argv[2]
src=open("trial.py").read(); exec(src[:src.index("path,w=")])
from cantus.core.observation import Observation, ToolErrorObservation, ValidationErrorObservation
from cantus.model.chat import Message
from cantus.model.providers.mlx import MLXChatModel
DATA={"Kaohsiung":"windy, 27 C","Hualien":"light rain, 20 C","高雄":"windy, 27 C","Emma":"shelf B-09","Beowulf":"shelf E-01","西遊記":"shelf A-11"}
Q=[("How warm is it in Kaohsiung?","get_weather",0,0,"27"),("Do I need an umbrella in Hualien today?","get_weather",0,0,""),("高雄今天天氣好嗎？","get_weather",0,0,""),
("What is 6041 plus 1288? Use the tool.","add",0,0,"7329"),("請用工具算出 905 加 668。","add",0,0,"1573"),("Which shelf has the book Emma?","find_book",0,0,"B-09"),
("Find the book Beowulf for me.","find_book",0,0,"E-01"),("《西遊記》在圖書館的哪裡？","find_book",0,0,"A-11")]
C=["Thank you, that is all.","What colour is the sky on a clear day?","請說一個關於數學的有趣事實。","Name two planets."]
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
m=MLXChatModel(ARG[0]); a=Agent(None,[get_weather,add,find_book]); base=W[W_]; again="\nReply with one JSON object." if W_!="turns_example" else ""
def messages(s):
    out=[]
    for r,c in base(a,s2:=AgentState(query=s.query)): out.append([r,c])
    for e in s.stream:
        if isinstance(e,CallToolAction): x=["assistant",json.dumps({"thought":e.thought,"action":{"tool_name":e.tool_name,"args":e.args}},ensure_ascii=False)]
        elif isinstance(e,ToolObservation): x=["user",f"Result of {e.tool_name}: {e.result!r}"+again]
        elif isinstance(e,ToolErrorObservation): x=["user",f"Error from {e.tool_name}: {e.message}"+again]
        else: x=["user","Your last reply was not accepted. "+e.feedback+again]
        if out[-1][0]==x[0]: out[-1][1]+="\n\n"+x[1]
        else: out.append(x)
    return [Message(r,c) for r,c in out]
def parse(raw):
    if ARG[1]=="first":
        t=raw.split("</think>")[-1]; i=t.find("{")
        try: raw=json.dumps(json.JSONDecoder().raw_decode(t,max(i,0))[0])
        except ValueError: pass
    return a._parse_action(raw)
good=calls=0; T0=time.time(); bad=[]
for q,want in [(q,(t,f)) for q,t,_,_,f in Q]+[(q,None) for q in C]:
    s=AgentState(query=q)
    for _ in range(5):
        raw=m.chat(messages(s)).message.content; calls+=1; o=parse(raw); s.stream.append(o)
        if isinstance(o,FinalAnswerAction): break
        if isinstance(o,CallToolAction): s.stream.append(a._dispatch_tool(o))
    used=[e.tool_name for e in s.stream if isinstance(e,ToolObservation)]
    ok=isinstance(o,FinalAnswerAction) and (want is None or (want[0] in used and want[1].lower() in o.answer.lower())); good+=ok
    if not ok: bad.append((q,raw[:160]))
print(f"{ARG[0].split('/')[-1]:22s} {W_:14s} whole runs, parser {ARG[1]:6s}: {good}/12 end as wanted, {calls} model calls, {time.time()-T0:.0f} s"); [print("    missed:",b) for b in bad]
