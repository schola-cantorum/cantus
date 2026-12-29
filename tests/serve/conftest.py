"""Shared by the tests of `cantus.serve`."""

from __future__ import annotations

import os

import pytest

_SETTINGS = ("SSL_CERT_FILE", "SSL_CERT_DIR", "PUBSUB_EMULATOR_HOST")


@pytest.fixture
def no_proxy_from_outside(monkeypatch: pytest.MonkeyPatch) -> None:
    """The computer that runs the tests can have settings of its own for what connects outside."""
    for name in list(os.environ):
        if name.lower().endswith("_proxy") or name in _SETTINGS:
            monkeypatch.delenv(name)
