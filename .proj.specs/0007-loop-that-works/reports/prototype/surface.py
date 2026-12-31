# ruff: noqa
"""Throwaway. surface.py <kernel|script|control>: real kernel and real Ctrl-C, on 0.7.3 (base) and on the prototype (repo). OVERRIDE is the check as 0.7.3 teaches it, CHECK is allow_tool."""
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
go = lambda cls, t: cls(Script(call(t), final), tools=[read, ask, slow]).run("q").stream[1]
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
        show("setup", cell(SETUP)); show("sqlite3 of another cell, in a Tool", cell("go(Agent, 'read')")); show("  control: from another thread", cell("r=[]\ndef f():\n    try: r.append(read())\n    except Exception as e: r.append(type(e).__name__)\nt=threading.Thread(target=f); t.start(); t.join(); r"))
        show("input() in a Tool", cell("go(Agent, 'ask')"))
        for c in ("Override", "Check"):
            for a in "yn": show(f"{c}, answer {a}", cell(f"go({c}, 'read')", answer=a))
        show("Agent, no check", cell("go(Agent, 'read')")); show("  control: slow Tool, no signal", cell("go(Agent, 'slow')")); show("stop button in a slow Tool", cell("steps.clear(); go(Agent, 'slow')", interrupt=True))
        show("  the Tool afterwards", cell("a = len(steps); time.sleep(0.5); a < 40, len(steps) - a")); show("next run", cell("go(Agent, 'read')"))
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
{"kernel": kernel, "script": lambda: script(True), "control": lambda: script(False)}[sys.argv[1]]()
