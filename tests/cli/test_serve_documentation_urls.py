"""`cantus serve` reports a documentation URL under `/channels/` as a CLI error (T-0040, D23)."""

from __future__ import annotations

import pytest

pytest.importorskip("fastapi")

from cantus.cli import main  # noqa: E402

REGISTRY = ["--registry-import", "tests.cli.fixture_registry:registry"]


@pytest.fixture
def uvicorn_calls(monkeypatch):
    import uvicorn

    calls: list[dict] = []
    monkeypatch.setattr(uvicorn, "run", lambda app, **kwargs: calls.append(kwargs))
    for name in (
        "CANTUS_SERVE_DOCS_URL",
        "CANTUS_SERVE_OPENAPI_URL",
        "CANTUS_SERVE_REDOC_URL",
        "CANTUS_SERVE_HOST",
        "CANTUS_SERVE_AUTH_MODE",
        "CANTUS_SERVE_PORT",
        "CANTUS_SERVE_ALLOW_UNAUTHENTICATED_REMOTE",
    ):
        monkeypatch.delenv(name, raising=False)
    return calls


def test_a_documentation_url_under_channels_is_reported_as_a_cli_error(
    monkeypatch, capsys, uvicorn_calls
):
    monkeypatch.setenv("CANTUS_SERVE_DOCS_URL", "/channels/docs")

    rc = main(["serve", *REGISTRY])

    err = capsys.readouterr().err
    assert rc == 1
    assert uvicorn_calls == []
    assert err.startswith("cantus serve: error: docs_url='/channels/docs' (CANTUS_SERVE_DOCS_URL)")
    assert "Traceback" not in err


def test_a_documentation_url_elsewhere_starts_the_server(monkeypatch, uvicorn_calls):
    monkeypatch.setenv("CANTUS_SERVE_DOCS_URL", "/api-docs")

    assert main(["serve", *REGISTRY]) == 0
    assert len(uvicorn_calls) == 1
