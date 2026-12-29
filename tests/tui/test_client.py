"""Tests for cantus.tui.client.IntrospectionClient.

The client is the read-only data layer of the TUI: it polls the serve
``/introspection`` + ``/health`` endpoints over HTTP, returns parsed data,
maps a workflow 404 to a "no trace" result, and turns connection failures
into an explicit error status instead of letting exceptions escape.
"""

from __future__ import annotations

from typing import Any

import httpx
import pytest
import respx

BASE = "http://tui-test.local"
OWN = "http://127.0.0.1"  # a token goes over http:// to this computer only (T-0087)


def _client(auth_mode: str = "none", base: str = BASE) -> Any:
    from cantus.tui.client import IntrospectionClient

    return IntrospectionClient(base, auth_mode=auth_mode)


@pytest.mark.anyio("asyncio")
async def test_snapshot_returns_parsed_data_via_get() -> None:
    c = _client()
    try:
        with respx.mock(base_url=BASE) as rmock:
            route = rmock.get("/introspection").mock(
                return_value=httpx.Response(
                    200, json={"sessions": [], "queues": []}
                )
            )
            result = await c.snapshot()
            assert result.ok is True
            assert result.data == {"sessions": [], "queues": []}
            assert route.called
            assert route.calls[0].request.method == "GET"
    finally:
        await c.aclose()


@pytest.mark.anyio("asyncio")
async def test_health_returns_parsed_data_via_get() -> None:
    c = _client()
    try:
        with respx.mock(base_url=BASE) as rmock:
            route = rmock.get("/health").mock(
                return_value=httpx.Response(
                    200, json={"status": "ok", "cantus_version": "0.4.8"}
                )
            )
            result = await c.health()
            assert result.ok is True
            assert result.data["cantus_version"] == "0.4.8"
            assert route.calls[0].request.method == "GET"
    finally:
        await c.aclose()


@pytest.mark.anyio("asyncio")
async def test_workflow_200_returns_steps() -> None:
    c = _client()
    try:
        with respx.mock(base_url=BASE) as rmock:
            rmock.get("/introspection/workflows/r1").mock(
                return_value=httpx.Response(
                    200, json={"run_id": "r1", "steps": [{"index": 0}]}
                )
            )
            result = await c.workflow("r1")
            assert result.ok is True
            assert result.data["run_id"] == "r1"
    finally:
        await c.aclose()


@pytest.mark.anyio("asyncio")
async def test_workflow_404_maps_to_none_data() -> None:
    c = _client()
    try:
        with respx.mock(base_url=BASE) as rmock:
            rmock.get("/introspection/workflows/missing").mock(
                return_value=httpx.Response(404, json={"detail": "not found"})
            )
            result = await c.workflow("missing")
            # Reached the server, but the run has no recorded trace.
            assert result.ok is True
            assert result.data is None
    finally:
        await c.aclose()


@pytest.mark.anyio("asyncio")
async def test_connection_error_returns_explicit_error_status() -> None:
    c = _client()
    try:
        with respx.mock(base_url=BASE) as rmock:
            rmock.get("/introspection").mock(
                side_effect=httpx.ConnectError("connection refused")
            )
            result = await c.snapshot()
            assert result.ok is False
            assert result.data is None
            assert result.error  # non-empty, human-readable
    finally:
        await c.aclose()


@pytest.mark.anyio("asyncio")
async def test_bearer_token_sent_from_environment(monkeypatch: Any) -> None:
    monkeypatch.setenv("CANTUS_SERVE_BEARER_TOKEN", "s3cret-token")
    c = _client(auth_mode="bearer", base=OWN)
    try:
        with respx.mock(base_url=OWN) as rmock:
            route = rmock.get("/introspection").mock(
                return_value=httpx.Response(200, json={})
            )
            await c.snapshot()
            sent = route.calls[0].request
            assert sent.headers["authorization"] == "Bearer s3cret-token"
    finally:
        await c.aclose()


@pytest.mark.anyio("asyncio")
async def test_api_key_sent_from_environment(monkeypatch: Any) -> None:
    monkeypatch.setenv("CANTUS_SERVE_API_KEY", "k3y-value")
    c = _client(auth_mode="api-key", base=OWN)
    try:
        with respx.mock(base_url=OWN) as rmock:
            route = rmock.get("/introspection").mock(
                return_value=httpx.Response(200, json={})
            )
            await c.snapshot()
            sent = route.calls[0].request
            assert sent.headers["x-api-key"] == "k3y-value"
    finally:
        await c.aclose()


@pytest.mark.anyio("asyncio")
async def test_repr_and_error_never_leak_token(monkeypatch: Any) -> None:
    monkeypatch.setenv("CANTUS_SERVE_BEARER_TOKEN", "s3cret-token")
    c = _client(auth_mode="bearer", base=OWN)
    try:
        assert "s3cret-token" not in repr(c)
        with respx.mock(base_url=OWN) as rmock:
            rmock.get("/introspection").mock(
                side_effect=httpx.ConnectError("connection refused")
            )
            result = await c.snapshot()
            assert "s3cret-token" not in str(result)
            assert "s3cret-token" not in (result.error or "")
    finally:
        await c.aclose()


# --- failed answers (T-0041; D37) -----------------------------------------------------------


async def _fetch_one(name: str, response: httpx.Response | Exception) -> Any:
    c = _client()
    path = {"snapshot": "/introspection", "health": "/health"}[name]
    try:
        with respx.mock(base_url=BASE) as rmock:
            route = rmock.get(path)
            if isinstance(response, Exception):
                route.mock(side_effect=response)
            else:
                route.mock(return_value=response)
            return await getattr(c, name)()
    finally:
        await c.aclose()


@pytest.mark.anyio("asyncio")
@pytest.mark.parametrize("name", ["snapshot", "health"])
@pytest.mark.parametrize("status", [307, 400, 401, 403, 404, 415, 422, 500, 503])
async def test_an_answer_other_than_200_gives_its_status_and_detail(name: str, status: int) -> None:
    result = await _fetch_one(name, httpx.Response(status, json={"detail": "Host not allowed"}))

    assert (result.ok, result.data, result.status) == (False, None, status)
    assert result.error == f"HTTP {status}: Host not allowed"


@pytest.mark.anyio("asyncio")
@pytest.mark.parametrize(
    "response",
    [
        httpx.Response(403, json={}),
        httpx.Response(403, json={"detail": [{"msg": "x"}]}),
        httpx.Response(403, json={"detail": None}),
        httpx.Response(403, json=["detail"]),
        httpx.Response(403, text="<h1>Forbidden</h1>"),
        httpx.Response(403),
        httpx.Response(403, text="[" * 100_000),
    ],
    ids=["no-detail", "list", "null", "not-an-object", "html", "empty", "deep"],
)
async def test_an_answer_without_a_text_detail_gives_its_status(response: httpx.Response) -> None:
    result = await _fetch_one("snapshot", response)

    assert (result.ok, result.status, result.error) == (False, 403, "HTTP 403")


@pytest.mark.anyio("asyncio")
async def test_a_detail_is_escaped_and_cut_between_characters() -> None:
    long = await _fetch_one("health", httpx.Response(400, json={"detail": "a" + "\x1b" * 300}))
    link = await _fetch_one("health", httpx.Response(400, json={"detail": "][@click=app.quit]x\n"}))

    # At most 120 characters on screen: a 30th escape would end at 121, so it is left out whole.
    assert long.error == "HTTP 400: a" + r"\x1b" * 29
    assert link.error == r"HTTP 400: ][@click=app.quit]x\x0a"


@pytest.mark.anyio("asyncio")
@pytest.mark.parametrize("body", ["<h1>hi</h1>", "", "[" * 100_000, "\xff\xfe{"])
async def test_a_200_that_is_not_json_is_an_error_with_its_status(body: str) -> None:
    result = await _fetch_one("snapshot", httpx.Response(200, content=body.encode("latin-1")))

    assert (result.ok, result.status, result.error) == (False, 200, "invalid JSON")


@pytest.mark.anyio("asyncio")
async def test_no_answer_has_no_status() -> None:
    result = await _fetch_one("health", httpx.ConnectError("refused\x1b"))

    assert (result.ok, result.status) == (False, None)
    assert result.error == r"ConnectError: refused\x1b"


# --- the run id in the request path (T-0041; D38) ---------------------------------------------


async def _workflow(run_id: str, status: int = 200) -> tuple[Any, list[bytes]]:
    c = _client()
    try:
        with respx.mock(base_url=BASE, assert_all_called=False) as rmock:
            route = rmock.route().mock(return_value=httpx.Response(status, json={"detail": "no"}))
            result = await c.workflow(run_id)
            return result, [call.request.url.raw_path for call in route.calls]
    finally:
        await c.aclose()


@pytest.mark.anyio("asyncio")
@pytest.mark.parametrize(
    ("run_id", "segment"),
    [
        ("0b9f-42", b"0b9f-42"),
        ("../x?y#z%2F", b"%2E%2E%2Fx%3Fy%23z%252F"),
        ("..", b"%2E%2E"),
        (".", b"%2E"),
        ("a b\\c", b"a%20b%5Cc"),
        ("\x1b]52", b"%1B%5D52"),
        ("天", b"%E5%A4%A9"),
    ],
)
async def test_a_run_id_stays_one_path_segment(run_id: str, segment: bytes) -> None:
    result, paths = await _workflow(run_id)

    assert paths == [b"/introspection/workflows/" + segment]
    assert (result.ok, result.status) == (True, 200)


@pytest.mark.anyio("asyncio")
@pytest.mark.parametrize(
    "run_id", ["", "\ud800", "a" * 70_000], ids=["empty", "lone-surrogate", "too-long"]
)
async def test_a_run_id_that_cannot_be_in_a_url_is_not_asked_about(run_id: str) -> None:
    result, paths = await _workflow(run_id)

    assert paths == []
    assert (result.ok, result.status, result.error) == (False, None, "invalid run id")


@pytest.mark.anyio("asyncio")
async def test_a_workflow_answer_other_than_404_is_an_error() -> None:
    missing, _ = await _workflow("r1", status=404)
    refused, _ = await _workflow("r1", status=401)

    assert (missing.ok, missing.data, missing.status) == (True, None, 404)
    assert (refused.ok, refused.status, refused.error) == (False, 401, "HTTP 401: no")


def test_the_error_of_a_late_answer_is_a_public_name() -> None:
    from cantus.tui import client

    assert "TIMED_OUT" in client.__all__
    assert client.TIMED_OUT == "timed out"
