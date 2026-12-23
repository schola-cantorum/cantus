"""`cantus serve` refuses an exposed bind without auth and reports settings errors (T-0037).

Epic 0002 AC-06 and AC-08. `uvicorn.run` is replaced in-process, so nothing binds.
"""

from __future__ import annotations

import logging
import subprocess
import sys

import pytest

pytest.importorskip("fastapi")

from cantus.cli import main  # noqa: E402

FLAG_ENV = "CANTUS_SERVE_ALLOW_UNAUTHENTICATED_REMOTE"
OPT_OUT = "allow_unauthenticated_remote is set"
REGISTRY = ["--registry-import", "tests.cli.fixture_registry:registry"]


@pytest.fixture
def uvicorn_calls(monkeypatch):
    import uvicorn

    calls: list[dict] = []
    monkeypatch.setattr(uvicorn, "run", lambda app, **kwargs: calls.append(kwargs))
    for name in (FLAG_ENV, "CANTUS_SERVE_HOST", "CANTUS_SERVE_AUTH_MODE"):
        monkeypatch.delenv(name, raising=False)
    return calls


@pytest.mark.parametrize("how", ["flag", "env"])
def test_an_exposed_host_without_auth_exits_1_and_never_starts(how, monkeypatch, capsys, uvicorn_calls):
    argv = ["serve", *REGISTRY]
    if how == "flag":
        argv += ["--host", "0.0.0.0"]
    else:
        monkeypatch.setenv("CANTUS_SERVE_HOST", "0.0.0.0")

    rc = main(argv)

    err = capsys.readouterr().err
    assert rc == 1
    assert uvicorn_calls == []
    assert err.startswith("cantus serve: error: ")
    assert "--allow-unauthenticated-remote" in err
    assert "error: cantus.serve:" not in err


@pytest.mark.parametrize(
    ("argv_tail", "env", "expected_host"),
    [
        (["--host", "127.0.0.1", "--allow-unauthenticated-remote"], {}, "127.0.0.1"),
        ([], {FLAG_ENV: "true"}, "127.0.0.1"),
        (["--host", "0.0.0.0", "--allow-unauthenticated-remote"], {}, "0.0.0.0"),
    ],
    ids=["flag", "env", "exposed-host-with-flag"],
)
@pytest.mark.parametrize("quiet_logging", [False, True], ids=["default-logging", "logging-turned-down"])
def test_the_opt_out_starts_the_server_and_prints_its_warning_once(
    argv_tail, env, expected_host, quiet_logging, monkeypatch, capsys, uvicorn_calls, recwarn, request
):
    for name, value in env.items():
        monkeypatch.setenv(name, value)
    # No logging handlers, as in a fresh `cantus serve` process before uvicorn configures
    # them (pytest attaches its own handlers only for the test call, so clear them here).
    monkeypatch.setattr(logging.root, "handlers", [])
    if quiet_logging:
        # A registry module may have turned logging down; the warning must still show.
        logging.disable(logging.CRITICAL)
        request.addfinalizer(lambda: logging.disable(logging.NOTSET))

    rc = main(["serve", *REGISTRY, *argv_tail])

    err = capsys.readouterr().err
    assert rc == 0
    assert [call["host"] for call in uvicorn_calls] == [expected_host]
    assert err.count(OPT_OUT) == 1
    assert "cantus serve: WARNING: allow_unauthenticated_remote is set" in err
    assert "auth-mode=none AND dashboard=on" in err
    # The existing introspection warning still goes through `warnings`; the opt-out does not.
    messages = [str(w.message) for w in recwarn]
    assert any("/introspection endpoints are enabled" in m for m in messages)
    assert not any(OPT_OUT in m for m in messages)


def test_help_lists_the_opt_out_flag():
    result = subprocess.run(["cantus", "serve", "--help"], capture_output=True, text=True, check=True)

    assert "--allow-unauthenticated-remote" in result.stdout


@pytest.mark.parametrize(
    "argv_tail",
    [
        ["--registry-import", "tests.cli.fixture_registry:registry"],
        ["--registry-import", "tests.cli.fixture_settings_at_import:registry"],
        [
            "--registry-import",
            "tests.cli.fixture_registry:registry",
            "--channels",
            "tests.cli.fixture_settings_at_import:settings",
        ],
    ],
    ids=["settings-in-cli", "settings-during-registry-import", "settings-during-channel-import"],
)
def test_a_malformed_setting_is_reported_as_a_cli_error(argv_tail, monkeypatch, capsys, uvicorn_calls):
    monkeypatch.delitem(sys.modules, "tests.cli.fixture_settings_at_import", raising=False)
    monkeypatch.setenv(FLAG_ENV, "maybe")

    rc = main(["serve", *argv_tail])

    err = capsys.readouterr().err
    assert rc == 1
    assert uvicorn_calls == []
    assert err.startswith("cantus serve: error: ")
    assert "allow_unauthenticated_remote" in err
    assert "Traceback" not in err
