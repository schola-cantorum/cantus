# ruff: noqa
import typing as T, collections, dataclasses, enum
from lib import *
import lib
from typing import Any, NamedTuple, TypedDict, Optional, Annotated, Iterable, Sequence
from pydantic import BaseModel, Field, Base64Str, computed_field, model_validator, AfterValidator, TypeAdapter
from dataclasses import dataclass
P=lambda n,r: print(f"{n:34s}",r)
class B(BaseModel): title:str="x"; tags:list[str]=[]
class E(BaseModel): name:Optional[str]=None
class Fz(BaseModel,frozen=True): x:int=0; tags:list[str]=[]
@dataclass
class D: x:int=1
@dataclass(eq=False)
class DN: log:list=dataclasses.field(default_factory=list)
class NT(NamedTuple): x:int; b:B
class TD(TypedDict): b:B
def t(ann,body,ret="Any",dflt=None):
    ns=dict(globals()); ns["DFLT"]=dflt
    exec(f"def f(b:{ann}{' = DFLT' if dflt is not None else ''}):\n"+"\n".join("    "+l for l in body.split("\n")),ns); return tool(ns["f"])
for n,ann,body,a in [
 ("for k in book","B","return [k for k in b]",{"title":"T"}),
 ("list(book)","B","return list(b)",{"title":"T"}),
 ("if not book.. (empty dict)","B","return 'empty' if not b else 'full'",{}),
 ("match case {'title': t}","B","match b:\n  case {'title': t}: return 'matched '+t\n  case _: return 'other'",{"title":"T"}),
 ("isinstance Mapping","B","import collections.abc\nreturn isinstance(b,collections.abc.Mapping)",{"title":"T"}),
 ("json.dumps default=str","B","import json; return json.dumps(b,default=str)",{"title":"T"}),
 ("NamedTuple type","NT","return type(b).__name__+' '+type(b[1]).__name__",{"x":1,"b":{}}),
 ("TypedDict of Book","TD","return repr(b)",{"b":{}}),
 ("defaultdict","T.DefaultDict[str,int]","return type(b).__name__",{"a":1}),
 ("defaultdict in-place miss","T.DefaultDict[str,int]","return b['zz']",{"a":1}),
 ("Counter","collections.Counter[str]","return type(b).__name__+str(b['nope'])",{"a":1}),
 ("OrderedDict","collections.OrderedDict[str,int]","return type(b).__name__",{"a":1}),
 ("deque","collections.deque[int]","return type(b).__name__",[1]),
 ("Iterable","Iterable[int]","return type(b).__name__",[1]),
 ("Sequence[Book]","Sequence[B]","return type(b[0]).__name__",[{}]),
 ("dedupe in list","list[B]","out=[]\nfor x in b:\n  if x not in out: out.append(x)\nreturn len(out)",[{},{}]),
 ("return set of frozen","set[Fz]","return b",[{"x":1}]),
 ("return dict keyed by enum","dict[str,Fz]","return b",{"a":{"x":1}}),
 ("return cyclic dict","dict","b['me']=b\nreturn b",{"a":1}),
 ("return book with cycle","dict[str,Any]","b['me']=b; return b",{"a":1}),
 ("return list+Book","list","b.append(B(title='new')); return b",[1]),
 ("return list with a lock","list","import threading; b.append(threading.Lock()); return type(b[-1]).__name__ and b",[1]),
 ("return list w generator","list","b.append(x for x in (1,2)); return b",[1]),
 ("Result.success(book)","B","return Result.success(b)",{}),
]:
    try: P(n, one(t(ann,body),b=a))
    except Exception as e: P(n,"DEF "+repr(e)[:150])
print("-- defaults across two calls")
def twice(tt): return show(Agent(Script(call("f"),call("f"),lib.final),tools=[tt]))
P("default Fz with list", twice(t("Fz","b['tags' ].append('a') if isinstance(b,dict) else b.tags.append('a')\nreturn len(b['tags'] if isinstance(b,dict) else b.tags)",dflt=Fz(x=1))))
P("default B with list", twice(t("B","(b['tags'] if isinstance(b,dict) else b.tags).append('a')\nreturn len(b['tags'] if isinstance(b,dict) else b.tags)",dflt=B())))
P("default dataclass eq=False", twice(t("DN","l=b['log'] if isinstance(b,dict) else b.log\nl.append(1)\nreturn len(l)",dflt=DN())))
P("default dict for Book", twice(t("B","return type(b).__name__",dflt={"title":"d"})))
P("default list", twice(t("list","b.append(1); return len(b)",dflt=[])))
class Any1:
    def __init__(s): s.items=[]
P("default live Any", twice(t("Any","b.items.append(1); return len(b.items)",dflt=Any1())))
print("-- plain object in Registry")
class Plain:
    name="plain"; description="x"
    def spec_for_llm(s): return {"name":"plain","description":"x","args_schema":{}}
    def __call__(s,**k): return repr(k)
reg=Registry(); reg.register("tool",Plain()); P("no Tool object", show(Agent(Script(call("plain",a=[1]),lib.final),tools=reg)))
from unittest.mock import Mock
m=Mock(); m.name="mk"; m.spec_for_llm.return_value={"name":"mk"}; m.validate_args.side_effect=lambda a:a; m._pre_hook=None; m._post_hook=None; m.return_value="mock ran"; reg=Registry(); reg.register("tool",m); P("Mock as Tool", show(Agent(Script(call("mk",a=1),lib.final),tools=reg)))
print("-- deep")
def deep(b:Any)->str: return "ran"
for n in (300,900,2000):
    P(f"deep {n}", show(Agent(Script('{"thought":"","action":{"tool_name":"deep","args":{"b":'+'['*n+']'*n+'}}}',lib.final),tools=[tool(deep)])))
    P(f"deep {n}, unknown to a hook", show(Agent(Script('{"thought":"","action":{"tool_name":"deep","args":{"b":'+'['*n+']'*n+'}}}',lib.final),tools=[tool(deep,post_hook=lambda r:r)])))
