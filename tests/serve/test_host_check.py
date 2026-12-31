"""Local requests must name the server by a loopback host name (T-0038, epic 0002).

AC-02, AC-04 and AC-06, and AC-01 as read with H2: a request remote only by a forwarding header
keeps the `Host` check unless its route demands a credential or it presents one.

Contract decisions D5–D11: `.proj.specs/0002-serve-hardening/reports/T-0038/test-plan.md`.
In-process clients set the connection address through their base URL (`scope["server"]`) and
the `Host` header explicitly; rows that need an exact scope call the ASGI app directly.
"""

from __future__ import annotations

import pytest

fastapi = pytest.importorskip("fastapi")

from pydantic import ValidationError  # noqa: E402
from starlette.requests import Request  # noqa: E402
from starlette.websockets import WebSocket  # noqa: E402

from cantus.config import Settings  # noqa: E402
from tests.serve.test_remote_access import (  # noqa: E402
    _app_with_websocket,
    _client,
    _recording_app,
)

HOSTS_ENV = "CANTUS_SERVE_ALLOWED_HOSTS"

# --- Settings.allowed_hosts (D6) --------------------------------------------------


def test_allowed_hosts_defaults_to_an_empty_list(monkeypatch):
    monkeypatch.delenv(HOSTS_ENV, raising=False)

    assert Settings().allowed_hosts == []


def test_allowed_hosts_reads_a_json_list_from_the_environment_and_lower_cases_names(monkeypatch):
    monkeypatch.setenv(HOSTS_ENV, '["a","B.example"]')

    assert Settings().allowed_hosts == ["a", "b.example"]


@pytest.mark.parametrize(
    "entry",
    [
        "",
        "dev.local:8765",
        "*",
        "a b",
        "a/b",
        "localhost.",
        ".a",
        "-a",
        "a\tb",
        "[::1]:8765",
        "[127.0.0.1]",
        "::g",
        "bücher.example",
        "a@b",
        "::1%eth0",
        "[::1% ]",
        "\u212adev.local",
        7,
    ],
)
def test_an_invalid_allowed_hosts_entry_raises_naming_the_field(entry):
    with pytest.raises(ValidationError) as excinfo:
        Settings(allowed_hosts=[entry])

    assert "allowed_hosts" in str(excinfo.value)


@pytest.mark.parametrize(
    "entry",
    ["dev.local", "my_host", "xn--bcher-kva.example", "192.168.1.5", "0.0.0.0", "::1", "[fd00::1]"],
)
def test_host_names_and_ip_literals_are_valid_allowed_hosts_entries(entry):
    assert Settings(allowed_hosts=[entry]).allowed_hosts == [entry]


# --- the local Host check (D5) ----------------------------------------------------

HOST_DETAIL = {"detail": "Host not allowed"}
HOST_BODY = b'{"detail":"Host not allowed"}'
AUTH_BODY = b'{"detail":"Authentication required"}'
LOOPBACK = "http://127.0.0.1:8765"
FOREIGN = "attacker.example:8765"
_NO_SERVER = object()


def _post_add(app, host, base_url=LOOPBACK, headers=None):
    """`POST /tools/add` on a connection to ``base_url`` with the given `Host` header."""
    return _client(app, base_url).post(
        "/tools/add", json={"a": 1, "b": 2}, headers={"Host": host, **(headers or {})}
    )


# Unlike test_remote_access's helper of the same name, this one sends exactly the `Host`
# headers it is given (none, one or several).
def _asgi_request(
    app,
    *,
    hosts=(b"127.0.0.1:8765",),
    server=("127.0.0.1", 8765),
    method="POST",
    path="/tools/add",
    headers=(),
    body=b'{"a": 1, "b": 2}',
    extra_scope=None,
):
    """Call the ASGI app with an exact scope; one `Host` header per entry of ``hosts``.

    Returns (status, body_bytes, response_headers).
    """
    import asyncio

    raw_headers = [(b"host", value) for value in hosts]
    raw_headers.append((b"content-type", b"application/json"))
    raw_headers += [(k.encode("latin-1"), v.encode("latin-1")) for k, v in headers]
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


def test_a_local_request_naming_a_foreign_host_is_refused_and_runs_no_tool():
    app, calls = _recording_app()

    response = _post_add(app, FOREIGN)

    assert response.status_code == 400
    assert response.content == HOST_BODY
    assert calls == []


@pytest.mark.parametrize(
    "hosts",
    [(), (b"attacker.example:8765", b"127.0.0.1:8765"), (b"127.0.0.1:8765", b"127.0.0.1:8765")],
    ids=["missing", "two-different", "two-identical-loopback"],
)
def test_a_missing_or_repeated_host_header_is_refused(hosts):
    app, calls = _recording_app()

    status, payload, _ = _asgi_request(app, hosts=hosts)

    assert (status, payload) == (400, HOST_BODY)
    assert calls == []


@pytest.mark.parametrize(
    "host",
    [
        b"0.0.0.0:8765",
        b"192.168.1.5:8765",
        b"foo.localhost",
        b"localhost.",
        b"",
        b"::1",
        b"[::1",
        b"[127.0.0.1]",
        b"localhost:",
        b"localhost:abc",
        b"localhost:8765:1",
        b"localhost:123456",
        b"127.1",
        b"2130706433",
        b"user@localhost",
        b" localhost",
        b"localhost ",
        b"[::1]x",
        b"[::1]:",
        b"[::1%eth0]",
        b"[::1%25eth0]:8765",
    ],
)
def test_host_values_that_do_not_name_a_loopback_host_are_refused(host):
    app, calls = _recording_app()

    status, payload, _ = _asgi_request(app, hosts=(host,))

    assert (status, payload) == (400, HOST_BODY)
    assert calls == []


@pytest.mark.parametrize(
    ("allowed", "host"),
    [
        (["dev.local"], b"DEV.local:1234"),
        (["fd00::1"], b"[FD00:0::1]:8765"),
        (["[fd00::1]"], b"[fd00::1]"),
        (["dev.local", "fd00::1"], b"[fd00::1]:8765"),
        (["0.0.0.0"], b"0.0.0.0:8765"),
        (["192.168.1.5"], b"192.168.1.5:8765"),
    ],
)
def test_an_allowed_hosts_entry_lets_that_name_through_on_any_port_and_in_any_case(allowed, host):
    app, calls = _recording_app(Settings(allowed_hosts=allowed))

    status, _, _ = _asgi_request(app, hosts=(host,))

    assert status == 200
    assert calls == [(1, 2)]


def test_an_allowed_hosts_entry_does_not_allow_another_name():
    app, calls = _recording_app(Settings(allowed_hosts=["dev.local"]))

    assert _post_add(app, "dev.local.attacker.example:8765").status_code == 400
    assert _post_add(app, "xdev.local").status_code == 400
    assert calls == []


# --- the `host` record (D8) -------------------------------------------------------

LOCAL_ADVICE = (
    "open http://localhost:8765 or http://127.0.0.1:8765; "
    "a name of your own for this machine can go in allowed_hosts"
)
LOCAL_ADVICE_NO_PORT = (
    "open http://localhost or http://127.0.0.1; "
    "a name of your own for this machine can go in allowed_hosts"
)
RELAY_ADVICE = (
    "this request came through a relay: send a credential, turning authentication on first "
    "if it is off; add the relay's host name to allowed_hosts only with authentication on"
)


def _records(caplog):
    """The refusal records on `cantus.serve` (the opt-out warning is logged there too)."""
    return [
        r
        for r in caplog.records
        if r.name == "cantus.serve"
        and r.levelname == "WARNING"
        and r.getMessage().startswith("refused ")
    ]


def test_a_host_refusal_writes_one_record_and_records_no_session(caplog):
    app, _ = _recording_app()

    with caplog.at_level("WARNING", logger="cantus.serve"):
        response = _post_add(app, FOREIGN)

    assert response.content == HOST_BODY
    assert [r.getMessage() for r in _records(caplog)] == [
        'refused host: POST "/tools/add" host="attacker.example:8765" forwarding="none" '
        f'advice="{LOCAL_ADVICE}"'
    ]
    assert _client(app).get("/introspection/sessions").json() == []


def test_the_advice_has_no_port_without_a_connection_address(caplog):
    app, _ = _recording_app()

    with caplog.at_level("WARNING", logger="cantus.serve"):
        _asgi_request(app, hosts=(b"attacker.example",), server=_NO_SERVER)

    assert _records(caplog)[0].getMessage().endswith(f'advice="{LOCAL_ADVICE_NO_PORT}"')


@pytest.mark.parametrize(
    ("hosts", "written"),
    [
        ((), "<missing>"),
        ((b"a.example", b"b.example"), "<duplicate:2>a.example"),
        ((b'a"b\r\n\\c',), 'a\\"b\\x0d\\x0a\\\\c'),
        ((b"\xe2\x80\xae",), "â\\x80®"),
        ((b"<missing>",), "\\x3cmissing>"),
        ((b"<duplicate:2>x",), "\\x3cduplicate:2>x"),
        ((b"<missing>", b"y"), "<duplicate:2>\\x3cmissing>"),
        ((b"a<b",), "a<b"),
        ((b"\xa0<missing>",), "\\u00a0<missing>"),
    ],
    ids=[
        "missing",
        "duplicate",
        "quote-crlf-backslash",
        "utf-8-bytes-read-as-latin-1",
        "forged-missing",
        "forged-duplicate",
        "duplicate-whose-first-is-forged",
        "inner-angle-bracket",
        "no-break-space-before-a-forged-placeholder",
    ],
)
def test_the_refused_host_value_is_written_escaped(hosts, written, caplog):
    app, _ = _recording_app()

    with caplog.at_level("WARNING", logger="cantus.serve"):
        _asgi_request(app, hosts=hosts)

    assert f' host="{written}" forwarding=' in _records(caplog)[0].getMessage()


def test_a_long_host_value_is_cut_to_200_characters(caplog):
    app, _ = _recording_app()

    with caplog.at_level("WARNING", logger="cantus.serve"):
        _asgi_request(app, hosts=(b"a" * 500,))

    assert f' host="{"a" * 199}…" forwarding=' in _records(caplog)[0].getMessage()


# --- WebSocket (D8) ---------------------------------------------------------------


def test_a_local_websocket_handshake_naming_a_foreign_host_gets_the_http_refusal(caplog):
    from starlette.testclient import WebSocketDenialResponse

    app = _app_with_websocket()

    with caplog.at_level("WARNING", logger="cantus.serve"):
        with pytest.raises(WebSocketDenialResponse) as excinfo:
            with _client(app).websocket_connect("ws://127.0.0.1:8765/ws", headers={"Host": FOREIGN}):
                pass

    assert excinfo.value.status_code == 400
    assert excinfo.value.json() == HOST_DETAIL
    assert [r.getMessage() for r in _records(caplog)] == [
        'refused host: WEBSOCKET "/ws" host="attacker.example:8765" forwarding="none" '
        f'advice="{LOCAL_ADVICE}"'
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
        "headers": [(b"host", b"attacker.example:8765")],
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
    assert len(_records(caplog)) == 1
    assert _records(caplog)[0].getMessage().startswith('refused host: WEBSOCKET "/ws" ')


@pytest.mark.parametrize(
    ("path", "host"),
    [("/ws", "127.0.0.1:8765"), ("/ws", "localhost:9"), ("/channels/ws", FOREIGN)],
    ids=["loopback-host", "localhost-other-port", "channels-path-foreign-host"],
)
def test_these_local_websockets_reach_their_route(path, host):
    app = _app_with_websocket()

    with _client(app).websocket_connect(f"ws://127.0.0.1:8765{path}", headers={"Host": host}) as ws:
        assert ws.receive_text() == "hello"


# --- H2: remote only by a forwarding header (D9) ----------------------------------

XFF = ("x-forwarded-for", "203.0.113.7")
OPEN = {"allow_unauthenticated_remote": True}
REMOTE_BODY = b'{"detail":"Remote access requires authentication"}'


@pytest.mark.parametrize(
    ("header", "names"),
    [(XFF, "x-forwarded-for"), (("via", "1.1 google"), "via")],
    ids=["x-forwarded-for", "via"],
)
@pytest.mark.parametrize("server", [("127.0.0.1", 8765), _NO_SERVER], ids=["loopback", "no-address"])
def test_with_the_opt_out_a_request_through_a_relay_still_meets_the_host_check(
    header, names, server, caplog
):
    app, calls = _recording_app(Settings(**OPEN))

    with caplog.at_level("WARNING", logger="cantus.serve"):
        status, payload, _ = _asgi_request(app, hosts=(b"t.example",), headers=[header], server=server)

    assert (status, payload) == (400, HOST_BODY)
    assert calls == []
    assert [r.getMessage() for r in _records(caplog)] == [
        f'refused host: POST "/tools/add" host="t.example" forwarding="{names}" '
        f'advice="{RELAY_ADVICE}"'
    ]


def test_with_the_opt_out_a_relayed_request_naming_a_loopback_or_allowed_host_runs():
    app, calls = _recording_app(Settings(allowed_hosts=["t.example"], **OPEN))

    assert _asgi_request(app, headers=[XFF])[0] == 200
    assert _asgi_request(app, hosts=(b"T.example:443",), headers=[XFF])[0] == 200
    assert calls == [(1, 2), (1, 2)]


def test_the_remote_gate_answers_before_the_host_check(caplog):
    app, calls = _recording_app()

    with caplog.at_level("WARNING", logger="cantus.serve"):
        status, payload, _ = _asgi_request(app, hosts=(b"t.example",), headers=[XFF])

    assert (status, payload) == (403, REMOTE_BODY)
    assert [r.getMessage().split(":")[0] for r in _records(caplog)] == ["refused remote"]
    assert calls == []


TOKEN = "t0k-for-tests"
AUTH = ("authorization", f"Bearer {TOKEN}")


def _bearer(**kwargs):
    return Settings(auth_mode="bearer", bearer_token=TOKEN, **kwargs)


def _get(app, path, *, host=b"t.example", headers=(XFF,), method="GET", extra_scope=None):
    """A request through a relay (loopback connection plus a forwarding header)."""
    return _asgi_request(
        app, hosts=(host,), headers=list(headers), method=method, path=path, extra_scope=extra_scope
    )


@pytest.mark.parametrize(
    ("flag", "path"),
    [
        ("dashboard_requires_auth", "/tools"),
        ("dashboard_requires_auth", "/health"),
        ("dashboard_requires_auth", "/events"),
        ("introspection_requires_auth", "/introspection/tools"),
    ],
)
def test_a_route_opened_by_a_flag_keeps_the_host_check_for_relayed_requests(flag, path):
    app, _ = _recording_app(_bearer(**{flag: False}))

    assert _get(app, path)[:2] == (400, HOST_BODY)
    assert _get(app, path, headers=[XFF, AUTH])[0] == 200
    assert _get(app, path, host=b"127.0.0.1:8765")[0] == 200

    allowing, _ = _recording_app(_bearer(allowed_hosts=["t.example"], **{flag: False}))
    assert _get(allowing, path)[0] == 200


def _app_with_extra_routes(settings):
    from fastapi import APIRouter, Depends

    from cantus.serve import require_auth

    app, calls = _recording_app(settings)
    app.state.served = []

    async def ok(request: Request):
        app.state.served.append(request.url.path)
        return {"ok": True}

    async def ok_param(request: Request, _: None = Depends(require_auth)):
        app.state.served.append(request.url.path)
        return {"ok": True}

    async def echo(websocket: WebSocket):
        await websocket.accept()
        await websocket.send_text("hello")
        await websocket.close()

    app.add_api_route("/extra", ok)
    app.add_api_route("/extra-auth", ok, dependencies=[Depends(require_auth)])
    app.add_api_route("/extra-param", ok_param)
    included = APIRouter()
    included.add_api_route("/included", ok)
    app.include_router(included, dependencies=[Depends(require_auth)])
    app.add_api_websocket_route("/ws", echo)
    return app, calls


@pytest.mark.parametrize(
    ("method", "path"),
    [
        # T-0040 took the documentation routes out of this list: with auth on they demand a
        # credential (tests/serve/test_documentation_routes.py).
        ("GET", "/nope"),
        ("GET", "/tools/add"),
        ("GET", "/extra"),
    ],
)
def test_relayed_requests_without_a_credential_to_ungated_paths_meet_the_host_check(method, path):
    app, _ = _app_with_extra_routes(_bearer())

    assert _get(app, path, method=method)[:2] == (400, HOST_BODY)


def test_a_relayed_request_to_a_gated_route_is_left_to_the_route():
    app, calls = _app_with_extra_routes(_bearer())

    assert _get(app, "/tools/add", method="POST")[0] == 401
    assert _get(app, "/extra-auth")[0] == 401
    assert _get(app, "/tools/add", method="POST", headers=[XFF, AUTH])[0] == 200
    assert _get(app, "/extra-auth", headers=[XFF, AUTH])[0] == 200
    assert calls == [(1, 2)]

    keyed, _ = _recording_app(Settings(auth_mode="api-key", api_key="k3y"))
    assert _get(keyed, "/tools/add", method="POST", headers=[XFF, ("x-api-key", "k3y")])[0] == 200
    assert _get(keyed, "/tools/add", method="POST")[0] == 401


def test_the_route_is_looked_up_with_the_root_path_removed():
    app, _ = _recording_app(_bearer())
    under_api = {"root_path": "/api"}

    status, _, _ = _get(app, "/api/tools/add", method="POST", extra_scope=under_api)

    assert status == 401


# FastAPI 0.137.0 changed how an included router's routes are kept. Before, the guard's lookup
# sees `require_auth` on them and leaves the request to the route, which refuses it with 401. From
# then on it does not see it, and the guard refuses with 400. Both refuse; which one it is follows
# from the installed FastAPI (T-0034). `require_auth` as a parameter it never sees.
_SEES_INCLUDED = tuple(int(n) for n in fastapi.__version__.split(".")[:2]) < (0, 137)


@pytest.mark.parametrize("path", ["/included", "/extra-param"])
def test_a_credential_exempts_a_relayed_request_where_the_route_lookup_is_blind(path):
    app, _ = _app_with_extra_routes(_bearer())
    seen = path == "/included" and _SEES_INCLUDED
    refused = (401, AUTH_BODY) if seen else (400, HOST_BODY)

    assert _get(app, path)[:2] == refused
    assert _get(app, path, headers=[XFF, ("authorization", "Bearer wrong")])[:2] == refused
    assert app.state.served == []
    assert _get(app, path, headers=[XFF, AUTH])[0] == 200
    assert app.state.served == [path]


def test_a_relayed_websocket_needs_a_credential_or_an_allowed_host():
    from starlette.testclient import WebSocketDenialResponse

    app, _ = _app_with_extra_routes(_bearer())
    url = "ws://127.0.0.1:8765/ws"
    relayed = {"Host": "t.example", "X-Forwarded-For": "203.0.113.7"}

    with pytest.raises(WebSocketDenialResponse) as excinfo:
        with _client(app).websocket_connect(url, headers=relayed):
            pass
    assert excinfo.value.status_code == 400

    with _client(app).websocket_connect(url, headers={**relayed, "Authorization": AUTH[1]}) as ws:
        assert ws.receive_text() == "hello"


def test_an_overridden_require_auth_does_not_exempt_a_route():
    from cantus.serve import require_auth

    app, calls = _recording_app(_bearer())
    app.dependency_overrides[require_auth] = lambda: None

    assert _get(app, "/tools/add", method="POST")[:2] == (400, HOST_BODY)
    assert calls == []


def test_an_unset_secret_accepts_no_credential():
    from cantus.config import AuthMode

    app, calls = _recording_app(_bearer())
    app.state.settings.auth_mode = AuthMode.API_KEY  # after build; api_key stays unset
    empty_key = ("x-api-key", "")

    assert _get(app, "/no-such-path", headers=[XFF, empty_key])[:2] == (400, HOST_BODY)
    assert _get(app, "/tools/add", method="POST", host=b"127.0.0.1:8765", headers=[empty_key])[0] == 401
    assert calls == []


def test_the_first_matching_route_decides_whatever_its_type():
    from starlette.applications import Starlette
    from starlette.routing import Mount

    app, _ = _recording_app(_bearer())
    app.router.routes.insert(0, Mount("/tools", app=Starlette()))

    assert _get(app, "/tools/add", method="POST")[:2] == (400, HOST_BODY)


def test_requests_remote_by_address_skip_the_host_check():
    lan = ("192.168.1.5", 8765)
    app, calls = _recording_app(_bearer(dashboard_requires_auth=False))

    assert _asgi_request(app, hosts=(b"t.example",), headers=[AUTH], server=lan)[0] == 200
    assert _asgi_request(app, hosts=(b"t.example",), server=lan, method="GET", path="/tools")[0] == 200
    assert _asgi_request(app, hosts=(b"t.example",), headers=[XFF], server=lan, method="GET", path="/tools")[0] == 200
    assert calls == [(1, 2)]


# --- allowed_hosts after build (D10) ----------------------------------------------


def test_changing_allowed_hosts_after_build_can_only_tighten_the_check():
    app, calls = _recording_app(Settings(allowed_hosts=["dev.local"]))

    app.state.settings.allowed_hosts.append("attacker.example")
    assert _post_add(app, FOREIGN).status_code == 400
    assert _post_add(app, "dev.local").status_code == 200

    app.state.settings.allowed_hosts.remove("dev.local")
    assert _post_add(app, "dev.local").status_code == 400
    assert calls == [(1, 2)]


# --- guard rows: behaviour the slices above already give (mutations in mutations.txt) ---


@pytest.mark.parametrize(
    "host",
    [
        b"localhost:8765",
        b"LOCALHOST:8765",
        b"127.0.0.1:9000",
        b"127.0.0.2:8765",
        b"[::1]:8765",
        b"127.0.0.1",
        b"[::ffff:127.0.0.1]:8765",
        b"[0:0:0:0:0:0:0:1]",
    ],
)
def test_loopback_names_are_allowed_on_any_port_and_in_any_case(host):
    app, calls = _recording_app()

    assert _asgi_request(app, hosts=(host,))[0] == 200
    assert calls == [(1, 2)]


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
        "/introspection/workflows/x",
        "/introspection/tools",
        "/introspection/permissions",
        "/introspection/queues",
        "/introspection/dataflow",
        "/nope",
    ],
)
def test_every_kind_of_path_refuses_a_foreign_host(path):
    app, _ = _recording_app()

    response = _client(app).get(path, headers={"Host": FOREIGN})

    assert (response.status_code, response.content) == (400, HOST_BODY)


def test_paths_under_channels_are_not_host_checked():
    from tests.serve.test_remote_access import _app_with_channels, _channel_requests

    app, line, _, discord, signing_key = _app_with_channels()
    foreign = {"Host": FOREIGN, "content-type": "application/json"}

    with _client(app) as client:
        good = [
            client.post(path, content=body, headers={**headers, **foreign}).status_code
            for path, body, headers in _channel_requests(signing_key)
        ]
        bad_line = client.post("/channels/line", content=b"{}", headers={"x-line-signature": "bad", **foreign})
        bad_discord = client.post(
            "/channels/discord/interactions",
            content=b"{}",
            headers={"X-Signature-Ed25519": "00" * 64, "X-Signature-Timestamp": "1700000000", **foreign},
        )

    assert good == [200, 200, 200]
    assert line.receive()["destination"] == "U1"
    assert discord.receive()["type"] == 2
    assert (bad_line.status_code, bad_discord.status_code) == (401, 401)
    assert bad_line.json() == {"detail": "Authentication required"}


def test_routes_added_after_serve_and_channels_outside_channels_are_host_checked():
    from tests.serve.test_remote_access import _HookChannel

    hook = _HookChannel()
    app, _ = _recording_app(channels=[hook])

    async def extra():
        return {"ok": True}

    app.add_api_route("/extra", extra)
    client = _client(app)

    assert client.get("/extra", headers={"Host": FOREIGN}).status_code == 400
    assert client.post("/hooks/x", json={"a": 1}, headers={"Host": FOREIGN}).status_code == 400
    assert client.get("/extra").status_code == 200
    assert hook.received == []


def test_under_a_root_path_the_host_check_follows_the_app_path():
    from fastapi import FastAPI
    from fastapi.testclient import TestClient

    from cantus.serve.channels.line import LineWebhookChannel
    from tests.serve.test_remote_access import LINE_SECRET

    line = LineWebhookChannel(channel_secret=LINE_SECRET, channel_access_token="line-token")
    app, calls = _recording_app(channels=[line])
    parent = FastAPI()
    parent.mount("/api", app)
    foreign = {"Host": FOREIGN, "content-type": "application/json"}

    for client in (TestClient(app, base_url=LOOPBACK, root_path="/api"), TestClient(parent, base_url=LOOPBACK)):
        channel = client.post("/api/channels/line", content=b"{}", headers={"x-line-signature": "bad", **foreign})
        tool = client.post("/api/tools/add", json={"a": 1, "b": 2}, headers=foreign)

        assert channel.status_code == 401
        assert (tool.status_code, tool.content) == (400, HOST_BODY)
    assert calls == []


def test_the_opt_out_keeps_the_host_check_for_local_requests():
    app, calls = _recording_app(Settings(**OPEN))

    assert _post_add(app, FOREIGN).status_code == 400
    assert calls == []


@pytest.mark.parametrize(
    "headers",
    [
        {},
        {"Authorization": AUTH[1]},
        {"Origin": "https://evil.example", "Content-Type": "text/plain"},
    ],
    ids=["no-token", "valid-token", "every-check-fails"],
)
def test_with_auth_on_a_local_foreign_host_is_refused_before_anything_else(headers):
    app, calls = _recording_app(_bearer())

    response = _client(app).post(
        "/tools/add", content=b'{"a": 1, "b": 2}', headers={"Host": FOREIGN, "Content-Type": "application/json", **headers}
    )

    assert (response.status_code, response.content) == (400, HOST_BODY)
    assert calls == []


def test_student_middleware_added_after_serve_never_sees_a_host_refusal():
    seen: list[str] = []
    app, _ = _recording_app()

    @app.middleware("http")
    async def record(request, call_next):
        seen.append(request.headers["host"])
        return await call_next(request)

    refused = _post_add(app, FOREIGN)
    served = _post_add(app, "localhost:8765")

    assert (refused.status_code, served.status_code) == (400, 200)
    assert seen == ["localhost:8765"]


# --- stage-6 additions ------------------------------------------------------------


@pytest.mark.parametrize("value", ["dev.local", ["user@localhost"], ["::1%eth0"], [7]])
def test_allowed_hosts_assigned_after_construction_is_checked_when_the_app_is_built(value):
    settings = Settings()
    settings.allowed_hosts = value

    with pytest.raises(ValueError, match="allowed_hosts"):
        _recording_app(settings)


def test_a_relayed_websocket_is_host_checked_even_if_its_route_lists_require_auth():
    from fastapi import Depends
    from starlette.testclient import WebSocketDenialResponse

    from cantus.serve import require_auth

    app, _ = _recording_app(_bearer())

    async def echo(websocket: WebSocket):
        await websocket.accept()

    app.add_api_websocket_route("/ws-auth", echo, dependencies=[Depends(require_auth)])

    with pytest.raises(WebSocketDenialResponse) as excinfo:
        with _client(app).websocket_connect(
            "ws://127.0.0.1:8765/ws-auth",
            headers={"Host": "t.example", "X-Forwarded-For": "203.0.113.7"},
        ):
            pass

    assert excinfo.value.status_code == 400


def test_a_relayed_request_without_a_credential_to_a_channel_outside_channels_is_host_checked():
    from tests.serve.test_remote_access import _HookChannel

    hook = _HookChannel()
    app, _ = _recording_app(_bearer(), channels=[hook])

    assert _get(app, "/hooks/x", method="POST")[:2] == (400, HOST_BODY)
    assert hook.received == []


@pytest.mark.parametrize("header", [XFF, ("via", "1.1 google")], ids=["x-forwarded-for", "via"])
@pytest.mark.parametrize("server", [("127.0.0.1", 8765), _NO_SERVER], ids=["loopback", "no-address"])
def test_with_the_opt_out_every_relayed_shape_runs_for_a_loopback_or_allowed_host(header, server):
    app, calls = _recording_app(Settings(allowed_hosts=["t.example"], **OPEN))

    assert _asgi_request(app, headers=[header], server=server)[0] == 200
    assert _asgi_request(app, hosts=(b"t.example",), headers=[header], server=server)[0] == 200
    assert calls == [(1, 2), (1, 2)]


def test_under_a_root_path_a_relayed_request_with_a_credential_runs():
    from fastapi import Depends

    from cantus.serve import require_auth

    app, calls = _recording_app(_bearer())

    async def ok():
        return {"ok": True}

    app.add_api_route("/later", ok, dependencies=[Depends(require_auth)])
    under_api = {"root_path": "/api"}

    assert _get(app, "/api/tools/add", method="POST", headers=[XFF, AUTH], extra_scope=under_api)[0] == 200
    assert _get(app, "/api/later", extra_scope=under_api)[0] == 401
    assert _get(app, "/api/later", headers=[XFF, AUTH], extra_scope=under_api)[0] == 200
    assert calls == [(1, 2)]


def test_an_entry_assigned_after_construction_is_lower_cased_when_the_app_is_built():
    settings = Settings()
    settings.allowed_hosts = ["Dev.Local"]
    app, _ = _recording_app(settings)

    assert _post_add(app, "DEV.local:1").status_code == 200
    settings.allowed_hosts = "dev.local"  # not a list any more: nothing is allowed
    assert _post_add(app, "dev.local").status_code == 400


def test_a_route_whose_matcher_raises_counts_as_demanding_no_credential():
    from starlette.routing import Route

    class Exploding(Route):
        def matches(self, scope):
            raise ValueError("too many digits")

    async def never(request):  # pragma: no cover - the route is never dispatched
        raise AssertionError

    app, _ = _recording_app(_bearer())
    app.router.routes.insert(0, Exploding("/boom", never))

    assert _get(app, "/boom")[:2] == (400, HOST_BODY)


def test_an_invalid_allowed_hosts_value_is_refused_before_the_opt_out_warning():
    import warnings

    settings = Settings(**OPEN)
    settings.allowed_hosts = ["a b"]

    with warnings.catch_warnings(record=True) as caught:
        warnings.simplefilter("always")
        with pytest.raises(ValueError, match="allowed_hosts"):
            _recording_app(settings)

    assert [str(w.message) for w in caught if "allow_unauthenticated_remote is set" in str(w.message)] == []


# --- stage 7 (SEC-3): only a real remote IP address skips the Host check ----------

ODD_ADDRESSES = [
    ("testserver", 80),
    ("/tmp/cantus.sock", None),
    ("0.0.0.0", 8765),
    ("::", 8765),
    ("::ffff:0.0.0.0", 8765),
    (),
    (8765, 8765),
]
ODD_IDS = [
    "name",
    "unix-socket",
    "unspecified-v4",
    "unspecified-v6",
    "mapped-unspecified",
    "empty",
    "non-string-host",
]


@pytest.mark.parametrize("server", ODD_ADDRESSES, ids=ODD_IDS)
def test_a_connection_address_that_is_not_a_remote_ip_keeps_the_host_check(server, caplog):
    app, _ = _recording_app(_bearer(dashboard_requires_auth=False))

    def get(path, host, headers=()):
        return _asgi_request(app, hosts=(host,), server=server, method="GET", path=path, headers=list(headers))

    with caplog.at_level("WARNING", logger="cantus.serve"):
        refused = get("/tools", b"t.example")

    assert refused[:2] == (400, HOST_BODY)
    assert [r.getMessage().split(" advice=")[0] for r in _records(caplog)] == [
        'refused host: GET "/tools" host="t.example" forwarding="none"'
    ]
    assert get("/tools", b"localhost")[0] == 200
    assert get("/tools", b"t.example", [AUTH])[0] == 200
    assert get("/introspection/tools", b"t.example")[0] == 401


@pytest.mark.parametrize("server", ODD_ADDRESSES, ids=ODD_IDS)
def test_under_the_opt_out_such_an_address_keeps_the_host_check_too(server):
    app, calls = _recording_app(Settings(**OPEN))

    assert _asgi_request(app, hosts=(b"t.example",), server=server)[:2] == (400, HOST_BODY)
    assert _asgi_request(app, hosts=(b"127.0.0.1:8765",), server=server)[0] == 200
    assert calls == [(1, 2)]


@pytest.mark.parametrize("server", [("192.168.1.5", 8765), ("[fd00::1]", 8765), ("2001:db8::1", 8765)])
def test_a_remote_ip_connection_address_still_skips_the_host_check(server):
    app, _ = _recording_app(_bearer(dashboard_requires_auth=False))

    status, _, _ = _asgi_request(app, hosts=(b"t.example",), server=server, method="GET", path="/tools")

    assert status == 200


def test_the_advice_follows_the_forwarding_header_not_the_connection_address(caplog):
    app, _ = _recording_app(_bearer(dashboard_requires_auth=False))
    odd = ("testserver", 80)

    with caplog.at_level("WARNING", logger="cantus.serve"):
        _asgi_request(app, hosts=(b"t.example",), server=odd, method="GET", path="/tools")
        _asgi_request(app, hosts=(b"t.example",), server=odd, method="GET", path="/tools", headers=[XFF])

    assert [r.getMessage().split(" advice=")[1] for r in _records(caplog)] == [
        '"open http://localhost:80 or http://127.0.0.1:80; '
        'a name of your own for this machine can go in allowed_hosts"',
        f'"{RELAY_ADVICE}"',
    ]


def test_a_remote_ip_including_an_ipv4_mapped_one_still_skips_the_host_check():
    app, _ = _recording_app(_bearer(dashboard_requires_auth=False))

    status, _, _ = _asgi_request(
        app, hosts=(b"t.example",), server=("::ffff:192.168.1.5", 8765), method="GET", path="/tools"
    )

    assert status == 200


@pytest.mark.parametrize("server", [("::1", 8765), ("[::1]", 8765), ("::ffff:127.0.0.1", 8765), ("127.0.0.2", 8765)])
def test_a_relayed_request_on_any_loopback_address_keeps_the_host_check(server):
    app, calls = _recording_app(Settings(**OPEN))

    assert _asgi_request(app, hosts=(b"t.example",), headers=[XFF], server=server)[:2] == (400, HOST_BODY)
    assert _asgi_request(app, hosts=(b"[::1]:8765",), headers=[XFF], server=server)[0] == 200
    assert calls == [(1, 2)]
