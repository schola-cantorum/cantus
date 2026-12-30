"""A client keeps the token that it was made with, and does not show it (T-0085).

The numbers are the rows of ``.proj.specs/0006-token-recipient/reports/T-0085/test-plan.md``.
"""

from __future__ import annotations

import os
import re
import secrets
from typing import Any
from urllib.parse import quote

import pytest

pytest.importorskip("textual")

from textual.selection import SELECT_ALL

from cantus.tui._text import Bounded
from cantus.tui.app import CantusTUI
from cantus.tui.client import FetchResult, IntrospectionClient
from cantus.tui.widgets import (
    DataflowPane,
    HealthPane,
    InspectorPane,
    PermissionsPane,
    QueuePane,
    SessionsPane,
    ToolsPane,
)
from tests.tui import loopback
from tests.tui.held import EVERY, limited
from tests.tui.leaks import MODES, VARIABLES

pytestmark = pytest.mark.anyio("asyncio")
SIGNS = "+/='\"\\.~"


class Keeps:
    """Answers every request, and keeps the token that each one carried; None for a request without one."""

    def __init__(self) -> None:
        self.tokens: list[str | None] = []

    async def __call__(self, peer: loopback.Peer) -> None:
        head = (await peer.reader.readuntil(b"\r\n\r\n")).decode("latin-1")
        found = re.search(r"^(?:authorization: bearer |x-api-key: )(.*?)\r$", head, re.IGNORECASE | re.MULTILINE)
        self.tokens.append(found[1] if found else None)
        await peer.send(loopback.OK)


async def every_call(client: IntrospectionClient) -> None:
    assert (await client.snapshot()).ok and (await client.health()).ok and (await client.workflow("r0")).ok


@pytest.mark.parametrize("mode", MODES)
@pytest.mark.parametrize("later", ["another", "removed", "empty", "cannot be sent"])
async def test_each_server_gets_the_token_its_client_was_made_with(
    later: str, mode: str, monkeypatch: pytest.MonkeyPatch
) -> None:
    """Row 1."""
    first, second = secrets.token_hex(8), secrets.token_hex(8)
    a, b = Keeps(), Keeps()
    async with loopback.serve(a) as one, loopback.serve(b) as two:
        monkeypatch.setenv(VARIABLES[mode], first)
        for_a = IntrospectionClient(f"http://127.0.0.1:{one.port}", auth_mode=mode)
        monkeypatch.setenv(VARIABLES[mode], second)
        for_b = IntrospectionClient(f"http://127.0.0.1:{two.port}", auth_mode=mode)
        for client in (for_a, for_b, for_a):
            await every_call(client)
        if later == "removed":
            monkeypatch.delenv(VARIABLES[mode])
        else:
            values = {"another": secrets.token_hex(8), "empty": "", "cannot be sent": "\u5929\n"}
            monkeypatch.setenv(VARIABLES[mode], values[later])
        for client in (for_b, for_a):
            await every_call(client)
    assert (a.tokens, b.tokens) == ([first] * 9, [second] * 6)


@pytest.mark.parametrize("mode", [*MODES, "none"])
@pytest.mark.parametrize("before", [None, ""])
async def test_a_client_made_without_a_token_never_sends_one(
    before: str | None, mode: str, monkeypatch: pytest.MonkeyPatch
) -> None:
    """Row 2; mode ``none`` was right before."""
    for variable in VARIABLES.values():
        monkeypatch.delenv(variable, raising=False)
        if before is not None:
            monkeypatch.setenv(variable, before)
    keeps = Keeps()
    async with loopback.serve(keeps) as server:
        client = IntrospectionClient(f"http://127.0.0.1:{server.port}", auth_mode=mode)
        for variable in VARIABLES.values():
            monkeypatch.setenv(variable, secrets.token_hex(8))
        await every_call(client)
    assert keeps.tokens == [None] * 3


@pytest.mark.parametrize("mode", MODES)
async def test_what_was_checked_is_what_is_sent(mode: str, monkeypatch: pytest.MonkeyPatch) -> None:
    """Row 3: an environment that gives another value each time it is asked."""
    good, given = secrets.token_hex(8), []
    real = os.environ.get

    def get(name: str, default: Any = None) -> Any:
        if name != VARIABLES[mode]:
            return real(name, default)
        given.append(name)
        return good if len(given) == 1 else "\u5929"

    monkeypatch.setattr(os.environ, "get", get)
    keeps = Keeps()
    async with loopback.serve(keeps) as server:
        await every_call(IntrospectionClient(f"http://127.0.0.1:{server.port}", auth_mode=mode))
    assert keeps.tokens == [good] * 3 and len(given) == 1


async def test_the_proxy_settings_are_read_at_every_request(monkeypatch: pytest.MonkeyPatch) -> None:
    """Row 5, a guard: unlike the token."""
    proxy = Keeps()
    async with loopback.serve(proxy) as server:
        client = IntrospectionClient("http://server.invalid", timeout=2)
        monkeypatch.setenv("HTTP_PROXY", f"http://127.0.0.1:{server.port}")
        assert (await client.health()).ok
    assert proxy.tokens == [None]


@pytest.mark.parametrize("mode", MODES)
@limited
async def test_an_app_uses_the_token_of_the_moment_it_starts_to_run(mode: str, monkeypatch: pytest.MonkeyPatch) -> None:
    """Row 6: two apps, made one after the other and then run."""
    a, b = Keeps(), Keeps()
    async with loopback.serve(a) as one, loopback.serve(b) as two:
        monkeypatch.setenv(VARIABLES[mode], "made with this one")
        apps = [CantusTUI(url=f"http://127.0.0.1:{s.port}", auth_mode=mode, poll_interval=EVERY) for s in (one, two)]
        for app, token in zip(apps, ("the first", "the second"), strict=True):
            monkeypatch.setenv(VARIABLES[mode], token)
            async with app.run_test() as pilot:
                await pilot.pause()
                before = len(a.tokens + b.tokens)
                monkeypatch.setenv(VARIABLES[mode], "changed meanwhile")
                while len(a.tokens + b.tokens) == before:
                    await pilot.press("r")
                    await pilot.pause(0.01)
    assert set(a.tokens) == {"the first"} and set(b.tokens) == {"the second"}


def forms(token: str) -> set[str]:
    return {token, repr(token)[1:-1], quote(token, safe=""), quote(token)}


@pytest.mark.parametrize("mode", MODES)
@pytest.mark.parametrize("token", ["~", secrets.token_hex(12) + SIGNS], ids=["short", "long"])
async def test_nothing_that_describes_a_client_has_its_token(
    token: str, mode: str, monkeypatch: pytest.MonkeyPatch
) -> None:
    """Row 8: neither the client, nor its attributes, nor what they hold."""
    monkeypatch.setenv(VARIABLES[mode], token)
    client = IntrospectionClient("http://127.0.0.1:9", auth_mode=mode)
    described = [repr(client), str(client), repr(vars(client))]
    for value in vars(client).values():
        described += [repr(value), str(value), repr(getattr(value, "__dict__", None))]
        described += [repr(getattr(value, name, None)) for name in getattr(type(value), "__slots__", ())]
    assert not [text for text in described if any(form in text for form in forms(token))]


def described(one: Any, depth: int = 3) -> list[str]:
    """What prints ``one`` or its attributes can show, and what those hold in turn."""
    names = [*getattr(one, "__dict__", {}), *(name for cls in type(one).__mro__ for name in vars(cls).get("__slots__", ()))]
    found = [repr(one), str(one), repr(getattr(one, "__dict__", None))]
    if depth:
        for name in names:
            found += described(getattr(one, name, None), depth - 1)
    return found


@pytest.mark.parametrize("token", ["~", secrets.token_hex(12) + SIGNS], ids=["short", "long"])
@limited
async def test_the_mask_does_not_show_what_it_hides(token: str, monkeypatch: pytest.MonkeyPatch) -> None:
    """T-0088, row 17: in the client, in the app and in each pane."""
    monkeypatch.setenv(VARIABLES["bearer"], token)

    class Refused(IntrospectionClient):
        async def _get(self, path: str) -> FetchResult:
            return FetchResult(ok=False, error="HTTP 401", status=401)

    client = Refused("http://127.0.0.1:9", auth_mode="bearer")
    app = CantusTUI(client=client, poll_interval=EVERY)
    async with app.run_test() as pilot:
        await pilot.pause()
        panes = [app.query_one(cls) for cls in (SessionsPane, ToolsPane, QueuePane, HealthPane, PermissionsPane, DataflowPane, InspectorPane)]
        assert all(pane._mask is client._credential.mask for pane in panes)
        texts = [text for one in (client, client._credential, client._credential.mask, Bounded(client._credential.mask)) for text in described(one)]
        texts += [text for pane in panes for text in (repr(pane), repr(vars(pane)))]
        assert not [text for text in texts if any(form in text for form in forms(token))]


@limited
async def test_what_one_reads_or_copies_from_a_pane_has_the_mask(monkeypatch: pytest.MonkeyPatch) -> None:
    """T-0088, row 17."""
    token = secrets.token_hex(12)
    monkeypatch.setenv(VARIABLES["bearer"], token)
    app = CantusTUI(client=IntrospectionClient("http://127.0.0.1:9", auth_mode="bearer"), poll_interval=EVERY)
    async with app.run_test():
        pane = app.query_one(DataflowPane)
        pane.update_dataflow({"nodes": [{"id": token, "kind": "k"}]})
        assert (pane.body, pane.get_selection(SELECT_ALL)) == ("*** [k]", ("*** [k]", "\n"))
