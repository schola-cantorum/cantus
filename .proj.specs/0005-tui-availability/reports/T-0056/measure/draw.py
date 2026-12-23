"""freeze and memory while one pane draws N characters. usage: draw.py kind N"""
import asyncio,sys,time,resource,signal,os
from cantus.tui.client import FetchResult
from cantus.tui.app import CantusTUI
from cantus.tui.widgets import SessionsPane
signal.alarm(50); kind,N=sys.argv[1],int(sys.argv[2])
small={"sessions":[{"id":"a"}],"tools":[],"queues":[],"permissions":{},"dataflow":{}}; big=dict(small); steps=[]; tab="1"
C={"x":"x","cjk":"天","word":"ab ","del":"\x7f","emoji":"👩🏽‍💻"}[sys.argv[3] if len(sys.argv)>3 else "x"]; v=(C*N)[:N]
if kind=="cell": big["sessions"]=[{"id":"w","source":v}]+[{"id":f"r{i}"} for i in range(999)]
if kind=="tools": big["tools"]=[{"name":f"t{i}","description":v[:N//1000]} for i in range(1000)]; tab="2"
if kind=="cells": big["sessions"]=[{"id":f"r{i}","source":v[:N//1000]} for i in range(1000)]
if kind=="fivecells": big["sessions"]=[{"id":v[:N//4],"source":v[:N//4],"status":v[:N//4],"started_at":v[:N//4]}]+[{"id":f"r{i}"} for i in range(999)]
if kind=="line": steps=[{"index":0,"summary":v}]; tab="5"
if kind=="lines": steps=[{"index":i,"summary":v[:N//1000]} for i in range(1000)]; tab="5"
if kind=="auth": big["permissions"]={"auth_mode":v}; tab="3"
class F:
    on=False
    async def snapshot(s): return FetchResult(True,big if s.on else small,status=200)
    async def health(s): return FetchResult(True,{},status=200)
    async def workflow(s,r): return FetchResult(True,{"steps":steps if s.on else []},status=200)
    async def aclose(s): pass
rss=lambda: resource.getrusage(resource.RUSAGE_SELF).ru_maxrss/1e6
async def main():
    f=F(); app=CantusTUI(client=f,poll_interval=999); worst=0.; stop=False
    async def beat():
        nonlocal worst
        while not stop: t=time.perf_counter(); await asyncio.sleep(.002); worst=max(worst,time.perf_counter()-t)
    async with app.run_test(size=(140,40)) as p:
        await p.press(tab); await p.pause(); f.on=True; b=asyncio.create_task(beat()); await asyncio.sleep(.02); worst=0.; m0=rss()
        await app._tick(); await p.pause(.2); w1=worst; worst=0.; await app._tick(); await p.pause(.2); w2=worst; worst=0.
        await p.press("1" if tab!="1" else "3"); await p.pause(.1); await p.press(tab); await p.pause(.2); w3=worst; m1=rss()
        if tab=="1":
            app.query_one(SessionsPane).focus()
            for _ in range(28): app.query_one(SessionsPane).action_page_down(); await asyncio.sleep(.02)
            await p.pause(.1)
        stop=True; await b
        end=rss()
    print(f"{kind:10}{C:4}{N:9}  poll {w1:.2f}/{w2:.2f}s  tab switch {w3:.2f}s  RSS +{m1-m0:.0f} MB, after all pages +{end-m0:.0f} MB",flush=True)
    os._exit(0)
asyncio.run(main())
