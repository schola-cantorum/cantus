"""`cantus serve` and the `allowed_origins` variable (T-0039).

Epic 0002 AC-06 (TR-43 for this field) and test plan D13. `uvicorn.run` is replaced in-process,
so nothing binds.
"""

from __future__ import annotations

import pytest

pytest.importorskip("fastapi")

from cantus.cli import main  # noqa: E402

ORIGINS_ENV = "CANTUS_SERVE_ALLOWED_ORIGINS"
REGISTRY = ["--registry-import", "tests.cli.fixture_registry:registry"]


@pytest.fixture
def uvicorn_calls(monkeypatch):
    import uvicorn

    calls: list[dict] = []
    monkeypatch.setattr(uvicorn, "run", lambda app, **kwargs: calls.append(kwargs))
    for name in (
        ORIGINS_ENV,
        "CANTUS_SERVE_ALLOWED_HOSTS",
        "CANTUS_SERVE_HOST",
        "CANTUS_SERVE_AUTH_MODE",
        "CANTUS_SERVE_PORT",
        "CANTUS_SERVE_ALLOW_UNAUTHENTICATED_REMOTE",
    ):
        monkeypatch.delenv(name, raising=False)
    return calls


@pytest.mark.parametrize(
    "value", ["http://a:1", '["http://a:1/"]'], ids=["not-a-json-list", "invalid-entry"]
)
def test_an_invalid_allowed_origins_variable_is_reported_as_a_cli_error(
    value, monkeypatch, capsys, uvicorn_calls
):
    monkeypatch.setenv(ORIGINS_ENV, value)

    rc = main(["serve", *REGISTRY])

    err = capsys.readouterr().err
    assert rc == 1
    assert uvicorn_calls == []
    assert err.startswith("cantus serve: error: invalid settings: ")
    assert "allowed_origins" in err
    assert "Traceback" not in err


def test_a_valid_allowed_origins_variable_starts_the_server(monkeypatch, uvicorn_calls):
    monkeypatch.setenv(ORIGINS_ENV, '["http://localhost:5173"]')

    assert main(["serve", *REGISTRY]) == 0
    assert len(uvicorn_calls) == 1
