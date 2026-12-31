# ruff: noqa
import asyncio, os, signal, sys, threading, time
import runner4 as R
signal.signal(signal.SIGINT, signal.default_int_handler)
T0=time.monotonic(); name=sys.argv[1]; B=R.blocking; run=R.run_sync; log=[]
def say(*a): print(f"{time.monotonic()-T0:5.2f}", *a, flush=True)
def after(s,n=1,gap=.5): [threading.Timer(s+i*gap, lambda: os.kill(os.getpid(),signal.SIGINT)).start() for i in range(n)]
threading.Timer(9, lambda: (say("HANGS"), os._exit(3))).__class__; w=threading.Timer(9, lambda: (say("HANGS"), os._exit(3))); w.daemon=True; w.start()
def tool(d=.1,n=30,tag="tool"):
    for i in range(n): time.sleep(d); log.append(tag)
    return "done"
ok=lambda: asyncio.sleep(0,"ok"); me=lambda: threading.current_thread().name
def tried(f):
    try: say("returned", f())
    except BaseException as e: say("raised", type(e).__name__, str(e)[:70], "| cause:", type(e.__cause__).__name__)
def later(): n=len(log); time.sleep(1); say("log grew in 1 s by", len(log)-n); say("next run():", run(ok))
if name=="ctrl_c_tool": after(.5); tried(lambda: run(lambda: B(tool))); later()
elif name=="ctrl_c_twice_blocked":
    async def c(): time.sleep(60)
    after(.5,2); tried(lambda: run(c)); say("next run():", run(ok))
elif name=="ctrl_c_asyncio_run": 
    async def m(): return run(lambda: B(tool,.1,10))
    after(.5); tried(lambda: asyncio.run(m())); later()
elif name=="swallows_cancel":
    async def c():
        try: await asyncio.sleep(30)
        except asyncio.CancelledError: await asyncio.sleep(3); log.append("cleaned")
        for i in range(3): await B(tool,.1,1,"STEP")
    after(.5); tried(lambda: run(c)); time.sleep(4); say(log)
elif name=="inner_run_in_thread":
    async def inner():
        for i in range(30): await B(tool,.1,1)
    after(.5); tried(lambda: run(lambda: asyncio.to_thread(run, inner))); later()
elif name=="cancel_arun_with_inner_run":
    async def inner():
        for i in range(30): await B(tool,.1,1)
    async def m():
        t=asyncio.create_task(R.arun(lambda: B(run,inner))); await asyncio.sleep(.5); t.cancel()
        try: await t
        except asyncio.CancelledError: say("CancelledError")
        n=len(log); await asyncio.sleep(1); say("inner went on by", len(log)-n)
    asyncio.run(m())
elif name=="tool_asyncio_run_arun": say("Tool with asyncio.run(arun()):", run(lambda: B(lambda: asyncio.run(R.arun(lambda: B(me))))))
elif name=="nested_arun_on_loop": say("arun() awaited in an async Tool:", run(lambda: R.arun(lambda: B(me))))
elif name=="exit_async":
    async def c(): sys.exit(3)
    tried(lambda: run(c)); say("next run():", run(ok))
elif name=="exit_own_task":
    async def c(): asyncio.create_task(c2()); await asyncio.sleep(1); return "went on"
    async def c2(): sys.exit(4)
    tried(lambda: run(c)); say("next run():", run(ok))
elif name=="exit_other_run":
    out=[]
    def other():
        try: out.append(run(lambda: asyncio.sleep(1,"finished")))
        except BaseException as e: out.append(type(e).__name__)
    t=threading.Thread(target=other); t.start(); time.sleep(.2)
    async def c(): sys.exit(3)
    tried(lambda: run(c)); t.join(); say("a run() in another thread:", out)
elif name=="exit_sync": tried(lambda: run(lambda: B(sys.exit,3))); say("next run():", run(ok))
elif name=="exit_arun_sync": tried(lambda: asyncio.run(R.arun(lambda: B(sys.exit,3))))
elif name=="stopiter":
    say("sync:", run(lambda: R.outcome(lambda: next(iter([])))))
    tried(lambda: run(lambda: B(lambda: next(iter([])))))
elif name=="deep":
    async def d(n): return me() if n==0 else await B(lambda: run(lambda: d(n-1)))
    say("20 deep, run:", run(lambda: d(20))); say("20 deep, arun:", asyncio.run(R.arun(lambda: d(20))))
elif name=="fork":
    run(ok); p=os.fork()
    if p==0: say("child", run(ok)); os._exit(0)
    os.waitpid(p,0)
elif name=="cost":
    t=time.perf_counter(); [run(lambda: B(me)) for _ in range(500)]; say(f"{(time.perf_counter()-t)*2:.2f} ms per run() with one call, threads {threading.active_count()}")
elif name=="early_ctrl_c":
    bad=n=0; T=time.monotonic(); import random; ran=[]
    async def c(): await asyncio.sleep(.004); ran.append(1)
    while time.monotonic()-T<6:
        n+=1; ran.clear(); d=random.random()*.0008
        s=threading.Thread(target=lambda: (time.sleep(d), os.kill(os.getpid(),signal.SIGINT)))
        got=False
        try: s.start(); run(c)
        except KeyboardInterrupt: got=True
        try: s.join(); time.sleep(.006)
        except KeyboardInterrupt: s.join(); got=got
        bad+= got and bool(ran)
    say(f"{n} interrupts near the start, {bad} times the work still ran to its end after KeyboardInterrupt"); say("next run():", run(ok))
