"""Tests for the `cantus tui` CLI subcommand wiring in cantus.cli."""

from __future__ import annotations

import builtins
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
