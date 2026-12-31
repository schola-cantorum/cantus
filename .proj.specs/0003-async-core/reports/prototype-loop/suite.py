# ruff: noqa
"""suite.py: every scenario x way of running sync work x Python, ten at a time."""
import os, pathlib, subprocess, sys, time
from concurrent.futures import ThreadPoolExecutor
here=pathlib.Path(__file__).parent; root=here.parents[2]
S="plain error inner_cancel reentrant running_loop nested_in_tool int_steps int_in_asyncio_run int_async_wait int_nested int_long_tool_exit fork sqlite".split()
S=sys.argv[1].split(",") if len(sys.argv)>1 else S
def one(j):
    v,m,s=j; t=time.monotonic()
    env=dict(os.environ,RUN_MODE=m,PYTHONPATH=f"{here}:{root}",PYTHONWARNINGS="ignore")
    try:
        p=subprocess.run([str(here.parent/v/"bin/python"),"child.py",s],cwd=here,env=env,capture_output=True,text=True,timeout=15)
        out,rc=p.stdout+p.stderr[-600:],p.returncode
    except subprocess.TimeoutExpired as e: out,rc=(e.stdout or b"").decode()+"\n","TIMEOUT 15 s"
    return j,f"{out.rstrip()}\n   [exit {rc}, {time.monotonic()-t:.1f} s]"
jobs=[(v,m,s) for s in S for m in("thread","daemon","caller") for v in("v3.12","v3.13","v3.14")]
with ThreadPoolExecutor(8) as ex: res=dict(ex.map(one,jobs))
for (v,m,s),o in res.items(): print(f"== {s} | {m} | {v}\n{o}")
