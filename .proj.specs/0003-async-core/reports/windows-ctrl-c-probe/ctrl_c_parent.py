"""Parent for the Windows Ctrl-C probe: tries two ways of delivering Ctrl-C, plus a control."""
import ctypes
import json
import os
import signal
import subprocess
import sys
import time

CHILD = os.path.join(os.path.dirname(__file__), "ctrl_c_child.py")


def start(flags=0, env=None):
    proc = subprocess.Popen([sys.executable, CHILD], stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                            text=True, creationflags=flags, env=env)
    ready = proc.stdout.readline().strip()
    return proc, ready


def finish(proc, wait=10):
    try:
        out, _ = proc.communicate(timeout=wait)
        return {"returncode": proc.returncode, "output": out.strip()}
    except subprocess.TimeoutExpired:
        proc.kill()
        out, _ = proc.communicate()
        return {"returncode": None, "output": out.strip(), "timed_out": True}


report = {"python": sys.version, "parent_console": ctypes.windll.kernel32.GetConsoleWindow()}

# Control: no signal; the child must still be waiting after 3 s (it is killed, not interrupted).
proc, ready = start()
time.sleep(1)
report["control"] = {"ready": ready, **finish(proc, wait=3)}

# M1: child shares the parent's console; Ctrl-C to process group 0 (every process on the console).
signal.signal(signal.SIGINT, signal.SIG_IGN)
proc, ready = start()
time.sleep(1)
try:
    os.kill(0, signal.CTRL_C_EVENT)
    sent = "ok"
except OSError as exc:
    sent = f"{type(exc).__name__}: {exc}"
report["m1_console_group0"] = {"ready": ready, "send": sent, **finish(proc)}

# M2: child in a new process group with Ctrl-C re-enabled; Ctrl-C to that group.
env = dict(os.environ, PROBE_REENABLE_CTRL_C="1")
proc, ready = start(subprocess.CREATE_NEW_PROCESS_GROUP, env)
time.sleep(1)
try:
    os.kill(proc.pid, signal.CTRL_C_EVENT)
    sent = "ok"
except OSError as exc:
    sent = f"{type(exc).__name__}: {exc}"
report["m2_new_group"] = {"ready": ready, "send": sent, **finish(proc)}

print(json.dumps(report, indent=2))
