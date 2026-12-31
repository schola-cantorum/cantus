# ruff: noqa
import os,signal,threading,time
from cantus import tool; from cantus.core.agent import Agent; from agentp import Script,call,final
signal.signal(signal.SIGINT, signal.default_int_handler); n=[]
@tool
def slow()->str:
    "Slow."
    for i in range(20): time.sleep(.1); n.append(i)
    return "x"
threading.Timer(1,lambda:os.kill(os.getpid(),signal.SIGINT)).start(); t=time.monotonic()
try: Agent(Script(call("slow"),final("x")),[slow]).run("q")
except BaseException as e: print("today's Agent.run raised",type(e).__name__,f"after {time.monotonic()-t:.1f} s")
a=len(n); time.sleep(.5); print("Tool went on by",len(n)-a)
