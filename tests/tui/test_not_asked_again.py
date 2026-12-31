"""Steps of a finished run that were too large or late are asked for again by the user only (T-0070).

The rows are those of ``reports/T-0070/test-plan.md`` in the epic's folder.
"""

from __future__ import annotations

from typing import Any

import pytest

textual = pytest.importorskip("textual")

from cantus.tui.app import CantusTUI  # noqa: E402
from cantus.tui.client import TIMED_OUT, TOO_LARGE, FetchResult  # noqa: E402
from cantus.tui.widgets import InspectorPane  # noqa: E402
from tests.tui.held import HeldClient, limited, roll_up, sessions, shown, trace, tui, use_tasks  # noqa: E402
from tests.tui.test_background import EAGER  # noqa: E402

LOADING = "(loading…)"
LATE = FetchResult(ok=False, error=TIMED_OUT)
LARGE = FetchResult(ok=False, error=TOO_LARGE, status=200)
TEXT = {
    TIMED_OUT: "timed out; not asked again. Press Enter to try again.",
    TOO_LARGE: "response too large; cannot be shown, and is not asked for again.",
}
NO_RUNS = FetchResult(ok=True, data={"sessions": []}, status=200)
BOTH = pytest.mark.parametrize("failure", [LATE, LARGE], ids=["late", "too large"])


def row(name: str, status: Any = "completed", source: str = "tool:add") -> dict[str, Any]:
    return {"id": name, "source": source, "status": status}


def last_line(app: Any) -> str:
    return shown(app).splitlines()[-1]


def _fails(*args: Any) -> None:
    raise RuntimeError


async def let(client: HeldClient, pilot: Any, result: FetchResult) -> None:
    """Answer the request for steps that is on its way."""
    assert client.last("trace").open
    client.last("trace").let(result)
    await pilot.pause()


async def refresh(app: Any, pilot: Any) -> None:
    app.tick()
    await pilot.pause()


# Row 1: no refresh asks again.


@limited
@EAGER
@BOTH
@pytest.mark.parametrize("status", ["completed", "error"])
async def test_no_refresh_asks_again(status: str, failure: FetchResult, tasks: str) -> None:
    use_tasks(tasks)
    client = HeldClient(row("r0", status), hold="trace")
    app = tui(client)
    async with app.run_test() as pilot:
        await pilot.pause()
        await let(client, pilot, failure)
        for _ in range(3):
            await refresh(app, pilot)
        await pilot.press("r")
        await pilot.pause()
        assert client.traces() == ["r0"]
        assert len(client.of("snapshot")) == 5, "the lists are still refreshed"


# Row 3: the Inspector says so.


@limited
@EAGER
@BOTH
async def test_the_inspector_says_that_it_does_not_ask_again(failure: FetchResult, tasks: str) -> None:
    use_tasks(tasks)
    client = HeldClient(row("r0"), hold="trace")
    app = tui(client)
    async with app.run_test() as pilot:
        await pilot.pause()
        await let(client, pilot, failure)
        assert shown(app) == f"run r0 · tool:add · completed\n\n{TEXT[str(failure.error)]}"


# Rows 2 and 2b: the user asks again.


@limited
@EAGER
@BOTH
@pytest.mark.parametrize("way", ["5", "tab enter"])
async def test_enter_in_the_inspector_asks_once_more(way: str, failure: FetchResult, tasks: str) -> None:
    use_tasks(tasks)
    client = HeldClient(row("r0"), hold="trace")
    app = tui(client)
    async with app.run_test() as pilot:
        await pilot.pause()
        await pilot.press(*way.split())
        await pilot.pause()
        await let(client, pilot, failure)
        asked = len(client.traces())

        await pilot.press("enter")
        await pilot.pause()
        assert len(client.traces()) == asked + 1
        assert last_line(app) == LOADING
        await let(client, pilot, failure)
        await refresh(app, pilot)
        assert len(client.traces()) == asked + 1, "a second failure stops it again"
        assert last_line(app) == TEXT[str(failure.error)]

        await pilot.press("enter")
        await pilot.pause()
        await let(client, pilot, trace("mine"))
        assert last_line(app).endswith("mine")


# Row 4: steps that are on the screen.


@limited
@EAGER
async def test_steps_stay_when_the_next_request_is_late(tasks: str) -> None:
    use_tasks(tasks)
    client = HeldClient(row("r0"), hold="trace")
    app = tui(client)
    async with app.run_test() as pilot:
        await pilot.press("5")
        await pilot.pause()
        await let(client, pilot, trace("mine"))
        await refresh(app, pilot)
        await let(client, pilot, LATE)
        assert last_line(app).endswith("mine")
        await refresh(app, pilot)
        assert len(client.traces()) == 2, "not asked for again"

        await pilot.press("enter")
        await pilot.pause()
        assert len(client.traces()) == 3
        assert last_line(app).endswith("mine"), "not `(loading…)`"
        await let(client, pilot, LATE)
        assert last_line(app).endswith("mine")
        await pilot.press("enter")
        await pilot.pause()
        await let(client, pilot, LARGE)
        assert last_line(app) == TEXT[TOO_LARGE]


# Row 4b: a refresh that brings no list, so that the row may be old.


@limited
@EAGER
@BOTH
@pytest.mark.parametrize(
    "no_list",
    [LATE, FetchResult(ok=False, error="ConnectError: x"), FetchResult(ok=True, data=[], status=200)],
    ids=["late", "unreachable", "no object"],
)
async def test_without_a_list_nothing_is_asked(no_list: FetchResult, failure: FetchResult, tasks: str) -> None:
    use_tasks(tasks)
    client = HeldClient(row("r0", "running"), hold="trace")
    app = tui(client)
    async with app.run_test() as pilot:
        await pilot.pause()
        client.roll_up = no_list
        await let(client, pilot, failure)
        for _ in range(3):
            await refresh(app, pilot)
        assert client.traces() == ["r0"]
        assert last_line(app) == failure.error, "nobody knows yet that the run has ended"

        client.roll_up = roll_up(row("r0"))
        await refresh(app, pilot)
        assert client.traces() == ["r0", "r0"]
        await let(client, pilot, failure)
        await refresh(app, pilot)
        assert client.traces() == ["r0", "r0"]
        assert last_line(app) == TEXT[str(failure.error)]


# Row 2b: the row in Sessions. Row 5 and 5b: another selection.


@limited
@EAGER
@BOTH
@pytest.mark.parametrize("paused", [False, True], ids=["polling", "paused"])
async def test_enter_on_the_row_asks_once_more(paused: bool, failure: FetchResult, tasks: str) -> None:
    use_tasks(tasks)
    client = HeldClient(row("r0"), hold="trace")
    app = tui(client)
    async with app.run_test() as pilot:
        await pilot.pause()
        await let(client, pilot, failure)
        await pilot.press(*(["p"] if paused else []), "tab", "enter")
        await pilot.pause()
        assert client.traces() == ["r0", "r0"]
        assert last_line(app) == LOADING


@limited
@BOTH
async def test_another_run_and_back_asks_once_more(failure: FetchResult) -> None:
    client = HeldClient(row("r0"), row("r1"), hold="trace")
    app = tui(client)
    async with app.run_test() as pilot:
        await pilot.pause()
        await let(client, pilot, failure)
        sessions(app).focus()
        await pilot.press("down", "up")
        await pilot.pause()
        assert client.traces() == ["r0", "r1", "r0"]
        assert last_line(app) == LOADING


@limited
@BOTH
async def test_a_run_that_comes_back_is_asked_for(failure: FetchResult) -> None:
    client = HeldClient(row("r0"), hold="trace")
    app = tui(client)
    async with app.run_test() as pilot:
        await pilot.pause()
        await let(client, pilot, failure)
        there, client.roll_up = client.roll_up, NO_RUNS
        await refresh(app, pilot)
        client.roll_up = there
        await refresh(app, pilot)
        assert client.traces() == ["r0", "r0"]


@limited
@BOTH
async def test_a_refresh_that_moves_the_run_is_no_selection(failure: FetchResult) -> None:
    client = HeldClient(row("r0"), hold="trace")
    app = tui(client)
    async with app.run_test() as pilot:
        await pilot.pause()
        await let(client, pilot, failure)
        client.roll_up = roll_up(row("new"), row("r0"))
        await refresh(app, pilot)
        assert sessions(app).cursor_row == 1
        assert client.traces() == ["r0"]
        assert last_line(app) == TEXT[str(failure.error)]


@limited
async def test_steps_of_one_run_do_not_hide_that_the_next_is_late() -> None:
    client = HeldClient(row("r0"), row("r1"), hold="trace")
    app = tui(client)
    async with app.run_test() as pilot:
        await pilot.pause()
        await let(client, pilot, trace("mine"))
        sessions(app).focus()
        await pilot.press("down")
        await pilot.pause()
        await let(client, pilot, LATE)
        assert shown(app) == f"run r1 · tool:add · completed\n\n{TEXT[TIMED_OUT]}"


# Rows 6 to 9: what stays as it was.


async def _asked_at_each_refresh(status: Any, result: FetchResult, line: str) -> None:
    client = HeldClient(row("r0", status), hold="trace")
    app = tui(client)
    async with app.run_test() as pilot:
        await pilot.pause()
        await let(client, pilot, result)
        for number in (2, 3):
            assert last_line(app) == line
            await refresh(app, pilot)
            assert len(client.traces()) == number
            await let(client, pilot, result)


@limited
@BOTH
@pytest.mark.parametrize("status", ["running", "waiting", None, ["completed"]], ids=str)
async def test_a_run_that_has_not_ended_is_asked_for(status: Any, failure: FetchResult) -> None:
    await _asked_at_each_refresh(status, failure, str(failure.error))


@limited
@BOTH
async def test_a_request_from_before_the_end_does_not_count(failure: FetchResult) -> None:
    client = HeldClient(row("r0", "running"), hold="trace")
    app = tui(client)
    async with app.run_test() as pilot:
        await pilot.pause()
        client.roll_up = roll_up(row("r0"))
        await refresh(app, pilot)
        assert client.traces() == ["r0"], "the request goes on"
        await let(client, pilot, failure)
        await refresh(app, pilot)
        assert client.traces() == ["r0", "r0"]
        await let(client, pilot, trace("mine"))
        assert last_line(app).endswith("mine")


NOTHING = "(no recorded steps for this run)"


@limited
@pytest.mark.parametrize(
    ("result", "line"),
    [
        (FetchResult(ok=False, error="compressed response", status=200), "compressed response"),
        (FetchResult(ok=False, error="ConnectError: x"), NOTHING),
        (FetchResult(ok=False, error="ConnectTimeout: x"), NOTHING),
        (FetchResult(ok=True, data=None, status=404), NOTHING),
        (FetchResult(ok=False, error="HTTP 401: no", status=401), "HTTP 401: no"),
        (FetchResult(ok=False, error="HTTP 500", status=500), "HTTP 500"),
        (FetchResult(ok=False, error="invalid JSON", status=200), "?"),
        (FetchResult(ok=False, error="invalid run id"), "?"),
        (trace("mine"), "[0]  ::  :: mine"),
    ],
    ids=["compressed", "unreachable", "no connection in time", "404", "401", "500", "no JSON", "bad id", "steps"],
)
async def test_every_other_answer_is_asked_for_again(result: FetchResult, line: str) -> None:
    await _asked_at_each_refresh("completed", result, line)


# Row 10: the key.


@limited
@BOTH
async def test_the_key_is_for_the_inspector_while_the_asking_has_stopped(failure: FetchResult) -> None:
    class Own(CantusTUI):
        keys = 0

        def key_enter(self) -> None:
            self.keys += 1

    client = HeldClient(row("r0"), hold="trace")
    app: Any = tui(client, Own)
    async with app.run_test() as pilot:
        await pilot.press("5", "enter")
        assert (len(client.traces()), app.keys) == (1, 1), "the first answer is on its way"
        await let(client, pilot, failure)
        await pilot.press("1", "enter")
        assert (len(client.traces()), app.keys) == (1, 2), "another tab"
        await pilot.press("5", "enter", "enter", "enter")
        await pilot.pause()
        assert (len(client.traces()), app.keys) == (2, 4), "one request at a time"
        assert client.last("trace").open


# Rows 11 and 12, and a pane that fails to draw.


@limited
async def test_steps_from_before_the_end_are_not_final() -> None:
    client = HeldClient(row("r0", "running"), hold="trace")
    app = tui(client)
    async with app.run_test() as pilot:
        await pilot.pause()
        await let(client, pilot, trace("a part"))
        client.roll_up = roll_up(row("r0"))
        await refresh(app, pilot)
        await let(client, pilot, LATE)
        assert last_line(app) == TEXT[TIMED_OUT]


@limited
@BOTH
async def test_the_header_follows_although_nothing_is_asked(failure: FetchResult) -> None:
    client = HeldClient(row("r0"), hold="trace")
    app = tui(client)
    async with app.run_test() as pilot:
        await pilot.pause()
        await let(client, pilot, failure)
        client.roll_up = roll_up(row("r0", source="other"))
        await refresh(app, pilot)
        assert shown(app) == f"run r0 · other · completed\n\n{TEXT[str(failure.error)]}"
        assert client.traces() == ["r0"]


@limited
@BOTH
async def test_a_text_that_was_not_drawn_does_not_stop_the_asking(
    failure: FetchResult, monkeypatch: pytest.MonkeyPatch
) -> None:
    client = HeldClient(row("r0"), hold="trace")
    app = tui(client)
    async with app.run_test() as pilot:
        await pilot.pause()
        with monkeypatch.context() as patch:
            patch.setattr(InspectorPane, "show_run", _fails)
            await let(client, pilot, failure)
        assert shown(app) == "?"
        await refresh(app, pilot)
        assert client.traces() == ["r0", "r0"]


@limited
@pytest.mark.parametrize("drawn_before", [False, True], ids=["never drawn", "drawn before"])
async def test_steps_that_were_not_drawn_do_not_hide_that_the_next_answer_is_late(
    drawn_before: bool, monkeypatch: pytest.MonkeyPatch
) -> None:
    client = HeldClient(row("r0"), hold="trace")
    app = tui(client)
    async with app.run_test() as pilot:
        await pilot.pause()
        if drawn_before:
            await let(client, pilot, trace("mine"))
            await refresh(app, pilot)
        with monkeypatch.context() as patch:
            patch.setattr(InspectorPane, "show_run", _fails)
            await let(client, pilot, trace("mine"))
            await refresh(app, pilot)
            assert shown(app) == "?", "the refresh could not draw them either"
        await let(client, pilot, LATE)
        assert last_line(app) == TEXT[TIMED_OUT]


@limited
async def test_steps_that_the_next_refresh_draws_stay(monkeypatch: pytest.MonkeyPatch) -> None:
    client = HeldClient(row("r0"), hold="trace")
    app = tui(client)
    async with app.run_test() as pilot:
        await pilot.pause()
        with monkeypatch.context() as patch:
            patch.setattr(InspectorPane, "show_run", _fails)
            await let(client, pilot, trace("mine"))
        await refresh(app, pilot)
        assert last_line(app).endswith("mine")
        await let(client, pilot, LATE)
        assert last_line(app).endswith("mine")
        await refresh(app, pilot)
        assert client.traces() == ["r0", "r0"]


@limited
@pytest.mark.parametrize("data", [{}, {"steps": []}, {"steps": 5}], ids=str)
async def test_an_answer_without_steps_does_not_stay(data: dict[str, Any]) -> None:
    client = HeldClient(row("r0"), hold="trace")
    app = tui(client)
    async with app.run_test() as pilot:
        await pilot.pause()
        await let(client, pilot, FetchResult(ok=True, data=data, status=200))
        await refresh(app, pilot)
        await let(client, pilot, LATE)
        assert last_line(app) == TEXT[TIMED_OUT]


@limited
async def test_a_header_that_was_not_drawn_is_drawn_at_the_next_refresh(monkeypatch: pytest.MonkeyPatch) -> None:
    client = HeldClient(row("r0"), hold="trace")
    app = tui(client)
    async with app.run_test() as pilot:
        await pilot.pause()
        await let(client, pilot, LATE)
        client.roll_up = roll_up(row("r0", source="other"))
        with monkeypatch.context() as patch:
            patch.setattr(InspectorPane, "show_run", _fails)
            await refresh(app, pilot)
        assert shown(app) == "?"
        await refresh(app, pilot)
        assert shown(app) == f"run r0 · other · completed\n\n{TEXT[TIMED_OUT]}"
        assert client.traces() == ["r0"]


# After the checks of the pull request.


@limited
@pytest.mark.parametrize("status", [500, None], ids=["500", "no status"])
async def test_steps_that_come_with_a_failed_answer_do_not_stay(status: int | None) -> None:
    """Only a client of one's own hands both over. Without a status the pane even shows the steps, but an
    answer that failed says nothing for good.
    """
    client = HeldClient(row("r0"), hold="trace")
    app = tui(client)
    async with app.run_test() as pilot:
        await pilot.pause()
        await let(client, pilot, FetchResult(ok=False, error="HTTP 500", status=status, data=trace("mine").data))
        await refresh(app, pilot)
        await let(client, pilot, LATE)
        assert last_line(app) == TEXT[TIMED_OUT]


@limited
@BOTH
async def test_a_text_that_was_not_drawn_does_not_come_back_while_it_asks(
    failure: FetchResult, monkeypatch: pytest.MonkeyPatch
) -> None:
    client = HeldClient(row("r0"), hold="trace")
    app = tui(client)
    async with app.run_test() as pilot:
        await pilot.pause()
        with monkeypatch.context() as patch:
            patch.setattr(InspectorPane, "show_run", _fails)
            await let(client, pilot, failure)
        await refresh(app, pilot)
        assert client.last("trace").open
        assert last_line(app) == LOADING


@limited
@BOTH
async def test_a_subclass_keeps_its_own_action_for_the_key(failure: FetchResult) -> None:
    class Own(CantusTUI):
        BINDINGS = [("enter", "ask_again", "Mine")]
        calls = 0

        def action_ask_again(self) -> None:
            self.calls += 1

    client = HeldClient(row("r0"), hold="trace")
    app: Any = tui(client, Own)
    async with app.run_test() as pilot:
        await pilot.pause()
        await let(client, pilot, failure)
        await pilot.press("5", "enter")
        assert (app.calls, client.traces()) == (1, ["r0"])


@limited
async def test_steps_asked_for_before_the_end_are_not_final_when_they_come_after_it() -> None:
    client = HeldClient(row("r0", "running"), hold="trace")
    app = tui(client)
    async with app.run_test() as pilot:
        await pilot.pause()
        client.roll_up = roll_up(row("r0"))
        await refresh(app, pilot)
        await let(client, pilot, trace("a part"))
        assert last_line(app).endswith("a part")
        await refresh(app, pilot)
        await let(client, pilot, LATE)
        assert last_line(app) == TEXT[TIMED_OUT]


@limited
async def test_steps_that_another_error_replaced_are_not_on_the_screen() -> None:
    client = HeldClient(row("r0"), hold="trace")
    app = tui(client)
    async with app.run_test() as pilot:
        await pilot.pause()
        for result in (trace("mine"), FetchResult(ok=False, error="HTTP 500", status=500), LATE):
            await let(client, pilot, result)
            await refresh(app, pilot)
        assert last_line(app) == TEXT[TIMED_OUT]


@limited
@BOTH
async def test_the_key_works_while_refreshes_are_paused(failure: FetchResult) -> None:
    client = HeldClient(row("r0"), hold="trace")
    app = tui(client)
    async with app.run_test() as pilot:
        await pilot.pause()
        await let(client, pilot, failure)
        await pilot.press("p", "5", "enter")
        await pilot.pause()
        assert client.traces() == ["r0", "r0"]


@limited
@BOTH
async def test_the_key_does_nothing_while_only_the_list_is_missing(failure: FetchResult) -> None:
    client = HeldClient(row("r0", "running"), hold="trace")
    app = tui(client)
    async with app.run_test() as pilot:
        await pilot.pause()
        client.roll_up = LATE
        await let(client, pilot, failure)
        await refresh(app, pilot)
        await pilot.press("5", "enter")
        await pilot.pause()
        assert client.traces() == ["r0"]


@limited
async def test_the_header_of_steps_that_stay_follows() -> None:
    client = HeldClient(row("r0"), hold="trace")
    app = tui(client)
    async with app.run_test() as pilot:
        await pilot.pause()
        await let(client, pilot, trace("mine"))
        await refresh(app, pilot)
        await let(client, pilot, LATE)
        client.roll_up = roll_up(row("r0", source="other"))
        await refresh(app, pilot)
        assert shown(app).startswith("run r0 · other · completed") and last_line(app).endswith("mine")
        assert client.traces() == ["r0", "r0"]


@limited
@BOTH
async def test_a_row_that_says_running_again_does_not_start_the_asking(failure: FetchResult) -> None:
    client = HeldClient(row("r0"), hold="trace")
    app = tui(client)
    async with app.run_test() as pilot:
        await pilot.pause()
        await let(client, pilot, failure)
        client.roll_up = roll_up(row("r0", "running"))
        await refresh(app, pilot)
        assert client.traces() == ["r0"]
