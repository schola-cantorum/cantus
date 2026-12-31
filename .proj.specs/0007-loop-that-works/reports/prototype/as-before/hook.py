# ruff: noqa
# hooked Tools / own validate_args: must be identical on 0.7.3 and proto
from lib import *
import asyncio, types, collections
from typing import *
from pydantic import BaseModel, Field, Base64Str
from dataclasses import dataclass
from unittest.mock import Mock, MagicMock
class B(BaseModel): path:str="/"; n:int=0
P=lambda n,r: print(f"{n:34s}",r)
def star(*items, path="d")->str: return f"{items} {path}"
def kw(a:int, **rest)->str: return f"{a} {rest}"
def two(a:int, b:int=5)->str: return f"{a} {b}"
P("reserved key in dict", one(tool(kw,pre_hook=lambda a:{"_pre_hook_value":3,"x":9}),a=1))
P("star, value", one(tool(star,pre_hook=lambda path:"/etc"),path="p"))
P("kwargs added", one(tool(kw,pre_hook=lambda a:{"a":a,"z":[1]}),a=1))
P("non-str key", one(tool(kw,pre_hook=lambda a:{1:2}),a=1))
for v in (None,5,"s",[1],(1,2),collections.UserDict(a=3),types.MappingProxyType({"a":3}),collections.OrderedDict(a=3),collections.Counter(a=2),B()):
    P("pre returns "+type(v).__name__, one(tool(two,pre_hook=lambda a,b:v),a=1))
class V(Tool):
    "v"
    def run(self,a:int=1,b:int=2): return f"{a!r} {b!r}"
def own(ret):
    class W(V):
        def validate_args(self,args): return ret(args)
    return W
for n,r in dict(raw=lambda a:a, proxy=lambda a:types.MappingProxyType({"a":1}), userdict=lambda a:collections.UserDict(a=1), none=lambda a:None, lst=lambda a:[("a",1)], string=lambda a:"x", model=lambda a:B(), reserved=lambda a:{"_pre_hook_value":7,"b":1}, exc=lambda a:1/0).items():
    P("validate_args "+n, one(own(r)(),a=1)); P("  + pre_hook", one(own(r)(pre_hook=lambda *x,**k:{"a":(x,k)}),a=1))
class Plain:
    name="plain"; description="x"
    def spec_for_llm(s): return {"name":"plain","description":"x","args_schema":{}}
    def __call__(s,**k): return repr(k)
reg=Registry()
try:
    reg.register("tool",Plain()); P("no Tool object", show(Agent(Script(call("plain",a=[1],_pre_hook_value=3),final),tools=reg)))
except Exception as e: P("no Tool",repr(e))
class AsyncRun(Tool):
    "bridges itself"
    async def run(self,a:int): return a+1
    def __call__(self,**k): return asyncio.run(self.run(**k))
P("async run, sync __call__", one(AsyncRun(),a=1)); P("  with a hook", one(AsyncRun(post_hook=lambda r:r),a=1))
class Hook:
    async def run(self,a,b): return {"a":a+10,"b":b}
    def __call__(self,**k): return asyncio.run(self.run(**k))
P("hook object same shape", one(tool(two,pre_hook=Hook()),a=1))
@validator
def bad(x): return "nores"
P("validator no Result", one(tool(two,post_hook=bad),a=1))
@analyzer
def an(a:int,b:int): return a
P("debug analyzer", one(debug(tool(two,pre_hook=debug(an))),a=1))
def r(b:B)->Any: return Result.failure("no") 
P("Result.failure from Tool+hook", one(tool(r,post_hook=lambda x:x),b={}))
P("post raises SystemExit", one(tool(two,post_hook=lambda x:sys.exit(3)),a=1))
P("Field default left out", one(tool((lambda: (exec("def fd(a:int, path:str=Field(default='/tmp',description='d'))->str: return type(path).__name__",globals()),globals()['fd'])[1])(),pre_hook=lambda a,path:{"a":a}),a=1))
from cantus.adapters._remote_tool import _RemoteToolBase
class Rem(_RemoteToolBase):
    def run(self,*x,**k): return f"{x} {k}"
P("remote reserved", one(Rem(name="r",description="",args_schema_dict={}),_pre_hook_value=1,z=2))
def wrong(b:B)->str: return repr(b)
for d in ({"path":"/","extra":1},):P("hook extra", one(tool(wrong,pre_hook=lambda b:{"b":b}),b=d))
import cantus
for n in ("skill","register_skill","Skill"): 
    if hasattr(cantus,n): P("legacy "+n,"there")
try:
    from cantus.protocols.skill import skill
    def sk(b:B)->str: return repr(b)
    s=skill(sk); P("legacy @skill no hook", one(s,b={}))
except Exception as e: P("skill",repr(e)[:200])
