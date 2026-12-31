# ruff: noqa
"""Interrupts around a lock: how often does it stay taken? with: "with lock". claim: owner token, claimed inside try, freed twice."""
import signal, sys, threading, time
signal.signal(signal.SIGALRM, signal.default_int_handler)
class Turn:
    def __init__(s): s.slot={}
    def free(s,t):
        if s.slot.get("o") is t: s.slot.pop("o",None)
def by_with(l):
    with l: pass
def by_poll(l):                         # acquire with a time limit, then try: the obvious way
    while not l.acquire(timeout=.1): pass
    try: pass
    finally: l.release()
def by_claim(l):
    t=object()
    try:
        while l.slot.setdefault("o",t) is not t: time.sleep(.001)
        return
    finally:
        try: l.free(t)
        finally: l.free(t)
taken={by_with:lambda l:l.locked(),by_poll:lambda l:l.locked(),by_claim:lambda l:bool(l.slot)}; new={by_with:threading.Lock,by_poll:threading.Lock,by_claim:Turn}
for f in (by_with,by_poll,by_claim):
    l=new[f](); n=got=left=0; T=time.monotonic()
    while time.monotonic()-T<6:
        n+=1
        try:
            signal.setitimer(signal.ITIMER_REAL,.00004+(n%60)*1e-6)
            while True: f(l)
        except KeyboardInterrupt: got+=1
        if taken[f](l): left+=1; l=new[f]()
    print(f"{sys.version.split()[0]:8s} {f.__name__:9s} {got} interrupts, left taken {left}",flush=True)
