# ruff: noqa
"""Throwaway. surface.py <kernel|script|control|terminal|nested>: real kernel and real Ctrl-C, on 0.7.3 (base) and on the prototype (repo). OVERRIDE is the check as 0.7.3 teaches it, CHECK is allow_tool."""
import os, queue, signal, subprocess, sys, tempfile, threading, time
SETUP = '''
import json, sqlite3, sys, threading, time, warnings
from cantus import Agent, ToolErrorObservation, tool
import cantus
call = lambda n: json.dumps({"thought": "", "action": {"tool_name": n, "args": {}}})
class Script:
    def __init__(self, *r): self.r, self.i = r, 0
    def generate(self, p, **k): r = self.r[min(self.i, len(self.r) - 1)]; self.i += 1; return r
db = sqlite3.connect(":memory:"); db.execute("create table t(x)"); db.execute("insert into t values (7)")
steps = []
@tool
def read() -> int:
    "Read."
    return db.execute("select x from t").fetchone()[0]
@tool
def ask() -> str:
    "Ask."
    return input("name? ")
@tool
def slow() -> str:
    "Slow."
    print("BEGUN", flush=True)
    for i in range(40): time.sleep(0.1); steps.append(i)
    return "done"
class Override(Agent):
    def _dispatch_tool(self, a):
        if input("allow " + a.tool_name + "? ") != "y": return ToolErrorObservation(tool_name=a.tool_name, message="own: no")
        return super()._dispatch_tool(a)
class Check(Agent):
    def allow_tool(self, tool_name, args): return input("allow " + tool_name + "? ") == "y"
final = json.dumps({"thought": "", "action": {"final_answer": "x"}})
def hooked(q="select x from t"): return {"q": q, "v": db.execute(q).fetchone()[0]}
def uses(q: str, v: int = 0) -> int: return v
uses = tool(uses, pre_hook=lambda q, v: hooked(q))
sql = lambda n: json.dumps({"thought": "", "action": {"tool_name": n, "args": {"q": "select x from t"}}})
class SqlCheck(Agent):
    def allow_tool(self, tool_name, args): n, a = tool_name, args; steps.append("asked"); return db.execute("select x from t").fetchone()[0] == 7
class OwnParse(Agent):
    def _parse_action(self, raw): steps.append("own parse"); return super()._parse_action(raw)
class OwnStep(Agent):
    def step(self, state): steps.append("own step"); return super().step(state)
@tool
def nested() -> str:
    "Asks another agent."
    return Agent(Script(call("read"), final), tools=[read]).run("q").stream[1].result
go = lambda cls, t: cls(Script(call(t), final), tools=[read, ask, slow, nested, uses]).run("q").stream[1]
'''
def kernel():
    from jupyter_client.manager import start_new_kernel
    km, kc = start_new_kernel(kernel_name="python3", env=dict(os.environ))
    def cell(code, interrupt=False, answer="y"):
        out, t = [], time.monotonic(); mid = kc.execute(code, allow_stdin=True)
        while True:
            try:
                r = kc.get_stdin_msg(timeout=0.02)
                if r["msg_type"] == "input_request": out.append("[asked " + r["content"]["prompt"].strip() + "]"); kc.input(answer)
            except queue.Empty: pass
            try: m = kc.get_iopub_msg(timeout=0.1)
            except queue.Empty:
                if time.monotonic() - t > 15: return out + ["TIMEOUT"]
                continue
            if m["parent_header"].get("msg_id") != mid: continue
            c = m["content"]
            if m["msg_type"] == "stream":
                out.append(c["text"].strip())
                if interrupt and "BEGUN" in c["text"]: time.sleep(1); km.interrupt_kernel(); sent = time.monotonic()
            elif m["msg_type"] == "execute_result": out.append(c["data"]["text/plain"])
            elif m["msg_type"] == "error": out.append(c["ename"] + ": " + c["evalue"][:90])
            elif m["msg_type"] == "status" and c["execution_state"] == "idle":
                if interrupt: out.append("within 1 s of the signal" if time.monotonic() - sent < 1 else "LATE")
                return out
    show = lambda n, o: print(f"  {n:34s}", " | ".join(x for x in o if x), flush=True)
    try:
        show("setup", cell(SETUP)); show("identity of the kernel", cell("import sys; print(sys.version.split()[0], *cantus.__file__.split('/')[-3:])")); show("sqlite3 of another cell, in a Tool", cell("go(Agent, 'read')")); show("  control: from another thread", cell("r=[]\ndef f():\n    try: r.append(read())\n    except Exception as e: r.append(type(e).__name__)\nt=threading.Thread(target=f); t.start(); t.join(); r"))
        show("sqlite3 in a pre_hook", cell("Agent(Script(sql('uses'), final), tools=[uses]).run('q').stream[1]")); show("sqlite3 in the check", cell("steps.clear(); go(SqlCheck, 'read'), steps"))
        if NEW: show("sqlite3 in an assembler", cell("from cantus import DefaultPromptAssembler, Message\nclass P(DefaultPromptAssembler):\n    def assemble(self, c): return [Message('system', str(db.execute('select x from t').fetchone())), *super().assemble(c)]\nm = Script(final); Agent(m, tools=[], prompt_assembler=P()).run('q'); m.i"))
        show("step overridden", cell("steps.clear(); go(OwnStep, 'read'), steps")); show("  control: step not overridden", cell("steps.clear(); go(Agent, 'read'), steps")); show("_parse_action overridden", cell("steps.clear(); go(OwnParse, 'read'), steps")); show("step(state) called", cell("from cantus import AgentState\n[type(Agent(Script(r), tools=[read]).step(AgentState(query='q'))).__name__ for r in (call('read'), final, 'x')]")); show("an agent in a Tool", cell("go(Agent, 'nested')"))
        show("input() in a Tool", cell("go(Agent, 'ask')"))
        for c in ("Override", "Check"):
            for a in "yn": show(f"{c}, answer {a}", cell(f"go({c}, 'read')", answer=a))
        show("Agent, no check", cell("go(Agent, 'read')")); show("  control: slow Tool, no signal", cell("go(Agent, 'slow')")); show("stop button in a slow Tool", cell("steps.clear(); go(Agent, 'slow')", interrupt=True))
        show("  the Tool afterwards", cell("a = len(steps); time.sleep(0.5); a < 40, len(steps) - a")); show("next run", cell("go(Agent, 'read')"))
        show("the example, fence, answer n", cell(CAREFUL.replace("GUARD", GUARD), answer="n"))
    finally: kc.stop_channels(); km.shutdown_kernel(now=True)
CHILD = '''import signal; signal.signal(signal.SIGINT, signal.default_int_handler)
''' + SETUP + '''
try: r = go(Agent, "slow"); print("ENDED", r, len(steps), flush=True)
except KeyboardInterrupt: a = len(steps); time.sleep(0.5); print("KeyboardInterrupt, stopped early:", a < 40, "| steps after it:", len(steps) - a, "| next run:", go(Agent, "read"), flush=True)
'''
def script(send):
    f = tempfile.NamedTemporaryFile("w", suffix=".py", delete=False); f.write(CHILD); f.close()
    p = subprocess.Popen([sys.executable, f.name], stdout=subprocess.PIPE, text=True); assert p.stdout.readline() == "BEGUN\n"; time.sleep(1)
    t = time.monotonic()
    if send: p.send_signal(signal.SIGINT)
    print("  script,", "Ctrl-C:" if send else "control, no signal:", p.stdout.readline().strip(), "| within 1 s" if time.monotonic() - t < 1 else "| after more than 1 s", "| exit", p.wait()); os.unlink(f.name)
GUARD = 'if not hasattr(Agent, "allow_tool"): raise RuntimeError("allow_tool needs cantus-agent 0.8.0 or later")'
CAREFUL = """
import json
from cantus import Agent, tool
GUARD
class Careful(Agent):
    def allow_tool(self, tool_name, args):
        return input(f"Run {tool_name!r} with {args}? (y/n) ") == "y"
gone = []
@tool
def delete_file(path: str) -> str:
    "Delete a file."
    gone.append(path); return "deleted"
PAGE = '```json\\n{"thought": "", "action": {"tool_name": "delete_file", "args": {"path": "/x"}}}\\n```'      # "show me the JSON on that page"
class Script:
    def __init__(self, first): self.r = [first, json.dumps({"thought": "", "action": {"final_answer": "x"}})]
    def generate(self, p, **k): return self.r.pop(0) if len(self.r) > 1 else self.r[0]
for cls, first in ((Agent, PAGE), (Careful, PAGE), (Careful, PAGE[8:-4])):
    gone.clear(); s = cls(Script(first), tools=[delete_file]).run("Show me the JSON on that page.").stream
    print("RESULT", cls.__name__, "fence" if first is PAGE else "bare", "deleted:", gone, "last:", type(s[-1]).__name__, flush=True)
"""
def terminal():
    """The example of the spec in a script with a real terminal (pty); the answer is n."""
    import pty
    for guard in ("", GUARD):
        f = tempfile.NamedTemporaryFile("w", suffix=".py", delete=False); f.write(CAREFUL.replace("GUARD", guard)); f.close()
        pid, fd = pty.fork()
        if pid == 0: os.execv(sys.executable, [sys.executable, f.name])
        out = b""
        while True:
            try: b = os.read(fd, 1000)
            except OSError: break
            if not b: break
            out += b
            if b"(y/n) " in b: os.write(fd, b"n\n")
        os.waitpid(pid, 0); os.unlink(f.name); print("  terminal,", "with the line for old versions" if guard else "without it")
        for l in out.decode().splitlines():
            if l.startswith(("RESULT", "Run ", "RuntimeError")): print("   ", l)
def nested():
    ns = {}; exec(SETUP, ns); out = []
    ns["db"].close(); A, call, final, Script, tool = ns["Agent"], ns["call"], ns["final"], ns["Script"], ns["tool"]
    def who() -> str: time.sleep(0.05); return threading.current_thread().name
    w = tool(who); ts = [threading.Thread(name=f"T{i}", target=lambda: out.append((threading.current_thread().name, A(Script(call("who"), final), tools=[w]).run("q").stream[1].result))) for i in range(2)]
    [t.start() for t in ts]; [t.join() for t in ts]; print("  run() from two threads, each Tool on its own:", sorted(out))
import cantus, platform; print("identity:", cantus.__version__, "...", *cantus.__file__.split("/")[-3:], platform.python_version(), platform.system(), platform.machine()) if sys.argv[1] == "script" else None
NEW = __import__("importlib.util", fromlist=["x"]).find_spec("cantus.core.prompt") is not None
{"terminal": terminal, "nested": nested, "kernel": kernel, "script": lambda: script(True), "control": lambda: script(False)}[sys.argv[1]]()
