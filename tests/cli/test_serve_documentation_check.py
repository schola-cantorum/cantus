"""`cantus serve` reports the documentation-route build check as a CLI error (T-0042, S-11, D42)."""

from __future__ import annotations

import pytest

pytest.importorskip("fastapi")

from cantus.cli import main  # noqa: E402
from cantus.serve.channel import LocalMockReceiver  # noqa: E402
from tests.cli import fixture_registry  # noqa: E402
from tests.cli.test_serve_documentation_urls import REGISTRY, uvicorn_calls  # noqa: E402, F401


@pytest.fixture
def drifted_fastapi(monkeypatch):
    """A FastAPI that registers one documentation route under another path."""
    import cantus.serve.app as app_module

    class Drifted(app_module.CantusFastAPI):
        def __init__(self, *args, **kwargs):
            super().__init__(*args, **kwargs)
            self.router.routes[0].path = "/elsewhere.json"

    monkeypatch.setattr(app_module, "CantusFastAPI", Drifted)


def test_a_failed_documentation_route_check_is_reported_as_one_cli_error_line(
    monkeypatch, capsys, uvicorn_calls, drifted_fastapi  # noqa: F811
):
    monkeypatch.setenv("CANTUS_SERVE_BEARER_TOKEN", "t0k-en")

    rc = main(["serve", *REGISTRY, "--auth-mode", "bearer"])

    err = capsys.readouterr().err
    assert rc == 1
    assert uvicorn_calls == []
    assert "Traceback" not in err
    [line] = err.splitlines()
    assert line.startswith(
        "cantus serve: error: cantus.serve cannot put the documentation routes behind "
        "authentication: the settings call for "
        "['/docs', '/docs/oauth2-redirect', '/openapi.json', '/redoc'], but the routes found on "
        "the new application are ['/docs', '/docs/oauth2-redirect', '/elsewhere.json', '/redoc']"
    )
    assert line.endswith("or install a FastAPI version cantus supports.")


class _ChannelWhoseMountFails(LocalMockReceiver):
    def mount(self, app):
        raise RuntimeError("mine")


def test_another_runtime_error_while_the_app_is_built_is_not_caught(monkeypatch, uvicorn_calls):  # noqa: F811
    monkeypatch.setattr(
        fixture_registry, "failing_channel", _ChannelWhoseMountFails(), raising=False
    )

    with pytest.raises(RuntimeError, match="^mine$"):
        main(["serve", *REGISTRY, "--channels", "tests.cli.fixture_registry:failing_channel"])

    assert uvicorn_calls == []
