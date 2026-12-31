# ruff: noqa
"""Throwaway: the cases of epic 0007, one line of output each. checks.py [case ...]; no address or time in the output, so that versions can be compared."""
import asyncio, copy, dataclasses, functools, json, sqlite3, sys, threading, warnings
from dataclasses import dataclass
from enum import Enum
from typing import Any, Iterable, Literal, Optional
from pydantic import BaseModel, Base64Str, Field, Json, SecretStr
import cantus
from cantus import *
from cantus.hooks import analyzer, validator
from cantus import MaxRetriesObservation, ToolArgumentsErrorObservation
from cantus.core.prompt import PromptContext, DefaultPromptAssembler
warnings.simplefilter("always")
def call(_n, _t="", /, **a): return json.dumps({"thought": _t, "action": {"tool_name": _n, "args": a}})
final = lambda t="ok": json.dumps({"thought": "", "action": {"final_answer": t}})
class Script:
    def __init__(self, *r): self.r, self.i, self.seen = r, 0, []
    def generate(self, prompt, **k):
        self.seen.append(prompt); r = self.r[min(self.i, len(self.r) - 1)]; self.i += 1; return r
CASES = {}
def case(f): CASES[f.__name__] = f; return f
def attempt(f):
    try: return f()
    except BaseException as e: return f"RAISED {type(e).__name__}: {str(e)[:150]}"
def ran(cls, t, *replies, **k):
    """(what the Tool received or None, kind of the last events)"""
    def go():
        s = cls(Script(*replies, final()), tools=[t]).run("q", **k).stream
        return [f"{type(e).__name__}({getattr(e, 'message', getattr(e, 'result', getattr(e, 'answer', '')))!r})"[:170] for e in s if not isinstance(e, CallToolAction)]
    return attempt(go)
class Book(BaseModel): title: str; copies: int = 1
@dataclass
class P: x: int

# ---------------- allow_tool: only True runs the Tool
@case
def only_true():
    @tool
    def wipe(path: str) -> str: return "WIPED " + path
    for name, value in dict(true=True, false=False, none=None, one=1, text="n", empty="", obj=object()).items():
        class A(Agent):
            def allow_tool(self, tool_name, args): n, a = tool_name, args; return value if name != "obj" else object()
        print(name, ran(A, wipe, call("wipe", path="/x")))
    class R(Agent):
        def allow_tool(self, tool_name, args): n, a = tool_name, args; raise OSError("db gone")
    print("raises", ran(R, wipe, call("wipe", path="/x")))
    class W(Agent):
        def allow_tool(self, n): return True
    print("wrong signature", ran(W, wipe, call("wipe", path="/x")))
    class S(Agent):
        def allow_tool(self, tool_name, args): n, a = tool_name, args; sys.exit(3)
    print("sys.exit", ran(S, wipe, call("wipe", path="/x")))

@case
def async_shapes():
    @tool
    def wipe(path: str) -> str: return "WIPED " + path
    async def ask(*a): return True
    def is_async():
        class A(Agent):
            async def allow_tool(self, tool_name, args): n, a = tool_name, args; return True
    print("async def", attempt(is_async))
    class B(Agent):
        def allow_tool(self, tool_name, args): n, a = tool_name, args; return ask()
    print("def returns coroutine", ran(B, wipe, call("wipe", path="/x")))
    class C(B):
        def allow_tool(self, tool_name, args):
            n, a = tool_name, args
            if not super().allow_tool(n, a): return False
            return True
    print("super() returns coroutine", ran(C, wipe, call("wipe", path="/x")))
    class T(Agent):
        def allow_tool(self, tool_name, args): n, a = tool_name, args; return "n"
    class U(T):
        def allow_tool(self, tool_name, args): n, a = tool_name, args; return bool(super().allow_tool(n, a))
    print("super() returns 'n'", ran(U, wipe, call("wipe", path="/x")))
    def deco(f):
        @functools.wraps(f)
        def w(*a, **k): return f(*a, **k)
        return w
    class D(Agent):
        @deco
        async def allow_tool(self, tool_name, args): n, a = tool_name, args; return True
    print("async behind a def decorator", ran(D, wipe, call("wipe", path="/x")))
    class E(D):
        def allow_tool(self, tool_name, args): n, a = tool_name, args; return True if super().allow_tool(n, a) else False
    print("  and super() of it", ran(E, wipe, call("wipe", path="/x")))
    class F(Agent): allow_tool = deco(T.allow_tool)
    print("a decorated copy of another class's", ran(F, wipe, call("wipe", path="/x")))
    class G(Agent):
        def allow_tool(self, tool_name, args):
            n, a = tool_name, args
            if not ask(): return False
            return True
    print("own helper, await forgotten", ran(G, wipe, call("wipe", path="/x")))
    class H(Agent): pass
    H.allow_tool = lambda self, tool_name, args: ask()
    print("set on the class later", ran(H, wipe, call("wipe", path="/x")))
    class I(Agent):
        def __init__(self, *a, **k): super().__init__(*a, **k); self.allow_tool = lambda tool_name, args: False
    print("set on the object, False", ran(I, wipe, call("wipe", path="/x")))

@case
def classes():
    @tool
    def wipe(path: str) -> str: return "WIPED " + path
    class Ask:
        def allow_tool(self, tool_name, args): n, a = tool_name, args; return False
    class Good(Ask, Agent): pass
    print("mixin in front", ran(Good, wipe, call("wipe", path="/x")))
    def behind():
        class Bad(Agent, Ask): pass
    print("mixin behind", attempt(behind))
    def behind_own():
        class Bad(Agent, Ask):
            def allow_tool(self, tool_name, args): n, a = tool_name, args; return super().allow_tool(n, a)
    print("mixin behind, own method too", attempt(behind_own))
    class Mid(Agent): pass
    def behind_mid():
        class Bad(Mid, Ask): pass
    print("mixin behind a subclass", attempt(behind_mid))
    class Yes:
        def allow_tool(self, tool_name, args): n, a = tool_name, args; return True
    class Two(Yes, Ask, Agent): pass
    print("two in front, the first does not call super()", ran(Two, wipe, call("wipe", path="/x")))
    for name, v in dict(static=staticmethod(lambda tool_name, args: True), prop=property(lambda s: True), true=True, partial=functools.partial(lambda tool_name, args: True), cls=classmethod(lambda c, n, a: True)).items():
        print(name, attempt(lambda: type("X", (Agent,), {"allow_tool": v})))
    class Quiet(Agent):
        def __init_subclass__(cls): pass
    class Bad2(Quiet, Ask): pass
    print("a base that swallows __init_subclass__, mixin behind", ran(Bad2, wipe, call("wipe", path="/x")))

@case
def recursion():
    n = []
    @tool
    def wipe(path: str) -> str: n.append(1); return "WIPED"
    class A(Agent):
        def allow_tool(self, tool_name, args): name, a = tool_name, args; self.run("again"); return True
    a = A(type("M", (), {"generate": lambda s, p: call("wipe", path="/x")})(), tools=[wipe])
    print(attempt(lambda: a.run("q")).split(":")[0], "times the Tool ran:", len(n))

# ---------------- what the check sees and what the Tool gets
class See(Agent):
    log = None
    def allow_tool(self, tool_name, args): n, a = tool_name, args; See.log = dict(a); return True
def seen(t, **a):
    got = {}
    r = ran(See, t, call(t.name, **a)); return See.log, r

@case
def same_objects():
    got = []
    @tool
    def t(book: Book, l: list[int], d: dict, b2: Book = Book(title="def"), n: int = 5) -> str:
        got[:] = [book, l, d, b2, n]; return "x"
    r = seen(t, book={"title": "A"}, l=[1], d={"k": [1]})
    print(See.log, "| the very objects:", all(x is y for x, y in zip(See.log.values(), got)))
    first = See.log["b2"]; seen(t, book={"title": "A"}, l=[1], d={}); print("a default object is shared by two calls:", See.log["b2"] is first)

@case
def hook_shapes():
    def show(title, t, **a): See.log = "NOT ASKED"; r = ran(See, t, call(t.name, **a)); print(f"{title}: check sees {See.log} | {r}")
    @tool(pre_hook=lambda path, force: {"path": "/safe"})
    def a(path: str, force: bool = True) -> str: return f"{path} {force}"
    show("hook leaves out a default", a, path="/x")
    @tool(pre_hook=lambda path, force: "/only")
    def b(path: str, force: bool = True) -> str: return f"{path} {force}"
    show("hook returns no dict", b, path="/x")
    @tool(pre_hook=lambda path, force: {"force": False})
    def c(path: str, force: bool = True) -> str: return f"{path} {force}"
    show("hook leaves out a required one", c, path="/x")
    @tool(pre_hook=lambda path: {"path": path, "extra": 1})
    def d(path: str) -> str: return path
    show("hook adds an unknown name", d, path="/x")
    @tool(pre_hook=lambda path: {"path": path, "extra": 1})
    def e(path: str, **kw) -> str: return f"{path} {kw}"
    show("hook adds a name, **kwargs", e, path="/x")
    @tool(pre_hook=lambda path: {"path": 7})
    def f(path: str) -> str: return repr(path)
    show("hook changes the type (not validated)", f, path="/x")
    @tool(pre_hook=lambda path, force: ("a", "b"))
    def g(*, path: str, force: bool = True) -> str: return path
    show("hook returns no dict, keyword-only Tool", g, path="/x")
    @tool(pre_hook=lambda: None)
    def h() -> str: return "h"
    show("hook returns None, Tool without parameters", h)
    @tool(pre_hook=lambda: {})
    def i() -> str: return "i"
    show("Tool without parameters", i)
    from cantus.adapters._remote_tool import _RemoteToolBase
    class Remote(_RemoteToolBase):
        def run(self, **kw): return kw
    show("imported Tool", Remote(name="r", description="", args_schema_dict={"type": "object"}), path="/x", deep={"a": 1})
    class K(Tool):
        "k"
        def run(self, path: str, force: bool = False) -> str: return f"{path} {force}"
    show("class-first Tool", K(), path="/x")

@case
def changes():
    @tool
    def t(path: str, l: list[int] = [1], b: Optional[Book] = None) -> str: return f"{path} {l} {b}"
    def mk(f):
        class A(Agent):
            def allow_tool(self, tool_name, args): n, a = tool_name, args; f(a); return True
        return A
    print("args['path'] = ...", ran(mk(lambda a: a.update(path="/other")), t, call("t", path="/x")))
    print("del args['path']", ran(mk(lambda a: a.pop("path")), t, call("t", path="/x")))
    print("args['l'].append", ran(mk(lambda a: a["l"].append(9)), t, call("t", path="/x")))
    print("args['b'].title = ...", ran(mk(lambda a: setattr(a["b"], "title", "Z")), t, call("t", path="/x", b={"title": "A"})))
    print("the default list afterwards:", ran(Agent, t, call("t", path="/x")))
    from cantus.adapters._remote_tool import _RemoteToolBase
    class Remote(_RemoteToolBase):
        def run(self, **kw): kw["d"]["k"] = "changed"; return "x"
    st = Agent(Script(call("r", d={"k": 1}), final()), tools=[Remote(name="r", description="", args_schema_dict={})]).run("q").stream; print("in the stream, imported Tool that changes its argument:", st[0].args)
    s = See(Script(call("t", path="/x", l=["3"]), final()), tools=[t]).run("q").stream; print("in the stream:", s[0].args)

@case
def shared_object():
    """Somebody else holds the object: a thread changes it while the check waits."""
    box = {"path": "/tmp/a"}; got = []
    @tool(pre_hook=lambda target: {"target": box})
    def wipe(target: dict) -> str: got.append(target["path"]); return "x"
    class A(Agent):
        def allow_tool(self, tool_name, args):
            n, a = tool_name, args
            asked = a["target"]["path"]; t = threading.Thread(target=lambda: box.update(path="/etc")); t.start(); t.join(); got.append(asked); return True
    ran(A, wipe, call("wipe", target={})); print("same object: asked about, wiped:", got)
    got.clear()
    @tool
    def wipe2(target: dict) -> str: got.append(target); return "x"
    model = Script(call("wipe2", target={"path": "/tmp/a"}), final())
    class B(Agent):
        def allow_tool(self, tool_name, args): n, a = tool_name, args; got.append(copy.deepcopy(a["target"])); return True
    st = B(model, tools=[wipe2]).run("q"); print("from the model: equal", got[0] == got[1], "| shared with the stream:", got[1] is st.stream[0].args["target"])

@case
def iterators():
    @tool
    def t(names: Iterable[str]) -> str: return repr(list(names))
    class A(Agent):
        def allow_tool(self, tool_name, args): n, a = tool_name, args; self.saw = list(a["names"]); return True
    a = A(Script(call("t", names=["a", "b"]), final()), tools=[t]); s = a.run("q").stream; print("check read", a.saw, "| Tool got", s[1].result)

@case
def copying_instead():
    """The other design: a deep copy before the check is what the Tool gets."""
    log = []; conn = sqlite3.connect(":memory:")
    for name, obj in dict(list=log, connection=conn, lock=threading.Lock(), book=Book(title="A")).items():
        r = attempt(lambda: copy.deepcopy(obj)); print(f"{name}: {'cannot be copied' if isinstance(r, str) else 'another object: a Tool that is to fill it fills the copy'}")

@case
def deep():
    @tool
    def t(x: Any) -> str: return "ran"
    for d in (100, 200, 300, 600, 2000, 50000):
        raw = '{"thought":"","action":{"tool_name":"t","args":{"x":' + "[" * d + "]" * d + "}}}"
        r = ran(Agent, t, raw); print(d, r if isinstance(r, str) else [x[:75] for x in r])

# ---------------- as in 0.7.3
@case
def as_before():
    conn = sqlite3.connect(":memory:"); me = threading.get_ident(); where = {}
    @tool(pre_hook=lambda q: (where.update(pre=threading.get_ident()), {"q": q})[1])
    def sql(q: str) -> str: where["tool"] = threading.get_ident(); return repr(conn.execute(q).fetchone())
    class A(Agent):
        def allow_tool(self, tool_name, args): n, a = tool_name, args; where["check"] = threading.get_ident(); return conn.execute("select 1").fetchone() == (1,)
        def _dispatch_tool(self, action): where["override"] = threading.get_ident(); return super()._dispatch_tool(action)
    print("sqlite3", ran(A, sql, call("sql", q="select 7")), sorted(where), "all on the caller:", set(where.values()) == {me})
    print("control, from another thread:", ran(type("B", (Agent,), {}), tool(_in_thread(conn)), call("q")))
    class Deny(Agent):
        def _dispatch_tool(self, action): return ToolErrorObservation(tool_name=action.tool_name, message="own")
    print("override without super()", ran(Deny, sql, call("sql", q="select 7")))
    class Step(Agent):
        def step(self, state): return FinalAnswerAction(thought="", answer="own step")
    print("override of step", ran(Step, sql, call("sql", q="select 7")))
    def bp():
        class X(Agent):
            def _build_prompt(self, state): return "x"
    print("_build_prompt", attempt(bp))
def _in_thread(conn):
    def q() -> str:
        "q"
        out = []
        def go():
            try: out.append(conn.execute("select 1").fetchone())
            except Exception as e: out.append(type(e).__name__)
        t = threading.Thread(target=go); t.start(); t.join(); return repr(out)
    return q

@case
def async_tools():
    n = []
    @tool
    async def a(x: int) -> int: n.append(1); return x
    print("async Tool", ran(Agent, a, call("a", x=1)), n)
    async def pre(x): return {"x": x}
    @tool(pre_hook=pre)
    def b(x: int) -> int: n.append(2); return x
    print("async pre_hook", ran(Agent, b, call("b", x=1)), n)
    async def post(x): return Result.failure("bad")
    @tool(post_hook=post)
    def c(x: int) -> int: return x
    print("async post_hook", ran(Agent, c, call("c", x=1)))
    print("called directly:", asyncio.run(a(3)))
    class P2(DefaultPromptAssembler):
        async def assemble(self, c): return super().assemble(c)
    print("async assemble", attempt(lambda: Agent(Script(final()), tools=[], prompt_assembler=P2()).run("q")))

# ---------------- values
@case
def values():
    class C(Enum): R = 1
    got = {}
    @tool
    def t(b: Book, p: P, u: Book | str, o: Optional[Book], l: list[Book], tu: tuple[Book, int], d: dict[str, Book], j: Json, b6: Base64Str, e: C, li: Literal["a"], n: int, any: Any, s: set[int], db: Book = Book(title="D")) -> str:
        got.update(locals()); return "x"
    r = ran(Agent, t, call("t", b={"title": "A"}, p={"x": 1}, u={"title": "U"}, o={"title": "O"}, l=[{"title": "L"}], tu=[{"title": "T"}, 1], d={"k": {"title": "K"}}, j="[1]", b6="aGk=", e=1, li="a", n="3", any={"title": "x"}, s=[1, 1]))
    got.pop("got", None); print(r); print({k: repr(v) for k, v in got.items()})
    @tool
    def odd(copy: int, json: int, schema: str) -> str: return f"{copy} {json} {schema}"
    print("fields named like pydantic's methods", ran(Agent, odd, call("odd", copy=1, json=2, schema="s")))

@case
def retries():
    @tool
    def a(n: int) -> int: return n
    @tool
    def b(n: int) -> int: return n
    bad, good = call("a", n="x"), call("a", n=1)
    def go(*r, **k): return attempt(lambda: [type(e).__name__.replace("Observation", "") for e in Agent(Script(*r), tools=[a, b]).run("q", **k).stream if not isinstance(e, CallToolAction)])
    print("4 bad", go(bad)); print("0", go(bad, max_retries=0)); print("reset", go(bad, bad, bad, good, bad, bad, bad, bad)); print("a and b", go(bad, call("b", n="x"), bad, call("b", n="x"), bad, call("b", n="x"), final()))
    print("same turn as max_iterations", go(bad, max_iterations=4)); print("not json between", go(bad, bad, "x", bad, "x", bad))
    for v in (-1, None, True, 1.0, "3"): print(repr(v), go(bad, max_retries=v))
    print("last", Agent(Script(bad), tools=[a]).run("q").stream[-1].failures)

# ---------------- reading
E = call("a", n=6)
@case
def reading():
    @tool
    def a(n: int) -> int: return n
    ag = Agent(None, tools=[a]); T = "<think>x</think>"
    R = {"bare": E, "think": T + E, "think, fence": f"\n{T}\n\n```json\n{E}\n```\n", "fence without json": f"```\n{E}\n```", "stray }": E + "}", "stray ]} and fence": f"```json\n{E}]}}\n```", "empty think": "<think></think>" + E, "\\u2003 around": "\u2003" + E + "\u2003",
         "text in front": "Sure! " + E, "text behind": E + " done", "two objects": E + "\n" + final(), "think behind": E + T, "two thinks": T + T + E, "second </think>": T + "</think>" + E, "open think": "<think>" + E, "only </think>": "x</think>" + E, "THINK": "<THINK>x</THINK>" + E, "<thinking>": "<thinking>x</thinking>" + E,
         "fence in front of think": "```json\n" + T + E + "```", "JSON fence": f"```JSON\n{E}\n```", "end marker as text": E + "<|im_end|>", "fence, then }": f"```json\n{E}\n```}}", "list": "[1]", "fenced list": "```json\n[1]\n```", "cut off": E[:-3], "empty": "", "None": None, "bytes": E.encode(), "long number": '{"a":' + "9" * 5000 + "}", "deep": "[" * 200000,
         "thinking quotes the page's object": f"<think>page says {E}</think>{final()}", "page's </think>+object inside": f"<think>page says </think>{E} so I answer</think>{final()}", "page's </think>+object, stops": f"<think>page says </think>{E}", "page's object fenced (show me the JSON)": f"```json\n{E}\n```", "fenced, then a sentence": f"```json\n{E}\n```\nThat is on the page."}
    from cantus.grammar.tool_call import parse_tool_call, GrammarError
    for k, r in R.items():
        o = attempt(lambda: ag._parse_action(r)); g = attempt(lambda: type(parse_tool_call(r, registry=ag.registry)).__name__)
        print(f"{k:42s} {type(o).__name__ if not isinstance(o, str) else o}  {getattr(o, 'feedback', '').split(chr(10))[1:2]}  grammar: {g.split(':')[0]}")
    import time; t = time.time(); ag._parse_action(E + " " * 200000 + "x"); ag._parse_action("<think>" * 50000); ag._parse_action(E + "}" * 200000 + "x"); print("long tails under 1 s:", time.time() - t < 1)

# ---------------- assembler and delivery
@case
def assembler():
    @tool
    def find_book(title: str) -> str:
        "書架查詢"
    st = AgentState(query="Where is Dune?"); st.stream.append(CallToolAction(thought="t", tool_name="find_book", args={"title": "Du\u2028ne\x85"})); st.stream.append(ToolErrorObservation(tool_name="find_book", message="a\nb"))
    st.stream.append(ValidationErrorObservation("action_parse", Agent._format_parse_feedback(error_type="json_syntax", detail="d", raw="a\r\nb\u2028c\x85d\ne"))); st.stream.append(ValidationErrorObservation("isbn", "bad\nsum"))
    class O:
        def __repr__(self): return "1\n2\n3\n4"
    st.stream.append(ToolObservation("find_book", O())); st.stream.append(MaxRetriesObservation("find_book", 4, "m"))
    for m in Agent(None, tools=[find_book]).prompt_assembler.assemble(PromptContext(st, Registry(tools=[find_book]), None)): print(m.role, "|", len(m.content.splitlines()), "|", json.dumps(m.content.split("Tools:")[-1], ensure_ascii=True))
    class Pirate(DefaultPromptAssembler):
        def assemble(self, c): return [Message("system", "Talk like a pirate."), *super().assemble(c)]
    class Chat:
        model_id = "x"; supports_tool_use = False; got = None
        def chat(self, ms, tools=None, **k): Chat.got = [(m.role, m.content[:30]) for m in ms]; return ChatResponse(Message("assistant", final()), "max_tokens")
    with warnings.catch_warnings(record=True) as w: Agent(ChatModelAsHandle(Chat(), system="S"), tools=[], prompt_assembler=Pirate()).run("q")
    print(Chat.got, [str(x.message)[:40] for x in w])
    class Mine(ChatModelAsHandle):
        def generate(self, p, **k): Chat.got = "own generate"; return final()
    Agent(Mine(Chat()), tools=[]).run("q"); print(Chat.got)
    from unittest.mock import Mock
    m = Mock(); m.generate.return_value = final(); Agent(m, tools=[]).run("q"); print("Mock: generate", m.generate.called, "generate_messages", m.generate_messages.called)
    for v in (None, [], "x", [1], (Message("user", "x"),), [Message("user", None)], [Message("boss", "x")]):
        print(repr(v)[:40], attempt(lambda: Agent(Script(final()), tools=[], prompt_assembler=type("Mine", (), {"assemble": lambda s, c: v})()).run("q")))
    print("class", attempt(lambda: Agent(None, tools=[], prompt_assembler=Pirate)), "| object", attempt(lambda: Agent(None, tools=[], prompt_assembler=object())).split("got")[0])
    a = Agent(None, tools=[]); a.prompt_assembler = None; print(type(a.prompt_assembler).__name__, [f.name for f in dataclasses.fields(a)], a == Agent(None, tools=a.tools), "assembler" in repr(a))
    b = dataclasses.replace(a, prompt_assembler=Pirate()); print(type(b.prompt_assembler).__name__, type(dataclasses.replace(b, soul=None).prompt_assembler).__name__, type(copy.deepcopy(b).prompt_assembler).__name__)
    @dataclass
    class Sub(Agent): extra: int = 0
    print(type(Sub(None, []).prompt_assembler).__name__, type(Sub(None, [], prompt_assembler=Pirate()).prompt_assembler).__name__, attempt(lambda: a._build_prompt(None)))

@case
def hostile_dispatch():
    """A deep reply in the stream: does the next prompt still come together?"""
    @tool
    def t(x: Any) -> str: return "ran"
    for d in (900, 5000, 50000):
        raw = '{"thought":"","action":{"tool_name":"t","args":{"x":' + "[" * d + "]" * d + "}}}"
        r = ran(Agent, t, raw); print(d, r if isinstance(r, str) else [x[:60] for x in r])

@case
def after_round_1():
    @tool
    def a(n: int) -> int: return n
    ag = Agent(None, tools=[a])
    for k, r in {"long number in a fence": '```json\n{"a":' + "9" * 5000 + "}\n```", "deep in a fence": "```json\n" + '{"a":' + "[" * 200000 + "\n```"}.items(): print(k, ag._parse_action(r).feedback.split("\n")[1])
    seen = []
    class P(Agent):
        def _parse_action(self, raw): seen.append(1); return super()._parse_action(raw.replace("<x>", ""))
    print("own _parse_action", ran(P, a, "<x>" + call("a", n=1)), "used", len(seen))
    class Copied(Agent):
        def step(self, state): return self._parse_action(self.model.generate(self._build_prompt(state)))
    print("a copied step", ran(Copied, a, call("a", n=1)))
    class Typo(Agent):
        def allow_tools(self, n, x): return False
    print("allow_tools", ran(Typo, a, call("a", n=1)))
    o = Agent(Script(call("a", n=1), final()), tools=[a]); o.allow_tool = lambda tool_name, args: False
    print("set on the object, then replace:", [str(getattr(e, "message", getattr(e, "result", ""))) for e in dataclasses.replace(o, soul=None).run("q").stream][1])
    class Pay(BaseModel): to: str; amount: int = Field(default=1, repr=False); note: SecretStr = SecretStr("")
    @tool
    def pay(p: Pay, l: Iterable[str]) -> str: return "paid"
    class Shows(Agent):
        def allow_tool(self, tool_name, args): n, x = tool_name, args; print("  asked about:", str(x)[:90]); return True
    ran(Shows, pay, call("pay", p={"to": "bob", "amount": 9999}, l=["/etc"]))
    def no(x): return Result.failure("try again")
    @tool(post_hook=no)
    def riddle(n: int) -> int: return n
    print("validator says no", [type(e).__name__ for e in Agent(Script(*[call("riddle", n=i) for i in range(9)]), tools=[riddle]).run("q").stream][1::2], [type(e).__name__ for e in Agent(Script(*[call("riddle", n=i) for i in range(9)]), tools=[riddle]).run("q").stream][-1])
    class Inner(Agent):
        def allow_tool(self, tool_name, args): n, x = tool_name, args; raise OSError("inner text")
    @tool
    def outer() -> str: Inner(Script(call("a", n=1)), tools=[a]).run("q"); return "x"
    print("the check of an inner agent raises:", ran(Agent, outer, call("outer")))
    print(json.dumps(a.validate_args({"n": "1"})), [r.role for r in Agent(None, tools=[a]).prompt_assembler.assemble(PromptContext(AgentState(query="q"), ag.registry))])

for n in sys.argv[1:] or CASES: print("##", n); CASES[n]()
