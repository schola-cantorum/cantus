# ruff: noqa
"""What the caller-thread design brings with it: child2.py <name>, RUN_MODE=caller."""
import asyncio, os, signal, sys, threading, time
import runner
signal.signal(signal.SIGINT, signal.default_int_handler)
T0=time.monotonic(); name=sys.argv[1]
def say(*a): print(f"{time.monotonic()-T0:5.2f}", *a, flush=True)
B=runner.blocking; R=runner.run_sync; me=lambda: threading.current_thread().name
signal.signal(signal.SIGALRM, lambda *a: (say("HANGS"), os._exit(3))); signal.alarm(8)
if name=="tool_calls_run":          # a Tool or hook on the caller's thread calls run()
    say("inner work ran on", R(lambda: B(lambda: R(lambda: B(me)))))
elif name=="async_seam_calls_run":  # an async Tool or seam is on the loop
    async def c(): return R(lambda: B(me))
    try: R(c)
    except RuntimeError as e: say("RuntimeError:", e)
elif name=="two_threads":           # two threads of a program call run() at once
    out={}
    async def c():
        r=[]
        for _ in range(5): r.append(await B(lambda: (time.sleep(.1), me())[1]))
        return set(r)
    ts=[threading.Thread(target=lambda n=n: out.__setitem__(n,R(c)),name=n) for n in ("one","two")]
    [t.start() for t in ts]; [t.join() for t in ts]; say("each on its own thread:", out, "(5 x 0.1 s each, side by side)")
elif name=="async_tool":            # an async Tool: which thread, and does it hold up others
    async def slow_async(): await asyncio.sleep(1); return me()
    async def bad(): time.sleep(1); return me()
    for n,f in (("awaits",slow_async),("blocks",bad)):
        t=time.monotonic(); th=threading.Thread(target=lambda: R(f)); th.start(); time.sleep(.1); R(lambda: asyncio.sleep(0)); say(f"async Tool that {n}: another run() waited {time.monotonic()-t-.1:.1f} s"); th.join()
elif name=="gather_two_sync":       # two sync calls at once: one after the other
    async def c(): t=time.monotonic(); await asyncio.gather(B(time.sleep,.5),B(time.sleep,.5)); return time.monotonic()-t
    say(f"two 0.5 s calls together took {R(c):.1f} s")
elif name=="cancel_while_sync":     # async code gives up on a sync Tool under run()
    async def c():
        try: await asyncio.wait_for(B(time.sleep,2),.5)
        except TimeoutError: return "timeout seen by the run"
    say(R(c), "- run() came back only now")
elif name=="arun_pool":             # arun(): 20 deep through run() inside sync Tools
    async def deep(n): return "bottom" if n==0 else await B(lambda: R(lambda: deep(n-1)))
    say("arun, 20 deep:", asyncio.run(deep(20)))
elif name=="arun_cancel":           # arun() in a script, Ctrl-C in a sync Tool
    n=[]
    def tool():
        for i in range(30): time.sleep(.1); n.append(i)
    threading.Timer(1,lambda: os.kill(os.getpid(),signal.SIGINT)).start()
    async def m(): await B(tool)
    try: asyncio.run(m())
    except KeyboardInterrupt: say("KeyboardInterrupt, Tool at step", len(n))
elif name=="arun_side_by_side":     # cantus serve: many arun() on one loop, slow sync Tools
    async def m():
        t=time.monotonic(); await asyncio.gather(*[B(time.sleep,.5) for _ in range(40)]); say(f"40 sync Tools of 0.5 s took {time.monotonic()-t:.1f} s, threads {threading.active_count()}")
    asyncio.run(m())
elif name=="tool_swallows_ctrl_c":  # try/except around everything in a Tool
    def tool():
        try: time.sleep(3)
        except BaseException: return "swallowed"
    threading.Timer(.5,lambda: os.kill(os.getpid(),signal.SIGINT)).start()
    say("run() returned:", R(lambda: B(tool)))
elif name=="system_exit":
    try: R(lambda: B(sys.exit,3))
    except BaseException as e: say("raised", type(e).__name__)
elif name=="async_tool_exits":      # sys.exit() in async code: does the shared loop survive
    async def c(): sys.exit(3)
    try: R(c)
    except BaseException as e: say("raised", type(e).__name__)
    time.sleep(.2); say("loop thread alive:", runner._thread.is_alive()); say("next run():", R(lambda: asyncio.sleep(0, "ok")))
elif name=="ctrl_c_under_asyncio_run_in_tool":
    n=[]
    def tool():
        for i in range(20): time.sleep(.1); n.append(i)
    threading.Timer(.5,lambda: os.kill(os.getpid(),signal.SIGINT)).start()
    async def m(): return R(lambda: B(tool))
    try: asyncio.run(m())
    except BaseException as e: say("raised", type(e).__name__, "Tool at step", len(n), "of 20")
elif name=="own_task_exits":
    async def c():
        async def x(): sys.exit(3)
        asyncio.create_task(x()); await asyncio.sleep(.2); return "run went on"
    say(R(c)); say("next run():", R(lambda: asyncio.sleep(0, "ok")))
elif name=="async_blocks_forever":
    async def c(): time.sleep(60)
    threading.Timer(.5,lambda: os.kill(os.getpid(),signal.SIGINT)).start()
    try: R(c)
    except KeyboardInterrupt: say("KeyboardInterrupt")
    say("next run():", R(lambda: asyncio.sleep(0, "ok")))
elif name=="arun_stuck_tools":      # 13 Tools that never return, a 14th call, then the end of the script
    async def m():
        stuck=[asyncio.create_task(B(time.sleep,3600)) for _ in range(13)]; await asyncio.sleep(.1)
        t=time.monotonic()
        try: say("14th call answered:", await asyncio.wait_for(B(lambda: "ok"),2), f"after {time.monotonic()-t:.2f} s")
        except TimeoutError: say("14th call: no answer in 2 s")
    asyncio.run(m()); say("end of main code")
