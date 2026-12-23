"""Remote requests need authentication (T-0037, epic 0002 AC-01, AC-04, AC-06).

The app `serve()` returns sorts every guarded request into local or remote and refuses remote
requests without authentication. In-process clients set the connection address through their base
URL (`scope["server"]`); rows that need an exact scope call the ASGI app directly.
"""

from __future__ import annotations

import logging

import pytest

pytest.importorskip("fastapi")

from pydantic import ValidationError  # noqa: E402
from starlette.requests import Request  # noqa: E402
from starlette.websockets import WebSocket  # noqa: E402

from cantus.config import Settings  # noqa: E402

FLAG_ENV = "CANTUS_SERVE_ALLOW_UNAUTHENTICATED_REMOTE"


def test_allow_unauthenticated_remote_defaults_to_false(monkeypatch):
    monkeypatch.delenv(FLAG_ENV, raising=False)

    assert Settings().allow_unauthenticated_remote is False


@pytest.mark.parametrize("value", ["true", "1", "yes", "on", "TRUE"])
def test_allow_unauthenticated_remote_reads_true_values_from_the_environment(monkeypatch, value):
    monkeypatch.setenv(FLAG_ENV, value)

    assert Settings().allow_unauthenticated_remote is True


@pytest.mark.parametrize("value", ["false", "0", "no", "off"])
def test_allow_unauthenticated_remote_reads_false_values_from_the_environment(monkeypatch, value):
    monkeypatch.setenv(FLAG_ENV, value)

    assert Settings().allow_unauthenticated_remote is False


def test_a_malformed_allow_unauthenticated_remote_value_names_the_field(monkeypatch):
    monkeypatch.setenv(FLAG_ENV, "maybe")

    with pytest.raises(ValidationError) as excinfo:
        Settings()

    assert "allow_unauthenticated_remote" in str(excinfo.value)


# --- request classification and the remote gate -----------------------------

REMOTE_DETAIL = {"detail": "Remote access requires authentication"}
REMOTE_BODY = b'{"detail":"Remote access requires authentication"}'


def _recording_app(settings=None, **kwargs):
    """App with one Tool `add(a, b)` that records each call; returns (app, calls)."""
    from cantus import Registry, tool
    from cantus.serve import serve

    calls: list[tuple[int, int]] = []

    def add(a: int, b: int) -> int:
        """Add two integers."""
        calls.append((a, b))
        return a + b

    app = serve(Registry(tools=[tool(add)]), settings=settings or Settings(), **kwargs)
    return app, calls


def _client(app, base_url="http://127.0.0.1:8765", **kwargs):
    from fastapi.testclient import TestClient

    return TestClient(app, base_url=base_url, **kwargs)


def test_a_request_from_a_lan_address_without_auth_is_refused_and_runs_no_tool():
    app, calls = _recording_app()

    response = _client(app, "http://192.168.1.5:8765").post("/tools/add", json={"a": 1, "b": 2})

    assert response.status_code == 403
    assert response.json() == REMOTE_DETAIL
    assert calls == []


def _asgi_request(app, *, server, method="POST", path="/tools/add", headers=None, body=b'{"a": 1, "b": 2}', extra_scope=None):
    """Call the ASGI app with an exact scope; returns (status, body_bytes, response_headers)."""
    import asyncio

    raw_headers = [(b"host", b"127.0.0.1:8765"), (b"content-type", b"application/json")]
    raw_headers += [(k.encode("latin-1"), v.encode("latin-1")) for k, v in (headers or [])]
    scope = {
        "type": "http",
        "asgi": {"version": "3.0"},
        "http_version": "1.1",
        "method": method,
        "scheme": "http",
        "path": path,
        "raw_path": path.encode(),
        "root_path": "",
        "query_string": b"",
        "headers": raw_headers,
        "client": ("127.0.0.1", 50000),
    }
    if server is not _NO_SERVER:
        scope["server"] = server
    scope.update(extra_scope or {})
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
    return start["status"], payload, start.get("headers", [])


_NO_SERVER = object()
_ABSENT = object()


@pytest.mark.parametrize(
    "server",
    [
        ("127.0.0.1", 8765),
        ("127.0.0.2", 8765),
        ("::1", 8765),
        ("::ffff:127.0.0.1", 8765),
        ("0:0:0:0:0:0:0:1", 8765),
        ("localhost", 8765),
        ("LOCALHOST", 8765),
    ],
)
def test_loopback_connection_addresses_are_local(server):
    app, calls = _recording_app()

    status, _, _ = _asgi_request(app, server=server)

    assert status == 200
    assert calls == [(1, 2)]


@pytest.mark.parametrize(
    "server",
    [
        ("testserver", 80),
        ("myhost", 8765),
        ("/tmp/cantus.sock", None),
        ("10.0.0.1", 8765),
        (8765, 8765),
        (),
        ("127.0.0.1",),
    ],
    ids=["testserver", "name", "unix-socket", "private-ip", "non-string-host", "empty", "no-port"],
)
def test_other_connection_addresses_are_remote(server):
    app, calls = _recording_app()

    status, payload, _ = _asgi_request(app, server=server)

    assert status == 403
    assert payload == REMOTE_BODY
    assert calls == []


@pytest.mark.parametrize("server", [_NO_SERVER, None])
def test_a_request_without_a_connection_address_is_local(server):
    app, calls = _recording_app()

    status, _, _ = _asgi_request(app, server=server)

    assert status == 200
    assert calls == [(1, 2)]


FORWARDING_HEADERS = [
    "Forwarded",
    "X-Forwarded-For",
    "X-Real-IP",
    "CF-Connecting-IP",
    "Via",
    "X-Forwarded-Host",
    "X-Forwarded-Proto",
]


@pytest.mark.parametrize("name", FORWARDING_HEADERS)
@pytest.mark.parametrize("spelling", [str.lower, str.upper, lambda n: n])
@pytest.mark.parametrize("value", ["for=1.2.3.4", ""])
def test_a_forwarding_header_on_a_loopback_connection_makes_the_request_remote(name, spelling, value):
    app, calls = _recording_app()

    status, payload, _ = _asgi_request(
        app, server=("127.0.0.1", 8765), headers=[(spelling(name), value)]
    )

    assert status == 403
    assert payload == REMOTE_BODY
    assert calls == []


# --- remote requests and authentication -------------------------------------

LAN = "http://192.168.1.5:8765"


def test_a_remote_request_runs_the_tool_when_the_operator_opted_out():
    app, calls = _recording_app(Settings(allow_unauthenticated_remote=True))

    response = _client(app, LAN).post("/tools/add", json={"a": 1, "b": 2})

    assert response.status_code == 200
    assert response.json() == {"result": 3}
    assert calls == [(1, 2)]


@pytest.mark.parametrize(
    ("fields", "credential"),
    [
        ({"auth_mode": "bearer", "bearer_token": "t0k"}, {"Authorization": "Bearer t0k"}),
        ({"auth_mode": "api-key", "api_key": "k3y"}, {"X-API-Key": "k3y"}),
    ],
)
def test_an_authenticated_remote_request_runs_the_tool(fields, credential):
    app, calls = _recording_app(Settings(**fields))

    by_address = _client(app, LAN).post("/tools/add", json={"a": 1, "b": 2}, headers=credential)
    by_header = _client(app).post(
        "/tools/add", json={"a": 1, "b": 2}, headers={**credential, "X-Forwarded-For": "1.2.3.4"}
    )

    assert (by_address.status_code, by_header.status_code) == (200, 200)
    assert calls == [(1, 2), (1, 2)]


@pytest.mark.parametrize(
    "fields",
    [{"auth_mode": "bearer", "bearer_token": "t0k"}, {"auth_mode": "api-key", "api_key": "k3y"}],
)
def test_a_remote_request_without_a_credential_gets_the_routes_401(fields):
    app, calls = _recording_app(Settings(**fields))

    response = _client(app, LAN).post("/tools/add", json={"a": 1, "b": 2})

    assert response.status_code == 401
    assert response.json() == {"detail": "Authentication required"}
    assert calls == []


def test_per_route_flags_apply_to_remote_requests_as_today():
    app, _ = _recording_app(
        Settings(
            auth_mode="bearer",
            bearer_token="t0k",
            dashboard_requires_auth=False,
            introspection_requires_auth=False,
        )
    )
    client = _client(app, LAN)

    assert client.get("/tools").status_code == 200
    assert client.get("/introspection/tools").status_code == 200


# --- routes declared under /channels/ are not guarded ------------------------------------------------

LINE_SECRET = "line-secret"
TELEGRAM_SECRET = "tg-secret"


def _app_with_channels():
    from nacl.signing import SigningKey

    from cantus.serve.channels.discord import DiscordRealtimeChannel
    from cantus.serve.channels.line import LineWebhookChannel
    from cantus.serve.channels.telegram import TelegramWebhookChannel

    signing_key = SigningKey.generate()
    line = LineWebhookChannel(channel_secret=LINE_SECRET, channel_access_token="line-token")
    telegram = TelegramWebhookChannel(
        secret_token=TELEGRAM_SECRET, bot_token="123:abcdefghijklmnopqrstuvwxyz"
    )
    discord = DiscordRealtimeChannel(
        bot_token="bot", public_key=bytes(signing_key.verify_key).hex(), application_id="app_1"
    )
    app, _ = _recording_app(channels=[line, telegram, discord])
    return app, line, telegram, discord, signing_key


def _channel_requests(signing_key):
    import json

    from cantus.serve.channels._signing import compute_line_signature

    line_body = json.dumps({"events": [{"type": "message"}], "destination": "U1"}).encode()
    discord_body = json.dumps({"type": 2, "data": {"name": "x"}}).encode()
    timestamp = b"1700000000"
    discord_sig = signing_key.sign(timestamp + discord_body).signature.hex()
    return [
        (
            "/channels/line",
            line_body,
            {"x-line-signature": compute_line_signature(LINE_SECRET, line_body)},
        ),
        (
            "/channels/telegram",
            json.dumps({"update_id": 1}).encode(),
            {"x-telegram-bot-api-secret-token": TELEGRAM_SECRET},
        ),
        (
            "/channels/discord/interactions",
            discord_body,
            {"X-Signature-Ed25519": discord_sig, "X-Signature-Timestamp": timestamp.decode()},
        ),
    ]


@pytest.mark.parametrize(
    ("base_url", "relay_header"),
    [(LAN, {}), ("http://127.0.0.1:8765", {"X-Forwarded-For": "1.2.3.4"})],
    ids=["lan-address", "forwarding-header"],
)
def test_remote_channel_requests_reach_the_channels_own_checks(base_url, relay_header):
    app, line, telegram, discord, signing_key = _app_with_channels()

    with _client(app, base_url) as client:
        statuses = [
            client.post(
                path,
                content=body,
                headers={**headers, **relay_header, "content-type": "application/json"},
            ).status_code
            for path, body, headers in _channel_requests(signing_key)
        ]
        bad = [
            client.post(
                path,
                content=b'{"events": []}',
                headers={**headers, **relay_header, "content-type": "application/json"},
            )
            for path, headers in [
                ("/channels/line", {"x-line-signature": "bad"}),
                ("/channels/telegram", {"x-telegram-bot-api-secret-token": "bad"}),
                (
                    "/channels/discord/interactions",
                    {"X-Signature-Ed25519": "00" * 64, "X-Signature-Timestamp": "1700000000"},
                ),
            ]
        ]

    assert statuses == [200, 200, 200]
    assert line.receive()["destination"] == "U1"
    assert telegram.receive() == {"update_id": 1}
    assert discord.receive()["type"] == 2
    assert [response.status_code for response in bad] == [401, 401, 401]
    assert bad[0].json() == {"detail": "Authentication required"}


def test_paths_under_a_root_path_are_matched_without_it():
    from fastapi import FastAPI
    from fastapi.testclient import TestClient

    from cantus.serve.channels.line import LineWebhookChannel

    line = LineWebhookChannel(channel_secret=LINE_SECRET, channel_access_token="line-token")
    app, calls = _recording_app(channels=[line])
    parent = FastAPI()
    parent.mount("/api", app)
    relay = {"X-Forwarded-For": "1.2.3.4", "content-type": "application/json"}

    for client in (
        TestClient(app, base_url="http://127.0.0.1:8765", root_path="/api"),
        TestClient(parent, base_url="http://127.0.0.1:8765"),
    ):
        channel = client.post("/api/channels/line", content=b"{}", headers={"x-line-signature": "bad", **relay})
        tool = client.post("/api/tools/add", json={"a": 1, "b": 2}, headers=relay)

        assert channel.status_code == 401
        assert tool.status_code == 403
    assert calls == []


@pytest.mark.parametrize(
    ("root_path", "path", "guarded"),
    [
        ("/api", "/api/channels/line", False),
        ("/api", "/apix/channels/line", True),
        ("/api", "/api", True),
        ("/api", "/channels/line", False),
        ("", "/channels/line", False),
        ("", "/channels", True),
        ("", "/channelsx/line", True),
    ],
)
def test_the_channels_exemption_is_matched_at_path_boundaries(root_path, path, guarded):
    app, *_ = _app_with_channels()  # only a path that a channel route serves is exempt (T-0060)

    status, _, _ = _asgi_request(
        app,
        server=("192.168.1.5", 8765),
        path=path,
        extra_scope={"root_path": root_path},
    )

    assert (status == 403) is guarded


class _HookChannel:
    """A custom WebhookChannel that mounts outside /channels/ (guarded, K2-F9)."""

    def __init__(self):
        self.received = []

    def send(self, message):  # pragma: no cover - not exercised
        return None

    def receive(self):  # pragma: no cover - not exercised
        return None

    def mount(self, app):
        async def hook(payload: dict) -> dict:
            self.received.append(payload)
            return {"ok": True}

        app.add_api_route("/hooks/x", hook, methods=["POST"])


@pytest.mark.parametrize(
    ("method", "path"),
    [
        ("GET", "/openapi.json"),
        ("GET", "/docs"),
        ("GET", "/tools"),
        ("GET", "/health"),
        ("GET", "/nope"),
        ("GET", "/extra"),
        ("POST", "/hooks/x"),
    ],
)
def test_the_remote_refusal_covers_every_guarded_route(method, path):
    hook = _HookChannel()
    app, calls = _recording_app(channels=[hook])

    async def extra() -> dict:
        return {"extra": True}

    app.add_api_route("/extra", extra, methods=["GET"])

    response = _client(app, LAN).request(method, path, json={"a": 1, "b": 2})

    assert response.status_code == 403
    assert response.json() == REMOTE_DETAIL
    assert calls == [] and hook.received == []


def test_the_remote_gate_answers_before_any_media_type_check():
    app, calls = _recording_app()

    response = _client(app, LAN).post(
        "/tools/add", content=b'{"a": 1, "b": 2}', headers={"content-type": "text/plain"}
    )

    assert response.status_code == 403
    assert response.json() == REMOTE_DETAIL
    assert calls == []


# --- refusal log record (D2) ----------------------------------------------------


def _guard_records(caplog):
    return [r.getMessage() for r in caplog.records if r.name == "cantus.serve" and r.getMessage().startswith("refused ")]


def test_a_remote_refusal_has_an_exact_body_no_session_and_one_warning_record(caplog):
    caplog.set_level(logging.WARNING, logger="cantus.serve")
    app, _ = _recording_app()

    response = _client(app, LAN).post("/tools/add", json={"a": 1, "b": 2})
    sessions = _client(app).get("/introspection/sessions").json()

    assert response.status_code == 403
    assert response.content == REMOTE_BODY
    assert sessions == []
    assert _guard_records(caplog) == [
        'refused remote: POST "/tools/add" address="192.168.1.5:8765" forwarding="none"'
    ]
    assert {r.levelname for r in caplog.records if r.name == "cantus.serve"} == {"WARNING"}


@pytest.mark.parametrize(
    ("server", "headers", "expected_tail"),
    [
        (("127.0.0.1", 8765), [("X-Forwarded-For", "1.2.3.4"), ("Via", "1.1 google")], 'address="127.0.0.1:8765" forwarding="via,x-forwarded-for"'),
        (("::1", 8765), [("Forwarded", "for=x")], 'address="[::1]:8765" forwarding="forwarded"'),
        (("/tmp/cantus.sock", None), [], 'address="/tmp/cantus.sock:-" forwarding="none"'),
        (_NO_SERVER, [("X-Real-IP", "1.2.3.4")], 'address="none" forwarding="x-real-ip"'),
        ((), [], 'address="invalid" forwarding="none"'),
    ],
    ids=["header-names-sorted", "ipv6-bracketed", "unix-socket", "no-address", "malformed-address"],
)
def test_the_remote_record_names_the_address_and_the_forwarding_headers(caplog, server, headers, expected_tail):
    caplog.set_level(logging.WARNING, logger="cantus.serve")
    app, _ = _recording_app()

    status, _, _ = _asgi_request(app, server=server, headers=headers)

    assert status == 403
    assert _guard_records(caplog) == [f'refused remote: POST "/tools/add" {expected_tail}']


@pytest.mark.parametrize(
    ("method", "path", "expected_start"),
    [
        ("POST", "/a\r\nb", 'refused remote: POST "/a\\x0d\\x0ab"'),
        ("POST", '/q"\\x', 'refused remote: POST "/q\\"\\\\x"'),
        ("POST", "/c\x7f\x85d", 'refused remote: POST "/c\\x7f\\x85d"'),
        ("PROPFIND", "/x", 'refused remote: PROPFIND "/x"'),
        ("get ", "/x", 'refused remote: <invalid> "/x"'),
        ("A" * 20, "/x", "refused remote: " + "A" * 20 + ' "/x"'),
        ("A" * 21, "/x", 'refused remote: <invalid> "/x"'),
        ("POST", "/" + "p" * 499, 'refused remote: POST "/' + "p" * 198 + '…"'),
        ("POST", "/" + "p" * 199, 'refused remote: POST "/' + "p" * 199 + '"'),
        ("POST", "/" + "p" * 200, 'refused remote: POST "/' + "p" * 198 + '…"'),
        ("POST", "/" + "p" * 196 + "\r\n", 'refused remote: POST "/' + "p" * 196 + '…"'),
        ("POST", "/a\u2028b\u202ec\ufeffd", 'refused remote: POST "/a\\u2028b\\u202ec\\ufeffd"'),
        ("POST", "/a\u2029b\U000e0001c", 'refused remote: POST "/a\\u2029b\\U000e0001c"'),
    ],
    ids=[
        "crlf",
        "quote-and-backslash",
        "del-and-c1",
        "unusual-method",
        "invalid-method",
        "method-of-20",
        "method-of-21",
        "long-path",
        "path-of-exactly-200",
        "path-of-201",
        "cut-does-not-split-an-escape",
        "line-separator-bidi-and-bom",
        "paragraph-separator-and-astral-format",
    ],
)
def test_the_record_escapes_and_cuts_the_method_and_path(caplog, method, path, expected_start):
    caplog.set_level(logging.WARNING, logger="cantus.serve")
    app, _ = _recording_app()

    status, _, _ = _asgi_request(app, server=("192.168.1.5", 8765), method=method, path=path)

    assert status == 403
    (message,) = _guard_records(caplog)
    assert message.startswith(expected_start + " ")


# --- WebSocket refusal (D3) -----------------------------------------------------


def _app_with_websocket(settings=None):
    app, _ = _recording_app(settings)

    async def echo(websocket: WebSocket):
        await websocket.accept()
        await websocket.send_text("hello")
        await websocket.close()

    app.add_api_websocket_route("/ws", echo)
    app.add_api_websocket_route("/channels/ws", echo)
    return app


def test_a_remote_websocket_handshake_gets_the_http_refusal_and_a_record(caplog):
    from starlette.testclient import WebSocketDenialResponse

    caplog.set_level(logging.WARNING, logger="cantus.serve")
    app = _app_with_websocket()

    with pytest.raises(WebSocketDenialResponse) as excinfo:
        with _client(app, LAN).websocket_connect("ws://192.168.1.5:8765/ws"):
            pass

    assert excinfo.value.status_code == 403
    assert excinfo.value.json() == REMOTE_DETAIL
    assert _guard_records(caplog) == [
        'refused remote: WEBSOCKET "/ws" address="192.168.1.5:8765" forwarding="none"'
    ]


@pytest.mark.parametrize("extensions", [{}, None, _ABSENT], ids=["empty", "none", "absent"])
def test_without_the_denial_extension_a_remote_websocket_is_closed_with_1008(extensions, caplog):
    import asyncio

    caplog.set_level(logging.WARNING, logger="cantus.serve")
    app = _app_with_websocket()
    scope = {
        "type": "websocket",
        "asgi": {"version": "3.0"},
        "scheme": "ws",
        "path": "/ws",
        "raw_path": b"/ws",
        "root_path": "",
        "query_string": b"",
        "headers": [(b"host", b"127.0.0.1:8765")],
        "server": ("192.168.1.5", 8765),
        "client": ("192.168.1.9", 50000),
        "subprotocols": [],
    }
    if extensions is not _ABSENT:
        scope["extensions"] = extensions
    sent: list[dict] = []
    queue = [{"type": "websocket.connect"}]

    async def receive():
        return queue.pop(0) if queue else {"type": "websocket.disconnect", "code": 1000}

    async def send(message):
        sent.append(message)

    asyncio.run(app(scope, receive, send))

    assert sent == [{"type": "websocket.close", "code": 1008, "reason": ""}]
    assert _guard_records(caplog) == [
        'refused remote: WEBSOCKET "/ws" address="192.168.1.5:8765" forwarding="none"'
    ]


def test_a_websocket_handshake_through_a_relay_is_refused():
    from starlette.testclient import WebSocketDenialResponse

    app = _app_with_websocket()

    with pytest.raises(WebSocketDenialResponse) as excinfo:
        with _client(app).websocket_connect(
            "ws://127.0.0.1:8765/ws", headers={"X-Forwarded-For": "1.2.3.4"}
        ):
            pass

    assert excinfo.value.status_code == 403
    assert excinfo.value.json() == REMOTE_DETAIL


@pytest.mark.parametrize(
    ("settings", "base_url", "path"),
    [
        (Settings(auth_mode="bearer", bearer_token="t0k"), LAN, "/ws"),
        (None, LAN, "/channels/ws"),
    ],
    ids=["authenticated-remote", "channels-path"],
)
def test_the_guard_lets_these_remote_websockets_through(settings, base_url, path):
    app = _app_with_websocket(settings)

    # websocket_connect does not apply base_url; give the full URL.
    host = base_url.split("://", 1)[1]
    with _client(app, base_url).websocket_connect(f"ws://{host}{path}") as websocket:
        assert websocket.receive_text() == "hello"


# --- lifespan, student middleware, settings after build -------------------------


class _RealtimeStub:
    def __init__(self):
        import asyncio

        self.connect_calls = 0
        self._stop = asyncio.Event()

    def receive(self):
        raise IndexError("empty")

    def send(self, message):
        return None

    async def connect(self):
        self.connect_calls += 1
        await self._stop.wait()

    async def disconnect(self):
        self._stop.set()


def test_the_lifespan_passes_through_the_guard():
    channel = _RealtimeStub()
    app, _ = _recording_app(channels=[channel])

    async def has_client(request: Request) -> dict:
        return {"http_client": hasattr(request.app.state, "http_client")}

    app.add_api_route("/probe", has_client, methods=["GET"])

    with _client(app) as client:
        assert client.get("/probe").json() == {"http_client": True}
    assert channel.connect_calls == 1


def test_student_middleware_added_after_serve_never_sees_a_refused_request():
    seen: list[str] = []
    app, _ = _recording_app()

    @app.middleware("http")
    async def record(request, call_next):
        seen.append(request.url.path)
        return await call_next(request)

    remote = _client(app, LAN).post("/tools/add", json={"a": 1, "b": 2})
    local = _client(app).post("/tools/add", json={"a": 1, "b": 2})

    assert (remote.status_code, local.status_code) == (403, 200)
    assert seen == ["/tools/add"]


@pytest.mark.parametrize(
    ("built_with", "changed_to"),
    [
        ({}, {"auth_mode": "bearer", "bearer_token": "t0k"}),
        ({"auth_mode": "bearer", "bearer_token": "t0k"}, {"auth_mode": "none"}),
        ({}, {"allow_unauthenticated_remote": True}),
        ({"allow_unauthenticated_remote": True}, {"allow_unauthenticated_remote": False}),
        (
            {"auth_mode": "bearer", "bearer_token": "t0k", "allow_unauthenticated_remote": True},
            {"auth_mode": "none"},
        ),
    ],
    ids=[
        "auth-turned-on-after-build",
        "auth-turned-off-after-build",
        "opt-out-set-after-build",
        "opt-out-cleared-after-build",
        "auth-turned-off-after-build-with-the-opt-out",
    ],
)
def test_settings_changed_after_build_never_open_the_remote_gate(built_with, changed_to):
    app, calls = _recording_app(Settings(**built_with))
    for name, value in changed_to.items():
        setattr(app.state.settings, name, value)

    response = _client(app, LAN).post(
        "/tools/add", json={"a": 1, "b": 2}, headers={"Authorization": "Bearer t0k"}
    )

    assert response.status_code == 403
    assert response.json() == REMOTE_DETAIL
    assert calls == []


# --- shared grammar for the later checks (D2) -----------------------------------


@pytest.mark.parametrize(
    ("headers", "expected"),
    [
        ([], "<missing>"),
        ([(b"host", b"a.example")], "a.example"),
        ([(b"Host", b"a.example"), (b"host", b"b.example")], "<duplicate:2>a.example"),
        ([(b"host", b"caf\xe9")], "café"),
    ],
    ids=["missing", "single", "duplicate", "latin-1"],
)
def test_a_header_value_is_named_in_a_record_as_missing_duplicate_or_itself(headers, expected):
    from cantus.serve._guard import header_log_value

    scope = {"type": "http", "headers": headers}

    assert header_log_value(scope, b"host") == expected
    assert header_log_value(scope, b"Host") == expected
