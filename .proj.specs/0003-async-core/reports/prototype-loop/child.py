# ruff: noqa
"""One scenario in a plain script: child.py <name>. Prints what it saw."""
import asyncio, contextvars, os, signal, sys, threading, time
import runner
# a job of a shell script starts with SIGINT ignored; undo that
signal.signal(signal.SIGINT, signal.default_int_handler)
T0=time.monotonic()
def say(*a): print(f"{time.monotonic()-T0:5.2f}", *a, flush=True)
def kill_after(s): threading.Timer(s, lambda: os.kill(os.getpid(), signal.SIGINT)).start()
name=sys.argv[1]
v=contextvars.ContextVar("v", default="unset")
steps=[]
async def model_steps(n=20, d=0.2):
    for i in range(n):
        await runner.blocking(time.sleep, d); steps.append(i)
    return "finished"
def interrupted(f):
    kill_after(1.0)
    try: say("returned", f())
    except BaseException as e: say("raised", type(e).__name__)
    n=len(steps); time.sleep(1.0); say("steps then / 1 s later:", n, len(steps))
if name=="plain":
    async def c(): v.set("inside"); return v.get(), threading.current_thread().name
    v.set("outside"); say(runner.run_sync(c), "caller still sees", v.get())
    async def seen(): return v.get(), await runner.blocking(v.get)
    say("context in the run and in sync work:", runner.run_sync(seen))
    t=time.perf_counter(); [runner.run_sync(seen) for _ in range(500)]; say(f"per call {(time.perf_counter()-t)/500*1000:.2f} ms, threads {threading.active_count()}")
elif name=="error":
    async def c(): raise ValueError("boom")
    try: runner.run_sync(c)
    except ValueError as e: say("ValueError", e)
elif name=="inner_cancel":
    async def c(): raise asyncio.CancelledError
    try: runner.run_sync(c)
    except BaseException as e: say(type(e).__mro__[1].__name__, type(e).__name__, "cause", type(e.__cause__).__name__)
elif name=="reentrant":
    async def c():
        async def x(): return 1
        return runner.run_sync(x)
    try: runner.run_sync(c)
    except RuntimeError as e: say("RuntimeError:", e)
elif name=="running_loop":
    async def m():
        async def c(): return threading.current_thread().name
        return runner.run_sync(c)
    say(asyncio.run(m()))
elif name=="nested_in_tool":
    async def deep(n):
        if n==0: return "bottom"
        return await runner.blocking(lambda: runner.run_sync(lambda: deep(n-1)))
    for n in (3, 20):
        say("depth", n, "->", runner.run_sync(lambda: asyncio.wait_for(deep(n), 4)) if n==3 else "")
    signal.signal(signal.SIGALRM, lambda *a: (say("depth 20 HANGS, workers", os.cpu_count()+4), os._exit(3))); signal.alarm(5)
    say("depth 20 ->", runner.run_sync(lambda: deep(20)))
elif name=="int_steps": interrupted(lambda: runner.run_sync(model_steps))
elif name=="int_in_asyncio_run":
    async def m(): return runner.run_sync(model_steps)
    interrupted(lambda: asyncio.run(m()))
elif name=="int_async_wait":
    async def c():
        try: await asyncio.sleep(6)
        finally: say("async work cleaned up")
    interrupted(lambda: runner.run_sync(c))
elif name=="int_nested":
    interrupted(lambda: runner.run_sync(lambda: runner.blocking(lambda: runner.run_sync(model_steps))))
elif name=="int_long_tool_exit":
    def tool():
        for _ in range(4): time.sleep(1); print("   tool still working", flush=True)
    kill_after(1.0)
    async def c(): await runner.blocking(tool)
    try: runner.run_sync(c)
    except KeyboardInterrupt: say("KeyboardInterrupt, script ends here")
elif name=="fork":
    async def c(): return "ok"
    runner.run_sync(c); pid=os.fork()
    if pid==0:
        signal.alarm(4); say("child:", runner.run_sync(c)); os._exit(0)
    say("child status", os.waitpid(pid,0)[1])
elif name=="sqlite":
    import sqlite3; from cantus import tool; from agentp import *
    db=sqlite3.connect(":memory:"); db.execute("create table t(x)"); db.execute("insert into t values (7)")
    @tool
    def read() -> int:
        "Read."
        return db.execute("select x from t").fetchone()[0]
    st=ProtoAgent(Script(call("read"),final("x")),[read]).run("q"); say(st.stream[1])
