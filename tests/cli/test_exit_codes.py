"""Exit-code contract for cantus-internal errors → exit 1.

Covers Requirement「CLI exit codes follow argparse error / cantus error /
signal convention」 — three error paths from the spec map to exit code 1:

1. `--registry-import` resolution failure (ImportError / AttributeError /
   non-Registry result).
2. `validate_auth_config` raising `ValueError` (auth_mode != NONE with the
   matching token field unset).
3. `import uvicorn` failure (missing `[serve]` extras).

The last test is about the end of `cantus serve` itself: status 0, and Python's clean-up runs.

argparse-driven errors (exit 2) and signal-driven shutdown (exit 0 / ≥130)
are covered by `test_serve_args.py` and `test_signal_handling.py`
respectively.
"""

from __future__ import annotations

import io
import os
import subprocess
import sys
from contextlib import redirect_stderr

from cantus.cli import main


def _no_op_uvicorn_run(*args, **kwargs):
    return None


def test_registry_import_failure_exits_1(monkeypatch):
    """Bad `--registry-import` → stderr with cantus-serve prefix + exit 1."""
    monkeypatch.delenv("CANTUS_SERVE_BEARER_TOKEN", raising=False)
    import uvicorn

    monkeypatch.setattr(uvicorn, "run", _no_op_uvicorn_run)

    err = io.StringIO()
    with redirect_stderr(err):
        rc = main(
            [
                "serve",
                "--registry-import",
                "definitely.not.a.module:registry",
            ]
        )
    assert rc == 1
    err_text = err.getvalue()
    assert err_text.startswith(
        "cantus serve: error: cannot import registry from "
        "'definitely.not.a.module:registry'"
    )


def test_bearer_without_env_token_exits_1(monkeypatch):
    """`--auth-mode bearer` without `CANTUS_SERVE_BEARER_TOKEN` → exit 1.

    Scenario: --auth-mode bearer without env token exits 1.
    """
    monkeypatch.delenv("CANTUS_SERVE_BEARER_TOKEN", raising=False)
    import uvicorn

    monkeypatch.setattr(uvicorn, "run", _no_op_uvicorn_run)

    err = io.StringIO()
    with redirect_stderr(err):
        rc = main(
            [
                "serve",
                "--registry-import",
                "tests.cli.fixture_registry:registry",
                "--auth-mode",
                "bearer",
            ]
        )
    assert rc == 1
    assert "bearer requires CANTUS_SERVE_BEARER_TOKEN" in err.getvalue()


def test_api_key_without_env_key_exits_1(monkeypatch):
    """`--auth-mode api-key` without `CANTUS_SERVE_API_KEY` → exit 1.

    Scenario: --auth-mode api-key without env key exits 1.
    """
    monkeypatch.delenv("CANTUS_SERVE_API_KEY", raising=False)
    import uvicorn

    monkeypatch.setattr(uvicorn, "run", _no_op_uvicorn_run)

    err = io.StringIO()
    with redirect_stderr(err):
        rc = main(
            [
                "serve",
                "--registry-import",
                "tests.cli.fixture_registry:registry",
                "--auth-mode",
                "api-key",
            ]
        )
    assert rc == 1
    assert "api-key requires CANTUS_SERVE_API_KEY" in err.getvalue()


def test_missing_uvicorn_exits_1(monkeypatch):
    """If `import uvicorn` fails inside _cmd_serve → exit 1 + install hint.

    Scenario: missing serve extras exits 1.

    Hides `uvicorn` from the import system for the duration of the test, so
    `_cmd_serve`'s check of the serve modules fails. An install without the
    whole extra is covered by `tests/test_install_hints.py` (T-0036).
    """
    # Force the lazy `import uvicorn` inside `_cmd_serve` to fail.
    monkeypatch.setitem(sys.modules, "uvicorn", None)

    err = io.StringIO()
    with redirect_stderr(err):
        rc = main(
            [
                "serve",
                "--registry-import",
                "tests.cli.fixture_registry:registry",
            ]
        )
    assert rc == 1
    assert "the serve extra is not installed" in err.getvalue()
    assert 'pip install "cantus-agent[serve]"' in err.getvalue()


def test_the_end_of_tui_is_not_the_end_of_serve(tmp_path):
    """T-0080, row 11b: a registry module that uses the TUI's client can leave a TLS call at work; `serve` ends as before."""
    (tmp_path / "bot.py").write_text(
        """
import asyncio, atexit, os, pathlib, threading
import uvicorn
from cantus import Registry
from cantus.tui._tls import Threads

def at_work():
    return sum(thread.name == "cantus-tui-tls" for thread in threading.enumerate())

def note(way):
    with open(pathlib.Path(__file__).with_name("notes"), "a") as file:
        file.write(f"{way} {at_work()}\\n")

def _exit(status, real=os._exit):
    note("os._exit")
    real(status)

async def give_up():
    try:
        await asyncio.wait_for(Threads().run(threading.Event().wait), 0.05)
    except asyncio.TimeoutError:
        pass

asyncio.run(give_up())
note("loaded")
atexit.register(note, "atexit")
os._exit = _exit
uvicorn.run = lambda *args, **kwargs: note("served")
registry = Registry()
""",
        encoding="utf-8",
    )
    kept = {name: value for name, value in os.environ.items() if not name.startswith("CANTUS_SERVE")}
    done = subprocess.run(
        [sys.executable, "-m", "cantus", "serve", "--registry-import", "bot:registry"],
        capture_output=True, text=True, timeout=60, env={**kept, "PYTHONPATH": str(tmp_path)},
    )  # fmt: skip
    assert done.returncode == 0, done.stderr
    assert (tmp_path / "notes").read_text().splitlines() == ["loaded 1", "served 1", "atexit 1"]
