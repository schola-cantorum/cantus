"""`cantus serve` and the `allowed_hosts` variable, and the loopback URL line (T-0038).

Epic 0002 AC-06 (TR-43) and test plan D6, D7. `uvicorn.run` is replaced in-process, so nothing binds.
"""

from __future__ import annotations

import sys

import pytest

pytest.importorskip("fastapi")

from cantus.cli import main  # noqa: E402

HOSTS_ENV = "CANTUS_SERVE_ALLOWED_HOSTS"
REGISTRY = ["--registry-import", "tests.cli.fixture_registry:registry"]
JSON_LIST_HINT = (
    "A list variable takes a JSON list, for example "
    "CANTUS_SERVE_ALLOWED_HOSTS='[\"dev.local\"]'."
)


@pytest.fixture
def uvicorn_calls(monkeypatch):
    import uvicorn

    calls: list[dict] = []
    monkeypatch.setattr(uvicorn, "run", lambda app, **kwargs: calls.append(kwargs))
    for name in (
        HOSTS_ENV,
        "CANTUS_SERVE_HOST",
        "CANTUS_SERVE_AUTH_MODE",
        "CANTUS_SERVE_PORT",
        "CANTUS_SERVE_ALLOW_UNAUTHENTICATED_REMOTE",
    ):
        monkeypatch.delenv(name, raising=False)
    return calls


@pytest.mark.parametrize(
    ("argv_tail", "prefix"),
    [
        (REGISTRY, "cantus serve: error: invalid settings: "),
        (
            ["--registry-import", "tests.cli.fixture_settings_at_import:registry"],
            "cantus serve: error: cannot import registry from "
            "'tests.cli.fixture_settings_at_import:registry': invalid settings: ",
        ),
        (
            [*REGISTRY, "--channels", "tests.cli.fixture_settings_at_import:settings"],
            "cantus serve: error: cannot import channel from "
            "'tests.cli.fixture_settings_at_import:settings': invalid settings: ",
        ),
    ],
    ids=["settings-in-cli", "settings-during-registry-import", "settings-during-channel-import"],
)
def test_a_list_variable_that_is_not_json_is_reported_as_a_cli_error(
    argv_tail, prefix, monkeypatch, capsys, uvicorn_calls
):
    monkeypatch.delitem(sys.modules, "tests.cli.fixture_settings_at_import", raising=False)
    monkeypatch.setenv(HOSTS_ENV, "dev.local")

    rc = main(["serve", *argv_tail])

    err = capsys.readouterr().err
    assert rc == 1
    assert uvicorn_calls == []
    assert err.startswith(prefix)
    assert "allowed_hosts" in err
    assert err.rstrip().endswith(JSON_LIST_HINT)
    assert "Traceback" not in err


def test_a_plain_value_error_while_importing_is_not_reported_as_invalid_settings(
    monkeypatch, uvicorn_calls
):
    monkeypatch.delitem(sys.modules, "tests.cli.fixture_value_error_at_import", raising=False)

    with pytest.raises(ValueError, match="a bug in the student's own module"):
        main(["serve", "--registry-import", "tests.cli.fixture_value_error_at_import:registry"])


def test_a_json_list_with_an_invalid_entry_is_reported_as_a_cli_error(
    monkeypatch, capsys, uvicorn_calls
):
    monkeypatch.setenv(HOSTS_ENV, '["a b"]')

    rc = main(["serve", *REGISTRY])

    err = capsys.readouterr().err
    assert rc == 1
    assert uvicorn_calls == []
    assert err.startswith("cantus serve: error: invalid settings: ")
    assert "allowed_hosts" in err
    assert "Traceback" not in err


# --- the loopback URL line for an unspecified bind (D7) ---------------------------

BEARER = ["--auth-mode", "bearer"]


@pytest.mark.parametrize(
    ("host", "line"),
    [
        (
            "0.0.0.0",
            "cantus serve: on this machine, open http://127.0.0.1:9123 "
            "(http://0.0.0.0:9123 is refused: Host not allowed)\n",
        ),
        (
            "::",
            "cantus serve: on this machine, open http://[::1]:9123 "
            "(http://[::]:9123 is refused: Host not allowed)\n",
        ),
    ],
)
def test_an_unspecified_bind_prints_the_loopback_url_once(host, line, monkeypatch, capsys, uvicorn_calls):
    monkeypatch.setenv("CANTUS_SERVE_BEARER_TOKEN", "t0k-for-tests")

    rc = main(["serve", *REGISTRY, *BEARER, "--host", host, "--port", "9123"])

    err = capsys.readouterr().err
    assert rc == 0
    assert [call["host"] for call in uvicorn_calls] == [host]
    assert err.count(line) == 1
    assert err.count("on this machine, open") == 1


@pytest.mark.parametrize("host", ["127.0.0.1", "localhost", "192.168.1.5", "::ffff:0.0.0.0", "0"])
def test_other_binds_print_no_loopback_url_line(host, monkeypatch, capsys, uvicorn_calls):
    monkeypatch.setenv("CANTUS_SERVE_BEARER_TOKEN", "t0k-for-tests")

    rc = main(["serve", *REGISTRY, *BEARER, "--host", host])

    assert rc == 0
    assert "on this machine, open" not in capsys.readouterr().err


def test_a_refused_start_prints_only_the_error(capsys, uvicorn_calls):
    rc = main(["serve", *REGISTRY, "--host", "0.0.0.0"])

    err = capsys.readouterr().err
    assert rc == 1
    assert err.startswith("cantus serve: error: ")
    assert "on this machine, open" not in err


@pytest.mark.parametrize(
    ("host", "url"),
    [("::0", "http://[::1]:8765"), ("0:0:0:0:0:0:0:0", "http://[::1]:8765")],
)
def test_other_spellings_of_the_unspecified_address_print_the_line_too(
    host, url, monkeypatch, capsys, uvicorn_calls
):
    monkeypatch.setenv("CANTUS_SERVE_BEARER_TOKEN", "t0k-for-tests")

    assert main(["serve", *REGISTRY, *BEARER, "--host", host]) == 0

    err = capsys.readouterr().err
    assert f"cantus serve: on this machine, open {url} (http://[{host}]:8765 is refused" in err


@pytest.mark.parametrize(("host", "entry"), [("0.0.0.0", "0.0.0.0"), ("::", "[::]"), ("::", "::")])
def test_no_line_when_the_bind_address_is_an_allowed_host(host, entry, monkeypatch, capsys, uvicorn_calls):
    monkeypatch.setenv("CANTUS_SERVE_BEARER_TOKEN", "t0k-for-tests")
    monkeypatch.setenv(HOSTS_ENV, f'["{entry}"]')

    assert main(["serve", *REGISTRY, *BEARER, "--host", host]) == 0

    assert "on this machine, open" not in capsys.readouterr().err


def test_the_line_is_printed_when_allowed_hosts_holds_other_names(monkeypatch, capsys, uvicorn_calls):
    monkeypatch.setenv("CANTUS_SERVE_BEARER_TOKEN", "t0k-for-tests")
    monkeypatch.setenv(HOSTS_ENV, '["dev.local", "192.168.1.5"]')

    assert main(["serve", *REGISTRY, *BEARER, "--host", "0.0.0.0"]) == 0

    assert capsys.readouterr().err.count("on this machine, open http://127.0.0.1:8765 ") == 1
