"""The Health pane says which endpoint failed and how (T-0041; AC-10, TR-64, D37)."""

from __future__ import annotations

from typing import Any

import pytest

pytest.importorskip("textual")

from cantus.tui.client import TIMED_OUT, FetchResult  # noqa: E402
from cantus.tui.widgets import HealthPane, InspectorPane  # noqa: E402
from tests.tui.test_malformed_data import GOOD, HEALTH, SNAPSHOT, WORKFLOW, _drawn  # noqa: E402
from tests.tui.test_server_values import _app  # noqa: E402

# No test in this module may reach a legacy name: a cantus deprecation warning is an error here.
pytestmark = pytest.mark.filterwarnings("error::cantus.CantusDeprecationWarning")


class SwitchableClient:
    """Serves good data until a test replaces one of its answers."""

    def __init__(self) -> None:
        self.answers = {
            "snapshot": FetchResult(ok=True, data=SNAPSHOT, status=200),
            "health": FetchResult(ok=True, data=HEALTH, status=200),
            "workflow": FetchResult(ok=True, data=WORKFLOW, status=200),
        }
        self.refreshes = 0

    async def snapshot(self) -> FetchResult:
        self.refreshes += 1
        return self.answers["snapshot"]

    async def health(self) -> FetchResult:
        return self.answers["health"]

    async def workflow(self, run_id: str) -> FetchResult:
        return self.answers["workflow"]

    async def aclose(self) -> None:
        return None


OK = None
DOWN = FetchResult(ok=False, error="ConnectError: refused")
LATE = FetchResult(ok=False, error=TIMED_OUT)
REFUSED = FetchResult(ok=False, error="HTTP 403: Origin not allowed", status=403)
NOT_JSON = FetchResult(ok=False, error="invalid JSON", status=200)
NOT_OBJECT = FetchResult(ok=True, data=[1], status=200)
MARKUP = FetchResult(ok=False, error="HTTP 400: ][@click=app.quit]x[/]", status=400)

UP = "up · cantus 0.8.0"
RUNS = "\nruns 1 · running 1 · completed 0 · error 0\nmax queue depth 3 · auth none"

HEALTH_LINES: dict[str, tuple[FetchResult | None, FetchResult | None, str]] = {
    "both-ok": (OK, OK, UP + RUNS),
    "both-down": (DOWN, DOWN, "— down (server unreachable)"),
    "health-ok-snapshot-refused": (OK, REFUSED, UP + "\n/introspection answered HTTP 403: Origin not allowed"),
    "health-ok-snapshot-down": (OK, DOWN, UP + "\n/introspection unreachable"),
    "health-ok-snapshot-not-json": (OK, NOT_JSON, UP + "\n/introspection sent an invalid response"),
    "health-ok-snapshot-not-object": (OK, NOT_OBJECT, UP + "\n/introspection sent an invalid response"),
    "health-refused-snapshot-ok": (REFUSED, OK, "— /health answered HTTP 403: Origin not allowed" + RUNS),
    "both-refused": (REFUSED, REFUSED, "— /health answered HTTP 403: Origin not allowed\n/introspection answered HTTP 403: Origin not allowed"),
    "health-refused-snapshot-down": (REFUSED, DOWN, "— /health answered HTTP 403: Origin not allowed\n/introspection unreachable"),
    "health-down-snapshot-ok": (DOWN, OK, "— /health unreachable" + RUNS),
    "health-down-snapshot-refused": (DOWN, REFUSED, "— /health unreachable\n/introspection answered HTTP 403: Origin not allowed"),
    "health-not-json-snapshot-ok": (NOT_JSON, OK, "— /health sent an invalid response" + RUNS),
    "health-not-object-snapshot-down": (NOT_OBJECT, DOWN, "— /health sent an invalid response\n/introspection unreachable"),
    "health-late-snapshot-ok": (LATE, OK, "— /health timed out" + RUNS),
    "health-ok-snapshot-late": (OK, LATE, UP + "\n/introspection timed out"),
    "both-late": (LATE, LATE, "— /health timed out\n/introspection timed out"),
    "health-late-snapshot-down": (LATE, DOWN, "— /health timed out\n/introspection unreachable"),
    "health-down-snapshot-late": (DOWN, LATE, "— /health unreachable\n/introspection timed out"),
    "health-late-snapshot-refused": (LATE, REFUSED, "— /health timed out\n/introspection answered HTTP 403: Origin not allowed"),
    "health-refused-snapshot-late": (REFUSED, LATE, "— /health answered HTTP 403: Origin not allowed\n/introspection timed out"),
    "health-late-snapshot-not-json": (LATE, NOT_JSON, "— /health timed out\n/introspection sent an invalid response"),
    "health-not-json-snapshot-late": (NOT_JSON, LATE, "— /health sent an invalid response\n/introspection timed out"),
    "markup-in-detail": (MARKUP, OK, "— /health answered HTTP 400: ][@click=app.quit]x[/]" + RUNS),
}


@pytest.mark.anyio("asyncio")
@pytest.mark.parametrize(("health", "snapshot", "lines"), list(HEALTH_LINES.values()), ids=list(HEALTH_LINES))
async def test_the_health_pane_names_what_failed(
    health: FetchResult | None, snapshot: FetchResult | None, lines: str
) -> None:
    client = SwitchableClient()
    app: Any = _app(client)  # type: ignore[arg-type]
    async with app.run_test(size=(160, 50)) as pilot:
        await pilot.pause()
        client.answers["health"] = health or client.answers["health"]
        client.answers["snapshot"] = snapshot or client.answers["snapshot"]
        await app.action_refresh()
        await pilot.pause()

        # Every pane but Health keeps the last good data: one endpoint's failure blanks nothing.
        assert _drawn(app) == {**GOOD, HealthPane: lines}
        assert client.refreshes == 2


@pytest.mark.anyio("asyncio")
@pytest.mark.parametrize(
    ("answer", "trace"),
    [
        (FetchResult(ok=True, data=None, status=404), "(no recorded steps for this run)"),
        (DOWN, "(no recorded steps for this run)"),
        (LATE, "timed out"),
        (NOT_JSON, "?"),
        (FetchResult(ok=False, error="invalid run id"), "?"),
        (REFUSED, "HTTP 403: Origin not allowed"),
    ],
    ids=["no-trace", "down", "late", "not-json", "invalid-id", "refused"],
)
async def test_the_inspector_says_why_there_is_no_trace(answer: FetchResult, trace: str) -> None:
    client = SwitchableClient()
    client.answers["workflow"] = answer
    app: Any = _app(client)  # type: ignore[arg-type]
    async with app.run_test(size=(160, 50)) as pilot:
        await pilot.pause()

        assert _drawn(app)[InspectorPane] == f"run r1 · tool:add · running\n\n{trace}"


# T-0053: every pair of results, and the two reasons with every status.

TOO_LARGE = FetchResult(ok=False, error="response too large", status=200)
COMPRESSED = FetchResult(ok=False, error="compressed response", status=200)
UNAUTHORIZED = FetchResult(ok=False, error="HTTP 401: Authentication required", status=401)

# result: (what /health gives, its line; what /introspection gives, its lines)
RESULTS: dict[str, tuple[FetchResult | None, str, FetchResult | None, str]] = {
    "ok": (OK, UP, OK, RUNS.removeprefix("\n")),
    "down": (DOWN, "— /health unreachable", DOWN, "/introspection unreachable"),
    "refused": (
        UNAUTHORIZED, "— /health answered HTTP 401: Authentication required",
        UNAUTHORIZED, "/introspection answered HTTP 401: Authentication required",
    ),
    "not json": (NOT_JSON, "— /health sent an invalid response", NOT_JSON, "/introspection sent an invalid response"),
    "late": (LATE, "— /health timed out", LATE, "/introspection timed out"),
    "too large": (
        TOO_LARGE, "— /health sent a response that is too large",
        TOO_LARGE, "/introspection sent a response that is too large",
    ),
    "compressed": (
        COMPRESSED, "— /health sent a compressed response", COMPRESSED, "/introspection sent a compressed response",
    ),
}


def _set(client: SwitchableClient, good: dict[str, FetchResult], **answers: FetchResult | None) -> None:
    client.answers = {**good, **{name: answer for name, answer in answers.items() if answer is not None}}


@pytest.mark.anyio("asyncio")
async def test_the_health_pane_has_a_text_for_every_pair_of_results() -> None:
    client = SwitchableClient()
    good, app = dict(client.answers), _app(client)  # type: ignore[arg-type]
    seen, expected = {}, {}
    async with app.run_test(size=(160, 50)) as pilot:
        for one, (health, first, _, _) in RESULTS.items():
            for other, (_, _, snapshot, rest) in RESULTS.items():
                _set(client, good, health=health, snapshot=snapshot)
                await app.action_refresh()
                await pilot.pause()
                seen[one, other] = _drawn(app)[HealthPane]
                expected[one, other] = f"{first}\n{rest}"
    expected["down", "down"] = "— down (server unreachable)"

    assert len(seen) == 49
    assert seen == expected


@pytest.mark.anyio("asyncio")
@pytest.mark.parametrize("status", [200, 401, 404, 500])
@pytest.mark.parametrize("error", ["response too large", "compressed response"])
async def test_the_two_reasons_read_the_same_for_every_status(error: str, status: int) -> None:
    client = SwitchableClient()
    app = _app(client)  # type: ignore[arg-type]
    async with app.run_test(size=(160, 50)) as pilot:
        await pilot.pause()  # one good refresh, so that a run is selected
        client.answers = dict.fromkeys(client.answers, FetchResult(ok=False, error=error, status=status))
        await app.action_refresh()
        await pilot.pause()
        drawn = _drawn(app)

    said = "a response that is too large" if "large" in error else "a compressed response"
    assert drawn[HealthPane] == f"— /health sent {said}\n/introspection sent {said}"
    header, blank, trace = drawn[InspectorPane].splitlines()
    assert header.startswith("run r1 ·") and (blank, trace) == ("", error)


@pytest.mark.anyio("asyncio")
@pytest.mark.parametrize("name", ["late", "too large", "compressed"])
async def test_the_other_panes_keep_the_last_good_data(name: str) -> None:
    client = SwitchableClient()
    app = _app(client)  # type: ignore[arg-type]
    async with app.run_test(size=(160, 50)) as pilot:
        await pilot.pause()
        before = _drawn(app)
        client.answers["snapshot"] = RESULTS[name][2] or client.answers["snapshot"]
        await app.action_refresh()
        await pilot.pause()

        assert before == GOOD
        assert _drawn(app) == {**GOOD, HealthPane: f"{UP}\n{RESULTS[name][3]}"}
