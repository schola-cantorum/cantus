"""Tool calls take `application/json` only (T-0039, epic 0002).

AC-05 and AC-04: a guarded `POST` to a Tool route (or its v0.6 alias, tested under
`tests/legacy/`) whose media type is not `application/json` is refused with 415 before routing,
for local and remote requests.

Contract decisions D15–D17: `.proj.specs/0002-serve-hardening/reports/T-0039/test-plan.md`.
"""

from __future__ import annotations

import pytest

pytest.importorskip("fastapi")

from starlette.websockets import WebSocket  # noqa: E402

from cantus.config import Settings  # noqa: E402
from tests.serve.test_origin_check import (  # noqa: E402
    BEARER,
    LAN,
    LOOPBACK,
    OPEN,
    ORIGIN_BODY,
    XFF,
    _bearer,
    _records,
)
from tests.serve.test_remote_access import _client, _recording_app  # noqa: E402

MEDIA_BODY = b'{"detail":"Content-Type must be application/json"}'
BODY = b'{"a": 1, "b": 2}'


def _post(app, content_type, path="/tools/add", base_url=LOOPBACK, headers=None, method="POST"):
    """`POST` a JSON body with the given `Content-Type` (none when ``content_type`` is None)."""
    sent = dict(headers or {})
    if content_type is not None:
        sent["Content-Type"] = content_type
    return _client(app, base_url).request(method, path, content=BODY, headers=sent)


def test_a_text_plain_tool_call_is_refused_and_runs_no_tool():
    app, calls = _recording_app()

    response = _post(app, "text/plain")

    assert response.status_code == 415
    assert response.content == MEDIA_BODY
    assert calls == []


# Not test_host_check's `_asgi_request`: that helper always adds `Content-Type:
# application/json`, and these rows need none, one or several values of their own.
def _raw(app, *content_types, **kwargs):
    """Raw ASGI `POST /tools/add` carrying exactly the given `Content-Type` header values."""
    import asyncio

    headers = [(b"host", b"127.0.0.1:8765")]
    headers += [(b"content-type", value.encode("latin-1")) for value in content_types]
    headers += [(k.encode("latin-1"), v.encode("latin-1")) for k, v in kwargs.pop("headers", ())]
    scope = {
        "type": "http",
        "asgi": {"version": "3.0"},
        "http_version": "1.1",
        "method": kwargs.pop("method", "POST"),
        "scheme": "http",
        "path": kwargs.pop("path", "/tools/add"),
        "root_path": "",
        "query_string": b"",
        "headers": headers,
        "client": ("127.0.0.1", 50000),
        "server": kwargs.pop("server", ("127.0.0.1", 8765)),
    }
    scope["raw_path"] = scope["path"].encode()
    body = kwargs.pop("body", BODY)
    assert not kwargs
    messages: list[dict] = []
    sent = False

    async def receive():
        nonlocal sent
        if not sent:
            sent = True
            return {"type": "http.request", "body": body, "more_body": False}
        return {"type": "http.disconnect"}

    async def send(message):
        messages.append(message)

    asyncio.run(app(scope, receive, send))
    start = next(m for m in messages if m["type"] == "http.response.start")
    payload = b"".join(m.get("body", b"") for m in messages if m["type"] == "http.response.body")
    return start["status"], payload


@pytest.mark.parametrize(
    "content_types",
    [
        (),
        ("",),
        ("application/x-www-form-urlencoded",),
        ("multipart/form-data; boundary=x",),
        ("text/json",),
        ("application/vnd.api+json",),
        ("application/json-seq",),
        ("json",),
        ("application/json, text/plain",),
        ("text/plain; application/json",),
        ("text/plain;charset=application/json",),
        ("text/plain", "application/json"),
        ("application/json", "text/plain"),
        ("application/json", "application/json"),
    ],
    ids=repr,
)
def test_a_tool_call_that_is_not_json_is_refused(content_types):
    app, calls = _recording_app()

    assert _raw(app, *content_types) == (415, MEDIA_BODY)
    assert calls == []


def test_a_bodyless_call_to_a_tool_without_parameters_is_refused():
    from cantus import Registry, tool
    from cantus.serve import serve

    def ping() -> str:
        """Ping."""
        return "pong"

    app = serve(Registry(tools=[tool(ping)]), settings=Settings())

    assert _raw(app, path="/tools/ping", body=b"") == (415, MEDIA_BODY)
    assert _client(app).post("/tools/ping", json={}).json() == {"result": "pong"}


# --- the `media-type` record (D16) ------------------------------------------------

MEDIA_ADVICE = "send the header Content-Type: application/json; with curl, add it with -H"


@pytest.mark.parametrize(
    ("content_types", "logged"),
    [
        (("text/plain",), "text/plain"),
        ((), "<missing>"),
        (("text/plain", "application/json"), "<duplicate:2>text/plain"),
        (("<missing>",), "\\x3cmissing>"),
        (('text/"x"\r\n',), 'text/\\"x\\"\\x0d\\x0a'),
    ],
    ids=repr,
)
def test_a_media_type_refusal_writes_one_record_and_records_no_session(content_types, logged, caplog):
    app, _ = _recording_app()

    with caplog.at_level("WARNING", logger="cantus.serve"):
        assert _raw(app, *content_types) == (415, MEDIA_BODY)

    assert _records(caplog) == [
        f'refused media-type: POST "/tools/add" content-type="{logged}" advice="{MEDIA_ADVICE}"'
    ]
    assert _client(app).get("/introspection/sessions").json() == []


def test_a_long_content_type_is_cut_to_200_characters_in_the_record(caplog):
    app, _ = _recording_app()

    with caplog.at_level("WARNING", logger="cantus.serve"):
        _raw(app, "text/" + "a" * 500)

    value = _records(caplog)[0].split('content-type="', 1)[1].split('" advice=', 1)[0]
    assert len(value) == 200 and value.endswith("…")


# --- guard rows -------------------------------------------------------------------


@pytest.mark.parametrize(
    "content_type",
    [
        "application/json; charset=utf-8",
        "Application/JSON",
        "application/json;charset=utf-8",
        "application/json ;charset=utf-8",
        " \tapplication/json\t ",
    ],
)
def test_json_with_parameters_in_any_case_or_padded_is_accepted(content_type):
    app, calls = _recording_app()

    assert _raw(app, content_type)[0] == 200
    assert calls == [(1, 2)]


def test_an_unknown_tool_name_with_a_non_json_body_is_refused_before_routing():
    app, _ = _recording_app()

    response = _post(app, "text/plain", path="/tools/unknown")

    assert (response.status_code, response.content) == (415, MEDIA_BODY)
    assert _post(app, "application/json", path="/tools/unknown").status_code == 404


def test_requests_that_are_not_tool_calls_are_not_media_type_checked():
    from tests.serve.test_remote_access import _HookChannel

    hook = _HookChannel()
    app, calls = _recording_app(channels=[hook])
    seen: list[str] = []

    async def extra():
        seen.append("extra")
        return {"ok": True}

    async def echo(websocket: WebSocket):
        await websocket.accept()
        await websocket.send_text("hello")
        await websocket.close()

    app.add_api_route("/extra", extra, methods=["POST"])
    app.add_api_websocket_route("/tools/ws", echo)
    client = _client(app)

    assert _post(app, "text/plain", path="/tools", method="GET").status_code == 200
    assert _post(app, "text/plain", path="/tools").status_code == 405
    assert _post(app, "text/plain", method="PUT").status_code == 405
    assert _post(app, "text/plain", path="/extra").status_code == 200
    assert _post(app, "text/plain", path="/hooks/x").status_code == 422  # the route's own answer
    assert _post(app, "text/plain", path="/toolsx/a").status_code == 404
    with client.websocket_connect("ws://127.0.0.1:8765/tools/ws") as ws:
        assert ws.receive_text() == "hello"
    assert seen == ["extra"]
    assert hook.received == []
    assert calls == []


def test_channels_are_not_media_type_checked_and_a_root_path_is_followed():
    from fastapi import FastAPI
    from fastapi.testclient import TestClient

    from cantus.serve.channels.line import LineWebhookChannel
    from tests.serve.test_remote_access import LINE_SECRET

    line = LineWebhookChannel(channel_secret=LINE_SECRET, channel_access_token="line-token")
    app, calls = _recording_app(channels=[line])
    parent = FastAPI()
    parent.mount("/api", app)
    bad = {"x-line-signature": "bad", "content-type": "text/plain"}

    assert _client(app).post("/channels/line", content=b"{}", headers=bad).status_code == 401
    for client in (
        TestClient(app, base_url=LOOPBACK, root_path="/api"),
        TestClient(parent, base_url=LOOPBACK),
    ):
        channel = client.post("/api/channels/line", content=b"{}", headers=bad)
        tool = client.post("/api/tools/add", content=BODY, headers={"content-type": "text/plain"})

        assert channel.status_code == 401
        assert (tool.status_code, tool.content) == (415, MEDIA_BODY)
    assert calls == []


FOREIGN_HOST = {"Host": "attacker.example:8765"}
FOREIGN_ORIGIN = {"Origin": "http://localhost:8899"}
REMOTE_BODY = b'{"detail":"Remote access requires authentication"}'
HOST_BODY = b'{"detail":"Host not allowed"}'


@pytest.mark.parametrize(
    ("settings", "base_url", "headers"),
    [
        (lambda: _bearer(), LAN, BEARER),
        (lambda: _bearer(), LOOPBACK, {**BEARER, **XFF}),
        (lambda: Settings(**OPEN), LAN, {}),
    ],
    ids=["by-address-bearer", "by-header-bearer", "by-address-opt-out"],
)
def test_a_remote_tool_call_that_is_not_json_is_refused(settings, base_url, headers):
    app, calls = _recording_app(settings())

    response = _post(app, "text/plain", base_url=base_url, headers=headers)

    assert (response.status_code, response.content) == (415, MEDIA_BODY)
    assert calls == []


# --- order (D17) ------------------------------------------------------------------


def _one_refusal(app, caplog, content_type="text/plain", **kwargs):
    with caplog.at_level("WARNING", logger="cantus.serve"):
        response = _post(app, content_type, **kwargs)
    return response.status_code, response.content, [r.split(":")[0] for r in _records(caplog)]


def test_the_host_check_answers_before_the_origin_and_media_type_checks(caplog):
    app, _ = _recording_app(_bearer())

    outcome = _one_refusal(app, caplog, headers={**FOREIGN_HOST, **FOREIGN_ORIGIN})

    assert outcome == (400, HOST_BODY, ["refused host"])


def test_the_origin_check_answers_before_the_media_type_check(caplog):
    app, _ = _recording_app(_bearer())

    outcome = _one_refusal(app, caplog, headers=FOREIGN_ORIGIN)

    assert outcome == (403, ORIGIN_BODY, ["refused origin"])


def test_the_media_type_check_answers_before_authentication(caplog):
    app, _ = _recording_app(_bearer())

    outcome = _one_refusal(app, caplog)

    assert outcome == (415, MEDIA_BODY, ["refused media-type"])
    assert _post(app, "application/json").status_code == 401


@pytest.mark.parametrize(
    ("base_url", "headers"), [(LAN, {}), (LOOPBACK, XFF)], ids=["by-address", "by-header"]
)
def test_the_remote_gate_answers_before_the_media_type_check(base_url, headers, caplog):
    app, _ = _recording_app()

    outcome = _one_refusal(app, caplog, base_url=base_url, headers=headers)

    assert outcome == (403, REMOTE_BODY, ["refused remote"])


def test_the_order_for_requests_through_a_relay(caplog):
    open_app, _ = _recording_app(Settings(**OPEN))
    bearer_app, _ = _recording_app(_bearer())
    relayed = {**XFF, **FOREIGN_ORIGIN}

    first = _one_refusal(open_app, caplog, headers={**relayed, **FOREIGN_HOST})
    caplog.clear()
    second = _one_refusal(open_app, caplog, headers=relayed)
    caplog.clear()
    third = _one_refusal(bearer_app, caplog, headers=XFF)

    assert first == (400, HOST_BODY, ["refused host"])
    assert second == (403, ORIGIN_BODY, ["refused origin"])
    assert third == (415, MEDIA_BODY, ["refused media-type"])


def test_student_middleware_added_after_serve_never_sees_an_origin_or_media_type_refusal():
    seen: list[str] = []
    app, _ = _recording_app()

    @app.middleware("http")
    async def record(request, call_next):
        seen.append(request.headers.get("content-type", ""))
        return await call_next(request)

    statuses = [
        _post(app, "application/json", headers=FOREIGN_ORIGIN).status_code,
        _post(app, "text/plain").status_code,
        _post(app, "application/json").status_code,
    ]

    assert statuses == [403, 415, 200]
    assert seen == ["application/json"]


def test_a_root_path_is_read_literally_by_the_guard_and_by_routing():
    """A `.` in it stands for itself only, so the guard and routing see the same Tool call (T-0094)."""
    from fastapi.testclient import TestClient

    app, calls = _recording_app()
    client = TestClient(app, base_url=LOOPBACK, root_path="/api/v1.0")
    plain = {"content-type": "text/plain"}

    under = client.post(f"{LOOPBACK}/api/v1.0/tools/add", content=BODY, headers=plain)
    beside = client.post(f"{LOOPBACK}/api/v1x0/tools/add", content=BODY, headers=plain)

    assert (under.status_code, beside.status_code) == (415, 404)
    assert calls == []
