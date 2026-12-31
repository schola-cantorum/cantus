# ruff: noqa
"""mlxp.py <how>: where is the model loaded, where does it generate; temperature 1."""
import sys, threading
from concurrent.futures import ThreadPoolExecutor
import mlx.core as mx, mlx_lm
from mlx_lm.sample_utils import make_sampler
M="mlx-community/SmolLM-135M-Instruct-4bit"; how=sys.argv[1]; box={}
def load(): box["m"]=mlx_lm.load(M); box["s"]=make_sampler(temp=1.0)
def gen():
    m,t=box["m"]; p=t.apply_chat_template([{"role":"user","content":"Tell me a story."}],add_generation_prompt=True)
    return mlx_lm.generate(m,t,p,max_tokens=12,sampler=box["s"])
def fresh(f):
    r=[]
    def w():
        try: r.append(f())
        except Exception as e: r.append(f"{type(e).__name__}: {str(e)[:150]}")
    t=threading.Thread(target=w); t.start(); t.join(); return r[0]
one=ThreadPoolExecutor(1)
if how=="main": load(); a,b=gen(),gen()
elif how=="load_main_gen_fresh_threads": load(); a,b=fresh(gen),fresh(gen)
elif how=="load_main_gen_one_worker": load(); a,b=[one.submit(lambda: fresh(gen) if 0 else gen()) for _ in "ab"]; a,b=[str(x.exception() or x.result()) for x in (a,b)]
elif how=="one_worker_for_all": one.submit(load).result(); a,b=one.submit(gen).result(),one.submit(gen).result()
elif how=="load_fresh_gen_other_fresh": fresh(load); a,b=fresh(gen),fresh(gen)
print(f"{how:30s} same={a==b}\n   1: {a!r}\n   2: {b!r}")
