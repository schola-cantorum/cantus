"""Stage-8 probe for epic 0005: an installed `cantus tui` in tmux against a server that misbehaves.

usage: run.py <python of the environment cantus is installed in> <workdir outside the checkout> [names]

Scenarios that measure drawing run one at a time; the others mostly wait, and run together. A key press "takes effect" when the
screen shows it: `3`, `4` or `5` hides the Dashboard's Queue pane and `1` brings it back; `q` ends
the program.
The time includes tmux and one screen capture (about 10 ms). Nothing is judged here: the output is
the measurements, and the spec's AC-17 to AC-19 say what they must be.
"""

import concurrent.futures as cf
import pathlib
import platform
import socket
import subprocess
import sys
import time

PY, W = pathlib.Path(sys.argv[1]).absolute(), pathlib.Path(sys.argv[2]).resolve()
HERE = pathlib.Path(__file__).resolve().parent
LIMIT = 6.0


def sh(*args):
    return subprocess.run([str(a) for a in args], capture_output=True, text=True, cwd=W).stdout


class Run:
    def __init__(self, name, first):
        self.sock, self.mode = f"t0049-{name}", W / f"{name}.mode"
        self.mode.write_text(first)
        self.log = self.mode.with_suffix(".log")
        self.log.write_text("")
        with socket.socket() as s:
            s.bind(("127.0.0.1", 0))
            port = s.getsockname()[1]
        self.server = subprocess.Popen([sys.executable, HERE / "server.py", str(port), self.mode])
        time.sleep(0.7)
        command = f"{PY.parent / 'cantus'} tui --url http://127.0.0.1:{port}"
        self.t("new-session", "-d", "-s", "p", "-x", "140", "-y", "40", command)
        self.t("set", "-g", "remain-on-exit", "on")
        time.sleep(3)

    def t(self, *args):
        return sh("tmux", "-L", self.sock, "-f", "/dev/null", *args)

    def screen(self):
        return self.t("capture-pane", "-p", "-t", "p")

    def key(self, key, done):
        start = time.time()
        self.t("send-keys", "-t", "p", key)
        while time.time() - start < LIMIT:
            if done():
                return time.time() - start
        return None

    def digits(self, tab, seconds):
        """Alternate one tab's key and 1 for some seconds; the slowest of them."""
        times, end = [], time.time() + seconds
        while time.time() < end:
            times.append(self.key(tab, lambda: "─ Queue" not in self.screen()))
            times.append(self.key("1", lambda: "─ Queue" in self.screen()))
            if None in times:
                return f"{len(times)} presses, one NOT handled in {LIMIT:g}s"
            time.sleep(0.13)
        return f"{len(times)} presses, slowest {max(times):.2f}s"

    def quit(self):
        dead = lambda: self.t("display", "-p", "-t", "p", "#{pane_dead}").strip() == "1"  # noqa: E731
        took = self.key("q", dead)
        if took is None:
            return f"q NOT handled in {LIMIT:g}s"
        status = self.t("display", "-p", "-t", "p", "#{pane_dead_status}").strip()
        return f"q {took:.2f}s, exit status {status}, traceback {'Traceback' in self.screen()}"

    def close(self):
        self.t("kill-server")
        self.server.terminate()
        self.server.wait()


def scenario(name, first, then, keys=(), measure=5.0, tab="3"):
    run = Run(name, first)
    try:
        run.mode.write_text(then)
        if then != first:
            run.log.write_text("")
        for key in keys:
            run.t("send-keys", "-t", "p", key)
            time.sleep(0.5)
        if not keys and then != first:
            time.sleep(2.5)  # one poll
        digits = run.digits(tab, measure) if measure else "-"
        health = [x.split("│")[-2].strip() for x in run.screen().splitlines() if "/introspection" in x or "/health" in x or "up ·" in x or "down" in x]
        asked = sorted({x.split()[1] for x in run.log.read_text().splitlines() if x.startswith(then + " ")})
        print(f"{name:18} digits: {digits:42} {run.quit()}\n{'':18} Health: {health}; asked for {asked}", flush=True)
    finally:
        run.close()


def late_answer():
    """Run r1 is selected while the trace of r0 is on its way; which run does the Inspector end on?"""
    run = Run("late-answer", "fast")
    try:
        run.t("send-keys", "-t", "p", "Tab")
        run.mode.write_text("late-r0")
        time.sleep(2.2)  # a poll is now waiting for r0
        run.log.write_text("")
        run.t("send-keys", "-t", "p", "Down")
        run.t("send-keys", "-t", "p", "5")
        time.sleep(0.6)
        seen = []
        for _ in range(20):
            lines = [x.strip() for x in run.screen().splitlines() if "run r" in x or "trace-of" in x or "loading" in x]
            if not seen or seen[-1] != lines:
                seen.append(lines)
            time.sleep(0.15)
        print(f"{'late-answer':18} r1 selected; the Inspector showed {seen}", flush=True)
    finally:
        run.close()


if __name__ == "__main__":
    W.mkdir(parents=True, exist_ok=True)
    print(platform.platform(), platform.machine(), sh("sysctl", "-n", "machdep.cpu.brand_string").strip(), sh("tmux", "-V").strip())
    print(sh(PY, "-c", "import sys,textual,httpx,cantus;print(sys.version.split()[0],'textual',textual.__version__,'httpx',httpx.__version__,cantus.__file__)"))
    only = sys.argv[3:]
    together = {
        "startup": ("drip-introspection", "drip-introspection"),
        "startup-health": ("drip-health", "drip-health"),
        "refresh": ("fast", "drip-introspection", ["r"]),
        "highlight": ("fast", "drip-workflow", ["Tab", "Down"]),
        "select": ("fast", "drip-workflow", ["Tab", "Enter", "1"]),
        "quit-in-poll": ("fast", "drip-introspection", (), 0),
        "gzip": ("fast", "gzip"),
        "toolarge": ("fast", "toolarge"),
    }
    alone = {
        "control": ("fast", "fast"),
        "tiny": ("fast", "tiny"),
        "product": ("fast", "product", (), 5, "4"),
        "wide": ("fast", "wide"),
        "wide-inspector": ("fast", "wide", (), 5, "5"),
    }
    with cf.ThreadPoolExecutor(9) as pool:
        jobs = [pool.submit(scenario, n, *a) for n, a in together.items() if not only or n in only]
        if not only or "late-answer" in only:
            jobs.append(pool.submit(late_answer))
        for job in jobs:
            job.result()
    for n, a in alone.items():
        if not only or n in only:
            scenario(n, *a)
