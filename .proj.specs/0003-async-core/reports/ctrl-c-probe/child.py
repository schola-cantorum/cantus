# ruff: noqa
"""child.py <design> <case> <log>: one case of the Ctrl-C criterion. Writes a line with the time for each thing that happens."""
import asyncio, os, signal, sys, threading, time
design, case, log = sys.argv[1:4]
if sys.platform == "win32":
    import ctypes
    ctypes.windll.kernel32.SetConsoleCtrlHandler(None, False)   # a new process group starts with Ctrl-C off
signal.signal(signal.SIGINT, signal.default_int_handler)
f = open(log, "a", buffering=1)
def note(what): f.write(f"{time.time():.3f} {what}\n")
if design == "to_thread":
    os.environ["RUN_MODE"] = "thread"; import design_to_thread as R
elif design == "caller":
    import design_caller as R
def tool(seconds=10):
    note("BEGAN")
    for _ in range(int(seconds * 10)):
        time.sleep(0.1); note("step")
    note("TOOL DONE"); return "x"
async def tidy():
    note("BEGAN")
    try: await asyncio.sleep(10)
    finally: await asyncio.sleep(1.5); note("CLEANED UP")
async def blocks(): note("BEGAN"); time.sleep(60)
async def steps():
    note("BEGAN")
    for _ in range(100): await R.blocking(lambda: (time.sleep(0.1), note("step")))
if design == "0.7.3":
    import json, cantus; from cantus import Agent, tool as T
    class Model:
        n = 0
        def generate(self, p, **k):
            self.n += 1
            return json.dumps({"thought": "", "action": {"tool_name": "slow", "args": {}} if self.n == 1 else {"final_answer": "x"}})
    @T
    def slow() -> str:
        "Slow."
        return tool()
    note(f"cantus {cantus.__file__.replace(os.sep, '/').rsplit('/site-packages/')[-1]}")
    go = lambda: Agent(Model(), [slow]).run("q")
else:
    run, B = R.run_sync, R.blocking
    go = {"tool": lambda: run(lambda: B(tool)), "async": lambda: run(tidy), "blocks": lambda: run(blocks), "twice": lambda: run(blocks),
          "inner": lambda: run(lambda: B(lambda: run(steps))), "under_asyncio_run": None}[case]
    if case == "under_asyncio_run":
        async def m(): return run(lambda: B(tool, 2))
        go = lambda: asyncio.run(m())
try: go(); note("RETURNED")
except BaseException as e: note(f"RAISED {type(e).__name__}")
if case != "tool" and design != "0.7.3":
    note(f"NEXT RUN {run(lambda: asyncio.sleep(0, 'ok'))}"); time.sleep(1); note("ONE SECOND LATER")
note("END OF MAIN CODE")
