"""Fixtures for the tests of this folder; none of them uses the proxy settings of the machine."""

from __future__ import annotations

import gc
import ssl
from collections.abc import Iterator
from pathlib import Path

import pytest


@pytest.fixture(autouse=True)
def no_proxy_of_the_machine(monkeypatch: pytest.MonkeyPatch) -> None:
    for name in ("HTTP_PROXY", "HTTPS_PROXY", "ALL_PROXY", "NO_PROXY"):
        monkeypatch.delenv(name, raising=False)
        monkeypatch.delenv(name.lower(), raising=False)


@pytest.fixture
def tls(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> ssl.SSLContext:
    """A server context whose certificate the client trusts, for ``localhost`` and for ``server.invalid``.

    A server on this computer is never asked through a proxy, so behind one a test needs the other name.
    """
    from tests.tui import loopback  # needs the package cryptography

    public, context = loopback.certificate(tmp_path, also="server.invalid")
    monkeypatch.setenv("SSL_CERT_FILE", str(public))
    return context


@pytest.fixture
def no_garbage_collection() -> Iterator[None]:
    """A collection would close a forgotten socket and hide that it was forgotten."""
    gc.collect()
    gc.disable()
    yield
    gc.enable()
