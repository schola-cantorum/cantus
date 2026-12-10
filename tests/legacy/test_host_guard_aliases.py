"""A request to a v0.6 alias route that the `Host` check refuses is not marked (T-0038, epic 0002).

Like the remote refusal (T-0037), it carries no `Deprecation` or `Link` header and logs no alias
notice: the request never reaches the alias route (TR-32, K2-F5). The second test covers a request
through a relay, where the guard looks the route up before refusing (test plan D9).
"""

import asyncio
import logging

import pytest

pytest.importorskip("fastapi")

from fastapi.testclient import TestClient  # noqa: E402

from cantus import Registry, tool  # noqa: E402
from cantus.config import Settings  # noqa: E402
from cantus.serve import serve  # noqa: E402

HOST_BODY = b'{"detail":"Host not allowed"}'


def _app(settings, calls):
    def add(a: int, b: int) -> int:
        """Add two integers."""
        calls.append((a, b))
        return a + b

    return serve(Registry(tools=[tool(add)]), settings=settings)


@pytest.mark.parametrize(
    ("method", "path"),
    [("GET", "/skills"), ("GET", "/introspection/skills"), ("POST", "/skills/add")],
)
def test_a_host_refused_local_request_to_an_alias_route_is_not_marked(method, path, caplog):
    caplog.set_level(logging.WARNING, logger="cantus.serve")
    calls: list = []
    client = TestClient(_app(Settings(), calls), base_url="http://127.0.0.1:8765")

    response = client.request(
        method, path, json={"a": 1, "b": 2}, headers={"Host": "attacker.example:8765"}
    )

    assert (response.status_code, response.content) == (400, HOST_BODY)
    assert "deprecation" not in response.headers
    assert "link" not in response.headers
    assert calls == []
    assert [r.getMessage() for r in caplog.records if "Legacy route" in r.getMessage()] == []


def test_a_host_refused_relayed_request_to_an_alias_route_is_not_marked(caplog):
    caplog.set_level(logging.WARNING, logger="cantus.serve")
    settings = Settings(auth_mode="bearer", bearer_token="t0k", dashboard_requires_auth=False)
    app = _app(settings, [])
    scope = {
        "type": "http",
        "asgi": {"version": "3.0"},
        "http_version": "1.1",
        "method": "GET",
        "scheme": "http",
        "path": "/skills",
        "raw_path": b"/skills",
        "root_path": "",
        "query_string": b"",
        "headers": [(b"host", b"t.example"), (b"x-forwarded-for", b"203.0.113.7")],
        "client": ("127.0.0.1", 50000),
        "server": ("127.0.0.1", 8765),
    }
    messages: list[dict] = []

    async def receive():
        return {"type": "http.request", "body": b"", "more_body": False}

    async def send(message):
        messages.append(message)

    asyncio.run(app(scope, receive, send))

    start = next(m for m in messages if m["type"] == "http.response.start")
    names = {name.lower() for name, _ in start["headers"]}
    assert start["status"] == 400
    assert b"deprecation" not in names
    assert b"link" not in names
    assert "route" not in scope
    assert [r.getMessage() for r in caplog.records if "Legacy route" in r.getMessage()] == []
