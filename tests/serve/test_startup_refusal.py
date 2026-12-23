"""serve() refuses a non-loopback bind without authentication (T-0037, epic 0002 AC-07)."""

from __future__ import annotations

import logging
import warnings

import pytest

pytest.importorskip("fastapi")

from cantus import Registry  # noqa: E402
from cantus.config import Settings  # noqa: E402
from cantus.serve import serve  # noqa: E402

OPT_OUT = "allow_unauthenticated_remote is set"


def _opt_out_warnings(caught):
    return [w for w in caught if issubclass(w.category, UserWarning) and OPT_OUT in str(w.message)]


@pytest.mark.parametrize("host", ["0.0.0.0", "::", "192.168.1.5", "myhost", ""])
def test_a_non_loopback_host_without_auth_is_refused(host):
    with pytest.raises(ValueError) as excinfo:
        serve(Registry(), settings=Settings(host=host))

    message = str(excinfo.value)
    for needle in (
        "bearer",
        "api-key",
        "allow_unauthenticated_remote",
        "CANTUS_SERVE_ALLOW_UNAUTHENTICATED_REMOTE",
        "--allow-unauthenticated-remote",
    ):
        assert needle in message
    assert message.index("bearer") < message.index("allow_unauthenticated_remote")


@pytest.mark.parametrize(
    "host",
    ["127.0.0.1", "127.0.0.2", "localhost", "LOCALHOST", "::1", "[::1]", "::ffff:127.0.0.1", "0:0:0:0:0:0:0:1"],
)
def test_a_loopback_host_builds_without_the_opt_out_warning(host):
    with warnings.catch_warnings(record=True) as caught:
        warnings.simplefilter("always")
        app = serve(Registry(), settings=Settings(host=host))

    assert app is not None
    assert _opt_out_warnings(caught) == []


@pytest.mark.parametrize(
    "fields",
    [{"auth_mode": "bearer", "bearer_token": "t0k"}, {"auth_mode": "api-key", "api_key": "k3y"}],
)
def test_an_authenticated_non_loopback_host_builds_without_the_opt_out_warning(fields):
    with warnings.catch_warnings(record=True) as caught:
        warnings.simplefilter("always")
        app = serve(Registry(), settings=Settings(host="0.0.0.0", **fields))

    assert app is not None
    assert _opt_out_warnings(caught) == []


@pytest.mark.parametrize("host", ["0.0.0.0", "127.0.0.1"])
def test_the_opt_out_without_auth_warns_once_and_logs_the_same_text(host, caplog):
    caplog.set_level(logging.WARNING, logger="cantus.serve")

    with warnings.catch_warnings(record=True) as caught:
        warnings.simplefilter("always")
        serve(Registry(), settings=Settings(host=host, allow_unauthenticated_remote=True))

    (warning,) = _opt_out_warnings(caught)
    text = str(warning.message)
    assert "other machines" in text
    assert "DNS rebinding" in text
    assert [r.getMessage() for r in caplog.records if OPT_OUT in r.getMessage()] == [text]


def test_the_opt_out_is_logged_even_when_warnings_are_ignored(caplog):
    caplog.set_level(logging.WARNING, logger="cantus.serve")

    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        serve(Registry(), settings=Settings(host="0.0.0.0", allow_unauthenticated_remote=True))

    assert [r.levelname for r in caplog.records if OPT_OUT in r.getMessage()] == ["WARNING"]


def test_the_opt_out_with_auth_does_not_warn(caplog):
    caplog.set_level(logging.WARNING, logger="cantus.serve")

    with warnings.catch_warnings(record=True) as caught:
        warnings.simplefilter("always")
        serve(
            Registry(),
            settings=Settings(auth_mode="bearer", bearer_token="t0k", allow_unauthenticated_remote=True),
        )

    assert _opt_out_warnings(caught) == []
    assert [r for r in caplog.records if OPT_OUT in r.getMessage()] == []
