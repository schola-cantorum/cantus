"""A remote request to a v0.6 alias route is refused before routing (T-0037, epic 0002).

The refusal carries no `Deprecation` or `Link` header and logs no alias notice: an explicit
exception to epic 0001's AC-27, because the request never reaches the alias route (K2-F5).
"""

import logging

import pytest

pytest.importorskip("fastapi")

from fastapi.testclient import TestClient  # noqa: E402

from cantus import Registry, tool  # noqa: E402
from cantus.config import Settings  # noqa: E402
from cantus.serve import serve  # noqa: E402


@pytest.mark.parametrize(
    ("method", "path"),
    [("GET", "/skills"), ("GET", "/introspection/skills"), ("POST", "/skills/add")],
)
def test_a_refused_remote_request_to_an_alias_route_is_not_marked(method, path, caplog):
    caplog.set_level(logging.WARNING, logger="cantus.serve")
    calls = []

    def add(a: int, b: int) -> int:
        """Add two integers."""
        calls.append((a, b))
        return a + b

    app = serve(Registry(tools=[tool(add)]), settings=Settings())
    client = TestClient(app, base_url="http://192.168.1.5:8765")

    response = client.request(method, path, json={"a": 1, "b": 2})

    assert response.status_code == 403
    assert response.json() == {"detail": "Remote access requires authentication"}
    assert "deprecation" not in response.headers
    assert "link" not in response.headers
    assert calls == []
    assert [r.getMessage() for r in caplog.records if "Legacy route" in r.getMessage()] == []
