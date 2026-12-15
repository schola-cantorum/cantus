"""Install hints name the distribution ``cantus-agent`` in a form every shell accepts (T-0036).

The package is imported as ``cantus`` but installed as ``cantus-agent``; a hint that says
``pip install cantus[serve]`` installs a different project from PyPI. Every hint the package
raises or prints gives the command in double quotes (single quotes fail in Windows ``cmd.exe``)
and names the uv form as well, because a uv-created virtual environment has no ``pip`` of its own.

The expected texts below are written out by hand from the approved test plan
(``.proj.specs/0002-serve-hardening/reports/T-0036/test-plan.md``, D26-D28); they are never
computed with the helper that builds them.
"""

from __future__ import annotations

import io
import sys
from collections.abc import Iterator
from contextlib import redirect_stderr, redirect_stdout

import pytest

import cantus


def _cmd(extra: str) -> str:
    """D26's command for ``extra``, spelled out independently of the package's helper."""
    return (
        f'pip install "cantus-agent[{extra}]" '
        f'(in a uv environment: uv pip install "cantus-agent[{extra}]")'
    )


H3_LINE = f"cantus serve: error: the serve extra is not installed. Run: {_cmd('serve')}"
H4_LINE = f"cantus tui: error: the tui extra is not installed. Run: {_cmd('tui')}"

_SERVE_MODULES = ("fastapi", "uvicorn", "pydantic_settings")


# --- the CLI without the serve extra (D32) ------------------------------------


@pytest.fixture
def fresh_cli(monkeypatch: pytest.MonkeyPatch) -> Iterator[pytest.MonkeyPatch]:
    """Let a test import ``cantus.cli`` again under blocked modules, then put everything back.

    ``cantus.cli``, ``cantus.config`` and the ``cantus.serve`` modules are taken out of
    ``sys.modules`` (and off the ``cantus`` package) through ``monkeypatch``, so the next import
    runs the module body again and the originals return at teardown.
    """
    for name in list(sys.modules):
        if name in ("cantus.cli", "cantus.config") or name == "cantus.serve" or name.startswith(
            "cantus.serve."
        ):
            monkeypatch.delitem(sys.modules, name)
    for attribute in ("cli", "config", "serve"):
        if attribute in vars(cantus):
            monkeypatch.delattr(cantus, attribute)
    yield monkeypatch
    # A module imported during the test may have set the package attribute again;
    # monkeypatch restores the original values it recorded above.
    for attribute in ("cli", "config", "serve"):
        if attribute in vars(cantus) and attribute not in _ORIGINAL_ATTRIBUTES:
            delattr(cantus, attribute)


_ORIGINAL_ATTRIBUTES = {name for name in ("cli", "config", "serve") if name in vars(cantus)}


def _block(monkeypatch: pytest.MonkeyPatch, *names: str) -> None:
    for name in names:
        for loaded in list(sys.modules):
            if loaded == name or loaded.startswith(f"{name}."):
                monkeypatch.delitem(sys.modules, loaded)
        monkeypatch.setitem(sys.modules, name, None)


def _run_cli(argv: list[str]) -> tuple[int, str, str]:
    import cantus.cli

    out, err = io.StringIO(), io.StringIO()
    with redirect_stdout(out), redirect_stderr(err):
        try:
            code = cantus.cli.main(argv)
        except SystemExit as exc:  # argparse's --help
            code = int(exc.code or 0)
    return code, out.getvalue(), err.getvalue()


@pytest.mark.parametrize(
    "blocked",
    [_SERVE_MODULES, *[(name,) for name in _SERVE_MODULES]],
    ids=["all-serve-modules", *_SERVE_MODULES],
)
def test_cantus_serve_without_the_serve_extra_prints_the_hint(
    fresh_cli: pytest.MonkeyPatch, blocked: tuple[str, ...]
) -> None:
    _block(fresh_cli, *blocked)

    code, _, err = _run_cli(["serve", "--registry-import", "tests.cli.fixture_registry:registry"])

    assert code == 1
    assert err == H3_LINE + "\n"
    assert "Traceback" not in err


def test_cantus_help_works_without_the_serve_extra(fresh_cli: pytest.MonkeyPatch) -> None:
    _block(fresh_cli, *_SERVE_MODULES)

    for argv in (["--help"], ["serve", "--help"], ["tui", "--help"]):
        code, out, err = _run_cli(argv)
        assert code == 0, (argv, err)
        assert "usage:" in out


def test_cantus_tui_without_textual_or_the_serve_extra_prints_the_tui_hint(
    fresh_cli: pytest.MonkeyPatch,
) -> None:
    _block(fresh_cli, *_SERVE_MODULES, "textual")

    code, _, err = _run_cli(["tui", "--url", "http://127.0.0.1:8765"])

    assert code == 1
    assert err == H4_LINE + "\n"


def test_cantus_tui_runs_with_only_the_tui_extra(fresh_cli: pytest.MonkeyPatch) -> None:
    _block(fresh_cli, *_SERVE_MODULES)
    calls: list[tuple[str, str, float]] = []

    def fake_run_tui(url: str, *, auth_mode: str = "none", poll_interval: float = 2.0) -> None:
        calls.append((url, auth_mode, poll_interval))

    import cantus.tui

    fresh_cli.setattr(cantus.tui, "run_tui", fake_run_tui)

    code, _, err = _run_cli(["tui", "--url", "http://127.0.0.1:8765"])

    assert code == 0, err
    assert calls and calls[0][0] == "http://127.0.0.1:8765"
