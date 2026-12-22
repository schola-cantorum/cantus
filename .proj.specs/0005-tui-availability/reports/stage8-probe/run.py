"""Stage-8 harness of epic 0005: an installed `cantus tui` in tmux against a server that misbehaves.

usage: run.py <python of the environment cantus is installed in> <workdir outside the checkout> [names]

Scenarios that measure drawing run one at a time; the others mostly wait, and run together. A key
press "takes effect" when the screen shows it: `3`, `4` or `5` hides the Dashboard's Queue pane and
`1` brings it back; `q` ends the program. The time includes tmux and one screen capture (about
10 ms). Where a scenario is about the request of one key, the TUI is paused first, so that no poll can
have sent it. Nothing is judged here: the output is the measurements, with "vacuous" when the server
never got the request a scenario is about; the spec says what the rest must be. Every captured screen
is kept in the workdir.
"""

import concurrent.futures as cf
import json
import os
import pathlib
import platform
import re
import secrets
import socket
import subprocess
import sys
import time
import urllib.error
import urllib.request

PY, W = pathlib.Path(sys.argv[1]).absolute(), pathlib.Path(sys.argv[2]).resolve()
HERE = pathlib.Path(__file__).resolve().parent
CANTUS = PY.parent / "cantus"
LIMIT = 6.0
TEXTS = r"timed out|too large|compressed|unreachable|\d+ hidden|\d+ more not shown|loading|cannot be sent"
REGISTRY = '''
from cantus import Registry, tool
registry = Registry()
@tool
def add(a: int, b: int) -> int:
    """Add two numbers."""
    return a + b
registry.register("tool", add)
'''


def sh(*args):
    return subprocess.run([str(a) for a in args], capture_output=True, text=True, cwd=W).stdout


def wait(done, seconds):
    end = time.time() + seconds
    while time.time() < end:
        if done():
            return True
        time.sleep(0.05)
    return False


def bound(port):
    with socket.socket() as s:
        return s.connect_ex(("127.0.0.1", port)) == 0


class Run:
    def __init__(self, name, mode="fast", args="", env=None, server=None):
        self.name, self.sock, self.mode = name, f"e0005-{name}-{os.getpid()}", W / f"{name}.mode"
        self.log = self.mode.with_suffix(".log")
        self.log.write_text("")
        self.set(mode)
        with socket.socket() as s:
            s.bind(("127.0.0.1", 0))
            self.port = s.getsockname()[1]
        assert not bound(self.port)
        environment = {**os.environ, **(env or {})}
        command = server or [sys.executable, HERE / "server.py", "{port}", self.mode]
        command = [str(a).replace("{port}", str(self.port)) for a in command]
        out = (W / f"{name}.server.txt").open("w")
        self.server = subprocess.Popen(command, cwd=W, env=environment, stdout=out, stderr=out)
        assert wait(lambda: bound(self.port), 20) and self.server.poll() is None, "server not bound"
        self.environment, self.shots = environment, 0
        self.command = f"{CANTUS} tui --url http://127.0.0.1:{self.port} {args}"

    def start(self):
        line = ["tmux", "-L", self.sock, "-f", "/dev/null", "new-session", "-d", "-s", "p", "-x", "140", "-y", "40", self.command]
        subprocess.run(line, env=self.environment, cwd=W, check=True)
        self.t("set", "-g", "remain-on-exit", "on")
        time.sleep(3)

    def set(self, mode):
        self.current = mode
        self.mode.write_text(mode)

    def t(self, *args):
        return sh("tmux", "-L", self.sock, "-f", "/dev/null", *args)

    def screen(self):
        return self.t("capture-pane", "-p", "-t", "p")

    def keep(self, text=None):
        self.shots += 1
        (W / f"{self.name}.{self.shots}.txt").write_text(text or self.screen())

    def press(self, *keys):
        for key in keys:
            self.t("send-keys", "-t", "p", key)
            time.sleep(0.3)

    def asked(self, path):
        """Whether the server got this request in the current mode."""
        rows = [line.split() for line in self.log.read_text().splitlines()]
        return any(m == self.current and p == path for _, m, p in rows)

    def key(self, key, done):
        start = time.time()
        self.t("send-keys", "-t", "p", key)
        while time.time() - start < LIMIT:
            if done():
                return time.time() - start
            time.sleep(0.01)
        return None

    def digits(self, tab, seconds):
        """Alternate one tab's key and 1 for some seconds and 20 presses; the slowest of them."""
        times, end = [], time.time() + seconds
        while time.time() < end or len(times) < 20:
            times.append(self.key(tab, lambda: "─ Queue" not in self.screen()))
            times.append(self.key("1", lambda: "─ Queue" in self.screen()))
            if None in times:
                return f"{len(times)} presses, one NOT handled in {LIMIT:g}s"
            time.sleep(0.13)
        return f"{len(times)} presses, slowest {max(times):.2f}s"

    def texts(self, tab):
        """The words of traceability 2.2 and 2.3 on the Dashboard and on the scenario's tab."""
        found = []
        for key in ("1", tab):
            self.press(key)
            self.keep()
            found += [f"tab {key}: {x}" for x in re.findall(TEXTS, self.screen())]
        return sorted(set(found))

    def dead(self):
        return self.t("display", "-p", "-t", "p", "#{pane_dead}").strip() == "1"

    def ended(self):
        text = self.t("capture-pane", "-p", "-S", "-", "-t", "p")
        self.keep(text)
        status = self.t("display", "-p", "-t", "p", "#{pane_dead_status}").strip()
        return f"exit status {status}, traceback {'Traceback' in text}", text

    def quit(self):
        took = self.key("q", self.dead)
        return f"q NOT handled in {LIMIT:g}s" if took is None else f"q {took:.2f}s, {self.ended()[0]}"

    def close(self):
        self.t("kill-server")
        self.server.terminate()
        self.server.wait()


def report(name, *lines):
    print("\n".join(f"{name if i == 0 else '':18} {line}" for i, line in enumerate(lines)), flush=True)


def scenario(name, mode, about, before=(), key=None, measure=5.0, tab="3"):
    """`before` is pressed against a fast server; then the mode changes; then `key` is pressed."""
    run = Run(name, mode if before is None else "fast")
    try:
        run.start()
        if before is not None:
            run.press(*before)
            run.set(mode)
            if key:
                run.press(key)
        landed, since = wait(lambda: run.asked(about), 4), time.time()
        digits = run.digits(tab, measure) if measure else "not measured"
        if mode.startswith("drip") and measure:
            time.sleep(max(0, since + 6.5 - time.time()))
        texts = run.texts(tab) if measure and "NOT" not in digits else "not read"
        if key and measure and mode.startswith("drip"):  # quit with a fresh slow request in flight
            run.press("1")
        report(name, f"digits: {digits}; {run.quit()}", f"texts: {texts}" + ("" if landed else f"; VACUOUS: no {about}"))
    finally:
        run.close()


def late_answer():
    """Run r1 is selected while the trace of r0 is on its way; which runs does the Inspector show?"""
    run = Run("late-answer")
    try:
        run.start()
        run.press("Tab")
        run.set("late-r0")
        landed = wait(lambda: run.asked("/introspection/workflows/r0"), 4)
        pressed = time.time()
        run.t("send-keys", "-t", "p", "Down")
        run.t("send-keys", "-t", "p", "5")
        seen = []
        while time.time() - pressed < 4.5:  # the late answer comes 3 s after its request
            lines = [x.strip(" │") for x in run.screen().splitlines() if "run r" in x or "trace-of" in x or "loading" in x]
            if lines and (not seen or seen[-1] != lines):
                seen.append(lines)
        run.keep()
        report("late-answer", f"r1 selected; the Inspector showed {seen}" + ("" if landed else "; VACUOUS: r0 not asked"))
    finally:
        run.close()


def bad_token():
    """A token that cannot be an HTTP header: how does the program end, and is the token printed?"""
    run = Run("bad-token", args="--auth-mode bearer", env={"CANTUS_SERVE_BEARER_TOKEN": "PROBETOKEN天"})
    try:
        run.start()
        ended = wait(run.dead, 5)
        state, text = run.ended()
        report("bad-token", f"ended {ended}, {state}, token printed {'PROBETOKEN' in text}", f"texts: {re.findall(TEXTS, text)}")
    finally:
        run.close()


def real_server():
    """A real `cantus serve`: one Tool, one run that worked and one that failed, so their traces differ."""
    token = secrets.token_hex(16)
    (W / "probe_registry.py").write_text(REGISTRY)
    env = {"PYTHONPATH": str(W), "CANTUS_SERVE_BEARER_TOKEN": token}
    server = [CANTUS, "serve", "--registry-import", "probe_registry:registry", "--port", "{port}", "--auth-mode", "bearer"]
    run = Run("real-server", args="--auth-mode bearer", env=env, server=server)
    try:
        for arguments in ({"a": 1, "b": 2}, {"wrong": 1}):
            headers = {"Authorization": f"Bearer {token}", "Content-Type": "application/json"}
            request = urllib.request.Request(f"http://127.0.0.1:{run.port}/tools/add", json.dumps(arguments).encode(), headers)
            try:
                urllib.request.urlopen(request).read()
            except urllib.error.HTTPError:
                pass
        run.start()
        shown = {}
        for key, expected in (("1", "runs 2"), ("2", "Add two numbers"), ("3", "auth_mode: bearer"), ("4", "add \\[")):
            run.press(key)
            shown[key] = bool(re.search(expected, run.screen()))
            run.keep()
        run.press("1", "Tab")
        traces = []
        for keys in (("5",), ("1", "Tab", "Tab", "Down", "5")):
            run.press(*keys)
            time.sleep(0.5)
            run.keep()
            traces.append([x.strip(" │") for x in run.screen().splitlines() if re.match(r"[ │]*(run |\[\d)", x)])
        report("real-server", f"tabs as expected {shown}; {run.quit()}", f"traces: {traces}")
    finally:
        run.close()


if __name__ == "__main__":
    W.mkdir(parents=True, exist_ok=True)
    only = sys.argv[3:]
    print(platform.platform(), platform.machine(), sh("sysctl", "-n", "machdep.cpu.brand_string").strip(), sh("tmux", "-V").strip())
    print(sh(PY, "-c", "import sys,textual,httpx,cantus;print(sys.version.split()[0],'textual',textual.__version__,'httpx',httpx.__version__,cantus.__file__)").strip())
    strays = [x.split()[0] for x in sh("ps", "-axo", "pid,command").splitlines() if re.match(r" *\d+ (tmux -L e0005-|\S*python\S* \S*stage8-probe/server.py)", x, re.I)]
    print("stray processes of earlier runs:", strays)
    roll, trace = "/introspection", "/introspection/workflows/r"
    together = {
        "startup": lambda n: scenario(n, "drip-introspection", roll, before=None),
        "startup-health": lambda n: scenario(n, "drip-health", "/health", before=None),
        "refresh": lambda n: scenario(n, "drip-introspection", roll, ["p"], "r"),
        "highlight": lambda n: scenario(n, "drip-r1", trace + "1", ["p", "Tab"], "Down", tab="5"),
        "select": lambda n: scenario(n, "drip-r0", trace + "0", ["p", "Tab"], "Enter", tab="5"),
        "gzip": lambda n: scenario(n, "gzip", roll),
        "toolarge": lambda n: scenario(n, "toolarge", roll),
        "quit-poll": lambda n: scenario(n, "drip-introspection", roll, measure=0),
        "quit-startup": lambda n: scenario(n, "drip-introspection", roll, before=None, measure=0),
        "quit-refresh": lambda n: scenario(n, "drip-introspection", roll, ["p"], "r", measure=0),
        "quit-trace": lambda n: scenario(n, "drip-r1", trace + "1", ["p", "Tab"], "Down", measure=0),
        "late-answer": lambda n: late_answer(),
        "bad-token": lambda n: bad_token(),
        "real-server": lambda n: real_server(),
    }
    alone = {
        "control": lambda n: scenario(n, "fast", roll),
        "chunks": lambda n: scenario(n, "chunks", roll),
        "informational": lambda n: scenario(n, "informational", roll),
        "tiny": lambda n: scenario(n, "tiny", roll),
        "product": lambda n: scenario(n, "product", roll, tab="4"),
        "label-small": lambda n: scenario(n, "label-small", roll, tab="4"),
        "collide": lambda n: scenario(n, "collide", roll, tab="4"),
        "wide": lambda n: scenario(n, "wide", roll),
        "wide-inspector": lambda n: scenario(n, "wide", trace + "0", tab="5"),
        "wide-cell": lambda n: scenario(n, "wide-cell", roll),
        "label": lambda n: scenario(n, "label", roll, tab="4"),
    }
    with cf.ThreadPoolExecutor(8) as pool:
        for job in [pool.submit(f, n) for n, f in together.items() if not only or n in only]:
            job.result()
    for n, f in alone.items():
        # `label` can use a gigabyte on a build without the fix, so it runs only when named.
        if n in only or (not only and n != "label"):
            f(n)
