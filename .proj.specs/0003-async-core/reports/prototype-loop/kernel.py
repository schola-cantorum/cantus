# ruff: noqa
"""One real ipykernel, driven by jupyter_client through nbclient's client: kernel.py <mode> <nest 0|1>"""
import os, sys, threading, time, queue
from jupyter_client.manager import start_new_kernel
mode, nest = sys.argv[1], sys.argv[2]=="1"
km,kc=start_new_kernel(kernel_name="python3",env=dict(os.environ,RUN_MODE=mode))
def cell(code, interrupt=None, answer="typed"):
    out=[]; mid=kc.execute(code,allow_stdin=True); t=time.monotonic()
    if interrupt: threading.Timer(interrupt,km.interrupt_kernel).start()
    while True:
        try:
            r=kc.get_stdin_msg(timeout=0.02)
            if r["msg_type"]=="input_request": out.append("[asked]"); kc.input(answer)
        except queue.Empty: pass
        try: m=kc.get_iopub_msg(timeout=0.1)
        except queue.Empty:
            if time.monotonic()-t>12: out.append("[CELL TIMEOUT]"); km.interrupt_kernel(); time.sleep(1); return out
            continue
        c,mine=m["content"],m["parent_header"].get("msg_id")==mid
        tag="" if mine else "(OTHER CELL)"
        if m["msg_type"]=="stream": out.append(tag+c["text"].strip())
        elif m["msg_type"]=="execute_result": out.append(tag+c["data"]["text/plain"])
        elif m["msg_type"]=="error": out.append(tag+c["ename"]+": "+c["evalue"][:110])
        elif m["msg_type"]=="status" and c["execution_state"]=="idle" and mine:
            return out+[f"[{time.monotonic()-t:.1f} s]"]
def show(n,o): print(f"{n:34s}"," | ".join(x for x in o if x),flush=True)
try:
    show("setup",cell(("import nest_asyncio; nest_asyncio.apply()\n" if nest else "")+'''
import asyncio, sqlite3, time, threading, runner
from cantus import tool
from agentp import *
db=sqlite3.connect(":memory:"); db.execute("create table t(x)"); db.execute("insert into t values (7)")
@tool
def read()->int:
    "Read."
    return db.execute("select x from t").fetchone()[0]
@tool
def ask()->str:
    "Ask."
    return input("name? ")
@tool
def loud()->str:
    "Print."
    print("printed in the Tool"); return "ok"
n=[]
@tool
def slow()->str:
    "Slow."
    for i in range(25): time.sleep(0.1); n.append(i)
    return "done"
A=lambda t,k=1: ProtoAgent(Script(*[call(t)]*k,final("x")),[read,ask,loud,slow])
'''))
    show("bare asyncio.run",cell("async def c(): return 1\nasyncio.run(c())"))
    show("run(), prints (cell 1)",cell("A('loud').run('q').stream[-1].answer"))
    show("run(), prints (cell 2)",cell("A('loud').run('q').stream[-1].answer"))
    show("run(), sqlite3 Tool",cell("A('read').run('q').stream[1]"))
    show("await arun(), sqlite3 Tool",cell("(await A('read').arun('q')).stream[1]"))
    show("run(), input() Tool",cell("A('ask').run('q').stream[1]"))
    show("run(), interrupted in slow Tool",cell("A('slow',9).run('q')",interrupt=1.0))
    show("  the Tool, 0.5 s later",cell("a=len(n); time.sleep(0.5); print('went on by',len(n)-a)"))
    show("await arun(), interrupted",cell("await A('slow',9).arun('q')",interrupt=1.0))
    show("run() again afterwards",cell("time.sleep(2); A('loud').run('q').stream[-1].answer"))
finally: kc.stop_channels(); km.shutdown_kernel(now=True)
