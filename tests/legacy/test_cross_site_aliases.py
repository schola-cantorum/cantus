"""A request to a v0.6 alias route that the `Origin` or media-type check refuses is not marked.

T-0039, epic 0002 (TR-32, TR-36, K2-F5): like the remote and `Host` refusals, it carries no
`Deprecation` or `Link` header and logs no alias notice, because it never reaches the alias route.
"""

import logging

import pytest

pytest.importorskip("fastapi")

from fastapi.testclient import TestClient  # noqa: E402

from cantus import Registry, tool  # noqa: E402
from cantus.config import Settings  # noqa: E402
from cantus.serve import serve  # noqa: E402

ORIGIN_BODY = b'{"detail":"Origin not allowed"}'
MEDIA_BODY = b'{"detail":"Content-Type must be application/json"}'
JSON = {"Content-Type": "application/json"}
FOREIGN = {"Origin": "http://localhost:8899"}


def _client(calls):
    def add(a: int, b: int) -> int:
        """Add two integers."""
        calls.append((a, b))
        return a + b

    app = serve(Registry(tools=[tool(add)]), settings=Settings())
    return TestClient(app, base_url="http://127.0.0.1:8765")


@pytest.mark.parametrize(
    ("method", "path", "headers", "status", "body"),
    [
        ("GET", "/skills", FOREIGN, 403, ORIGIN_BODY),
        ("GET", "/introspection/skills", FOREIGN, 403, ORIGIN_BODY),
        ("POST", "/skills/add", {**JSON, **FOREIGN}, 403, ORIGIN_BODY),
        ("POST", "/skills/add", {"Content-Type": "text/plain"}, 415, MEDIA_BODY),
    ],
    ids=["origin-list", "origin-introspection", "origin-call", "media-type-call"],
)
def test_a_refused_request_to_an_alias_route_is_not_marked(method, path, headers, status, body, caplog):
    caplog.set_level(logging.WARNING, logger="cantus.serve")
    calls: list = []

    response = _client(calls).request(method, path, content=b'{"a": 1, "b": 2}', headers=headers)

    assert (response.status_code, response.content) == (status, body)
    assert "deprecation" not in response.headers
    assert "link" not in response.headers
    assert calls == []
    assert [r.getMessage() for r in caplog.records if "Legacy route" in r.getMessage()] == []
