# ruff: noqa
"""One lock per model object. Taken and released by the thread that generates; a call from inside a generation of the same model passes."""
import asyncio, contextvars, os, threading, time
import runner2 as R
w=threading.Timer(9, lambda: (print("HANGS",flush=True), os._exit(3))); w.daemon=True; w.start()
_holding=contextvars.ContextVar("holding",default=())
class Turn:
    def __init__(self): self.lock=threading.Lock()
    def generate(self, model, prompt):
        if model in _holding.get(): return model.generate(prompt)          # from inside a generation of this model
        t=time.monotonic(); warned=False
        while not self.lock.acquire(timeout=.1):
            r=R._run.get()
            if r and r.ended(): raise RuntimeError("the run is over")
            if not warned and time.monotonic()-t>1: warned=True; print("   (warning: waiting for the model)")
        tok=_holding.set(_holding.get()+(model,))
        try: return model.generate(prompt)
        finally: _holding.reset(tok); self.lock.release()
class M:
    now=most=0
    def __init__(self,d=.2,inner=None): self.d,self.inner,self.turn=d,inner,Turn()
    def __eq__(self,o): return self is o
    __hash__=object.__hash__
    def generate(self,p):
        M.now+=1; M.most=max(M.most,M.now); time.sleep(self.d); r=self.inner(p) if self.inner and p!="inner" else p; M.now-=1; return r
ask=lambda m,p: R.blocking(m.turn.generate,m,p)
m=M(); 
async def two(): await asyncio.gather(R.arun(lambda: ask(m,"a")),R.arun(lambda: ask(m,"b")))
asyncio.run(two()); print("two arun(), most at once:",M.most)
t=threading.Thread(target=lambda: R.run_sync(lambda: ask(m,"a"))); t.start(); asyncio.run(R.arun(lambda: ask(m,"b"))); t.join(); print("run() beside arun(), most at once:",M.most)
c=M(.1); c.inner=lambda p: R.run_sync(lambda: ask(c,"inner"))
print("critic that asks its own model:",R.run_sync(lambda: ask(c,"q")), "|", asyncio.run(R.arun(lambda: ask(c,"q"))))
async def b():      # async code on the user's loop calls run() while another arun() generates with the same model
    x=asyncio.create_task(R.arun(lambda: ask(m,"long"))); await asyncio.sleep(.05); r=R.run_sync(lambda: ask(m,"short")); await x; return r
print("run() on the user's loop while the model is busy:",asyncio.run(b()))
s=M(3.5)
async def d():
    x=asyncio.create_task(R.arun(lambda: ask(s,"never mind"))); await asyncio.sleep(.1); x.cancel()
    y=asyncio.create_task(R.arun(lambda: ask(s,"next"))); await asyncio.sleep(1.5); y.cancel(); t=time.monotonic()
    try: await y
    except asyncio.CancelledError: print(f"cancelling the call that waits: after {time.monotonic()-t:.2f} s")
asyncio.run(d()); os._exit(0)
