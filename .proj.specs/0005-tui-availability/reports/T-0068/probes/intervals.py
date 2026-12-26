"""What `cantus tui --poll-interval=<value>` of an installed build does, in tmux against the stub server.

usage: intervals.py <python of the build> <workdir outside the checkout> [--mode fast] [--seconds 3] value ...

One value at a time. The kernel ends each program after LIMIT seconds (`alarm` survives `exec`, and
Python has no handler for it), so a program that hangs ends by itself. Per value: whether it drew, the
slowest of the digit keys, the share of one CPU, the requests for the roll-up per second, how `q` went, the status.
"""

from __future__ import annotations

import argparse
import pathlib
import subprocess
import sys
import time

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2] / "stage8-probe"))
import run  # noqa: E402

LIMIT = 40
run.DEAD_AFTER = 3.0


def cpu(pid: str) -> float:
    """Seconds of CPU time that the process has used."""
    out = subprocess.run(["ps", "-o", "time=", "-p", pid], capture_output=True, text=True).stdout.strip()
    total = 0.0
    for part in out.replace("-", ":").split(":") if out else []:
        total = total * 60 + float(part)
    return total


def last_line(text: str) -> str:
    lines = [line for line in text.splitlines() if line.strip() and "Pane is dead" not in line]
    return lines[-1].strip() if lines else ""


def measure(bench: run.Bench, number: int, value: str, mode: str, seconds: float, tick: float) -> str:
    with run.Run(bench, f"interval-{number}", mode) as r:
        r.tui = f"exec perl -e 'alarm {LIMIT}; exec @ARGV' {r.tui} '--poll-interval={value}'"
        if tick:
            slow = pathlib.Path(__file__).with_name("slow_tick.py").resolve()
            r.tui = f"exec perl -e 'alarm {LIMIT}; exec @ARGV' {r.short}python {slow} {r.url} {value} {tick}"
        r.start()
        if r.dead():
            return f"ended by itself, status {r.terminal.status()}: {last_line(r.terminal.everything())}"
        drew = run.wait(lambda: "up · cantus stub" in r.screen(), 4)
        pid = r.terminal.tmux("display", "-p", "-t", "p", "#{pane_pid}").strip()
        used, asked, began, slowest, keys = cpu(pid), len(r.starts(run.ROLL_UP)), time.time(), 0.0, 0
        for press in r.digits("3"):
            if press.seconds is None:
                slowest = float("inf")
                break
            slowest, keys = max(slowest, press.seconds), keys + 1
            if time.time() - began > seconds:
                break
        took = time.time() - began
        share, rate = (cpu(pid) - used) / took, (len(r.starts(run.ROLL_UP)) - asked) / took
        title = next((w for w in r.screen().splitlines() if "polling every" in w), "").strip()
        end = r.quit()
        if end.seconds is None:
            others = [k for k in ("C-c", "C-q") if r.effect(k, r.dead) is not None]
            return f"drew {drew}; {keys} digit keys worked; CPU {share:.0%}; {rate:.1f} refreshes/s; q no effect; of Ctrl+C and Ctrl+Q {others or 'none'} worked"
        q = "no effect" if end.seconds is None else f"{end.seconds:.2f} s, status {end.status}"
        pressed = "not handled" if slowest == float("inf") else f"slowest of {keys}: {slowest:.2f} s"
        shown = title[title.find("polling") :] if title else "-"
        return f"drew {drew}; keys {pressed}; CPU {share:.0%}; {rate:.1f} refreshes/s; q {q}; title: {shown}"


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("python", type=pathlib.Path)
    parser.add_argument("workdir", type=pathlib.Path)
    parser.add_argument("--mode", default="fast")
    parser.add_argument("--seconds", type=float, default=3.0)
    parser.add_argument("--tick-ms", type=float, default=0, help="make each tick cost this much (slow_tick.py)")
    parser.add_argument("values", nargs="+")
    args = parser.parse_args()
    args.workdir.mkdir(parents=True, exist_ok=True)
    code = "import cantus,sys,textual;from importlib.metadata import version as v;print('cantus',v('cantus-agent'),cantus.__file__,'Python',sys.version.split()[0],'textual',textual.__version__)"
    built = subprocess.run([args.python, "-c", code], capture_output=True, text=True, cwd=args.workdir, env=run.CLEAN)
    print(built.stdout.strip(), "|", run.machine(), "| server mode", args.mode, f"| a tick costs {args.tick_ms:g} ms more" if args.tick_ms else "", flush=True)
    bench = run.Bench(args.python.absolute(), args.workdir.resolve())
    for number, value in enumerate(args.values):
        print(f"{value!r:>12}  {measure(bench, number, value, args.mode, args.seconds, args.tick_ms)}", flush=True)


if __name__ == "__main__":
    main()
