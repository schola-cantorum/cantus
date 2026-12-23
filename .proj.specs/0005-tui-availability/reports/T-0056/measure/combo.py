"""What a bounded TUI would draw in one poll, on the unbounded baseline: longest stall of the event loop.
usage: combo.py <characters in the trace> <kind of text> <tables: none|del> <size> <cursor row>"""
import asyncio,sys,time,signal,os,json
from cantus.tui.client import FetchResult
from cantus.tui.app import CantusTUI
from cantus.tui.widgets import SessionsPane
signal.alarm(40); B,kind,tables,size,row=int(sys.argv[1]),sys.argv[2],sys.argv[3],sys.argv[4],int(sys.argv[5])
han=[chr(c) for c in range(0x4e00,0x9fff)]
def text(n):
    if kind=="han": return "".join(han[i%len(han)] for i in range(n))
    return {"x":"x"*n,"del":"\x7f"*(n//4),"emoji":("👩🏽💻🎉"*n)[:n],"words":("a "*n)[:n]}[kind]
T=text(B); per=B//1000; steps=[{"index":i,"summary":T[i*per:(i+1)*per]} for i in range(1000)] if kind!="del" else [{"index":i,"summary":"\x7f"*(per//4)} for i in range(1000)]
small={"sessions":[{"id":f"r{i}"} for i in range(4)],"tools":[],"queues":[],"permissions":{},"dataflow":{}}; big=dict(small)
if tables=="del":
    big["sessions"]=[{"id":f"r{i}","source":"\x7f"*250} for i in range(1000)]; big["tools"]=[{"name":f"t{i}","description":"\x7f"*500} for i in range(1000)]
class F:
    on=False
    async def snapshot(s): return FetchResult(True,big if s.on else small,status=200)
    async def health(s): return FetchResult(True,{},status=200)
    async def workflow(s,r): return FetchResult(True,{"steps":steps if s.on else []},status=200)
    async def aclose(s): pass
async def main():
    f=F(); app=CantusTUI(client=f,poll_interval=999); worst=0.; total=0.; stop=False
    async def beat():
        nonlocal worst,total
        while not stop:
            t=time.perf_counter(); await asyncio.sleep(.002); d=time.perf_counter()-t; worst=max(worst,d); total+=d if d>.02 else 0
    w,h=map(int,size.split("x"))
    async with app.run_test(size=(w,h)) as p:
        app.query_one(SessionsPane).move_cursor(row=row); await p.pause(.1); await p.press("5"); await p.pause(); f.on=True
        b=asyncio.create_task(beat()); await asyncio.sleep(.02); res=[]
        for _ in range(3): worst=total=0.; await app._tick(); await p.pause(.25); res.append((worst,total))
        stop=True; await b
    print(f"trace {B:7} {kind:6} tables {tables:4} {size:7} cursor {row}: longest stall {max(r[0] for r in res):.2f}s, stalled in all {max(r[1] for r in res):.2f}s",flush=True); os._exit(0)
asyncio.run(main())
