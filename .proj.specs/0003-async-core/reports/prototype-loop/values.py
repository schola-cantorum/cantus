# ruff: noqa
"""Second validation of only what the hook changed; deep copy of the raw arguments."""
import base64, copy
from dataclasses import dataclass
from typing import Annotated, Any
from pydantic import AfterValidator, Base64Str, BaseModel, Json, ValidationError, create_model
class Book(BaseModel): title: str; copies: int = 1
@dataclass
class P: x: int
def model(**f): return create_model("Args", **{k:(v,...) for k,v in f.items()})
def first(M, raw): m=M(**copy.deepcopy(raw)); return m,{k:getattr(m,k) for k in M.model_fields}
def second(M, m, given, back):
    missing=[k for k,f in M.model_fields.items() if k not in back and f.is_required()]
    if missing: raise ValueError(f"missing: {missing}")
    changed={k:v for k,v in back.items() if k in M.model_fields and not (k in given and v is given[k])}
    n=m.model_copy()
    for k,v in changed.items(): M.__pydantic_validator__.validate_assignment(n,k,v)
    for k,f in M.model_fields.items():
        if k not in back: M.__pydantic_validator__.validate_assignment(n,k,f.get_default(call_default_factory=True))
    return {k:getattr(n,k) for k in M.model_fields}
F=Annotated[float,AfterValidator(lambda c:c*9/5+32)]
for name,t,raw in (("c->f",F,100),("Json",Json,"[1,2]"),("Base64Str",Base64Str,base64.b64encode(b"hello").decode())):
    M=model(v=t); m,g=first(M,{"v":raw}); print(f"{name:10s} first {g['v']!r}, hook returns the same: {second(M,m,g,dict(g))['v']!r}")
M=model(book=Book,p=P,b=Book|str,l=list[Book],n=int); raw={"book":{"title":"Dune"},"p":{"x":1},"b":{"title":"E"},"l":[{"title":"A"}],"n":"3"}
m,g=first(M,raw); print({k:type(v).__name__ for k,v in g.items()}, type(g["l"][0]).__name__)
for what,back in (("changes n to '7'",{**g,"n":"7"}),("changes n to 'x'",{**g,"n":"x"}),("a dict for book",{**g,"book":{"title":"New"}}),("leaves out n",{k:v for k,v in g.items() if k!="n"})):
    try: r=second(M,m,g,back); print(f"{what:18s}", r["n"], repr(r["book"]))
    except (ValidationError,ValueError) as e: print(f"{what:18s}", type(e).__name__, str(e).split(chr(10))[0])
M=model(a=Any,d=dict,l=list); raw={"a":[1],"d":{"k":[1]},"l":[1]}; m,g=first(M,raw); g["a"].append(9); g["d"]["k"].append(9); g["l"].append(9); print("raw arguments after the Tool changed its own:",raw)
