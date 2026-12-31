"""Tests for the `cantus tui` CLI subcommand wiring in cantus.cli."""

from __future__ import annotations

import builtins
import subprocess
import sys
from decimal import Decimal
from typing import Any

import pytest


def test_tui_help_lists_options(capsys: Any) -> None:
    from cantus.cli import main

    with pytest.raises(SystemExit) as exc_info:
        main(["tui", "--help"])
    assert exc_info.value.code == 0
    out = capsys.readouterr().out
    assert "--url" in out
    assert "--auth-mode" in out
    assert "--poll-interval" in out


def test_tui_missing_extra_exits_nonzero_with_hint(
    monkeypatch: Any, capsys: Any
) -> None:
    from cantus.cli import main

    real_import = builtins.__import__

    def fake_import(name: str, *args: Any, **kwargs: Any) -> Any:
        if name == "textual":
            raise ModuleNotFoundError("No module named 'textual'", name="textual")
        return real_import(name, *args, **kwargs)

    monkeypatch.setattr(builtins, "__import__", fake_import)

    rc = main(["tui", "--url", "http://127.0.0.1:8765"])
    assert rc == 1
    err = capsys.readouterr().err
    assert "cantus-agent[tui]" in err
    # No traceback leaked to stderr.
    assert "Traceback" not in err


@pytest.mark.parametrize("wrong", [["--colour"], ["--auth-mode", "basic"], ["http://127.0.0.1:8765"]])
def test_a_wrong_argument_ends_with_status_2(wrong: list[str], capsys: Any) -> None:
    from cantus.cli import main

    with pytest.raises(SystemExit) as exc_info:
        main(["tui", *wrong])
    assert exc_info.value.code == 2
    assert "Traceback" not in capsys.readouterr().err


def test_the_interval_and_the_client_reach_the_app(monkeypatch: pytest.MonkeyPatch) -> None:
    pytest.importorskip("textual")
    from cantus.cli import main
    from cantus.tui.app import CantusTUI
    from cantus.tui.client import IntrospectionClient

    apps: list[Any] = []
    made: list[IntrospectionClient] = []
    real = IntrospectionClient.__init__

    def init(self: IntrospectionClient, *args: Any, **kwargs: Any) -> None:
        made.append(self)
        real(self, *args, **kwargs)

    monkeypatch.setattr(IntrospectionClient, "__init__", init)
    monkeypatch.setattr(CantusTUI, "run", lambda app: apps.append(app))
    assert main(["tui", "--url", "http://127.0.0.1:9", "--poll-interval", "7"]) == 0
    assert [(app._poll_interval, app._client) for app in apps] == [(7.0, made[0])]
    assert len(made) == 1


# The values of `--poll-interval` and `poll_interval` (T-0068). The rows are those of `reports/T-0068/test-plan.md`.

INTERVAL = "has to be a finite number of seconds, at least 0.01"
UNUSABLE = ["-1", "0", "-0.0", "nan", "inf", "-inf", "1e999", "5e-324", "1e-9", "0.00999"]


@pytest.fixture
def ran(monkeypatch: pytest.MonkeyPatch) -> list[Any]:
    """The apps that were run; none of them really runs, so no timer starts."""
    pytest.importorskip("textual")
    from cantus.tui.app import CantusTUI

    apps: list[Any] = []
    monkeypatch.setattr(CantusTUI, "run", lambda app: apps.append(app))
    return apps


@pytest.mark.parametrize("value", [*UNUSABLE, "abc", ""])
def test_an_interval_that_cannot_work_is_refused_like_any_wrong_argument(
    value: str, ran: list[Any], capsys: Any
) -> None:
    """Row 1."""
    from cantus.cli import main

    with pytest.raises(SystemExit) as exc_info:
        main(["tui", f"--poll-interval={value}"])
    out, err = capsys.readouterr()
    assert exc_info.value.code == 2
    assert err.startswith("usage: cantus tui ")
    assert err.splitlines()[-1] == f"cantus tui: error: argument --poll-interval: {INTERVAL}"
    assert "Traceback" not in err
    assert (out, ran) == ("", [])


@pytest.mark.parametrize(
    ("given", "seconds"),
    [([], 2.0), (["--poll-interval=0.01"], 0.01), (["--poll-interval=1e1"], 10.0), (["--poll-interval=1e300"], 1e300)],
)
def test_an_interval_that_works_reaches_the_app_as_it_is(given: list[str], seconds: float, ran: list[Any]) -> None:
    """Row 2."""
    from cantus.cli import main

    assert main(["tui", *given]) == 0
    assert [app._poll_interval for app in ran] == [seconds]


def test_a_wrong_interval_is_told_before_the_missing_extra() -> None:
    """Row 6: the check needs no Textual. In a process of its own, where neither cantus nor Textual is imported yet."""
    code = "import sys; sys.modules['textual'] = None; from cantus.cli import main; main(['tui', '--poll-interval=-1'])"
    ended = subprocess.run([sys.executable, "-c", code], capture_output=True, text=True, timeout=60)
    assert ended.returncode == 2
    assert ended.stderr.splitlines()[-1].endswith(INTERVAL)
    assert "extra" not in ended.stderr and "Traceback" not in ended.stderr


@pytest.mark.parametrize(
    "value",
    [*map(float, UNUSABLE), "2", None, True, Decimal("0.5"), pytest.param(10**400, id="10**400")],
    ids=str,
)
def test_the_app_refuses_an_interval_that_cannot_work(value: Any) -> None:
    """Row 3."""
    pytest.importorskip("textual")
    from cantus.tui.app import CantusTUI

    with pytest.raises(ValueError) as exc_info:
        CantusTUI(poll_interval=value)
    assert str(exc_info.value) == f"poll_interval {INTERVAL}"


@pytest.mark.parametrize("value", [-1, float("nan"), 1e-9])
def test_run_tui_refuses_it_before_anything_is_drawn(value: float, ran: list[Any], capsys: Any) -> None:
    """Row 4."""
    from cantus.tui import run_tui

    with pytest.raises(ValueError) as exc_info:
        run_tui("http://127.0.0.1:9", poll_interval=value)
    assert str(exc_info.value) == f"poll_interval {INTERVAL}"
    assert (ran, capsys.readouterr()) == ([], ("", ""))


def test_the_help_says_which_intervals_work(capsys: Any) -> None:
    """Row 7."""
    from cantus.cli import main

    with pytest.raises(SystemExit):
        main(["tui", "--help"])
    assert "refresh ticks, at least 0.01 (default: 2.0)." in " ".join(capsys.readouterr().out.split())


# A token over http:// to another computer (T-0087, row 14).

ALLOW = "--allow-token-over-http"
ALLOW_HELP = (
    "Not needed for a server on this computer. Sends the bearer token or API key over http:// to another computer, "
    "where whoever is on the way, a proxy included, can read it."
)


@pytest.mark.parametrize(("given", "allowed"), [([], False), ([ALLOW], True), (["--allow"], True)])
def test_the_permission_is_off_until_somebody_asks_for_it(
    given: list[str], allowed: bool, ran: list[Any], monkeypatch: pytest.MonkeyPatch
) -> None:
    """No variable switches it on, or a student could have it without knowing."""
    from cantus.cli import main

    for place in ("SERVE_", "TUI_", ""):
        monkeypatch.setenv(f"CANTUS_{place}ALLOW_TOKEN_OVER_HTTP", "true")
    assert main(["tui", *given]) == 0
    assert [app._allow_token_over_http for app in ran] == [allowed]


@pytest.mark.parametrize("wrong", [[f"{ALLOW}=yes"], ["--a", "bearer"]])
def test_the_permission_takes_no_value_and_a_short_name_has_to_fit_one_option(
    wrong: list[str], ran: list[Any], capsys: Any
) -> None:
    from cantus.cli import main

    with pytest.raises(SystemExit) as exc_info:
        main(["tui", *wrong])
    assert (exc_info.value.code, ran) == (2, [])
    assert capsys.readouterr().err.startswith("usage: cantus tui ")


def test_the_help_says_who_can_read_the_token(capsys: Any, monkeypatch: pytest.MonkeyPatch) -> None:
    from cantus.cli import main

    monkeypatch.setenv("COLUMNS", "80")
    with pytest.raises(SystemExit):
        main(["tui", "--help"])
    out = capsys.readouterr().out
    assert ALLOW_HELP in " ".join(out.split())
    assert max(map(len, out.split(ALLOW)[-1].splitlines())) <= 80
