import collections, socket, subprocess, sys, threading, time, tempfile
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
sys.path.insert(0, "/repo"); from tests.tui import loopback
_, ctx = loopback.only_dhe(Path(tempfile.mkdtemp()), bits=10_000)
l = socket.create_server(("127.0.0.1", 0), backlog=64); port = str(l.getsockname()[1])
def one(r):
    try:
        with ctx.wrap_socket(r, server_side=True) as p: p.recv(100)
    except OSError: pass
def acc():
    while True: threading.Thread(target=one, args=[l.accept()[0]], daemon=True).start()
threading.Thread(target=acc, daemon=True).start()
def run(m):
    t = time.monotonic(); r = subprocess.run([sys.executable, "/w/c2.py", m, port], capture_output=True)
    return m, r.returncode, r.stdout.decode().strip(), time.monotonic() - t
jobs = [m for m in ("wide", "wide-idle", "wide-hard", "wide-wait", "soft", "wait") for _ in range(12)]
n = collections.defaultdict(list)
with ThreadPoolExecutor(3) as p:
    for m, c, a, t in p.map(run, jobs): n[m, c, a].append(t)
for k, v in n.items(): print(*k, "n=%d" % len(v), "median %.2f s" % sorted(v)[len(v)//2], flush=True)
