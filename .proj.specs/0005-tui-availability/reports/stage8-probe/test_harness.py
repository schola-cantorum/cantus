"""Tests of the stage-8 harness (T-0051). Not collected by CI, which runs `tests/` only:

python -m pytest -c /dev/null .proj.specs/0005-tui-availability/reports/stage8-probe/test_harness.py
"""

import json
import pathlib
import socket
import subprocess
import sys
import time
from dataclasses import replace

import pytest

import run
from verdict import (
    Measured, Press, Quit, bad_token, failure, interval, judge, judge_run, late_answer, loading, real_server, redirect,
    tls,
)  # fmt: skip

DASHBOARD = """\
╭─ Sessions · 499000 hidden ─────╮╭─ Queue ───────────────────╮
│ r0  ssss  completed            ││                           │
│ r1  ssss  completed            │╭─ Health ──────────────────╮
│                                ││ up · cantus stub          │
│                                ││ /introspection timed out  │
╰────────────────────────────────╯╰───────────────────────────╯"""


# Row 1: a named text has to be on the screen of its own tab.


@pytest.mark.parametrize("text", ["/introspection timed out", "· 499000 hidden", "up · cantus stub"])
def test_a_scenario_whose_named_texts_are_on_their_tab_passes(text):
    assert judge(Measured("x", texts=[("1", text)], screens={"1": DASHBOARD})) == "PASS"


@pytest.mark.parametrize(
    "texts",
    [[("1", "/health timed out")], [("1", "up ·"), ("1", "/health timed out")]],
    ids=["other endpoint", "one of two"],
)
def test_a_named_text_that_is_not_there_fails_and_is_quoted(texts):
    verdict = judge(Measured("x", texts=texts, screens={"1": DASHBOARD}))

    assert verdict == "FAIL: tab 1 does not show '/health timed out'"


def test_a_text_on_another_tab_does_not_count():
    screens = {"1": DASHBOARD, "5": "run r1 · ssss"}

    assert judge(Measured("x", texts=[("5", "up ·")], screens=screens)) == "FAIL: tab 5 does not show 'up ·'"


# Row 2: without the request a scenario is about, nothing else counts.


@pytest.mark.parametrize("texts", [[("1", "up ·")], [("1", "nowhere")]], ids=["text there", "text missing"])
def test_a_scenario_without_its_request_is_not_verified(texts):
    m = Measured("x", texts=texts, screens={"1": DASHBOARD}, unmet=["the server never got GET /introspection"])

    assert judge(m).startswith("NOT VERIFIED: the server never got GET /introspection")


def test_what_else_went_wrong_is_still_told():
    m = Measured("x", texts=[("1", "nowhere")], screens={"1": DASHBOARD}, unmet=["no request"])

    assert judge(m) == "NOT VERIFIED: no request (and: tab 1 does not show 'nowhere')"


def test_a_text_with_a_time_limit_has_to_be_read_in_time():
    m = Measured("x", texts=[("1", "up ·")], screens={"1": DASHBOARD}, read_by=6.5)

    assert judge(replace(m, read_at=6.7)) == "PASS"
    assert judge(replace(m, read_at=6.8)) == "NOT VERIFIED: the screen was read at 6.8 s, not 6.5 s"


# Row 3: every press within 1 s, at least 20 of them, every digit key among them.


def presses(count=20, slowest=0.05, keys="21314151"):
    made = [Press(keys[i % len(keys)], 0.05) for i in range(count)]
    return [Press(made[0].key, slowest), *made[1:]]


def test_a_press_of_one_second_passes_and_a_slower_one_fails():
    assert judge(Measured("x", presses=presses(slowest=1.0))) == "PASS"
    assert judge(Measured("x", presses=presses(slowest=1.01))) == "FAIL: key 2 took 1.01 s"


def test_a_press_that_was_never_handled_fails_even_when_it_cut_the_run_short():
    assert judge(Measured("x", presses=presses(count=2, slowest=None))) == "FAIL: key 2 was not handled"


def test_too_few_presses_or_a_digit_key_left_out_is_not_verified():
    assert judge(Measured("x", presses=presses(count=19))) == "NOT VERIFIED: 19 presses, not 20"
    assert judge(Measured("x", presses=presses(keys="213151"))) == "NOT VERIFIED: key 4 never pressed"


# Row 4: leaving with q.


@pytest.mark.parametrize(
    ("quit_", "verdict"),
    [
        (Quit(1.0, "0"), "PASS"),
        (Quit(1.01, "0"), "FAIL: q took 1.01 s"),
        (Quit(None, ""), "FAIL: q was not handled"),
        (Quit(0.3, "1"), "FAIL: exit status 1, not 0"),
        (Quit(0.3, "0", traceback=True), "FAIL: a traceback"),
        (Quit(0.3, "0", early=True), "FAIL: the program had ended before q"),
        (Quit(0.3, "0", in_flight=True), "PASS"),
        (Quit(0.3, "0", in_flight=False), "NOT VERIFIED: no request was in flight at q"),
    ],
    ids=["1.00 s", "1.01 s", "not handled", "status", "traceback", "ended early", "in flight", "claimed in flight"],
)
def test_q_has_to_end_the_program_cleanly_and_in_time(quit_, verdict):
    assert judge(Measured("x", quit=quit_)) == verdict


def test_a_scenario_may_expect_another_exit_status():
    assert judge(Measured("x", quit=Quit(0.0, "1"), status="1")) == "PASS"
    assert judge(Measured("x", quit=Quit(0.0, "0"), status="1")) == "FAIL: exit status 0, not 1"


# Row 5: nothing in a run counts unless its control passed.


def control(slowest=0.05, status="0"):
    return Measured("control", presses=presses(slowest=slowest), quit=Quit(0.3, status))


def test_a_run_with_a_good_control_keeps_each_verdict():
    failing = Measured("gzip", texts=[("1", "compressed")])

    assert judge_run([control(slowest=0.3), Measured("wide"), failing]) == {
        "control": "PASS",
        "wide": "PASS",
        "gzip": "FAIL: tab 1 does not show 'compressed'",
    }


@pytest.mark.parametrize(
    ("measured", "why"),
    [
        ([control(slowest=0.31)], "key 2 took 0.31 s"),
        ([control(status="1")], "exit status 1, not 0"),
        ([], "it did not run"),
        ([Measured("control")], "no digit key was measured"),
    ],
    ids=["slow", "status", "missing", "unmeasured"],
)
def test_a_run_without_a_good_control_is_void(measured, why):
    failing = Measured("gzip", texts=[("1", "compressed")])
    verdicts = judge_run([*measured, Measured("wide"), failing])

    assert verdicts["wide"] == verdicts["gzip"] == f"NOT VERIFIED: the run is void, control: {why}"
    assert "PASS" not in verdicts.values()


# Row 6: the Inspector after r1 was selected while the first trace of r0 was late.

R0 = "╭─ Inspector ─╮\n│ run r0 · ssss · completed │\n│ [0] k :: t :: trace-of-r0 │"
R1 = R0.replace("r0", "r1")
CLEAN_END = Quit(0.3, "0")
R1_HEADER = "╭─ Inspector ─╮\n│ run r1 · ssss · completed │\n│ (loading…) │"


@pytest.mark.parametrize(
    ("screens", "verdict"),
    [
        ([DASHBOARD, R0, R1_HEADER, R1, R1], "PASS"),
        ([R1, DASHBOARD], "FAIL: the last screen is not r1 with its trace"),
        ([R1, "Pane is dead"], "FAIL: the last screen is not r1 with its trace"),
        ([R1_HEADER.replace("(loading…)", "trace-of-r0"), R1], "FAIL: the Inspector showed r0's steps under r1"),
        ([R0, R0], "FAIL: the Inspector never showed r1 with its trace"),
        ([DASHBOARD], "FAIL: the Inspector never showed r1 with its trace"),
        ([R1_HEADER], "FAIL: the Inspector never showed r1 with its trace"),
        ([R1, R0], "FAIL: the Inspector showed r0 after r1"),
        ([R1_HEADER, R0, R1], "FAIL: the Inspector showed r0 after r1"),
        ([R1, R1_HEADER.replace("(loading…)", "trace-of-r0")], "FAIL: the Inspector showed r0's steps under r1"),
    ],
    ids=["r0 first", "dashboard after", "dead after", "mixed first", "only r0", "no inspector", "no trace", "r0 last", "r0 between", "r0's steps"],
)
def test_the_inspector_ends_on_the_latest_selection(screens, verdict):
    assert judge(late_answer("late-answer", screens, CLEAN_END, late_request_logged=True)) == verdict


def test_a_program_that_crashed_on_the_late_answer_fails():
    end = Quit(0.0, "1", traceback=True, early=True)
    verdict = judge(late_answer("late-answer", [R1], end, late_request_logged=True))

    assert verdict == "FAIL: the program had ended before q; exit status 1, not 0; a traceback"


def test_without_the_late_request_the_sequence_shows_nothing():
    verdict = judge(late_answer("late-answer", [R1], CLEAN_END, late_request_logged=False))

    assert verdict == "NOT VERIFIED: no trace of r0 was on its way when r1 was selected"


# T-0055: the Inspector while the trace of r1 is on its way.


@pytest.mark.parametrize(
    ("before", "screen", "seconds", "verdict"),
    [
        (R0, R1_HEADER, 0.4, "PASS"),
        (R0, R0, 3.0, "FAIL: the Inspector does not name r1; (loading…) is not there; the trace of r0 is still there"),
        (R0, R0.replace("run r0", "run r1"), 3.0, "FAIL: (loading…) is not there; the trace of r0 is still there"),
        (R0, R1_HEADER + "trace-of-r0", 0.4, "FAIL: the trace of r0 is still there"),
        (R0, R1, 0.4, "FAIL: (loading…) is not there"),
        (R0, R1_HEADER, 3.3, "FAIL: it took 3.3 s, not 3.2 s"),
        (DASHBOARD, R1_HEADER, 0.4, "NOT VERIFIED: the trace of r0 was not on the screen before the key"),
        (R1_HEADER.replace("r1", "r0"), R1_HEADER, 0.4, "NOT VERIFIED: the trace of r0 was not on the screen before the key"),
    ],
    ids=["loading", "nothing changed", "only the name", "both", "already there", "late", "no inspector", "r0 not there yet"],
)
def test_the_inspector_says_that_r1_is_loading(before, screen, seconds, verdict):
    assert judge(loading("loading", before, screen, CLEAN_END, seconds=seconds, limit=3.2)) == verdict


# Row 7: the two scenarios that are about no single request.

TOKEN_LINE = "cantus tui: error: CANTUS_SERVE_BEARER_TOKEN holds a character that cannot be sent"


def test_a_token_that_cannot_be_sent_ends_with_a_message_and_status_1():
    end = Quit(0.0, "1")

    assert judge(bad_token("bad-token", TOKEN_LINE, end, secret="PROBE", message="cannot be sent")) == "PASS"


def test_a_printed_token_a_traceback_and_status_0_all_fail():
    end = Quit(0.0, "0", traceback=True)
    verdict = judge(bad_token("bad-token", "Traceback ... PROBE", end, secret="PROBE", message="cannot be sent"))

    assert verdict == (
        "FAIL: the token is on the screen; the message is missing; exit status 0, not 1; a traceback"
    )


def test_a_program_that_keeps_running_with_such_a_token_fails():
    verdict = judge(bad_token("bad-token", TOKEN_LINE, Quit(None, ""), secret="PROBE", message="cannot be sent"))

    assert verdict == "FAIL: the program did not end"


@pytest.mark.parametrize("status", ["126", "127"])
def test_a_command_that_could_not_be_started_shows_nothing(status):
    end = Quit(0.0, status)
    verdict = judge(bad_token("bad-token", "not found", end, secret="PROBE", message="cannot be sent"))

    assert verdict == "NOT VERIFIED: the command could not be started"


@pytest.mark.parametrize("output", ["x PROBE12 y", "│ key PRO   │\n│ BE12      │", "| PROBE\n12"])
def test_a_credential_in_the_output_of_a_redirect_fails_also_when_a_frame_breaks_it(output):
    assert judge(redirect("redirect", ["", output], "PROBE12")) == "FAIL: the credential is 1 times in the output"


def test_a_redirect_without_the_credential_is_judged_by_the_rest():
    assert redirect("redirect", ["HTTP 302", ""], "PROBE12").failed == []


STEPS = ["run a1 · tool:add · completed\n[0] keys=['a', 'b']", "run b2 · tool:add · error\n[0] keys=['wrong']"]
OWN = [["· completed", "keys=['a', 'b']"], ["· error", "keys=['wrong']"]]
MIXED = STEPS[0].replace("completed", "error")


@pytest.mark.parametrize(
    ("calls", "traces", "verdict"),
    [
        ([200, 422], STEPS, "PASS"),
        ([200, None], STEPS, "NOT VERIFIED: a Tool call did not reach the server"),
        ([200, 200], [STEPS[0], STEPS[0]], "FAIL: run 2 does not show its own steps; run 2 also shows steps of run 1"),
        ([200, 422], [f"{STEPS[0]}\n[1] keys=['wrong']", STEPS[1]], "FAIL: run 1 also shows steps of run 2"),
        ([200, 422], [MIXED, STEPS[1]], "FAIL: run 1 does not show its own steps"),
        ([200, 422], STEPS[::-1], (
            "FAIL: run 1 does not show its own steps; run 1 also shows steps of run 2; "
            "run 2 does not show its own steps; run 2 also shows steps of run 1"
        )),
    ],
    ids=["own steps", "call lost", "same steps", "both runs' steps", "other header", "swapped"],
)
def test_each_run_of_a_real_server_shows_its_own_steps(calls, traces, verdict):
    assert judge(real_server(calls, traces, OWN)) == verdict


def test_two_runs_with_equal_expected_steps_cannot_be_told_apart():
    verdict = judge(real_server([200, 200], [STEPS[0]] * 2, [OWN[0]] * 2))

    assert verdict == "NOT VERIFIED: both runs have the same steps"


# Row 8: the server's log says when each request began and how it ended.


@pytest.fixture
def server(tmp_path):
    """Starts server.py in a mode; gives a function that sends a request and one that reads the log."""
    mode = tmp_path / "x.mode"
    with socket.socket() as s:
        s.bind(("127.0.0.1", 0))
        port = s.getsockname()[1]
    mode.write_text("fast")
    script = pathlib.Path(__file__).with_name("server.py")
    process = subprocess.Popen([sys.executable, script, str(port), str(mode)])

    def ask(word, path):
        mode.write_text(word)
        for _ in range(100):
            try:
                connection = socket.create_connection(("127.0.0.1", port), timeout=10)
                break
            except ConnectionRefusedError:
                time.sleep(0.05)
        connection.sendall(f"GET {path} HTTP/1.1\r\nHost: x\r\nConnection: close\r\n\r\n".encode())
        return connection

    def log(until, seconds=5):
        """The log's lines as (event, request, rest) once there are ``until`` of them."""
        file, end = tmp_path / "x.log", time.time() + seconds
        while time.time() < end:
            lines = file.read_text().splitlines() if file.exists() else []
            if len(lines) >= until:
                break
            time.sleep(0.05)
        rows = [line.split(maxsplit=3) for line in lines]
        assert all(abs(float(when) - time.time()) < 20 for _, when, _, _ in rows)
        return [(event, number, rest) for event, _, number, rest in rows]

    yield ask, log
    process.terminate()
    process.wait()


def read(connection):
    data = b""
    while piece := connection.recv(65536):
        data += piece
    connection.close()
    return data


def test_an_answered_request_has_a_start_and_an_end(server):
    ask, log = server
    read(ask("fast", "/health"))

    assert log(2) == [("start", "1", "fast /health"), ("end", "1", "sent")]


def test_a_request_still_being_sent_has_only_a_start_and_ends_as_gone_when_its_client_leaves(server):
    ask, log = server
    connection = ask("drip-health", "/health")
    assert log(2, seconds=1.5) == [("start", "1", "drip-health /health")]

    connection.close()

    assert log(2) == [("start", "1", "drip-health /health"), ("end", "1", "gone")]


# Row 9: `chunks` ends well before the deadline.


def test_chunks_sends_256_kilobytes_of_json_one_byte_at_a_time(server):
    ask, _ = server
    raw = read(ask("chunks", "/introspection")).partition(b"\r\n\r\n")[2]

    chunks = raw.split(b"\r\n")
    assert raw.endswith(b"0\r\n\r\n")
    sizes, body = chunks[:-3:2], b"".join(chunks[1:-3:2])
    assert set(sizes) == {b"1"}
    assert len(body) == 262_144
    assert [s["id"] for s in json.loads(body)["sessions"]] == ["r0", "r1", "r2", "r3"]


# Every scenario of the table names a text (ticket-rules, section 3).


@pytest.mark.parametrize(("name", "scenario"), list({**run.TOGETHER, **run.ALONE}.items()))
def test_every_scenario_names_a_text_and_no_text_is_there_before_the_answer(name, scenario):
    assert scenario.texts
    if name not in ("control", "quit-poll", "quit-refresh", "quit-trace"):
        fast = ["up · cantus stub", "runs 3 ·", "[0] k :: t :: trace-of-r0", "run r0 ·"]
        assert not all(any(text in line for line in fast) for _, text in scenario.texts)


# Row 1 again, with a screen that went through a real terminal.


def test_the_text_search_works_on_a_captured_screen(tmp_path):
    (tmp_path / "screen").write_text(DASHBOARD)
    terminal = run.Terminal(f"e0005-test-{tmp_path.name}", tmp_path)
    try:
        terminal.start(f"cat '{tmp_path / 'screen'}'; sleep 30", {})
        assert run.wait(lambda: "timed out" in terminal.screen(), 5)
        screens = {"1": terminal.screen()}
    finally:
        terminal.close()

    found = [("1", "· 499000 hidden"), ("1", "/introspection timed out")]
    assert judge(Measured("x", texts=found, screens=screens)) == "PASS"
    missing = Measured("x", texts=[("1", "/health timed out")], screens=screens)
    assert judge(missing) == "FAIL: tab 1 does not show '/health timed out'"


# T-0054: a start or a run that fails, in several modes.
SECRETS = {"token": "tok12", "password": "pwa/pwb"}
LINE = "cantus tui: error: the line"
CRASH = "Traceback\n│ cantus/tui/client.py:1 in _fetch │\nExceptionGroup: at x [OverflowError at y]"


def failed_with(output: str, end: Quit = Quit(1.0, "1"), secrets=SECRETS, **expected):
    expected = expected or {"line": LINE}
    return judge(failure("url", {"bearer": ("nothing", Quit(1.0, "1")), "none": (output, end)}, secrets, **expected))


def test_a_failure_with_its_line_passes_in_every_mode():
    outputs = {mode: (f"{LINE}\n", Quit(1.0, "1")) for mode in ("bearer", "none")}
    assert judge(failure("url", outputs, SECRETS, line=LINE)) == "PASS"


@pytest.mark.parametrize(
    ("output", "told"),
    [
        ("tok\n│12", "none: token 1 times"),
        ("tok12 pwb", "none: token 1 times; none: password 1 times"),
        ("pwa%2Fpwb", "none: password 1 times"),
        ("bmFtZTpwd2EvcHdi", "none: password 1 times"),  # name:pwa/pwb in base64
        ("bmFtZTo=", "none: user 1 times"),  # name:
    ],
)
def test_a_secret_in_any_form_fails(output, told):
    outputs = {"none": (f"{LINE}\n{output}", Quit(1.0, "1"))}
    assert judge(failure("url", outputs, {**SECRETS, "user": "name"}, line=LINE)) == f"FAIL: {told}"


def test_a_failure_is_judged_by_line_traceback_and_status():
    assert "bearer: the line is missing" in failed_with(LINE)
    assert "none: a traceback" in failed_with(f"{LINE} Traceback")
    assert "none: exit status 0, not 1" in failed_with(LINE, Quit(1.0, "0"))
    assert "none: the program did not end" in failed_with(LINE, Quit(None, ""))


def test_a_crash_needs_its_traceback_with_a_frame_of_the_client():
    outputs = {"none": (CRASH, Quit(1.0, "1"))}
    assert judge(failure("proxy-port", outputs, SECRETS, words=("OverflowError",))) == "PASS"
    assert "OverflowError is missing" in judge(failure("proxy-port", {"none": (CRASH[:60], Quit(1.0, "1"))}, SECRETS, words=("OverflowError",)))


@pytest.mark.parametrize(
    ("end", "secrets", "why"),
    [(Quit(0.1, "127"), SECRETS, "could not be started"), (Quit(1.0, "1"), {"token": ""}, "token is empty")],
)
def test_a_failure_that_shows_nothing_is_not_verified(end, secrets, why):
    verdict = failed_with(LINE, end, secrets)
    assert verdict.startswith("NOT VERIFIED: ") and why in verdict


# T-0068: an interval that cannot work is refused, one that can draws and refreshes.

REFUSED = {"output": f"usage: cantus tui\n{LINE}\n", "end": Quit(0.4, "2"), "requests": 0}
RUNS = {"screen": DASHBOARD, "presses": [Press("3", 0.1)], "requests": 3, "end": Quit(0.3, "0")}


def intervals(refused=REFUSED, runs=RUNS, line=LINE):
    return judge(interval("interval", {"-1": refused}, {"0.01": (runs, 2, 4)}, line=line))


def test_an_interval_refused_and_one_that_runs_pass():
    assert intervals() == "PASS"


@pytest.mark.parametrize(
    ("changed", "told"),
    [
        ({"end": Quit(None, "")}, "-1: the program did not end"),
        ({"end": Quit(0.4, "0")}, "-1: exit status 0, not 2"),
        ({"output": "usage: cantus tui\n"}, "-1: the line is missing"),
        ({"output": f"{LINE}\n"}, "-1: the usage is missing"),
        ({"output": f"usage: cantus tui\n{LINE}\nTraceback"}, "-1: a traceback"),
        ({"requests": 1}, "-1: 1 requests reached the server"),
    ],
)
def test_an_interval_that_is_not_refused_as_it_should_fails(changed, told):
    assert intervals(refused={**REFUSED, **changed}) == f"FAIL: {told}"


@pytest.mark.parametrize(
    ("changed", "told"),
    [
        ({"screen": ""}, "0.01: the dashboard is not there"),
        ({"presses": [Press("3", None)]}, "0.01: key 3 was not handled"),
        ({"presses": [Press("3", 1.2)]}, "0.01: key 3 took 1.20 s"),
        ({"presses": []}, "0.01: no key was pressed"),
        ({"requests": 1}, "0.01: 1 refreshes, not at least 2"),
        ({"requests": 9}, "0.01: 9 refreshes, not at most 4"),
        ({"end": Quit(None, "")}, "0.01: q was not handled"),
    ],
)
def test_an_interval_that_should_work_and_does_not_fails(changed, told):
    assert intervals(runs={**RUNS, **changed}) == f"FAIL: {told}"


def test_an_interval_whose_command_could_not_be_started_shows_nothing():
    assert intervals(refused={**REFUSED, "end": Quit(0.1, "127")}).startswith("NOT VERIFIED: -1: ")


# TLS servers (T-0069).


@pytest.mark.parametrize(
    ("asked", "slowest", "told"),
    [
        (3, 0.3, "PASS"),
        (3, 0.8, "FAIL: key 3 took 0.80 s"),
        (0, 0.1, "NOT VERIFIED: the server got no request"),
    ],
)
def test_a_tls_server_is_reached_and_does_not_hold_the_keys(asked, slowest, told):
    presses = [Press(key, 0.05) for key in "3132341535" * 2] + [Press("3", slowest)]
    assert judge(tls("t", asked=asked, presses=presses)) == told
