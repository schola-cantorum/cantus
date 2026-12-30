"""A token that a server sends back is drawn as ``***`` (T-0088).

The numbers are the rows of ``.proj.specs/0006-token-recipient/reports/T-0088/test-plan.md``; the rows about the report
of a crash are in ``test_crash_report.py``. No client here connects to anything but a listener of its test.
"""

from __future__ import annotations

import json
import re
import secrets
import subprocess
import sys
from pathlib import Path
from types import SimpleNamespace
from typing import Any
from urllib.parse import quote

import pytest

pytest.importorskip("textual")

from cantus.tui import widgets
from cantus.tui.app import CantusTUI, _over
from cantus.tui.client import TIMED_OUT, TOO_LARGE, FetchResult, IntrospectionClient
from cantus.tui.widgets import (
    DataflowPane,
    HealthPane,
    InspectorPane,
    PermissionsPane,
    QueuePane,
    SessionsPane,
    ToolsPane,
)
from tests.tui import loopback
from tests.tui.held import EVERY
from tests.tui.leaks import VARIABLES
from tests.tui.test_server_values import StubClient, _drawn_rows, _drawn_text, _everywhere

pytestmark = pytest.mark.anyio("asyncio")
ROOT = Path(__file__).resolve().parents[2]
PANES = [SessionsPane, ToolsPane, QueuePane, PermissionsPane, DataflowPane, InspectorPane, HealthPane]


class Echo(IntrospectionClient):
    """A client of the dashboard's own kind, with its token, whose answers are given. It never connects."""

    def __init__(self, answers: StubClient, mode: str = "bearer") -> None:
        super().__init__("http://127.0.0.1:9", auth_mode=mode)
        self.answers = answers
        self.asked: list[str] = []
        self.trace: FetchResult | None = None

    async def snapshot(self) -> FetchResult:
        return await self.answers.snapshot()

    async def health(self) -> FetchResult:
        return await self.answers.health()

    async def workflow(self, run_id: str) -> FetchResult:
        self.asked.append(run_id)
        return self.trace or await self.answers.workflow(run_id)


@pytest.fixture
def token(monkeypatch: pytest.MonkeyPatch) -> str:
    """Of 8 to 32 characters, at random."""
    made = "t" + secrets.token_hex(16)[: 7 + secrets.randbelow(25)]
    monkeypatch.setenv(VARIABLES["bearer"], made)
    return made


async def settled(app: CantusTUI, pilot: Any) -> None:
    for _ in range(200):
        await pilot.pause()
        if all(_over(worker) for worker in (app._refreshing, app._tracing)):
            break
    await pilot.pause()


def drawn_in(app: CantusTUI) -> dict[str, Any]:
    """What stands in each pane: the cells of a table, the text of any other."""
    panes = {cls.__name__: app.query_one(cls) for cls in PANES}
    return {name: _drawn_rows(pane) if hasattr(pane, "row_count") else _drawn_text(pane) for name, pane in panes.items()}


async def drawn(client: Any) -> dict[str, Any]:
    app = CantusTUI(client=client, poll_interval=EVERY)
    async with app.run_test(size=(120, 40)) as pilot:
        await settled(app, pilot)
        return drawn_in(app)


VALUES = {
    "the token": "TOKEN",
    "once": "a-TOKEN-b",
    "twice": "TOKEN.TOKEN",
    # Row 2. The ids of runs end at 8 characters, Health at 24, an arrow and the header at 80, all others at 500.
    **{f"across {limit}": "x" * (limit - 3) + "TOKENy" for limit in (8, 24, 80, 500)},
    "the mask is cut": "x" * 6 + "TOKEN",
    "beside an escape": "\x1bTOKEN\x1b",
}


@pytest.mark.parametrize("value", list(VALUES.values()), ids=list(VALUES))
async def test_every_field_of_every_pane_is_drawn_with_the_mask(value: str, token: str) -> None:
    """Rows 1 and 2: as a pane without a mask draws the same value with ``***`` in place of the token."""
    ours = await drawn(Echo(_everywhere(value.replace("TOKEN", token))))
    theirs = await drawn(_everywhere(value.replace("TOKEN", "***")))
    for pane, text in theirs.items():
        assert "**" in str(text) or value.startswith("xxxxxxxx"), f"the value is not in {pane}"
        assert ours[pane] == text
    assert "**" in str(theirs)


async def test_the_header_of_the_inspector_follows_what_is_drawn(token: str) -> None:
    """Row 2: a change behind the 80 characters of the value, but inside the 80 that are drawn."""
    answers = _everywhere("x")
    session = {"id": "r0", "status": "completed", "source": "before"}
    answers.results["snapshot"] = {"sessions": [session]}
    client = Echo(answers)
    # Nothing but the header is drawn again then, and that only when it reads otherwise.
    client.trace = FetchResult(ok=False, error=TOO_LARGE, status=200)
    app = CantusTUI(client=client, poll_interval=EVERY)
    async with app.run_test(size=(120, 40)) as pilot:
        await settled(app, pilot)
        for word in ("before", "after"):
            answers.results["snapshot"] = {"sessions": [{**session, "source": token * 8 + "z" * 20 + word}]}
            await pilot.press("r")
            await settled(app, pilot)
            assert _drawn_text(app.query_one(InspectorPane)).splitlines()[0] == f"run r0 · {'***' * 8}{'z' * 20}{word} · completed"


# --- numbers, and which tokens (rows 3 and 4) -------------------------------------------------


@pytest.mark.parametrize(("number", "text", "short"), [(12345678, "***", "***"), (9123456789, "9***9", "9***9"), (-12345678, "-***", "-***")])
async def test_a_number_is_masked_as_its_text(number: int, text: str, short: str, monkeypatch: pytest.MonkeyPatch) -> None:
    """Row 3: in a column for counts too, and never ``?``."""
    monkeypatch.setenv(VARIABLES["bearer"], "12345678")
    answers = StubClient(
        snapshot={
            "sessions": [{"id": number, "source": number, "status": float(f"{number}.5"), "started_at": number, "event_count": number}],
            "tools": [{"name": number, "description": float(number), "args_schema": {"properties": {str(number): {}}}}],
            "queues": [{"channel": number, "kind": number, "depth": number}],
            "permissions": {"auth_mode": number, "gated_routes": [number]},
            "dataflow": {"nodes": [{"id": number, "kind": number}], "edges": [{"source": number, "target": number, "label": number}]},
        },
        health={"cantus_version": number},
        workflow={"steps": [{"index": number, "kind": number, "type": number, "summary": number}]},
    )
    seen = await drawn(Echo(answers))
    assert seen["SessionsPane"] == [[short, text, f"{text}.5", text, text]]
    assert seen["ToolsPane"] == [[text, f"{text}.0", text, ""]]
    assert seen["QueuePane"] == [[text, text, text]]
    assert seen["PermissionsPane"].splitlines()[0::3] == [f"auth_mode: {text}", f"gated_routes: {text}"]
    assert seen["DataflowPane"] == f"{text} [{text}]\n  --{text}--> {text}"
    assert seen["InspectorPane"] == f"run {short} · {text} · {text}.5\n\n[{text}] {text} :: {text} :: {text}"
    assert seen["HealthPane"] == f"up · cantus {text}\nruns 1 · running 0 · completed 0 · error 0\nmax queue depth {text} · auth {text}"


@pytest.mark.parametrize(
    ("mode", "token", "sent_back", "shown"),
    [
        ("bearer", "tok-4567", "tok-4567", "***"),
        ("bearer", "tok-456", "tok-456", "tok-456"),
        ("bearer", " tok-456", " tok-456", " tok-456"),
        ("bearer", " tok-4567", "tok-4567", "***"),
        ("bearer", " tok-4567", " tok-4567", " ***"),
        ("api-key", "tok-4567", "tok-4567", "***"),
        ("api-key", "tok-456", "tok-456", "tok-456"),
        ("none", "tok-4567", "tok-4567", "tok-4567"),
        ("bearer", "", "", ""),
        ("bearer", "tok-4567", "TOK-4567", "TOK-4567"),
        ("bearer", "tok-4567", "tok-456 7", "tok-456 7"),
    ],
)
async def test_a_token_of_eight_characters_is_masked(mode: str, token: str, sent_back: str, shown: str, monkeypatch: pytest.MonkeyPatch) -> None:
    """Row 4. The last two are no promise but what the page says: another case, and a token that is split, are shown."""
    for variable in VARIABLES.values():
        monkeypatch.setenv(variable, token)
    seen = await drawn(Echo(_everywhere(sent_back), mode))
    assert seen["ToolsPane"] == [[shown, shown, shown or "\u2014", ""]]


# --- what it costs (rows 5 and 6) -------------------------------------------------------------


class Counted(str):
    """A text that counts what a search passes over, and can be read in no other way than ``find`` and slices."""

    looked = 0

    def __str__(self) -> str:
        return self

    def find(self, what: str, start: int = 0, end: int | None = None) -> int:  # type: ignore[override]
        last = len(self) if end is None else min(end, len(self))
        hit = str.find(self, what, start, last)
        Counted.looked += (hit + len(what) if hit >= 0 else last) - start
        return hit

    def __getitem__(self, part: Any) -> str:
        cut = str.__getitem__(self, part)
        if len(cut) > 2000:
            raise AssertionError("a long slice")
        return cut

    def _refuses(self, *_: Any, **__: Any) -> Any:
        raise AssertionError("read as a whole")

    __iter__ = __contains__ = __add__ = __mul__ = __mod__ = __format__ = __repr__ = _refuses  # type: ignore[assignment]
    replace = split = rsplit = splitlines = partition = rpartition = index = rfind = rindex = count = _refuses  # type: ignore[assignment]
    encode = translate = join = strip = lstrip = rstrip = lower = upper = casefold = format = expandtabs = _refuses  # type: ignore[assignment]


@pytest.fixture(params=[8, 32, 200])
def long_token(request: pytest.FixtureRequest, monkeypatch: pytest.MonkeyPatch) -> str:
    token = "a" * (request.param - 1) + "b"
    monkeypatch.setenv(VARIABLES["bearer"], token)
    return token


def costly(token: str, limit: int) -> list[tuple[Counted, int, str]]:
    """Values, how much of each may be looked at (reading 7), and what is drawn of it."""
    n = len(token)
    almost, tokens = 2 * (limit + n), (limit // 3 + 2) * n
    late = "x" * (limit - 3) + token
    return [
        (Counted("a" * 900_000), almost, "a" * limit + "\u2026"),
        (Counted((token[:-1] + "c") * (900_000 // n)), almost, ((token[:-1] + "c") * limit)[:limit] + "\u2026"),
        (Counted(token * (900_000 // n)), tokens, ("***" * limit)[:limit] + "\u2026"),
        (Counted(late + "a" * 900_000), almost, late[: limit - 3] + "***\u2026"),
    ]


@pytest.mark.parametrize("kind", range(4), ids=["one letter", "almost", "tokens", "at the end"])
async def test_masking_looks_at_no_more_than_the_limit_needs(kind: int, long_token: str, monkeypatch: pytest.MonkeyPatch) -> None:
    """Row 5, at a pane for each limit."""
    calls = {
        500: lambda value: ({"tools": [{"name": "x", "description": value}]}, "ToolsPane", [["x", "SHOWN", "\u2014", ""]]),
        80: lambda value: ({"dataflow": {"nodes": [{"id": "n"}], "edges": [{"source": "n", "target": value}]}}, "DataflowPane", "n []\n  ----> SHOWN"),
        24: lambda value: ({"permissions": {"auth_mode": value}}, "HealthPane", None),
    }
    for limit, call in calls.items():
        value, bound, shown = costly(long_token, limit)[kind]
        snapshot, pane, expected = call(value)
        app = CantusTUI(client=Echo(StubClient(snapshot, {}, {})), poll_interval=EVERY)
        async with app.run_test(size=(120, 40)) as pilot:
            await settled(app, pilot)
            Counted.looked = 0
            if limit == 24:  # ``Permissions`` draws it too, with a limit of its own
                app.query_one(HealthPane).update_health(reachable=True, snapshot=snapshot, health={})
                assert _drawn_text(app.query_one(HealthPane)).endswith(f"auth {shown}")
            else:
                app._start_refresh()
                await settled(app, pilot)
                assert str(drawn_in(app)[pane]) == str(expected).replace("SHOWN", shown)
        assert 0 < Counted.looked <= bound, limit


COSTLY = r"""
import asyncio, os, sys, time
from cantus.tui.app import CantusTUI
from cantus.tui.client import FetchResult, IntrospectionClient
from cantus.tui.widgets import DataflowPane
token = "a" * 31 + "b"
os.environ["CANTUS_SERVE_BEARER_TOKEN"] = token
label = token + "a" * 900_000
class Client(IntrospectionClient):
    async def snapshot(self):
        edges = [{"source": "n", "target": "m", "label": label} for _ in range(999)]
        return FetchResult(ok=True, data={"dataflow": {"nodes": [{"id": "n"}, {"id": "m", "label": label}], "edges": edges}}, status=200)
    async def health(self):
        return FetchResult(ok=True, data={}, status=200)
begun = []
async def leave(pilot):
    await pilot.press("4")
    for _ in range(600):
        if "--***a" in pilot.app.query_one(DataflowPane).visual.plain:
            break
        await asyncio.sleep(0.05)
    else:
        print("not drawn")
    begun.append(time.process_time())
    pilot.app.query_one(DataflowPane).update_dataflow((await pilot.app._client.snapshot()).data["dataflow"])
    await pilot.press("q")
app = CantusTUI(client=Client("http://127.0.0.1:9", auth_mode="bearer"), poll_interval=0.01)
app.run(headless=True, auto_pilot=leave)
print(f"{time.process_time() - begun[0]:.3f}")
"""


async def test_the_costly_answer_is_drawn_and_q_ends_the_program_within_a_second() -> None:
    """Row 6: a label of 900,000 characters, nearly the token again and again, that 999 edges have and lead to.

    The app draws it again and again meanwhile, and once more before the key at least. It is a second of the processor, so that a busy computer counts less, on
    Linux and macOS with Python 3.10 to 3.15. The second that a user waits is measured in stage 8.
    """
    took = []
    for _ in range(3):  # the best of them: a crowded computer slows the processor's work too
        done = subprocess.run([sys.executable, "-c", COSTLY], cwd=ROOT, capture_output=True, text=True, timeout=60)
        assert "not drawn" not in done.stdout and done.returncode == 0, done.stderr[-1500:]
        took.append(float(done.stdout))
        if took[-1] < 1.0:
            return
    assert min(took) < 1.0, took


# --- what stays as it came (rows 9 to 11) -----------------------------------------------------


async def test_the_app_asks_for_the_run_and_tells_runs_apart_by_the_real_id(token: str) -> None:
    """Row 9."""
    answers = _everywhere("x")
    runs = [{"id": f"{at}{token}", "source": f"run-{at}", "status": "running"} for at in ("", "a", "b")]
    # Drawn as "xxxxxx**" both.
    runs += [{"id": f"xxxxxx{token}{end}", "source": f"run-{end}", "status": "running"} for end in "cd"]
    answers.results["snapshot"] = {"sessions": runs}
    client = Echo(answers)
    app = CantusTUI(client=client, poll_interval=EVERY)
    async with app.run_test(size=(120, 40)) as pilot:
        await settled(app, pilot)
        app.query_one(SessionsPane).focus()
        for number, run in enumerate(runs):
            if number:
                await pilot.press("down")
                for _ in range(200):
                    if len(client.asked) > number:
                        break
                    await pilot.pause(0.01)
            assert client.asked[-1] == run["id"]
        assert app.query_one(SessionsPane).current_run_id() == runs[-1]["id"]
        answers.results["snapshot"] = {"sessions": [runs[4], *runs[:4]]}
        await pilot.press("r")
        await settled(app, pilot)
        sessions = app.query_one(SessionsPane)
        assert sessions.cursor_row == 0 and sessions.current_run_id() == runs[-1]["id"]
        assert _drawn_rows(sessions)[0][0] == _drawn_rows(sessions)[4][0] == "xxxxxx**"


async def test_a_tool_is_active_and_edges_are_joined_by_the_real_names(token: str) -> None:
    """Row 9: also beside names that look the same when they are masked."""
    tools = [{"name": name} for name in (token, "***")]
    nodes = [{"id": token, "label": "the token"}, {"id": "***", "label": "stars"}]
    edges = [{"source": token, "target": "***", "label": "e"}, {"source": "***", "target": token, "label": "f"}]
    snapshot = {
        "sessions": [{"id": "r0", "status": "running", "source": f"tool:{token}"}],
        "tools": tools,
        "dataflow": {"nodes": nodes, "edges": edges},
    }
    seen = await drawn(Echo(StubClient(snapshot, {}, {})))
    assert [(row[0], row[-1]) for row in seen["ToolsPane"]] == [("***", "active"), ("***", "")]
    assert seen["DataflowPane"] == "the token []\n  --e--> stars\nstars []\n  --f--> the token"


@pytest.mark.parametrize(
    ("known", "error"),
    [("completed", ""), ("completed", TOO_LARGE), (TIMED_OUT, TIMED_OUT), (TOO_LARGE, TOO_LARGE), ("unreachable", ""), ("(loading", "")],
)
async def test_a_token_that_is_a_word_of_the_dashboard_changes_nothing_that_it_does(known: str, error: str, monkeypatch: pytest.MonkeyPatch) -> None:
    """Row 9: what the app decides goes by the value that came, and its own words are not masked."""
    monkeypatch.setenv(VARIABLES["bearer"], known)
    client = Echo(StubClient({"sessions": [{"id": "r0", "status": "completed", "source": known}]}, {}, {"steps": []}))
    if error:
        client.trace = FetchResult(ok=False, error=error, status=None if error == TIMED_OUT else 200)
    app = CantusTUI(client=client, poll_interval=EVERY)
    async with app.run_test(size=(120, 40)) as pilot:
        await settled(app, pilot)
        for _ in range(2):
            await pilot.press("r")
            await settled(app, pilot)
        seen = drawn_in(app)
    status = "***" if known == "completed" else "completed"
    assert seen["SessionsPane"] == [["r0", "***", status, "", "0"]]
    assert "completed 1" in seen["HealthPane"]
    if client.trace is None:
        assert len(client.asked) == 3 and seen["InspectorPane"].endswith("(no recorded steps for this run)")
    else:
        assert client.asked == ["r0"], "asked again"
        assert f"{error};" in seen["InspectorPane"] and "not asked" in seen["InspectorPane"]


async def test_the_data_of_a_result_is_as_it_came(token: str) -> None:
    """Row 10."""
    body = json.dumps({"id": token, token: [f"a {token}"]})

    async def script(peer: loopback.Peer) -> None:
        while await peer.request():
            await peer.send(f"HTTP/1.1 200 OK\r\ncontent-length: {len(body)}\r\n\r\n{body}".encode())

    async with loopback.serve(script) as server:
        client = IntrospectionClient(f"http://127.0.0.1:{server.port}", auth_mode="bearer")
        for result in (await client.snapshot(), await client.health(), await client.workflow(token)):
            assert result == FetchResult(ok=True, data=json.loads(body), status=200)


async def test_the_public_helpers_mask_nothing(token: str) -> None:
    """Row 11."""
    CantusTUI(client=Echo(_everywhere(token)))
    session = {"id": token, "source": f"tool:{token}", "status": "running"}
    assert widgets.short_id(token) == token[:8] and widgets.short_id(token, 99) == token
    assert token in widgets.format_step({"summary": token})
    assert token in widgets.format_replay([{"summary": token}])
    assert token in widgets.format_dataflow({"nodes": [{"id": token}]})
    assert widgets.format_inspector_header(token, session) == f"run {token[:8]} · tool:{token} · running"
    assert widgets.active_tool_names([session]) == {token}


async def test_a_pane_that_the_app_does_not_know_masks_nothing(token: str) -> None:
    """Row 11: one that a program adds, beside the app's own."""

    app = CantusTUI(client=Echo(_everywhere(token)), poll_interval=EVERY)
    async with app.run_test(size=(120, 40)) as pilot:
        await app.mount(QueuePane(id="more"))
        await settled(app, pilot)
        more = app.query_one("#more", QueuePane)
        more.update_queues([{"channel": token, "kind": "k"}])
        assert _drawn_rows(more) == [[token, "k", "\u2014"]]
        assert _drawn_rows(app.query_one("#queue", QueuePane))[0][0] == "***"


class Wraps:
    """A client of one's own around one of ours."""

    def __init__(self, inside: Echo) -> None:
        self.inside = inside
        self.snapshot, self.health, self.workflow, self.aclose = inside.snapshot, inside.health, inside.workflow, inside.aclose


class NoConstructor(Echo):
    def __init__(self, answers: StubClient) -> None:
        self.answers, self.asked, self.trace = answers, [], None

    async def aclose(self) -> None:
        pass


class ItsOwn(NoConstructor):
    """The attribute of that name is not ours."""

    def __init__(self, answers: StubClient) -> None:
        super().__init__(answers)
        self._credential: Any = "a login"


class Refuses(NoConstructor):
    @property
    def _credential(self) -> Any:  # type: ignore[override]
        raise RuntimeError


@pytest.mark.parametrize("made", [lambda answers: answers, lambda answers: Wraps(Echo(answers)), NoConstructor, ItsOwn, Refuses], ids=["one's own", "wraps", "no constructor", "its own", "refuses"])
async def test_a_client_without_a_known_token_works_and_masks_nothing(made: Any, token: str) -> None:
    """Row 11."""
    assert await drawn(made(_everywhere(token))) == await drawn(_everywhere(token))


# --- FetchResult.error (rows 5, 7 and 8) ------------------------------------------------------

SIGNS = [
    "tok-0123456789",
    "tok\\0123456789",
    "tok'0123456789",
    "t\\o'k\"0+/=.~%9",
    "\\tok0123456789",
    "'tok0123456789",
]


async def asked(answer: bytes, *, close: bool = False, **more: Any) -> FetchResult:
    """What a request to a listener here gives, which sends that answer."""

    async def script(peer: loopback.Peer) -> None:
        await peer.request()
        await peer.send(answer)
        if close:
            peer.writer.close()

    async with loopback.serve(script) as server:
        client = IntrospectionClient(f"http://127.0.0.1:{server.port}", auth_mode="bearer", **more)
        try:
            return await client.snapshot()
        finally:
            await client.aclose()


def refusal(detail: str) -> bytes:
    body = json.dumps({"detail": detail}).encode()
    return b"HTTP/1.1 401 No\r\ncontent-length: %d\r\n\r\n%s" % (len(body), body)


@pytest.mark.parametrize("known", SIGNS)
@pytest.mark.parametrize("before", [0, 3, 115, 119])
async def test_the_detail_of_a_refusal_is_masked_before_it_is_cut(before: int, known: str, monkeypatch: pytest.MonkeyPatch) -> None:
    """Rows 2 and 7: it is cut at 120."""
    monkeypatch.setenv(VARIABLES["bearer"], known)
    result = await asked(refusal("x" * before + known + "y" * 200))
    assert result.error == "HTTP 401: " + ("x" * before + "***" + "y" * 200)[:120]


@pytest.mark.parametrize("known", SIGNS)
@pytest.mark.parametrize("before", [0, *range(400, 500, 9)])
async def test_the_message_of_a_library_is_masked_before_it_is_cut(before: int, known: str, monkeypatch: pytest.MonkeyPatch) -> None:
    """Row 7: h11 quotes a header line that it does not understand, as a ``repr``. The whole is cut at 500."""
    monkeypatch.setenv(VARIABLES["bearer"], known)
    result = await asked(b"HTTP/1.1 200 OK\r\n" + b"x" * before + known.encode() + b"y" * 600 + b"\r\n\r\n")
    assert result.error is not None and result.error.startswith("RemoteProtocolError: ") and "x" * min(before, 440) in result.error
    written = known.replace("\\", "\\\\")
    assert not [at for at in range(len(written) - 4) if written[at : at + 5] in result.error], result.error
    assert len(result.error) <= 500 and ("***" in result.error or before > 440)


async def test_the_words_of_the_client_are_not_masked(monkeypatch: pytest.MonkeyPatch) -> None:
    """Row 7: with a token that is that text. What a message says is masked, the type in front of it is not."""

    async def with_token(known: str, answer: bytes, **more: Any) -> str | None:
        monkeypatch.setenv(VARIABLES["bearer"], known)
        return (await asked(answer, **more)).error

    assert await with_token("timed out", b"", timeout=0.3) == "timed out"
    assert await with_token("invalid JSON", b"HTTP/1.1 200 OK\r\ncontent-length: 1\r\n\r\n{") == "invalid JSON"
    big = b"HTTP/1.1 200 OK\r\ncontent-length: 1100000\r\n\r\n" + b"x" * 1_100_000
    assert await with_token("response too large", big, timeout=10) == "response too large"
    packed = b"HTTP/1.1 200 OK\r\ncontent-encoding: gzip\r\ncontent-length: 1\r\n\r\nx"
    assert await with_token("compressed response", packed) == "compressed response"
    assert await with_token("HTTP 401", refusal("HTTP 401")) == "HTTP 401: ***"
    said = await with_token("RemoteProtocolError", b"HTTP/1.1 200 OK\r\nRemoteProtocolError\r\n\r\n")
    assert said is not None and said.startswith("RemoteProtocolError: ") and said.count("RemoteProtocolError") == 1 and "***" in said
    for known, call in (("client closed", "snapshot"), ("invalid run id", "")):
        monkeypatch.setenv(VARIABLES["bearer"], known)
        client = IntrospectionClient("http://127.0.0.1:9", auth_mode="bearer")
        if call:
            await client.aclose()
        assert (await client.snapshot() if call else await client.workflow("")).error == known
    monkeypatch.setenv(VARIABLES["bearer"], "not connected within")

    async def silent(peer: loopback.Peer) -> None:
        await peer.until_closed()

    async with loopback.serve(silent) as server:
        client = IntrospectionClient(f"https://127.0.0.1:{server.port}", auth_mode="bearer", timeout=0.3)
        assert (await client.snapshot()).error == "ConnectTimeout: not connected within 0.3 s"
    monkeypatch.setenv(VARIABLES["bearer"], "the proxy settings cannot be used")
    client = IntrospectionClient("https://server.invalid", auth_mode="bearer")
    monkeypatch.setenv("HTTPS_PROXY", "http://127.0.0.1:abc")
    assert (await client.snapshot()).error == "ConnectError: the proxy settings cannot be used"
    monkeypatch.setenv(VARIABLES["bearer"], "the URL has no host")
    assert (await IntrospectionClient("http:/x", auth_mode="bearer").snapshot()).error == "ConnectError: the URL has no host"


@pytest.mark.parametrize("kind", range(4), ids=["one letter", "almost", "tokens", "at the end"])
async def test_masking_a_detail_looks_at_no_more_than_its_limit_needs(kind: int, long_token: str, monkeypatch: pytest.MonkeyPatch) -> None:
    """Row 5, for the reason of a refusal."""
    value, bound, shown = costly(long_token, 120)[kind]
    monkeypatch.setattr("cantus.tui.client.json", SimpleNamespace(loads=lambda body: {"detail": value}))
    Counted.looked = 0
    assert (await asked(refusal("x"))).error == "HTTP 401: " + shown[:120]
    assert 0 < Counted.looked <= bound


@pytest.mark.parametrize("known", SIGNS)
async def test_every_written_form_of_the_token_is_masked(known: str) -> None:
    """Row 8. A ``repr`` of a ``repr`` is not promised: with a backslash in the token it is not found."""
    from cantus.tui._text import Mask  # here, so that ``red_green.py`` can run this file on the product without it

    coded = quote(known, safe="")
    for text in (known, repr(known), repr(known.encode()), repr(known + "'\""), coded, quote(known), coded.replace(".", "%2E")):
        masked = Mask(known).everywhere(f"<{text}|{text}>")
        inside = masked.replace("***", "").strip("<|>").replace("|", "")
        assert masked.count("***") == 2 and re.fullmatch(r"""[b'"\\]*""", inside) and "\\***" not in masked, masked
    if known == "tok\\0123456789":
        assert "***" not in Mask(known).everywhere(repr(repr(known)))


async def test_the_form_between_double_quotes_is_masked() -> None:
    """T-0089, row 18a: with a ``'`` and no ``"`` in it Python takes double quotes: ``\\`` is doubled, ``'`` stays."""
    from cantus.tui._text import Mask

    known = "tok\\0123'456789"
    assert repr(known) == '"tok\\\\0123\'456789"'
    assert Mask(known).everywhere(f"unexpected {known!r} here") == 'unexpected "***" here'
