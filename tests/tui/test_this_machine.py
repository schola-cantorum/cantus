"""Which hosts are this computer for a client of the TUI (T-0086, rows 18 and 19; T-0087, rows 10 and 21)."""

from __future__ import annotations

import httpx
import pytest

pytest.importorskip("textual")

from cantus.tui.client import IntrospectionClient, _is_this_machine

# What stands between "http://" and the path, and whether that is this computer.
HOSTS = {
    "localhost": True,
    "LOCALHOST": True,
    "127.0.0.1": True,
    "127.8.9.10": True,
    "[::1]": True,
    "[::ffff:127.0.0.1]": True,
    "localhost#@evil.test": True,
    "u@localhost": True,
    "127.0.0.1\\@evil.test": False,
    "0x7f.0.0.1": False,
    "127.1": False,
    "x.localhost": False,
    "localhost.": False,
    "0.0.0.0": False,
    "[::]": False,
    "192.0.2.10": False,
    "[2001:db8::1]": False,
    "class.test": False,
    "127.0.0.1.evil.test": False,
    "": False,
}
ZONES = ["[::1%lo0]", "[::1%25lo0]"]


def parsed(host: str) -> str:
    return httpx.URL(f"http://{host}/").host


@pytest.mark.parametrize("host", [*HOSTS, *ZONES])
def test_the_rule_for_this_computer(host: str) -> None:
    """Row 18."""
    assert _is_this_machine(parsed(host)) is HOSTS.get(host, False)


def test_it_is_the_rule_of_cantus_serve() -> None:
    """Row 19: but for an address with a zone."""
    from cantus.serve._guard import is_loopback_host  # needs the ``serve`` extra, and the client does not

    assert [host for host in HOSTS if _is_this_machine(parsed(host)) != is_loopback_host(parsed(host))] == []
    assert [is_loopback_host(parsed(host)) for host in ZONES] == [True, True]


def test_a_client_takes_the_modes_of_cantus_serve(monkeypatch: pytest.MonkeyPatch) -> None:
    """T-0087, row 10: a member of ``AuthMode`` is a text too."""
    from cantus.config import AuthMode

    for variable in ("CANTUS_SERVE_BEARER_TOKEN", "CANTUS_SERVE_API_KEY"):
        monkeypatch.setenv(variable, "made by the test")
    kept = [IntrospectionClient("http://127.0.0.1:9", auth_mode=mode)._credential.headers() for mode in AuthMode]
    assert kept == [{}, {"Authorization": "Bearer made by the test"}, {"X-API-Key": "made by the test"}]
