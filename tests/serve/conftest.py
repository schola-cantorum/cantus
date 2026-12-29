"""Shared by the tests of `cantus.serve`."""

from __future__ import annotations

import os

import pytest


@pytest.fixture
def no_proxy_from_outside(monkeypatch: pytest.MonkeyPatch) -> None:
    """The computer that runs the tests can have proxy settings and certificates of its own."""
    for name in list(os.environ):
        if name.lower().endswith("_proxy") or name in ("SSL_CERT_FILE", "SSL_CERT_DIR"):
            monkeypatch.delenv(name)
