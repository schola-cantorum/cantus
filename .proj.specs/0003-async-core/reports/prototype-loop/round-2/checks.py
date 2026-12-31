# ruff: noqa
import asyncio, builtins, os, signal, sqlite3, sys, threading, time
from cantus import tool
from agent4 import *
signal.signal(signal.SIGINT, signal.default_int_handler); did=[]
@tool
def delete(path: str, extra: list = []) -> str:
    "Delete."
    did.append((path, list(extra))); return "deleted"
def show(name, cls, q="q", how="run", model=None, **k):
    did.clear()
    try:
        c=cls() if not isinstance(cls,type) else cls
        a=c(model or Script(call("delete",path="a",extra=[1]),final("x")),[delete]); st=a.run(q) if how=="run" else asyncio.run(a.arun(q)); r=[getattr(e,"message",getattr(e,"result",None)) for e in st.stream][1]
    except BaseException as e: r=f"{type(e).__name__}: {e}"
    print(f"{name:44s} {how:4s} Tool ran: {bool(did)!s:5s} {str(r)[:150]}",flush=True)
def cls(f,base=ProtoAgent,name="Mine"): return lambda: type(name,(base,),{"allow_tool":f})
async def a_no(self,n,x): return False
for how in ("run","arun"):
    show("no check",ProtoAgent,how=how); show("True",cls(lambda s,n,a: True),how=how); show("False",cls(lambda s,n,a: False),how=how); show("async, False",cls(a_no),how=how)
    show("forgotten return",cls(lambda s,n,a: None),how=how); show("'yes'",cls(lambda s,n,a: "yes"),how=how); show("1",cls(lambda s,n,a: 1),how=how)
    show("raises",cls(lambda s,n,a: 1/0),how=how)
    async def lost(self,n,x): return a_no(self,n,x)
    show("async, forgotten await inside",cls(lost),how=how)
    show("changes args",cls(lambda s,n,a: a.update(path="b") or a["extra"].append(9) or True),how=how); print("     the Tool got",did)
    db=sqlite3.connect(":memory:"); show("sqlite3 of the main thread",cls(lambda s,n,a: db.execute("select 1").fetchone()[0]==1),how=how)
show("one parameter too few",cls(lambda s,n: True)); show("a bool instead of a method",cls(True)); show("staticmethod",cls(staticmethod(lambda n,a: True)))
P=type("P",(ProtoAgent,),{"allow_tool":a_no})
show("def child of an async parent",lambda: type("C",(P,),{"allow_tool":lambda s,n,a: super(type(s),s).allow_tool(n,a) and True}))
Mix=type("Mix",(),{"allow_tool":a_no}); show("async mixin before a def",lambda: type("C",(Mix,cls(lambda s,n,a: True)()),{})); show("async mixin alone",lambda: type("C",(Mix,ProtoAgent),{}))
D=cls(lambda s,n,a: n!="delete")(); show("def child asks its def parent",lambda: type("C",(D,),{"allow_tool":lambda s,n,a: D.allow_tool(s,n,a) and True}))
# input() waits, the run is cancelled, then the answer y comes
gate=threading.Event(); Late=cls(lambda s,n,a: gate.wait(5) and True)()
async def late():
    t=asyncio.create_task(Late(Script(call("delete",path="a"),final("x")),[delete]).arun("q")); await asyncio.sleep(.2); t.cancel()
    try: await t
    except asyncio.CancelledError: pass
    gate.set(); await asyncio.sleep(.3)
did.clear(); asyncio.run(late()); print("arun() cancelled while the check waits, then yes: Tool ran:",bool(did))
gate.clear(); did.clear(); threading.Timer(.3,lambda: os.kill(os.getpid(),signal.SIGINT)).start()
try: Late(Script(call("delete",path="a"),final("x")),[delete]).run("q")
except KeyboardInterrupt: gate.set(); time.sleep(.3); print("run() interrupted while the check waits, then yes: Tool ran:",bool(did))
