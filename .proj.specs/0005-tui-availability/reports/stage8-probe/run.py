"""Stage-8 harness of epic 0005: an installed `cantus tui` in tmux against a server that misbehaves.

usage: run.py <python of the build's environment> <workdir outside the checkout> --wheel W --commit C [names]

Without names every scenario runs but `label` and `socks-crash`; `control` always runs. `--list` prints what would run.
It takes about three minutes. The verdicts are those of `verdict.py`; the exit status is 0 when
every scenario passed.

Those in FAILURES (T-0054) end by themselves, once in each auth mode that they are about. Scenarios in ALONE measure drawing and run one at a time; those in TOGETHER mostly wait, and run at the
same time. A digit key "takes effect" when the screen shows it: `2` to `5` hide the Dashboard's Queue
pane and `1` brings it back; `q` ends the program. The time includes tmux and one screen capture (about
10 ms). Where a scenario is about the request of one key, the TUI is paused first, so that no poll can
have sent it. The workdir keeps every judged screen; of the digit keys, all times and the slowest screen
(`<scenario>.presses.txt`). README.md says how to add a scenario.
"""

from __future__ import annotations

import argparse
import concurrent.futures as cf
import contextlib
import dataclasses
import hashlib
import itertools
import json
import os
import pathlib
import platform
import re
import secrets
import socket
import subprocess
import sys
import threading
import time
import urllib.error
import urllib.parse
import urllib.request
import zipfile
from collections.abc import Callable, Iterator, Mapping, Sequence
from dataclasses import dataclass, replace
from typing import Any

import tls_server
import verdict
from verdict import Measured, Press, Quit

HERE = pathlib.Path(__file__).resolve().parent
DEAD_AFTER = 6.0  # seconds after which a key counts as not handled
READ_BY = 6.5  # seconds after a slow request began at which its text must be on the screen
LOADING_BY = 3.0  # seconds after the key at which the Inspector must say that it is loading
LATE_ANSWER = 4.5  # seconds to watch the Inspector; the late answer comes 3 s after its request
ROLL_UP, HEALTH, TRACE = "/introspection", "/health", "/introspection/workflows/"
CLEAN = {k: v for k, v in os.environ.items() if k != "PYTHONPATH" and not k.startswith("CANTUS_")}
REGISTRY = '''
from cantus import Registry, tool
registry = Registry()
@tool
def add(a: int, b: int) -> int:
    """Add two numbers."""
    return a + b
registry.register("tool", add)
'''


@dataclass(frozen=True)
class Scenario:
    """`before` is pressed against a fast server; then the mode changes; then `key` is pressed.

    ``before`` of None starts the TUI in the mode. ``about`` is the request that has to reach the server.
    ``texts`` are (tab, text) pairs, at least one, that the answers of the fast server do not show.
    ``read_by`` is the time after that request at which they must be on the screen; without it they are
    read after the digit keys. ``again`` are the keys that send the request once more, so that it is in
    flight when `q` is pressed. ``tab`` is the one looked at most. Without ``digits`` only `q` is measured.
    ``first`` is the mode while `before` is pressed: `going` is a fast server whose run r0 has not ended.
    """

    mode: str
    about: str
    texts: tuple[tuple[str, str], ...]
    before: tuple[str, ...] | None = ()
    key: str | None = None
    again: tuple[str, ...] = ()
    tab: str = "3"
    read_by: float | None = None
    digits: bool = True
    first: str = "fast"


PAUSED, IN_SESSIONS = ("p",), ("p", "Tab")
TIMED_OUT = (("1", "/introspection timed out"),)
UP = (("1", "up · cantus stub"),)

TOGETHER = {
    "startup": Scenario("drip-introspection", ROLL_UP, TIMED_OUT, None, read_by=READ_BY),
    "startup-health": Scenario("drip-health", HEALTH, (("1", "— /health timed out"),), None, read_by=READ_BY),
    "poll-slow": Scenario("drip-introspection", ROLL_UP, TIMED_OUT, read_by=READ_BY),
    "refresh": Scenario("drip-introspection", ROLL_UP, TIMED_OUT, PAUSED, "r", ("r",), read_by=READ_BY),
    "highlight": Scenario(
        "drip-r1", TRACE + "r1", (("5", "run r1 ·"), ("5", "timed out")), IN_SESSIONS, "Down",
        ("1", "Tab", "Tab", "Up", "Down"), "5", READ_BY,
    ),
    # `going`: the steps of a finished run would stay on the screen when the next request is late (T-0070).
    "select": Scenario(
        "drip-r0", TRACE + "r0", (("5", "run r0 ·"), ("5", "timed out")), IN_SESSIONS, "Enter",
        ("1", "Tab", "Tab", "Enter"), "5", READ_BY, first="going",
    ),
    "gzip": Scenario("gzip", ROLL_UP, (("1", "/introspection sent a compressed response"),)),
    "toolarge": Scenario("toolarge", ROLL_UP, (("1", "/introspection sent a response that is too large"),)),
    "quit-poll": Scenario("drip-introspection", ROLL_UP, UP, digits=False),
    "quit-startup": Scenario("drip-introspection", ROLL_UP, (("1", "(connecting…)"),), None, digits=False),
    "quit-refresh": Scenario("drip-introspection", ROLL_UP, UP, PAUSED, "r", digits=False),
    "quit-trace": Scenario("drip-r1", TRACE + "r1", UP, IN_SESSIONS, "Down", digits=False),
}
# Name of a scenario of its own kind -> the method of Bench that runs it. They run with TOGETHER.
SPECIAL = {"late-answer": "late_answer", "loading": "loading", "bad-token": "bad_token", "real-server": "real_server", "redirect": "redirect", "redirect-bearer": "redirect", "interval": "interval"}


@dataclass(frozen=True)
class Failure:
    """A start or a run that fails (T-0054), once in each of ``modes``. A token and a login are made for the run.

    ``url`` and the values of ``env`` can have {token}, {login}, {port} of the stub and {deaf}, a port whose listener
    closes every connection. All of them reach the program through its environment. ``line`` is what it has to say;
    without one it has to crash, and ``words`` have to be in the output. ``socksio`` says whether the package has to
    be there; None when it does not matter. One that needs it runs only when it is named, like `label`.
    """

    url: str = "http://127.0.0.1:{port}"
    env: Mapping[str, str] = dataclasses.field(default_factory=dict)
    line: str = ""
    words: tuple[str, ...] = ()
    modes: tuple[str, ...] = ("bearer", "api-key", "none")
    socksio: bool | None = None


SAYS = "cantus tui: error: "
URL_LINE = SAYS + "--url is not an address that can be used; check the host and the port"
TOKEN_LINE = SAYS + "VARIABLE holds a character that cannot be sent in an HTTP header"
CERTIFICATES_LINE = SAYS + "the certificates cannot be loaded; check SSL_CERT_FILE and SSL_CERT_DIR"
PROXY_LINE = SAYS + (
    "the proxy settings cannot be used; check HTTP_PROXY, HTTPS_PROXY, ALL_PROXY and NO_PROXY, "
    "also in lower case, and the proxy settings of the system"
)
TOKENS = ("CANTUS_SERVE_BEARER_TOKEN", "CANTUS_SERVE_API_KEY")
FAILURES = {
    "url-address": Failure("http://192.168.1.500:8765", line=URL_LINE),
    "url-port": Failure("http://localhost:abc", line=URL_LINE),
    "url-login": Failure("http://{login}@localhost:abc", line=URL_LINE),
    "url-xn": Failure("http://{login}@xn--a:1", line=URL_LINE),
    "token-wide": Failure(env=dict.fromkeys(TOKENS, "{token}\u5929"), line=TOKEN_LINE, modes=("bearer", "api-key")),
    "token-space": Failure(env=dict.fromkeys(TOKENS, "{token} "), line=TOKEN_LINE, modes=("bearer", "api-key")),
    "proxy-socks5": Failure(env={"ALL_PROXY": "socks5://{login}@127.0.0.1:9"}, line=PROXY_LINE, socksio=False),
    "proxy-socks4": Failure(env={"ALL_PROXY": "socks4://{login}@127.0.0.1:9"}, line=PROXY_LINE),
    "proxy-exception": Failure(env={"NO_PROXY": "localhost,fe80::/10"}, line=PROXY_LINE),
    "proxy-password": Failure(env={"HTTP_PROXY": "http://{login}@127.0.0.1:abc"}, line=PROXY_LINE),
    "cert-missing": Failure(env={"SSL_CERT_FILE": "/nonexistent/certificates"}, line=CERTIFICATES_LINE),
    "cert-empty": Failure(env={"SSL_CERT_FILE": str(HERE / "run.py")}, line=CERTIFICATES_LINE),
    "proxy-port": Failure(  # nobody has to break the program for this crash
        "http://server.invalid", {"HTTP_PROXY": "http://{login}@127.0.0.1:99999"}, words=("OverflowError",)
    ),
    "socks-crash": Failure(
        "http://server.invalid", {"ALL_PROXY": "socks5://{login}@127.0.0.1:{deaf}"}, words=("ProtocolError",), socksio=True
    ),
}
INTERVAL_LINE = SAYS + "argument --poll-interval: has to be a finite number of seconds, at least 0.01"
REFUSED_INTERVALS = ("-1", "-inf", "1e-9", "nan", "0", "inf", "abc", "")
RUNNING_INTERVALS = {"0.01": (20, None), "1e300": (1, 1)}  # fewest and most refreshes, with the one at the start
# The program is watched for about a second after it has drawn. An Apple M1 made 60 to 95 refreshes; an interval
# of 0.1 s would give about ten. A slow machine may need a lower number than 20.
INTERVAL_LIMIT = 25  # seconds until the kernel ends the program; one that hangs is watched for 17
# `label` can use a gigabyte on a build without a fix, so it runs only when it is named.
ALONE = {
    "control": Scenario("fast", ROLL_UP, (*UP, ("1", "runs 3 ·"))),
    "chunks": Scenario("chunks", ROLL_UP, (*UP, ("1", "runs 4 ·"))),
    "informational": Scenario("informational", ROLL_UP, TIMED_OUT, read_by=READ_BY),
    "spaces": Scenario("spaces", ROLL_UP, (("1", "/introspection unreachable"),)),
    "chunk-spaces": Scenario("chunk-spaces", ROLL_UP, (("1", "/introspection unreachable"),)),
    "tiny": Scenario("tiny", ROLL_UP, (("1", "· 499000 hidden"),)),
    "product": Scenario("product", ROLL_UP, (("4", "· 1000000 hidden"),), tab="4"),
    "collide": Scenario("collide", ROLL_UP, (("4", "· 31000 hidden"),), tab="4"),
    "label-small": Scenario("label-small", ROLL_UP, (("4", "LLLLLLLL"),), tab="4"),
    "wide": Scenario("wide", ROLL_UP, (("1", "runs 1000 ·"), ("1", "Sessions · "), ("2", "Tools · "), ("2", "dddddddd"))),
    "wide-inspector": Scenario("wide", TRACE + "r0", (("5", "[1] k :: t ::"),), tab="5"),
    "wide-cell": Scenario("wide-cell", ROLL_UP, (("1", "runs 1000 ·"), ("1", "· long text cut"))),
    "wide-cell-del": Scenario("wide-cell-del", ROLL_UP, (("1", "runs 1000 ·"), ("1", "· long text cut"))),
    "wide-text": Scenario("wide-text", TRACE + "r0", (("5", "[1] k :: t ::"), ("5", "Inspector · 572 hidden")), tab="5"),
    "wide-permissions": Scenario("wide-text", ROLL_UP, (("3", "Permissions · "), ("4", "Dataflow · ")), tab="3"),
    "many-cells": Scenario(  # the cursor is on another row than the first, so one poll asks for the trace three times
        "many-cells", ROLL_UP, (("1", "runs 627 ·"), ("5", "run r1 ·"), ("5", " hidden")), ("Tab", "Down"), tab="5"
    ),
    "label": Scenario("label", ROLL_UP, (("4", "LLLLLLLL"),), tab="4"),
}


# TLS servers (T-0069), one at a time after ALONE. The modes are those of tls_server.py; each server is reached.
TLS = ("tls-usual", "tls-dhe", "tls-dhe-close", "tls-dhe-proxy")


def wait(done: Callable[[], object], seconds: float) -> bool:
    end = time.time() + seconds
    while time.time() < end:
        if done():
            return True
        time.sleep(0.02)
    return False


def bound(port: int) -> bool:
    with socket.socket() as s:
        return s.connect_ex(("127.0.0.1", port)) == 0


class Terminal:
    """A command in a tmux server of its own, 140×40."""

    def __init__(self, sock: str, folder: pathlib.Path):
        self.folder, self.sock = folder, sock
        self.settings = folder / f"{sock}.conf"
        self.settings.write_text("set -g remain-on-exit on\n")

    def tmux(self, *args: str) -> str:
        line = ["tmux", "-L", self.sock, "-f", str(self.settings), *args]
        return subprocess.run(line, capture_output=True, text=True, cwd=self.folder).stdout

    def start(self, command: str, environment: Mapping[str, str]) -> None:
        line = ["tmux", "-L", self.sock, "-f", str(self.settings), "new-session", "-d", "-s", "p"]
        line += ["-x", "140", "-y", "40", command]
        subprocess.run(line, env={**CLEAN, **environment}, cwd=self.folder, check=True)

    def screen(self) -> str:
        return self.tmux("capture-pane", "-p", "-t", "p")

    def everything(self) -> str:
        """The screen and its history, with wrapped lines joined."""
        return self.tmux("capture-pane", "-p", "-J", "-S", "-", "-t", "p")

    def dead(self) -> bool:
        return self.tmux("display", "-p", "-t", "p", "#{pane_dead}").strip() == "1"

    def status(self) -> str:
        return self.tmux("display", "-p", "-t", "p", "#{pane_dead_status}").strip()

    def close(self) -> None:
        self.tmux("kill-server")


class Run:
    """One TUI in a terminal, and the server it talks to. A context manager: it stops both."""

    def __init__(self, bench: Bench, name: str, mode="fast", auth="none", env=None, server=None):
        self.name, self.folder, self.auth, self.env = name, bench.folder, auth, dict(env or {})
        self.mode_file = self.folder / f"{name}.mode"
        self.log, self.shots, self.pressed = self.mode_file.with_suffix(".log"), 0, []
        self.log.write_text("")
        self.set_mode(mode)
        with socket.socket() as s:
            s.bind(("127.0.0.1", 0))
            self.port = s.getsockname()[1]
        self.url = f"http://127.0.0.1:{self.port}"
        command = server or [sys.executable, HERE / "server.py", "{port}", self.mode_file]
        self.serve = [str(a).replace("{port}", str(self.port)) for a in command]
        self.tui = f"{bench.cantus} tui --url {self.url}" + (f" --auth-mode {auth}" if auth != "none" else "")
        self.short = str(bench.cantus.parent) + "/"
        self.terminal = Terminal(f"e0005-{name}-{os.getpid()}", self.folder)
        self.screen, self.dead = self.terminal.screen, self.terminal.dead

    def __enter__(self) -> Run:
        if bound(self.port):
            raise RuntimeError(f"{self.name}: port {self.port} is taken")
        self.out = (self.folder / f"{self.name}.server.txt").open("w")
        self.server = subprocess.Popen(
            self.serve, cwd=self.folder, env={**CLEAN, **self.env}, stdout=self.out, stderr=self.out
        )
        if not wait(lambda: bound(self.port), 20) or self.server.poll() is not None:
            self.__exit__()
            raise RuntimeError(f"{self.name}: the server did not start, see {self.out.name}")
        return self

    def __exit__(self, *exc: object) -> None:
        self.terminal.close()
        self.server.terminate()
        self.server.wait()
        self.out.close()

    def start(self) -> None:
        self.terminal.start(self.tui, self.env)
        wait(lambda: "─ Queue" in self.screen() or self.dead(), 3)

    def set_mode(self, mode: str) -> None:
        self.mode = mode
        self.mode_file.write_text(mode)

    def keep(self, text: str) -> str:
        self.shots += 1
        (self.folder / f"{self.name}.{self.shots}.txt").write_text(text)
        return text

    def send(self, key: str) -> None:
        self.pressed.append(key)
        self.terminal.tmux("send-keys", "-t", "p", key)

    def press(self, *keys: str) -> None:
        for key in keys:
            self.send(key)
            time.sleep(0.3)

    def look(self, tab: str, texts: Sequence[str], until: float) -> str:
        """The screen of a tab when it shows the texts, or else at the given time."""
        if tab != "1" or "─ Queue" not in self.screen():
            self.send(tab)
        screen = self.screen()
        while any(text not in screen for text in texts) and time.time() < until:
            time.sleep(0.02)
            screen = self.screen()
        return self.keep(screen)

    def starts(self, path: str) -> list[list[str]]:
        """The log's start lines, split, of the requests for a path in the current mode."""
        rows = [line.split() for line in self.log.read_text().splitlines()]
        return [r for r in rows if r[0] == "start" and r[3:] == [self.mode, path]]

    def in_flight(self, path: str) -> bool:
        ended = {r.split()[2] for r in self.log.read_text().splitlines() if r.startswith("end ")}
        return any(row[2] not in ended for row in self.starts(path))

    def effect(self, key: str, done: Callable[[], object]) -> float | None:
        start = time.time()
        self.send(key)
        while time.time() - start < DEAD_AFTER:
            if done():
                return time.time() - start
            time.sleep(0.01)
        return None

    def digits(self, tab: str) -> Iterator[Press]:
        """The digit keys without end: `tab` twice, then one of the others, each followed by `1`."""
        others = itertools.cycle(k for k in "2345" if k != tab)
        slowest, file = -1.0, self.folder / f"{self.name}.presses.txt"
        times: list[str] = []
        while True:
            for key in (tab, "1", tab, "1", next(others), "1"):
                last = ""

                def shown() -> bool:
                    nonlocal last
                    last = self.screen()
                    return "Permissions" in last and ("─ Queue" in last) == (key == "1")

                press = Press(key, self.effect(key, shown))
                seconds = DEAD_AFTER if press.seconds is None else press.seconds
                times.append(f"{key} {'not handled' if press.seconds is None else f'{seconds:.2f} s'}")
                if seconds > slowest:
                    slowest, screen = seconds, f"the screen after the slowest, {times[-1]}:\n{last}"
                file.write_text(f"{', '.join(times)}\n{screen}")
                time.sleep(0.13)
                yield press

    def ending(self, seconds: float | None, **known: bool | None) -> Quit:
        """How the program ended; what the terminal holds is kept."""
        text = self.keep(self.terminal.everything())
        return Quit(seconds, self.terminal.status(), "Traceback" in text, **known)

    def quit(self, in_flight: bool | None = None) -> Quit:
        early = self.dead()
        return self.ending(self.effect("q", self.dead), in_flight=in_flight, early=early)

    def tell(self, end: Quit, *notes: str) -> None:
        """Print what a scenario did, for the record."""
        after = "after q" if "q" in self.pressed else "after its start"
        left = "did not end" if end.seconds is None else f"ended {end.seconds:.2f} s {after}"
        flight = {None: "", True: ", with the request in flight", False: ", nothing in flight"}[end.in_flight]
        presses = f", {self.name}.presses.txt" if (self.folder / f"{self.name}.presses.txt").exists() else ""
        serve = " ".join(self.serve)
        for path in (self.short, f"{HERE}/", f"{self.folder}/"):
            serve = serve.replace(path, "")
        lines = [
            *notes,
            f"{left}{flight}; exit status {end.status or '-'}, traceback {end.traceback}",
            f"tui: {self.tui.replace(self.short, '')}; auth {self.auth}",
            f"server: {serve}",
            f"keys: {' '.join(self.pressed) or '-'}",
            f"screens: {self.name}.1.txt to {self.name}.{self.shots}.txt{presses}",
        ]
        print("\n".join(f"{self.name if i == 0 else '':15} {x}" for i, x in enumerate(lines)), flush=True)


class Bench:
    """Runs scenarios on one installed build."""

    def __init__(self, python: pathlib.Path, folder: pathlib.Path):
        self.folder, self.cantus = folder, python.parent / "cantus"

    def measure(self, name: str) -> Measured:
        if name in FAILURES:
            return self.failure(name, FAILURES[name])
        if name in TLS:
            return self.tls(name)
        if name in SPECIAL:
            return getattr(self, SPECIAL[name])(name)
        return self.scenario(name, {**TOGETHER, **ALONE}[name])

    def scenario(self, name: str, s: Scenario) -> Measured:
        with Run(self, name, s.mode if s.before is None else s.first) as run:
            run.start()
            unmet = []
            if s.before is not None:
                # On a busy machine the first request can come late; it must not meet the new mode.
                if not wait(lambda: "up · cantus" in run.screen(), 8):
                    unmet.append("the fast answers never came to the screen")
                run.press(*s.before)
                run.set_mode(s.mode)
                if s.key:
                    run.send(s.key)
            landed = wait(lambda: run.starts(s.about), 4)
            row = run.starts(s.about)[0] if landed else []
            began = float(row[1]) if landed else time.time()

            presses: list[Press] = []
            keys = run.digits(s.tab)

            def go(until: float, least: int = 0) -> bool:
                """Press digit keys; False when one was not handled."""
                while s.digits and (time.time() < until or len(presses) < least):
                    presses.append(next(keys))
                    if presses[-1].seconds is None:
                        return False
                return True

            def read(until: float) -> dict[str, str]:
                tabs = dict.fromkeys(tab for tab, _ in s.texts)
                return {tab: run.look(tab, [x for t, x in s.texts if t == tab], until) for tab in tabs}

            screens: dict[str, str] = {}
            read_at = None
            if s.read_by is None:
                if go(time.time() + 5, verdict.FEWEST):
                    screens = read(time.time() + verdict.SLOWEST)
            elif go(began + s.read_by - 1.2):  # a key may take a second, and the tab one more key
                screens, read_at = read(began + s.read_by), time.time() - began
                go(0, verdict.FEWEST)
            alive = not presses or presses[-1].seconds is not None
            if alive:
                run.press(*s.again)
            claimed = bool(s.again) or not s.digits
            end = run.quit(wait(lambda: run.in_flight(s.about), 1) if claimed else None)
            sent = f"request: {' '.join(row)}" if landed else f"request: no GET {s.about}"
            when = f"; texts read {read_at:.1f} s after it" if read_at is not None else ""
            run.tell(end, *([pace(presses)] if presses else []), sent + when)
            return Measured(
                name,
                texts=s.texts,
                screens=screens,
                unmet=unmet if landed else [*unmet, f"the server never got GET {s.about}"],
                presses=presses if s.digits else None,
                quit=end,
                read_by=None if read_at is None else s.read_by,
                read_at=read_at,
            )

    def late_answer(self, name: str) -> Measured:
        """Run r1 is selected while the trace of r0 is on its way."""
        with Run(self, name) as run:
            run.start()
            run.press("Tab")
            run.set_mode("late-r0")
            logged = wait(lambda: run.in_flight(TRACE + "r0"), 4)
            pressed, screens = time.time(), []
            run.send("Down")
            run.send("5")
            while time.time() - pressed < LATE_ANSWER:
                screen = run.screen()
                if not screens or screens[-1] != screen:
                    screens.append(run.keep(screen))
            end = run.quit()
            shown = [r for r, _ in itertools.groupby(filter(None, map(verdict.run_shown, screens)))]
            row = " ".join(run.starts(TRACE + "r0")[0]) if logged else "none"
            run.tell(end, f"late request: {row}; Down pressed at {pressed:.3f}", f"Inspector showed {shown}")
            return verdict.late_answer(name, screens, end, late_request_logged=logged)

    def loading(self, name: str) -> Measured:
        """Run r1, whose trace is slow, is selected while the trace of r0 is on the screen."""
        with Run(self, name) as run:
            run.start()
            run.press(*IN_SESSIONS)
            before = run.look("5", ["trace-of-r0"], time.time() + 4)
            run.press("1", "Tab", "Tab")
            run.set_mode("drip-r1")
            pressed = time.time()
            run.send("Down")
            screen = run.look("5", ["run r1 ·", "(loading…)"], pressed + LOADING_BY)
            seconds = time.time() - pressed
            landed = wait(lambda: run.starts(TRACE + "r1"), 1)
            end = run.quit()
            row = " ".join(run.starts(TRACE + "r1")[0]) if landed else "none"
            run.tell(end, f"request: {row}; Down pressed at {pressed:.3f}, the Inspector read {seconds:.2f} s later")
            found = verdict.loading(name, before, screen, end, seconds=seconds, limit=LOADING_BY + verdict.LATE_READING)
            return found if landed else replace(found, unmet=[*found.unmet, f"the server never got GET {TRACE}r1"])

    def bad_token(self, name: str) -> Measured:
        """A token that cannot be an HTTP header."""
        variable = "CANTUS_SERVE_BEARER_TOKEN"
        with Run(self, name, auth="bearer", env={variable: "PROBETOKEN天"}) as run:
            began = time.time()
            run.start()
            ended = wait(run.dead, 5)
            end = run.ending(time.time() - began if ended else None)
            output = run.terminal.everything()
            run.tell(end, f"token printed {'PROBETOKEN' in output}")
            message = f"cantus tui: error: {variable} holds a character that cannot be sent in an HTTP header"
            took = replace(end, seconds=0.0) if ended else end  # it is not about q
            return verdict.bad_token(name, output, took, secret="PROBETOKEN", message=message)

    def failure(self, name: str, f: Failure) -> Measured:
        """The program is given what it cannot use, or crashes, and has to end by itself."""
        made = {"token": "tok" + secrets.token_hex(8), "user": "usr" + secrets.token_hex(4)}
        made["password"] = f"pwa{secrets.token_hex(4)}/pwb{secrets.token_hex(4)}"
        login = f"{made['user']}:{urllib.parse.quote(made['password'], safe='')}"
        has = subprocess.run([self.cantus.parent / "python", "-c", "import socksio"], capture_output=True).returncode == 0
        ends: dict[str, tuple[str, Quit]] = {}
        with socket.create_server(("127.0.0.1", 0)) as deaf:
            threading.Thread(target=refuse, args=[deaf], daemon=True).start()
            for mode in f.modes:
                with Run(self, f"{name}-{mode}", auth=mode) as run:
                    fill = {**made, "login": login, "port": run.port, "deaf": deaf.getsockname()[1]}
                    run.env = {k: v.format(**fill) for k, v in {**dict.fromkeys(TOKENS, "{token}"), **f.env}.items()}
                    run.env["PROBE_URL"] = f.url.format(**fill)
                    run.tui = run.tui.replace(run.url, '"$PROBE_URL"')
                    began = time.time()
                    run.start()
                    ended = wait(run.dead, 8)
                    end = run.ending(time.time() - began if ended else None)
                    output = run.terminal.everything()
                    counts = ", ".join(f"{k} {n}" for k, n in verdict.times(output, made).items())
                    run.tell(end, f"environment: {', '.join(f.env) or '-'}", f"times in the output: {counts}")
                    ends[mode] = output, end
        found = verdict.failure(name, ends, made, line=f.line, words=f.words)
        if f.socksio is not None and f.socksio != has:
            return replace(found, unmet=[*found.unmet, f"the package socksio is {'there' if has else 'missing'}"])
        return found

    def interval(self, name: str) -> Measured:
        """One start for each interval. `alarm` survives `exec`, and Python has no handler for it."""
        ends: dict[str, dict[str, Any]] = {}
        for number, value in enumerate([*REFUSED_INTERVALS, *RUNNING_INTERVALS]):
            with Run(self, f"{name}-{number}") as run:
                run.tui = f"exec perl -e 'alarm {INTERVAL_LIMIT}; exec @ARGV or exit 127' {run.tui} '--poll-interval={value}'"
                began, notes = time.time(), []
                run.start()
                if value in RUNNING_INTERVALS:
                    wait(lambda: "up · cantus stub" in run.screen(), 4)
                    presses = list(itertools.islice(run.digits("3"), 6))
                    screen, asked = run.look("1", ["up · cantus stub"], time.time() + 1), len(run.starts(ROLL_UP))
                    notes = [pace(presses), f"interval {value!r}: {asked} refreshes in {time.time() - began:.1f} s"]
                    was = {"screen": screen, "presses": presses, "requests": asked, "end": run.quit()}
                else:
                    ended = wait(run.dead, 2)
                    asked = run.log.read_text().count("start ")
                    end = run.ending(time.time() - began if ended else None)
                    was = {"output": run.terminal.everything(), "requests": asked, "end": end}
                    notes = [f"interval {value!r}: {asked} requests of any kind"]
                    if not ended:  # what a user would try next
                        drew = "─ Queue" in run.screen()
                        key = next((key for key in ("q", "C-c") if run.effect(key, run.dead) is not None), "neither q nor Ctrl+C")
                        notes.append(f"drew {drew}; {key} ended it")
                ends[value] = was
                run.tell(was["end"], *notes)
        refused = {value or "nothing": ends[value] for value in REFUSED_INTERVALS}
        runs = {value: (ends[value], *bounds) for value, bounds in RUNNING_INTERVALS.items()}
        return verdict.interval(name, refused, runs, line=INTERVAL_LINE)

    def redirect(self, name: str) -> Measured:
        """A redirect to an address that httpx cannot use. With `api-key` httpx prints the header in the open."""
        mode = "bearer" if name.endswith("bearer") else "api-key"
        key, texts = "PROBE" + secrets.token_hex(8), (("1", "/introspection answered HTTP 302"),)
        with Run(self, name, "redirect", mode, dict.fromkeys(TOKENS, key)) as run:
            run.start()
            screens = {"1": run.look("1", [texts[0][1]], time.time() + 4)}
            landed = run.starts(ROLL_UP)
            crashed = run.terminal.everything()
            end = run.quit()
            found = verdict.redirect(name, (crashed, run.terminal.everything()), key)
            run.tell(end, *(found.failed or ["the credential is not in the output"]), f"requests: {len(landed)}")
            unmet = [] if landed else [f"the server never got GET {ROLL_UP}"]
            return replace(found, texts=texts, screens=screens, unmet=unmet, quit=end)

    def tls(self, name: str) -> Measured:
        """The program starts against a TLS server, or with one as its proxy, and the digit keys are pressed for 6 s."""
        if not (self.folder / "tls-dh.pem").exists():
            tls_server.make(self.folder)
        command = [sys.executable, HERE / "tls_server.py", "{port}", self.folder / f"{name}.mode", self.folder]
        with Run(self, name, name, env={"SSL_CERT_FILE": str(self.folder / "tls-cert.pem")}, server=command) as run:
            address = f"https://127.0.0.1:{run.port}"
            if name == "tls-dhe-proxy":
                run.env["HTTP_PROXY"], address = address, "http://probe.invalid"
            run.tui = run.tui.replace(run.url, address)
            run.start()
            keys, presses, until = run.digits("3"), [], time.time() + 6
            while time.time() < until or len(presses) < verdict.FEWEST:
                presses.append(next(keys))
                if presses[-1].seconds is None:
                    break
            screens = {"1": run.look("1", [text for _, text in UP], time.time() + verdict.SLOWEST)}
            asked = len(run.starts(ROLL_UP))
            end = run.quit()
            proxy = f"; HTTP_PROXY=https://127.0.0.1:{run.port}" if "proxy" in name else ""
            run.tell(end, pace(presses), f"requests for {ROLL_UP}: {asked}{proxy}")
            return replace(verdict.tls(name, asked=asked, presses=presses), texts=UP, screens=screens, quit=end)

    def real_server(self, name: str) -> Measured:
        """A real `cantus serve`: one Tool, one run that worked and one that failed."""
        token = secrets.token_hex(16)
        (self.folder / "probe_registry.py").write_text(REGISTRY)
        env = {"PYTHONPATH": str(self.folder), "CANTUS_SERVE_BEARER_TOKEN": token}
        server = [self.cantus, "serve", "--registry-import", "probe_registry:registry"]
        server += ["--port", "{port}", "--auth-mode", "bearer"]
        texts = (("1", "runs 2 ·"), ("2", "Add two numbers"), ("3", "auth_mode: bearer"), ("4", "add ["))
        own = [("· completed", "arg_keys=['a', 'b']"), ("· error", "arg_keys=['wrong']")]
        with Run(self, name, auth="bearer", env=env, server=server) as run:
            calls = [call(run.url, token, {"a": 1, "b": 2}), call(run.url, token, {"wrong": 1})]
            run.start()
            wait(lambda: "runs 2 ·" in run.screen(), 5)
            screens = {tab: run.look(tab, [text], time.time() + verdict.SLOWEST) for tab, text in texts}
            traces = []
            for keys in (("1", "Tab", "5"), ("1", "Tab", "Tab", "Down", "5")):
                run.press(*keys)
                time.sleep(0.5)
                traces.append(run.keep(run.screen()))
            end = run.quit()
            run.tell(end, f"Tool calls answered {calls}")
            found = verdict.real_server(calls, traces, own)
            return replace(found, texts=texts, screens=screens, quit=end)


def refuse(listener: socket.socket) -> None:
    """Close every connection after its first bytes, as a proxy that breaks off."""
    with contextlib.suppress(OSError):
        while True:
            peer, _ = listener.accept()
            with peer:
                peer.recv(4096)


def pace(presses: Sequence[Press]) -> str:
    if presses[-1].seconds is None:
        return f"{len(presses)} digit presses, the last not handled"
    return f"{len(presses)} digit presses, slowest {max(p.seconds or 0.0 for p in presses):.2f} s"


def call(url: str, token: str, arguments: dict[str, int]) -> int | None:
    """The status of one Tool call; None when the server did not answer."""
    headers = {"Authorization": f"Bearer {token}", "Content-Type": "application/json"}
    request = urllib.request.Request(f"{url}/tools/add", json.dumps(arguments).encode(), headers)
    try:
        return urllib.request.urlopen(request, timeout=10).status
    except urllib.error.HTTPError as error:
        return error.code
    except OSError:
        return None


def git(*args: str) -> str:
    done = subprocess.run(["git", "-C", HERE, *args], capture_output=True, text=True)
    if done.returncode:
        raise SystemExit(f"run.py: git {args[0]}: {done.stderr.strip()}")
    return done.stdout.strip()


def identify(
    python: pathlib.Path, wheel: pathlib.Path, commit: str, workdir: pathlib.Path
) -> dict[str, str]:
    """What is installed in the environment; refuses anything but this wheel, built from this commit."""
    commit = git("rev-parse", "--verify", f"{commit}^{{commit}}")
    code = (
        "import json,sys,textual,httpx,cantus;"
        "print(json.dumps([sys.version.split()[0],sys.prefix,textual.__version__,httpx.__version__,cantus.__file__]))"
    )
    out = subprocess.run([python, "-c", code], capture_output=True, text=True, cwd=workdir, env=CLEAN)
    if out.returncode:
        raise SystemExit(f"run.py: no usable build in {python}: {out.stderr.strip()}")
    version, prefix, textual, httpx, file = json.loads(out.stdout)
    package = pathlib.Path(file).resolve().parent
    if not package.is_relative_to(pathlib.Path(prefix).resolve()):
        raise SystemExit(f"run.py: {file} is not installed in {prefix}; an editable install is no build")
    with zipfile.ZipFile(wheel) as archive:
        for name in archive.namelist():
            if name.startswith("cantus/") and name.endswith(".py"):
                installed = package.parent / name
                if not installed.exists() or installed.read_bytes() != archive.read(name):
                    raise SystemExit(f"run.py: {name} differs from the one in {wheel.name}")
    for line in git("ls-tree", "-r", "--full-tree", commit, "cantus").splitlines():
        blob, name = line.split()[2], line.partition("\t")[2]
        if name.endswith(".py"):
            installed = package.parent / name
            data = installed.read_bytes() if installed.exists() else b""
            if hashlib.sha1(b"blob %d\0" % len(data) + data).hexdigest() != blob:
                raise SystemExit(f"run.py: the installed {name} is not the one of {commit[:7]}")
    return {
        "commit": commit,
        "cantus.__file__": file,
        "wheel": f"{wheel.name} sha256 {hashlib.sha256(wheel.read_bytes()).hexdigest()}",
        "versions": f"Python {version}, textual {textual}, httpx {httpx}",
    }


def machine() -> str:
    def out(*line: str) -> str:
        return subprocess.run(line, capture_output=True, text=True).stdout.strip()

    chip = out("sysctl", "-n", "machdep.cpu.brand_string") if sys.platform == "darwin" else ""
    return f"{platform.platform()} {platform.machine()} {chip}, {out('tmux', '-V')}, 140x40"


def strays() -> list[str]:
    """Process ids left by earlier runs: a terminal, the stub server, or the real server."""
    ps = subprocess.run(["ps", "-axo", "pid,command"], capture_output=True, text=True).stdout
    ours = r" *\d+ (tmux -L e0005-|\S*python.*(stage8-probe/(tls_)?server\.py \d+ |probe_registry:registry))"
    return [x.split()[0] for x in ps.splitlines() if re.match(ours, x, re.I)]


def main() -> int:
    parser = argparse.ArgumentParser(description="Stage-8 harness of epic 0005")
    parser.add_argument("python", type=pathlib.Path)
    parser.add_argument("workdir", type=pathlib.Path)
    parser.add_argument("names", nargs="*")
    parser.add_argument("--wheel", type=pathlib.Path, required=True)
    parser.add_argument("--commit", required=True, help="the commit the wheel was built from")
    parser.add_argument("--list", action="store_true", help="print what would run")
    args = parser.parse_args()

    known = [*TOGETHER, *SPECIAL, *FAILURES, *ALONE, *TLS]
    unknown = [n for n in args.names if n not in known]
    if unknown:
        parser.error(f"unknown scenario: {', '.join(unknown)}; there are: {', '.join(known)}")
    wanted = {"control", *args.names} if args.names else set(known) - {"label", *(n for n, f in FAILURES.items() if f.socksio)}
    if args.list:
        print("\n".join(n for n in known if n in wanted))
        return 0

    workdir = args.workdir.resolve()
    if HERE.parents[3] in (workdir, *workdir.parents):
        parser.error("the workdir has to be outside the checkout")
    workdir.mkdir(parents=True, exist_ok=True)
    python = args.python.absolute()
    build = {**identify(python, args.wheel, args.commit, workdir), "machine": machine()}
    print("\n".join(f"{key}: {value}" for key, value in build.items()))
    print(f"stray processes of earlier runs: {strays()}\n", flush=True)

    bench = Bench(python, workdir)
    with cf.ThreadPoolExecutor(8) as pool:
        measured = list(pool.map(bench.measure, [n for n in (*TOGETHER, *SPECIAL, *FAILURES) if n in wanted]))
    measured += [bench.measure(n) for n in (*ALONE, *TLS) if n in wanted]

    verdicts = verdict.judge_run(measured)
    print("\nVerdicts")
    print("\n".join(f"{name:15} {verdicts[name]}" for name in known if name in verdicts))
    return 0 if set(verdicts.values()) == {verdict.PASS} else 1


if __name__ == "__main__":
    sys.exit(main())
