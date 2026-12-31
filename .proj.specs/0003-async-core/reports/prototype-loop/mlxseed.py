# ruff: noqa
"""Two fresh threads, then: does mx.random.seed(1) in the main thread reach a worker? Raw draws, no model."""
import threading, mlx.core as mx
def fresh(f):
    r=[]; t=threading.Thread(target=lambda: r.append(f())); t.start(); t.join(); return r[0]
d=lambda: [round(float(x),4) for x in mx.random.uniform(shape=(2,))]
print("mlx",mx.__version__,"| fresh threads:",fresh(d),fresh(d),end=" | ")
mx.random.seed(1); a=fresh(d); mx.random.seed(1); b=fresh(d); print("seeded in main, drawn in workers:",a,b,end=" | ")
mx.random.seed(1); a=d(); mx.random.seed(1); print("seeded and drawn in main equal:",a==d())
