# ruff: noqa
"""Starts each child, waits for BEGAN in its log, sends Ctrl-C one second later, and says what the log then shows."""
import json, os, pathlib, platform, signal, subprocess, sys, tempfile, time
from concurrent.futures import ThreadPoolExecutor
here = pathlib.Path(__file__).parent; WIN = sys.platform == "win32"; tmp = pathlib.Path(tempfile.mkdtemp())
def one(design, case, signals):
    log = tmp / f"{design}-{case}-{signals}.txt"; log.touch()
    flags = {"creationflags": subprocess.CREATE_NEW_PROCESS_GROUP} if WIN else {"start_new_session": True}
    p = subprocess.Popen([sys.executable, str(here / "child.py"), design, case, str(log)], cwd=here, stdout=subprocess.DEVNULL, stderr=subprocess.PIPE, text=True, **flags)
    def lines(): return [(float(l.split(" ", 1)[0]), l.split(" ", 1)[1]) for l in log.read_text().splitlines() if " " in l]
    limit = time.time() + 20
    while not any(w == "BEGAN" for _, w in lines()) and p.poll() is None and time.time() < limit: time.sleep(0.02)
    sent = []
    for i in range(signals):
        time.sleep(1 if i == 0 else 0.5); sent.append(time.time())
        os.kill(p.pid, signal.CTRL_C_EVENT if WIN else signal.SIGINT)
    if not signals:
        time.sleep(4); alive = p.poll() is None; p.kill(); p.wait(); L = lines()
        return dict(design=design, case=case, signal="none sent", still_running_after_4_s=alive, steps=sum(w == "step" for _, w in L))
    try: err = p.communicate(timeout=25)[1]; code = p.returncode
    except subprocess.TimeoutExpired: p.kill(); err = p.communicate()[1]; code = "STILL RUNNING AFTER 25 s"
    ended = time.time(); L = lines(); at = lambda s: next((t for t, w in L if w.startswith(s)), None); since = lambda t: None if t is None else round(t - sent[-1], 2)
    r = at("RAISED") or at("RETURNED")
    return dict(design=design, case=case, signal=f"sent {signals}", outcome=next((w for _, w in L if w.startswith(("RAISED", "RETURNED"))), "nothing"), after_s=since(r),
                steps_after=sum(w == "step" and r is not None and t > r for t, w in L), cleaned_up=at("CLEANED UP") is not None, next_run=next((w[9:] for _, w in L if w.startswith("NEXT RUN")), None),
                process_ended_after_s=round(ended - sent[-1], 2), exit=code, stderr=(err or "").strip().splitlines()[-1:] )
jobs = [("caller", c, s) for c, s in (("tool", 0), ("async", 0), ("tool", 1), ("async", 1), ("blocks", 1), ("twice", 2), ("inner", 1), ("under_asyncio_run", 1))]
jobs += [("0.7.3", "tool", 0), ("0.7.3", "tool", 1), ("to_thread", "tool", 1), ("to_thread", "inner", 1)]
print(json.dumps(dict(python=platform.python_version(), system=platform.platform(), cpus=os.cpu_count())))
with ThreadPoolExecutor(4) as ex:
    for r in ex.map(lambda j: one(*j), jobs): print(json.dumps(r), flush=True)
