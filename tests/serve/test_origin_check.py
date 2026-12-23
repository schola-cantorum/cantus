"""Cross-site browser calls are refused by the `Origin` check (T-0039, epic 0002).

AC-03, AC-04 and AC-06, and AC-01 as read with D14: a remote request that did not arrive on a
remote IP address meets the `Origin` check too.

Contract decisions D12–D18: `.proj.specs/0002-serve-hardening/reports/T-0039/test-plan.md`.
In-process clients set the connection address through their base URL (`scope["server"]`); rows
that need an exact scope call the ASGI app directly.
"""

from __future__ import annotations

import warnings

import pytest

pytest.importorskip("fastapi")

from pydantic import ValidationError  # noqa: E402

from cantus.config import Settings  # noqa: E402
from tests.serve.test_host_check import _NO_SERVER, _asgi_request  # noqa: E402
from tests.serve.test_remote_access import (  # noqa: E402
    _app_with_websocket,
    _client,
    _recording_app,
)

ORIGINS_ENV = "CANTUS_SERVE_ALLOWED_ORIGINS"

# --- Settings.allowed_origins (D13) -----------------------------------------------


def test_allowed_origins_defaults_to_an_empty_list(monkeypatch):
    monkeypatch.delenv(ORIGINS_ENV, raising=False)

    assert Settings().allowed_origins == []


def test_allowed_origins_reads_a_json_list_from_the_environment_and_normalises_it(monkeypatch):
    monkeypatch.setenv(ORIGINS_ENV, '["HTTP://Dev.Local:8765","http://a:80","https://b:443"]')

    assert Settings().allowed_origins == ["http://dev.local:8765", "http://a", "https://b"]


@pytest.mark.parametrize(
    "entry",
    [
        "null",
        "*",
        "http://a:1/",
        "http://a:1/x",
        "ftp://a",
        "a:1",
        "",
        "http://",
        "http://:80",
        "http://u@a:1",
        "http://a:1#f",
        "http://a:1?q",
        "http://a:0",
        "http://a:65536",
        "http://a:abc",
        "http://a:",
        "http://a b",
        " http://a",
        "http://*.example",
        "http://[::1",
        "http://::1",
        "http://[::1%eth0]",
        "http://[::g]",
        "http://[127.0.0.1]:8765",
        "http://bücher.example",
        "chrome-extension://abc",
        "//a:1",
        "NULL",
        "http\u017f://a",
        "http\u017f://a:1",
        7,
    ],
)
def test_an_invalid_allowed_origins_entry_raises_naming_the_field(entry):
    with pytest.raises(ValidationError) as excinfo:
        Settings(allowed_origins=[entry])

    assert "allowed_origins" in str(excinfo.value)


@pytest.mark.parametrize(
    "entry",
    [
        "http://dev.local:8765",
        "https://app.example",
        "http://192.168.1.5:3000",
        "http://[fd00::1]:8765",
        "https://xn--bcher-kva.example",
        "http://my_host:1",
        "http://a:65535",
        "http://a:443",
        "https://b:80",
    ],
)
def test_origins_with_http_or_https_are_valid_allowed_origins_entries(entry):
    assert Settings(allowed_origins=[entry]).allowed_origins == [entry]


@pytest.mark.parametrize(
    "value",
    [["http://a/"], "http://a", ["http\u017f://a"]],
    ids=["bad-entry", "not-a-list", "long-s-in-the-scheme"],
)
def test_allowed_origins_assigned_after_construction_is_checked_when_the_app_is_built(value):
    settings = Settings(allow_unauthenticated_remote=True)
    settings.allowed_origins = value

    with warnings.catch_warnings(record=True) as caught:
        warnings.simplefilter("always")
        with pytest.raises(ValueError, match="allowed_origins"):
            _recording_app(settings)

    assert caught == []  # refused before the opt-out warning is emitted


# --- the local Origin check (D12) -------------------------------------------------

ORIGIN_DETAIL = {"detail": "Origin not allowed"}
ORIGIN_BODY = b'{"detail":"Origin not allowed"}'
LOOPBACK = "http://127.0.0.1:8765"
FOREIGN_ORIGIN = "http://localhost:8899"
WS_URL = "ws://127.0.0.1:8765/ws"


def _post_add(app, origin=None, base_url=LOOPBACK, headers=None, **kwargs):
    """`POST /tools/add` on a connection to ``base_url``, with the given `Origin` if any."""
    sent = dict(headers or {})
    if origin is not None:
        sent["Origin"] = origin
    return _client(app, base_url, **kwargs).post("/tools/add", json={"a": 1, "b": 2}, headers=sent)


def test_a_local_request_from_another_local_port_is_refused_and_runs_no_tool():
    app, calls = _recording_app()

    response = _post_add(app, FOREIGN_ORIGIN)

    assert response.status_code == 403
    assert response.content == ORIGIN_BODY
    assert calls == []


def _raw(app, *origins, **kwargs):
    """Raw ASGI `POST /tools/add` carrying exactly the given `Origin` header values."""
    headers = [("origin", value) for value in origins] + list(kwargs.pop("headers", ()))
    return _asgi_request(app, headers=headers, **kwargs)


def test_a_request_without_an_origin_runs():
    app, calls = _recording_app()

    assert _post_add(app).status_code == 200
    assert calls == [(1, 2)]


@pytest.mark.parametrize(
    "origin",
    [
        "http://127.0.0.1:8765",
        "http://localhost:8765",
        "http://[::1]:8765",
        "HTTP://LOCALHOST:8765",
        "http://127.0.0.2:8765",
        "http://[::ffff:127.0.0.1]:8765",
        "http://[::ffff:7f00:1]:8765",
        "http://[0:0:0:0:0:0:0:1]:8765",
    ],
)
def test_own_origins_are_allowed(origin):
    app, calls = _recording_app()

    assert _raw(app, origin)[0] == 200
    assert calls == [(1, 2)]


def test_own_origins_follow_the_port_of_the_connection_not_the_settings():
    app, calls = _recording_app()

    assert _raw(app, "http://localhost:9000", server=("127.0.0.1", 9000))[0] == 200
    assert _raw(app, "http://localhost:8765", server=("127.0.0.1", 9000))[0] == 403
    assert calls == [(1, 2)]


@pytest.mark.parametrize("origin", ["http://localhost", "http://localhost:80"])
def test_on_port_80_the_own_origin_may_leave_the_port_out(origin):
    app, calls = _recording_app()

    assert _raw(app, origin, server=("127.0.0.1", 80))[0] == 200
    assert calls == [(1, 2)]


@pytest.mark.parametrize(
    "origins",
    [
        ("https://evil.example",),
        ("null",),
        ("NULL",),
        ("",),
        ("https://127.0.0.1:8765",),
        ("http://localhost",),
        ("https://evil.example", "http://localhost:8765"),
        ("http://localhost:8765", "http://localhost:8765"),
        ("http://localhost:8765/",),
        ("http://localhost:8765/x",),
        ("http://user@localhost:8765",),
        ("http://localhost:8765#f",),
        ("http://localhost:8765?q",),
        (" http://localhost:8765",),
        ("http://localhost:8765 ",),
        ("http://localhost:abc",),
        ("http://localhost:",),
        ("http://localhost:123456",),
        ("http://foo.localhost:8765",),
        ("http://localhost.:8765",),
        ("http://127.1:8765",),
        ("http://[::1%eth0]:8765",),
        ("http://::1:8765",),
        ("http://[::1",),
        ("http://[::g]:8765",),
        ("http://[127.0.0.1]:8765",),
        ("localhost:8765",),
        ("//localhost:8765",),
        ("ftp://localhost:8765",),
        ("chrome-extension://abcdef",),
        ("file://",),
        ("http://0.0.0.0:8765",),
        ("http://192.168.1.5:8765",),
        ("http://localhost:8765, http://localhost:8765",),
    ],
    ids=repr,
)
def test_origins_that_are_not_allowed_are_refused(origins):
    app, calls = _recording_app()

    status, payload, _ = _raw(app, *origins)

    assert (status, payload) == (403, ORIGIN_BODY)
    assert calls == []


@pytest.mark.parametrize(
    "path",
    [
        "/openapi.json",
        "/docs",
        "/redoc",
        "/tools",
        "/health",
        "/events",
        "/introspection",
        "/introspection/sessions",
        "/introspection/tools",
        "/nope",
    ],
)
def test_every_kind_of_path_refuses_a_foreign_origin(path):
    app, _ = _recording_app()

    response = _client(app).get(path, headers={"Origin": FOREIGN_ORIGIN})

    assert (response.status_code, response.content) == (403, ORIGIN_BODY)


def test_a_preflight_from_a_foreign_origin_is_refused_and_one_from_an_own_origin_gets_405():
    app, _ = _recording_app()
    client = _client(app)

    foreign = client.options("/tools/add", headers={"Origin": FOREIGN_ORIGIN})
    own = client.options("/tools/add", headers={"Origin": "http://127.0.0.1:8765"})

    assert (foreign.status_code, foreign.content) == (403, ORIGIN_BODY)
    assert own.status_code == 405


def test_routes_added_after_serve_and_channels_outside_channels_are_origin_checked():
    from tests.serve.test_remote_access import _HookChannel

    hook = _HookChannel()
    app, _ = _recording_app(channels=[hook])

    async def extra():
        return {"ok": True}

    app.add_api_route("/extra", extra)
    client = _client(app)
    foreign = {"Origin": FOREIGN_ORIGIN}

    assert client.get("/extra", headers=foreign).status_code == 403
    assert client.post("/hooks/x", json={"a": 1}, headers=foreign).status_code == 403
    assert client.get("/extra").status_code == 200
    assert hook.received == []


def test_paths_under_channels_are_not_origin_checked_and_a_root_path_is_followed():
    from fastapi import FastAPI
    from fastapi.testclient import TestClient

    from cantus.serve.channels.line import LineWebhookChannel
    from tests.serve.test_remote_access import LINE_SECRET

    line = LineWebhookChannel(channel_secret=LINE_SECRET, channel_access_token="line-token")
    app, calls = _recording_app(channels=[line])
    parent = FastAPI()
    parent.mount("/api", app)
    foreign = {"Origin": FOREIGN_ORIGIN, "content-type": "application/json"}
    bad = {"x-line-signature": "bad", **foreign}

    direct = _client(app).post("/channels/line", content=b"{}", headers=bad)
    assert (direct.status_code, direct.json()) == (401, {"detail": "Authentication required"})
    for client in (
        TestClient(app, base_url=LOOPBACK, root_path="/api"),
        TestClient(parent, base_url=LOOPBACK),
    ):
        channel = client.post("/api/channels/line", content=b"{}", headers=bad)
        tool = client.post("/api/tools/add", json={"a": 1, "b": 2}, headers=foreign)

        assert channel.status_code == 401
        assert (tool.status_code, tool.content) == (403, ORIGIN_BODY)
    assert calls == []


@pytest.mark.parametrize(
    ("allowed_host", "host", "origin"),
    [
        ("dev.local", "dev.local:8765", "http://dev.local:8765"),
        ("0.0.0.0", "0.0.0.0:8765", "http://0.0.0.0:8765"),
    ],
)
def test_an_allowed_host_name_does_not_make_its_origin_an_own_origin(allowed_host, host, origin):
    app, calls = _recording_app(Settings(allowed_hosts=[allowed_host]))
    both, _ = _recording_app(Settings(allowed_hosts=[allowed_host], allowed_origins=[origin]))
    headers = {"Host": host}

    assert _post_add(app, origin, headers=headers).status_code == 403
    assert calls == []
    assert _post_add(both, origin, headers=headers).status_code == 200


def test_without_a_connection_address_or_port_there_is_no_own_origin():
    app, calls = _recording_app()
    listed, _ = _recording_app(Settings(allowed_origins=["http://localhost:8765"]))
    own = "http://localhost:8765"

    assert _raw(app, own, server=_NO_SERVER)[0] == 403
    assert _raw(app, own, server=("127.0.0.1", None))[0] == 403
    assert calls == []
    assert _raw(app, server=_NO_SERVER)[0] == 200
    assert _raw(listed, own, server=_NO_SERVER)[0] == 200


def test_on_a_tls_connection_the_https_origin_is_not_an_own_origin():
    tls = "https://127.0.0.1:8765"
    app, calls = _recording_app()
    listed, _ = _recording_app(Settings(allowed_origins=["https://localhost:8765"]))

    assert _post_add(app, "https://localhost:8765", base_url=tls).status_code == 403
    assert calls == []
    assert _post_add(listed, "https://localhost:8765", base_url=tls).status_code == 200


OPEN = {"allow_unauthenticated_remote": True}
TOKEN = "t0k-for-tests"
BEARER = {"Authorization": f"Bearer {TOKEN}"}
XFF = {"X-Forwarded-For": "203.0.113.7"}
LAN = "http://192.168.1.5:8765"


def _bearer(**kwargs):
    return Settings(auth_mode="bearer", bearer_token=TOKEN, **kwargs)


def test_the_opt_out_keeps_the_origin_check_for_local_requests():
    app, calls = _recording_app(Settings(**OPEN))

    assert _post_add(app, FOREIGN_ORIGIN).status_code == 403
    assert calls == []


def test_a_valid_credential_does_not_exempt_a_local_request_from_the_origin_check():
    app, calls = _recording_app(_bearer())

    assert _post_add(app, FOREIGN_ORIGIN, headers=BEARER).status_code == 403
    assert calls == []


@pytest.mark.parametrize("extra", [{}, XFF], ids=["by-address", "by-address-and-header"])
def test_a_request_that_arrived_on_a_remote_ip_skips_the_origin_check(extra):
    app, calls = _recording_app(_bearer())
    key_app, key_calls = _recording_app(Settings(auth_mode="api-key", api_key=TOKEN))

    bearer = _post_add(app, FOREIGN_ORIGIN, base_url=LAN, headers={**BEARER, **extra})
    api_key = _post_add(key_app, FOREIGN_ORIGIN, base_url=LAN, headers={"X-API-Key": TOKEN, **extra})

    assert (bearer.status_code, api_key.status_code) == (200, 200)
    assert (calls, key_calls) == ([(1, 2)], [(1, 2)])


# D14, option B: a remote request that did not arrive on a remote IP address is checked too.
ATTACKER = {"Host": "attacker.example:8765"}
RELAYED = [
    pytest.param(lambda: _bearer(), LOOPBACK, {**BEARER, **XFF}, id="by-header-bearer"),
    pytest.param(lambda: Settings(**OPEN), LOOPBACK, XFF, id="by-header-opt-out"),
    pytest.param(
        lambda: Settings(allowed_hosts=["testserver"], **OPEN), "http://testserver", {}, id="odd-address"
    ),
]


@pytest.mark.parametrize(("settings", "base_url", "headers"), RELAYED)
def test_a_remote_request_not_on_a_remote_ip_meets_the_origin_check(settings, base_url, headers):
    app, calls = _recording_app(settings())

    response = _post_add(app, FOREIGN_ORIGIN, base_url=base_url, headers=headers)

    assert (response.status_code, response.content) == (403, ORIGIN_BODY)
    assert calls == []


def test_a_rebinding_page_that_marks_its_request_and_holds_the_token_runs_no_tool():
    app, calls = _recording_app(_bearer())

    response = _post_add(app, "http://attacker.example:8765", headers={**BEARER, **XFF, **ATTACKER})

    assert (response.status_code, response.content) == (403, ORIGIN_BODY)
    assert calls == []


@pytest.mark.parametrize(("settings", "base_url", "headers"), RELAYED)
def test_a_relayed_request_runs_without_an_origin_or_from_an_own_or_listed_origin(
    settings, base_url, headers
):
    plain = settings()
    listed = settings()
    listed.allowed_origins = [FOREIGN_ORIGIN]
    app, calls = _recording_app(plain)
    listed_app, listed_calls = _recording_app(listed)

    # The own origin follows the connection: port 8765 on loopback, port 80 for `testserver`.
    own = "http://localhost:8765" if base_url == LOOPBACK else "http://localhost"

    assert _post_add(app, base_url=base_url, headers=headers).status_code == 200
    assert _post_add(app, own, base_url=base_url, headers=headers).status_code == 200
    assert _post_add(listed_app, FOREIGN_ORIGIN, base_url=base_url, headers=headers).status_code == 200
    assert (calls, listed_calls) == ([(1, 2), (1, 2)], [(1, 2)])


# --- allowed_origins (D13, D18) ---------------------------------------------------


@pytest.mark.parametrize(
    ("entry", "origin"),
    [
        ("http://dev.local:8765", "http://dev.local:8765"),
        ("http://dev.local:8765", "HTTP://DEV.LOCAL:8765"),
        ("http://dev.local:80", "http://dev.local"),
        ("https://app.example", "https://app.example:443"),
        ("http://[fd00::1]:8765", "http://[FD00:0::1]:8765"),
    ],
)
def test_a_configured_origin_is_allowed_in_any_spelling(entry, origin):
    app, calls = _recording_app(Settings(allowed_origins=[entry]))

    assert _raw(app, origin)[0] == 200
    assert calls == [(1, 2)]


@pytest.mark.parametrize(
    "origin", ["http://dev.local:9000", "https://dev.local:8765", "http://xdev.local:8765"]
)
def test_an_entry_allows_no_other_port_scheme_or_name(origin):
    app, calls = _recording_app(Settings(allowed_origins=["http://dev.local:8765"]))

    assert _raw(app, origin)[0] == 403
    assert calls == []


def test_changes_to_allowed_origins_after_build_can_only_tighten_the_check():
    app, calls = _recording_app(Settings(allowed_origins=["http://dev.local:8765"]))

    app.state.settings.allowed_origins.append(FOREIGN_ORIGIN)
    assert _post_add(app, FOREIGN_ORIGIN).status_code == 403
    assert _post_add(app, "http://dev.local:8765").status_code == 200

    app.state.settings.allowed_origins.remove("http://dev.local:8765")
    assert _post_add(app, "http://dev.local:8765").status_code == 403

    app.state.settings.allowed_origins = "http://dev.local:8765"  # not a list any more
    assert _post_add(app, "http://dev.local:8765").status_code == 403
    assert _post_add(app, "http://localhost:8765").status_code == 200
    assert calls == [(1, 2), (1, 2)]


def test_an_origin_assigned_after_construction_is_compared_as_an_origin_not_as_text():
    settings = Settings()
    settings.allowed_origins = ["HTTP://Dev.Local:80"]
    app, calls = _recording_app(settings)

    assert _post_add(app, "http://dev.local").status_code == 200
    assert calls == [(1, 2)]


def test_invalid_entries_appended_after_build_are_ignored_and_raise_nothing():
    app, calls = _recording_app(Settings(allowed_origins=["http://dev.local:8765"]))
    app.state.settings.allowed_origins.extend(["*", "http://a/", 123, "http\u017f://a"])

    assert _post_add(app, FOREIGN_ORIGIN).status_code == 403
    assert _post_add(app, "http://dev.local:8765").status_code == 200
    assert _post_add(app, "http://localhost:8765").status_code == 200
    assert calls == [(1, 2), (1, 2)]


# --- the `origin` record (D16) ----------------------------------------------------

PAGE_ADVICE = (
    "a web page at this origin sent the request; if the page is yours, add its origin to "
    "allowed_origins (a page on another origin also needs CORS middleware of your own); "
    "otherwise nothing needs changing"
)
NO_ORIGIN_ADVICE = (
    "the page has no origin that allowed_origins can name; if it is yours, serve it over http "
    "and add that origin; otherwise nothing needs changing"
)
NOT_A_BROWSER_ADVICE = (
    "this is not an Origin a browser sends; a client of your own should send none"
)


def _records(caplog):
    """The refusal records on `cantus.serve` (the opt-out warning is logged there too)."""
    return [
        r.getMessage()
        for r in caplog.records
        if r.name == "cantus.serve"
        and r.levelname == "WARNING"
        and r.getMessage().startswith("refused ")
    ]


def test_an_origin_refusal_writes_one_record_and_records_no_session(caplog):
    app, _ = _recording_app()

    with caplog.at_level("WARNING", logger="cantus.serve"):
        response = _post_add(app, FOREIGN_ORIGIN)

    assert response.content == ORIGIN_BODY
    assert _records(caplog) == [
        f'refused origin: POST "/tools/add" origin="{FOREIGN_ORIGIN}" advice="{PAGE_ADVICE}"'
    ]
    assert _client(app).get("/introspection/sessions").json() == []


@pytest.mark.parametrize(
    ("origins", "logged", "advice"),
    [
        (("https://evil.example:444",), "https://evil.example:444", PAGE_ADVICE),
        (("null",), "null", NO_ORIGIN_ADVICE),
        (("NULL",), "NULL", NO_ORIGIN_ADVICE),
        (("chrome-extension://abc",), "chrome-extension://abc", NO_ORIGIN_ADVICE),
        (("file://",), "file://", NO_ORIGIN_ADVICE),
        (("",), "", NOT_A_BROWSER_ADVICE),
        (("http://localhost:8765/x",), "http://localhost:8765/x", NOT_A_BROWSER_ADVICE),
        (("localhost:8765",), "localhost:8765", NOT_A_BROWSER_ADVICE),
        (("http://localhost:0",), "http://localhost:0", NOT_A_BROWSER_ADVICE),
        (("http://a.example:70000",), "http://a.example:70000", NOT_A_BROWSER_ADVICE),
        (
            ("http://a.example", "http://localhost:8765"),
            "<duplicate:2>http://a.example",
            NOT_A_BROWSER_ADVICE,
        ),
        (("<missing>",), "\\x3cmissing>", NOT_A_BROWSER_ADVICE),
    ],
    ids=repr,
)
def test_the_origin_record_names_the_value_and_gives_the_advice_for_its_kind(
    origins, logged, advice, caplog
):
    app, _ = _recording_app()

    with caplog.at_level("WARNING", logger="cantus.serve"):
        status, payload, _ = _raw(app, *origins)

    assert (status, payload) == (403, ORIGIN_BODY)
    assert _records(caplog) == [
        f'refused origin: POST "/tools/add" origin="{logged}" advice="{advice}"'
    ]


def test_the_origin_record_escapes_quotes_controls_and_odd_white_space(caplog):
    app, _ = _recording_app()
    # Header bytes are read as Latin-1: U+202E arrives as three bytes, U+00A0 as one.
    # U+00AD (soft hyphen) is a format character Latin-1 can carry.
    value = 'http://a"b\r\n' + "\u202e".encode().decode("latin-1") + "\u00a0\u00ad"

    with caplog.at_level("WARNING", logger="cantus.serve"):
        _raw(app, value)

    assert 'origin="http://a\\"b\\x0d\\x0a\u00e2\\x80\u00ae\\u00a0\\u00ad"' in _records(caplog)[0]


def test_a_long_origin_is_cut_to_200_characters_in_the_record(caplog):
    app, _ = _recording_app()

    with caplog.at_level("WARNING", logger="cantus.serve"):
        _raw(app, "http://" + "a" * 500)

    value = _records(caplog)[0].split('origin="', 1)[1].split('" advice=', 1)[0]
    assert len(value) == 200 and value.endswith("…")


# --- WebSocket (D3, D14) ----------------------------------------------------------


def test_a_local_websocket_handshake_from_a_foreign_origin_gets_the_http_refusal(caplog):
    from starlette.testclient import WebSocketDenialResponse

    app = _app_with_websocket()

    with caplog.at_level("WARNING", logger="cantus.serve"):
        with pytest.raises(WebSocketDenialResponse) as excinfo:
            with _client(app).websocket_connect(WS_URL, headers={"Origin": FOREIGN_ORIGIN}):
                pass

    assert excinfo.value.status_code == 403
    assert excinfo.value.json() == ORIGIN_DETAIL
    assert _records(caplog) == [
        f'refused origin: WEBSOCKET "/ws" origin="{FOREIGN_ORIGIN}" advice="{PAGE_ADVICE}"'
    ]


def test_without_the_denial_extension_the_websocket_is_closed_with_1008(caplog):
    import asyncio

    app = _app_with_websocket()
    scope = {
        "type": "websocket",
        "asgi": {"version": "3.0"},
        "scheme": "ws",
        "path": "/ws",
        "raw_path": b"/ws",
        "root_path": "",
        "query_string": b"",
        "headers": [(b"host", b"127.0.0.1:8765"), (b"origin", FOREIGN_ORIGIN.encode())],
        "server": ("127.0.0.1", 8765),
        "client": ("127.0.0.1", 50000),
        "subprotocols": [],
    }
    sent: list[dict] = []
    queue = [{"type": "websocket.connect"}]

    async def receive():
        return queue.pop(0) if queue else {"type": "websocket.disconnect", "code": 1000}

    async def send(message):
        sent.append(message)

    with caplog.at_level("WARNING", logger="cantus.serve"):
        asyncio.run(app(scope, receive, send))

    assert sent == [{"type": "websocket.close", "code": 1008, "reason": ""}]
    assert [r.split('"')[0] for r in _records(caplog)] == ["refused origin: WEBSOCKET "]


@pytest.mark.parametrize(
    ("path", "headers", "base_url", "settings"),
    [
        ("/ws", {"Origin": "http://localhost:8765"}, LOOPBACK, Settings),
        ("/ws", {}, LOOPBACK, Settings),
        ("/channels/ws", {"Origin": FOREIGN_ORIGIN}, LOOPBACK, Settings),
        ("/ws", {"Origin": FOREIGN_ORIGIN}, LAN, lambda: _bearer()),
    ],
    ids=["own-origin", "no-origin", "under-channels", "on-a-remote-ip"],
)
def test_these_websockets_are_not_refused_by_the_origin_check(path, headers, base_url, settings):
    app = _app_with_websocket(settings())
    host = base_url.removeprefix("http://")

    with _client(app, base_url).websocket_connect(f"ws://{host}{path}", headers=headers) as ws:
        assert ws.receive_text() == "hello"


def test_a_relayed_websocket_from_a_foreign_origin_is_refused():
    from starlette.testclient import WebSocketDenialResponse

    app = _app_with_websocket(Settings(**OPEN))

    with pytest.raises(WebSocketDenialResponse) as excinfo:
        with _client(app).websocket_connect(WS_URL, headers={"Origin": FOREIGN_ORIGIN, **XFF}):
            pass

    assert (excinfo.value.status_code, excinfo.value.json()) == (403, ORIGIN_DETAIL)
    with _client(app).websocket_connect(WS_URL, headers=XFF) as ws:
        assert ws.receive_text() == "hello"
