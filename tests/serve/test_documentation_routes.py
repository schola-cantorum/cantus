"""Documentation routes need the credential when auth is on (T-0040, epic 0002).

AC-09 (TR-52–57), read with C2-18 and K2-F3: the Swagger OAuth2 redirect route is the one FastAPI
names by `swagger_ui_oauth2_redirect_url` (`/docs/oauth2-redirect` whatever `docs_url` is).

Contract decisions D19–D25: `.proj.specs/0002-serve-hardening/reports/T-0040/test-plan.md`.
"""

from __future__ import annotations

import pytest

pytest.importorskip("fastapi")

from pydantic import SecretStr  # noqa: E402

from cantus.config import Settings  # noqa: E402
from tests.serve.test_host_check import _asgi_request  # noqa: E402
from tests.serve.test_remote_access import _client, _recording_app  # noqa: E402

TOKEN = "t0k-en"
KEY = "k3y"
BEARER = {"Authorization": f"Bearer {TOKEN}"}
API_KEY = {"X-API-Key": KEY}
FOUR = ["/openapi.json", "/docs", "/redoc", "/docs/oauth2-redirect"]
CUSTOM = {"docs_url": "/api-docs", "openapi_url": "/spec.json", "redoc_url": "/api-redoc"}
CUSTOM_FOUR = ["/spec.json", "/api-docs", "/api-redoc", "/docs/oauth2-redirect"]
XFF = ("x-forwarded-for", "203.0.113.7")
AUTHORIZATION = ("authorization", f"Bearer {TOKEN}")
UNAUTHENTICATED = b'{"detail":"Authentication required"}'


def _bearer(**kwargs):
    return Settings(auth_mode="bearer", bearer_token=TOKEN, **kwargs)


def _api_key(**kwargs):
    return Settings(auth_mode="api-key", api_key=KEY, **kwargs)


def _app(settings=None, **kwargs):
    return _recording_app(settings, **kwargs)[0]


def _answer(response):
    """What a client can tell two answers apart by: status, body and headers."""
    headers = {k: v for k, v in response.headers.items() if k != "content-length"}
    return response.status_code, response.content, headers


def _tool_route_401(client):
    """The answer `POST /tools/add` gives without a credential on the same app."""
    response = client.post("/tools/add", json={"a": 1, "b": 2})
    assert response.status_code == 401
    assert response.json() == {"detail": "Authentication required"}
    return _answer(response)


def _gated(client, headers):
    return client.get("/introspection/permissions", headers=headers).json()["gated_routes"]


# --- slice 1: the gate (TR-52, TR-57, D19, D22) --------------------------------------


@pytest.mark.parametrize(
    ("settings", "paths"),
    [({}, FOUR), (CUSTOM, CUSTOM_FOUR)],
    ids=["default-urls", "custom-urls"],
)
def test_with_bearer_auth_the_documentation_routes_refuse_a_request_without_a_credential(
    settings, paths
):
    client = _client(_app(_bearer(**settings)))
    expected = _tool_route_401(client)

    assert {path: _answer(client.get(path)) for path in paths} == dict.fromkeys(paths, expected)
    assert set(paths) <= set(_gated(client, BEARER))


# --- slice 2: the build check (D20) --------------------------------------------------


def _fastapi_that(change):
    """A `CantusFastAPI` whose documentation routes differ from what the settings call for."""
    from cantus.serve._aliases import CantusFastAPI

    class Drifted(CantusFastAPI):
        def __init__(self, *args, **kwargs):
            super().__init__(*args, **kwargs)
            change(self)

    return Drifted


def _moved(app):
    app.router.routes[0].path = "/elsewhere.json"


def _none_registered(app):
    app.router.routes.clear()


def _without_a_handler(app):
    from starlette.routing import Mount

    # Same path as the schema route, but nothing that could be registered again.
    app.router.routes[0] = Mount(app.openapi_url, app=lambda scope, receive, send: None)


@pytest.mark.parametrize(
    ("change", "found"),
    [
        (_moved, "['/docs', '/docs/oauth2-redirect', '/elsewhere.json', '/redoc']"),
        (_none_registered, "are []"),
        (_without_a_handler, str(sorted(FOUR))),
    ],
)
def test_serve_refuses_to_build_with_auth_on_when_fastapi_registers_other_documentation_routes(
    change, found, monkeypatch
):
    import cantus.serve.app as app_module

    monkeypatch.setattr(app_module, "CantusFastAPI", _fastapi_that(change))

    with pytest.raises(RuntimeError) as raised:
        _app(_bearer())

    message = str(raised.value)
    assert "documentation routes" in message
    assert f"call for {sorted(FOUR)}" in message
    assert found in message
    assert "FastAPI" in message

    _app()  # with auth off nothing is gated, so nothing is checked


# --- slice 3: no documentation URL under /channels/ (D23) ----------------------------


@pytest.mark.parametrize(
    ("field", "value"),
    [
        ("docs_url", "/channels/docs"),
        ("openapi_url", "/channels/openapi.json"),
        ("redoc_url", "/channels/redoc"),
    ],
)
@pytest.mark.parametrize("auth", [Settings, _bearer], ids=["auth-none", "auth-bearer"])
def test_serve_refuses_a_documentation_url_under_channels(field, value, auth, recwarn):
    with pytest.raises(ValueError) as raised:
        _app(auth(allow_unauthenticated_remote=True, **{field: value}))

    message = str(raised.value)
    assert field in message
    assert f"CANTUS_SERVE_{field.upper()}" in message
    assert value in message
    assert "Routes declared under /channels/ skip the remote gate" in message
    assert [str(w.message) for w in recwarn.list] == []


@pytest.mark.parametrize(
    ("field", "value"),
    [
        ("docs_url", "/{p}/docs"),
        ("openapi_url", "/{p:path}/openapi.json"),
        ("redoc_url", "/redoc/{anything}"),
    ],
)
@pytest.mark.parametrize("auth", [Settings, _bearer], ids=["auth-none", "auth-bearer"])
def test_serve_refuses_a_documentation_url_with_a_path_parameter(field, value, auth, recwarn):
    """A documentation route has a fixed path (D23); since T-0060 the checks are not the reason."""
    with pytest.raises(ValueError) as raised:
        _app(auth(allow_unauthenticated_remote=True, **{field: value}))

    message = str(raised.value)
    assert field in message
    assert f"CANTUS_SERVE_{field.upper()}" in message
    assert value in message
    assert "path parameter" in message
    assert "/channels/" not in message
    assert [str(w.message) for w in recwarn.list] == []


@pytest.mark.parametrize("value", ["/channels", "/channelsx/docs"])
def test_a_documentation_url_that_only_resembles_the_channels_prefix_is_accepted(value):
    client = _client(_app(Settings(docs_url=value)))

    assert client.get(value).status_code == 200


# --- guard rows: one mechanism, proven by the mutations in reports/T-0040/mutations.txt ---


def _refused_everywhere(client, expected, headers=None):
    return {path: _answer(client.get(path, headers=headers)) for path in FOUR} == dict.fromkeys(
        FOUR, expected
    )


@pytest.mark.parametrize(
    "headers",
    [
        {"Authorization": "Bearer wrong"},
        {"X-API-Key": TOKEN},
        {"Authorization": "Basic dDBrLWVuOg=="},
    ],
    ids=["wrong-token", "api-key-header", "basic"],
)
def test_with_bearer_auth_a_wrong_credential_is_refused_like_a_missing_one(headers):
    client = _client(_app(_bearer()))

    assert _refused_everywhere(client, _tool_route_401(client), headers)


@pytest.mark.parametrize(
    "headers",
    [None, {"X-API-Key": "wrong"}, {"Authorization": f"Bearer {KEY}"}],
    ids=["no-key", "wrong-key", "bearer-header"],
)
def test_with_api_key_auth_the_documentation_routes_refuse_a_missing_or_wrong_key(headers):
    client = _client(_app(_api_key()))

    assert _refused_everywhere(client, _tool_route_401(client), headers)


@pytest.mark.parametrize(
    ("settings", "headers"), [(_bearer, BEARER), (_api_key, API_KEY)], ids=["bearer", "api-key"]
)
def test_with_a_valid_credential_each_route_answers_what_an_open_app_answers(settings, headers):
    gated = _client(_app(settings()))
    open_app = _client(_app())

    for path in FOUR:
        answer = gated.get(path, headers=headers)
        assert answer.status_code == 200
        assert _answer(answer) == _answer(open_app.get(path))
    assert "/tools/add" in gated.get("/openapi.json", headers=headers).json()["paths"]


def test_under_a_root_path_the_gated_pages_name_the_prefixed_schema_url():
    gated = _client(_app(_bearer()), root_path="/api")
    open_app = _client(_app(), root_path="/api")

    for path in ("/docs", "/redoc"):
        page = gated.get(path, headers=BEARER)
        assert "/api/openapi.json" in page.text
        assert _answer(page) == _answer(open_app.get(path))
    schema = gated.get("/openapi.json", headers=BEARER)
    assert schema.json()["servers"] == [{"url": "/api"}]
    assert _answer(schema) == _answer(open_app.get("/openapi.json"))


def test_the_two_requires_auth_flags_do_not_open_the_documentation_routes():
    client = _client(
        _app(_bearer(dashboard_requires_auth=False, introspection_requires_auth=False))
    )

    assert _refused_everywhere(client, _tool_route_401(client))
    assert client.get("/tools").status_code == 200
    assert client.get("/introspection/tools").status_code == 200


def test_with_auth_off_the_documentation_routes_answer_as_before():
    client = _client(_app())

    for method in ("GET", "HEAD"):
        assert [client.request(method, path).status_code for path in FOUR] == [200] * 4
    assert _gated(client, None) == []


_OFF = {
    "docs_url": {"/docs", "/docs/oauth2-redirect"},
    "redoc_url": {"/redoc"},
    "openapi_url": set(FOUR),
}


@pytest.mark.parametrize("field", list(_OFF))
@pytest.mark.parametrize("value", [None, ""], ids=["None", "empty"])
def test_a_switched_off_route_stays_off_with_auth_on_and_off(field, value):
    off = _OFF[field]
    on = [path for path in FOUR if path not in off]

    open_client = _client(_app(Settings(**{field: value})))
    assert {p: open_client.get(p).status_code for p in FOUR} == {
        p: 404 if p in off else 200 for p in FOUR
    }

    client = _client(_app(_bearer(**{field: value})))
    for headers in (None, BEARER):
        assert [client.get(p, headers=headers).status_code for p in sorted(off)] == [404] * len(off)
    assert [client.get(p).status_code for p in on] == [401] * len(on)
    assert [client.get(p, headers=BEARER).status_code for p in on] == [200] * len(on)
    assert set(_gated(client, BEARER)) & set(FOUR) == set(on)


@pytest.mark.parametrize(
    ("settings", "paths", "schema_url"),
    [({}, FOUR, "/openapi.json"), (CUSTOM, CUSTOM_FOUR, "/spec.json")],
    ids=["default-urls", "custom-urls"],
)
def test_the_gated_routes_stay_out_of_the_schema_and_the_app_keeps_its_urls(
    settings, paths, schema_url
):
    app, calls = _recording_app(_bearer(**settings))
    client = _client(app)

    listed = client.get(schema_url, headers=BEARER).json()["paths"]
    assert set(paths) & set(listed) == set()
    assert (app.docs_url, app.openapi_url, app.redoc_url) == (
        settings.get("docs_url", "/docs"),
        schema_url,
        settings.get("redoc_url", "/redoc"),
    )
    assert client.get("/tools", headers=BEARER).status_code == 200
    assert client.post("/tools/add", json={"a": 1, "b": 2}, headers=BEARER).json() == {"result": 3}
    assert calls == [(1, 2)]


def test_head_is_gated_like_get_and_other_methods_are_not_allowed():
    client = _client(_app(_bearer()))

    assert [client.head(path).status_code for path in FOUR] == [401] * 4
    assert [client.head(path, headers=BEARER).status_code for path in FOUR] == [200] * 4
    for method in ("POST", "PUT", "DELETE"):
        for headers in (None, BEARER):
            statuses = [client.request(method, p, headers=headers).status_code for p in FOUR]
            assert statuses == [405] * 4


def test_custom_urls_are_served_with_the_token_and_the_redirect_route_does_not_move():
    client = _client(_app(_bearer(**CUSTOM)))

    assert [client.get(p, headers=BEARER).status_code for p in CUSTOM_FOUR] == [200] * 4
    gone = ["/docs", "/openapi.json", "/redoc", "/api-docs/oauth2-redirect"]
    assert [client.get(p, headers=BEARER).status_code for p in gone] == [404] * 4
    assert "/spec.json" in client.get("/api-docs", headers=BEARER).text


@pytest.mark.parametrize("path", FOUR)
def test_a_relayed_or_remote_request_gets_the_routes_401_or_with_the_token_the_page(path):
    app = _app(_bearer())

    def relayed(*extra):
        return _asgi_request(
            app, hosts=(b"t.example",), headers=[XFF, *extra], method="GET", path=path
        )

    assert relayed()[:2] == (401, UNAUTHENTICATED)
    assert relayed(AUTHORIZATION)[0] == 200

    lan = _client(app, "http://192.168.1.5:8765")
    assert _answer(lan.get(path))[:2] == (401, UNAUTHENTICATED)
    assert lan.get(path, headers=BEARER).status_code == 200


def test_a_local_request_with_a_foreign_host_or_origin_is_refused_before_the_route():
    client = _client(_app(_bearer()))

    foreign_host = client.get("/openapi.json", headers={**BEARER, "Host": "attacker.example:8765"})
    assert (foreign_host.status_code, foreign_host.json()) == (400, {"detail": "Host not allowed"})
    foreign_origin = client.get(
        "/openapi.json", headers={**BEARER, "Origin": "http://localhost:8899"}
    )
    assert (foreign_origin.status_code, foreign_origin.json()) == (
        403,
        {"detail": "Origin not allowed"},
    )


def test_after_build_the_documentation_routes_follow_the_settings_like_the_tool_routes():
    from cantus.config import AuthMode
    from cantus.serve.security import require_auth

    switched_off = _app(_bearer())
    switched_off.state.settings.auth_mode = AuthMode.NONE
    assert [_client(switched_off).get(path).status_code for path in FOUR] == [200] * 4

    overridden = _app(_bearer())
    overridden.dependency_overrides[require_auth] = lambda: None
    assert [_client(overridden).get(path).status_code for path in FOUR] == [200] * 4

    switched_on = _app()
    switched_on.state.settings.auth_mode = AuthMode.BEARER
    # A real SecretStr, so that a gate applied by mistake answers 401, not an error.
    switched_on.state.settings.bearer_token = SecretStr(TOKEN)
    client = _client(switched_on)
    assert [client.get(path).status_code for path in FOUR] == [200] * 4
    assert client.post("/tools/add", json={"a": 1, "b": 2}).status_code == 200
