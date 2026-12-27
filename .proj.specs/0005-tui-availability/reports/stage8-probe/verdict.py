"""What a stage-8 measurement of the TUI means: PASS, FAIL or NOT VERIFIED, with the reasons.

No input or output here; `run.py` measures and prints. The time limits are those of `ticket-rules.md`,
section 3; the number of presses is the spec's (AC-17 to AC-19).
"""

from __future__ import annotations

import base64
import re
from collections.abc import Mapping, Sequence
from dataclasses import dataclass, field
from typing import Any

PASS = "PASS"
SLOWEST = 1.0  # seconds a key press may take
SLOWEST_CONTROL = 0.3  # the same for `control`, whose server answers at once
FEWEST = 20  # digit presses that make a measurement
LATE_READING = 0.2  # seconds a screen may be read after the time a scenario names
DIGITS = "12345"
VARIABLES = {"bearer": "CANTUS_SERVE_BEARER_TOKEN", "api-key": "CANTUS_SERVE_API_KEY"}


@dataclass(frozen=True)
class Press:
    """A digit key and the seconds until the screen showed its effect; None when it never did."""

    key: str
    seconds: float | None


@dataclass(frozen=True)
class Quit:
    """How the program ended: seconds after `q` (None when it did not), exit status, a traceback seen.

    ``in_flight`` is None unless the scenario claims that a request was unanswered at that moment;
    ``early`` says that the program was gone before the key.
    """

    seconds: float | None
    status: str
    traceback: bool = False
    in_flight: bool | None = None
    early: bool = False


@dataclass(frozen=True)
class Measured:
    """What one scenario measured.

    ``texts`` are the (tab, text) pairs that must be on the screen, ``screens`` the judged screens.
    ``unmet`` says what kept the scenario from showing anything, such as a request that never came;
    ``failed`` what a scenario of its own kind already found wrong.
    ``presses`` and ``quit`` are None where they are not measured; ``status`` is the expected one.
    ``read_by`` is the time after the request at which the texts must be on the screen, ``read_at`` when
    the screen was read.
    """

    name: str
    texts: Sequence[tuple[str, str]] = ()
    screens: Mapping[str, str] = field(default_factory=dict)
    unmet: Sequence[str] = ()
    failed: Sequence[str] = ()
    presses: Sequence[Press] | None = None
    quit: Quit | None = None
    status: str = "0"
    read_by: float | None = None
    read_at: float | None = None


def judge(m: Measured) -> str:
    """The verdict on one scenario. A condition that was not met comes before every failure."""
    unmet, failed = list(m.unmet), list(m.failed)
    for tab, text in m.texts:
        if text not in m.screens.get(tab, ""):
            failed.append(f"tab {tab} does not show {text!r}")
    if m.presses is not None:
        slow = _slow_presses(m.presses, SLOWEST)
        failed += slow
        if not slow:  # a run that a dead key cut short has shown its failure
            unmet += _too_few(m.presses)
    if m.quit is not None:
        failed += _unclean(m.quit, m.status)
        if m.quit.in_flight is False:
            unmet.append("no request was in flight at q")
    if m.read_by is not None and (m.read_at is None or m.read_at > m.read_by + LATE_READING):
        when = "never" if m.read_at is None else f"at {m.read_at:.1f} s"
        unmet.append(f"the screen was read {when}, not {m.read_by:.1f} s")
    if unmet:
        also = f" (and: {'; '.join(failed)})" if failed else ""
        return f"NOT VERIFIED: {'; '.join(unmet)}{also}"
    return f"FAIL: {'; '.join(failed)}" if failed else PASS


def judge_run(measured: Sequence[Measured]) -> dict[str, str]:
    """The verdict on each scenario of one run; without a good control none of them counts."""
    verdicts = {m.name: judge(m) for m in measured}
    control = next((m for m in measured if m.name == "control"), None)
    if control is None:
        why = "it did not run"
    elif not control.presses:
        why = "no digit key was measured"
    else:
        slow = _slow_presses(control.presses, SLOWEST_CONTROL)
        why = '; '.join(slow) if slow else verdicts["control"].partition(": ")[2]
    if not why:
        return verdicts
    void = f"NOT VERIFIED: the run is void, control: {why}"
    return dict.fromkeys(verdicts, void)


def _slow_presses(presses: Sequence[Press], limit: float) -> list[str]:
    dead = [p for p in presses if p.seconds is None]
    if dead:
        return [f"key {dead[0].key} was not handled"]
    slowest = max(presses, key=lambda p: p.seconds or 0.0, default=None)
    if slowest is None or slowest.seconds is None or slowest.seconds <= limit:
        return []
    return [f"key {slowest.key} took {slowest.seconds:.2f} s"]


def _too_few(presses: Sequence[Press]) -> list[str]:
    if len(presses) < FEWEST:
        return [f"{len(presses)} presses, not {FEWEST}"]
    pressed = {p.key for p in presses}
    return [f"key {key} never pressed" for key in DIGITS if key not in pressed]


def _unclean(quit_: Quit, status: str) -> list[str]:
    if quit_.seconds is None:
        return ["q was not handled"]
    found = ["the program had ended before q"] if quit_.early else []
    if quit_.seconds > SLOWEST:
        found.append(f"q took {quit_.seconds:.2f} s")
    if quit_.status != status:
        found.append(f"exit status {quit_.status}, not {status}")
    return [*found, "a traceback"] if quit_.traceback else found


def run_shown(screen: str) -> str | None:
    """The run in the Inspector's header; None when the screen is not the Inspector."""
    header = re.search(r"run (r\d) ·", screen)
    return header[1] if header else None


def late_answer(name: str, screens: Sequence[str], end: Quit, *, late_request_logged: bool) -> Measured:
    """r1 was selected while the trace of r0 was late; ``screens`` are in the order they were seen."""
    unmet = [] if late_request_logged else ["no trace of r0 was on its way when r1 was selected"]
    seen_r1 = whole = ever_whole = False
    failed: list[str] = []
    for screen in screens:
        header, trace = run_shown(screen), re.search(r"trace-of-(r\d)", screen)
        if seen_r1 and header == "r0":
            failed.append("the Inspector showed r0 after r1")
        if header == "r1" and trace and trace[1] == "r0":
            failed.append("the Inspector showed r0's steps under r1")
        seen_r1 |= header == "r1"
        whole = header == "r1" and trace is not None and trace[1] == "r1"
        ever_whole |= whole
    if not failed and not ever_whole:
        failed.append("the Inspector never showed r1 with its trace")
    elif not failed and not whole:
        failed.append("the last screen is not r1 with its trace")
    return Measured(name, unmet=unmet, failed=list(dict.fromkeys(failed)), quit=end)


def loading(name: str, before: str, screen: str, end: Quit, *, seconds: float, limit: float) -> Measured:
    """r1 was selected after the trace of r0 was on the screen; ``screen`` is the Inspector ``seconds`` later."""
    if run_shown(before) != "r0" or "trace-of-r0" not in before:
        return Measured(name, unmet=["the trace of r0 was not on the screen before the key"], quit=end)
    failed = [] if run_shown(screen) == "r1" else ["the Inspector does not name r1"]
    if "(loading…)" not in screen:
        failed.append("(loading…) is not there")
    if "trace-of-r0" in screen:
        failed.append("the trace of r0 is still there")
    if not failed and seconds > limit:
        failed.append(f"it took {seconds:.1f} s, not {limit:.1f} s")
    return Measured(name, failed=failed, quit=end)


def bad_token(name: str, output: str, end: Quit, *, secret: str, message: str) -> Measured:
    """`cantus tui` was given a token that cannot be sent; ``output`` is all the terminal showed."""
    if end.status in ("126", "127"):  # the shell's own: not executable, not found
        return Measured(name, unmet=["the command could not be started"])
    failed = ["the token is on the screen"] if secret in output else []
    if message not in output:
        failed.append("the message is missing")
    if end.seconds is None:
        return Measured(name, failed=[*failed, "the program did not end"])
    return Measured(name, failed=failed, quit=end, status="1")


def redirect(name: str, outputs: Sequence[str], secret: str) -> Measured:
    """`cantus tui` met a redirect that httpx cannot use; ``outputs`` are all that the terminal held, at two moments.

    A crash is drawn in boxes, which can break the secret over two lines, so frames and spaces do not count.
    """
    times = max(re.sub(r"[\s\u2500-\u257f|]", "", text).count(secret) for text in outputs)
    return Measured(name, failed=[f"the credential is {times} times in the output"] if times else [])


def times(output: str, secrets: Mapping[str, str]) -> dict[str, int]:
    """How often each secret is in the output: as it is, a password in its parts, and the login in base64.

    A crash is drawn in boxes, which can break a secret over two lines, so frames and spaces do not count.
    """
    text = re.sub(r"[\s\u2500-\u257f|]", "", output)
    found = {name: max(text.count(part) for part in secret.split("/")) for name, secret in secrets.items()}
    if "password" in secrets:
        for end in (secrets["password"], ""):
            login = f"{secrets.get('user', 'user')}:{end}"
            found["password" if end else "user"] = found.get("password" if end else "user", 0) + text.count(
                base64.b64encode(login.encode()).decode()
            )
    return found


def failure(
    name: str, ends: Mapping[str, tuple[str, Quit]], secrets: Mapping[str, str], *, line: str = "", words: Sequence[str] = ()
) -> Measured:
    """`cantus tui` ended by itself in every mode; ``ends`` has all that each terminal showed.

    With ``line`` it has to say that, with the mode's variable for ``VARIABLE``, without a traceback.
    Without one it has to be a crash: a traceback with a frame of the client, and ``words``.
    """
    unmet = [f"the {secret} is empty" for secret, value in secrets.items() if not value]
    failed: list[str] = []
    for mode, (output, end) in ends.items():
        if end.status in ("126", "127"):
            unmet.append(f"{mode}: the command could not be started")
            continue
        found = [f"{secret} {n} times" for secret, n in times(output, secrets).items() if n and secrets[secret]]
        said = " ".join(re.sub(r"[\u2500-\u257f]", " ", output).split())
        if line:
            found += [] if line.replace("VARIABLE", VARIABLES.get(mode, "")) in said else ["the line is missing"]
            found += ["a traceback"] if "Traceback" in output else []
        else:
            found += [f"{word} is missing" for word in ("Traceback", "cantus/tui/client.py", *words) if word not in said]
        if end.seconds is None:
            found.append("the program did not end")
        elif end.status != "1":
            found.append(f"exit status {end.status}, not 1")
        failed += [f"{mode}: {what}" for what in found]
    return Measured(name, unmet=unmet, failed=failed)


def interval(
    name: str, refused: Mapping[str, Mapping[str, Any]], runs: Mapping[str, tuple[Mapping[str, Any], int, int | None]], *, line: str
) -> Measured:
    """`cantus tui` was started with one interval after another (T-0068).

    One in ``refused`` has to end by itself with the usage, ``line`` and status 2, before any request. That there is
    none stands for "nothing was drawn", which row 1 of the test plan of T-0068 checks directly. One in ``runs`` has
    to draw, handle every key, refresh as often as the two numbers say, and end with status 0 on `q`.
    """
    unmet: list[str] = []
    failed: list[str] = []
    for value, was in refused.items():
        end = was["end"]
        if end.status in ("126", "127"):
            unmet.append(f"{value}: the command could not be started")
            continue
        found = [] if line in was["output"].splitlines() else ["the line is missing"]
        found += [] if "usage: cantus tui" in was["output"] else ["the usage is missing"]
        found += ["a traceback"] if "Traceback" in was["output"] else []
        found += [f"{was['requests']} requests reached the server"] if was["requests"] else []
        if end.seconds is None:
            found.append("the program did not end")
        elif end.status != "2":
            found.append(f"exit status {end.status}, not 2")
        failed += [f"{value}: {what}" for what in found]
    for value, (was, least, most) in runs.items():
        found = [] if "up · cantus stub" in was["screen"] else ["the dashboard is not there"]
        found += _slow_presses(was["presses"], SLOWEST) if was["presses"] else ["no key was pressed"]
        found += [f"{was['requests']} refreshes, not at least {least}"] if was["requests"] < least else []
        found += [f"{was['requests']} refreshes, not at most {most}"] if most is not None and was["requests"] > most else []
        failed += [f"{value}: {what}" for what in [*found, *_unclean(was["end"], "0")]]
    return Measured(name, unmet=unmet, failed=failed)


def real_server(calls: Sequence[int | None], traces: Sequence[str], own: Sequence[Sequence[str]]) -> Measured:
    """``calls`` are the HTTP statuses of the Tool calls; ``own`` is what each run's Inspector must hold.

    The last text of each ``own`` is a step that no other run has.
    """
    unmet = ["a Tool call did not reach the server"] if None in calls else []
    steps = [texts[-1] for texts in own]
    if len(set(steps)) < len(steps):
        unmet.append("both runs have the same steps")
        steps = []
    failed = []
    for i, (trace, texts) in enumerate(zip(traces, own, strict=True), 1):
        if any(text not in trace for text in texts):
            failed.append(f"run {i} does not show its own steps")
        others = [j for j, step in enumerate(steps, 1) if j != i and step in trace]
        failed += [f"run {i} also shows steps of run {j}" for j in others]
    return Measured("real-server", unmet=unmet, failed=failed)


def tls(name: str, *, asked: int, presses: Sequence[Press]) -> Measured:
    """A TLS server that is reached, whatever key exchange it asks for, and never holds the keys.

    ``asked`` are the requests that arrived. The limit is that of `control`, because the costly key exchange takes less than a second.
    """
    slow = _slow_presses(presses, SLOWEST_CONTROL)
    return Measured(name, failed=slow, unmet=[] if asked else ["the server got no request"], presses=presses)
