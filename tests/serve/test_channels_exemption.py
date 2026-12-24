"""Only routes declared under `/channels/` skip the request guard (T-0060, K1).

A request whose path starts with `/channels/` is exempt when the route that serves it is itself
declared there. A parameterised first segment, a catch-all or a mount at the root answers there
too, and meets the same checks as on any other path. In-process, on a loopback base URL unless a
test says otherwise.
"""

from __future__ import annotations

import logging
import re

import pytest

pytest.importorskip("fastapi")

import fastapi  # noqa: E402
from fastapi import APIRouter, Depends, FastAPI, Request  # noqa: E402
from fastapi.testclient import TestClient  # noqa: E402
from starlette.routing import BaseRoute, Match  # noqa: E402
from starlette.staticfiles import StaticFiles  # noqa: E402
from starlette.testclient import WebSocketDenialResponse  # noqa: E402
from starlette.websockets import WebSocket  # noqa: E402

from cantus.config import Settings  # noqa: E402
from cantus.core.registry import Registry  # noqa: E402
from cantus.serve import require_auth, serve  # noqa: E402
from tests.serve.test_remote_access import _app_with_channels, _channel_requests  # noqa: E402

LOOPBACK = "http://127.0.0.1:8765"
JSON = {"content-type": "application/json"}
FOREIGN_ORIGIN = {**JSON, "origin": "http://evil.example:9"}
FOREIGN_HOST = {**JSON, "host": "evil.example"}
RELAYED = {**JSON, "host": "evil.example", "x-forwarded-for": "1.2.3.4"}
FOREIGN = {"origin": FOREIGN_ORIGIN, "host": FOREIGN_HOST, "relayed": RELAYED}


def _bearer(**kwargs):
    return Settings(auth_mode="bearer", bearer_token="t0k", **kwargs)


AUTH = pytest.mark.parametrize("settings", [Settings, _bearer], ids=["auth-none", "auth-bearer"])
ROOTS = pytest.mark.parametrize("root_path", ["", "/api"], ids=["no-root-path", "root-path"])


class _Channel:
    """A custom WebhookChannel whose `mount()` is the given function."""

    def __init__(self, mount):
        self._mount = mount

    def receive(self):
        return {}

    def send(self, message):
        pass

    def mount(self, app):
        self._mount(app)


def _http(path, methods=("POST",), ran=None, declared=None, **kwargs):
    """Adds one HTTP route at `path`; each run is added to `ran`.

    Its answer names the path it is declared with: `declared`, when a prefix goes in front.
    """

    async def endpoint(request: Request):
        if ran is not None:
            ran.append(request.url.path)
        return {"declared": declared or path}

    return lambda app: app.add_api_route(path, endpoint, methods=list(methods), **kwargs)


def _websocket(path, declared=None):
    async def endpoint(websocket: WebSocket):
        await websocket.accept()
        await websocket.send_text(declared or path)
        await websocket.close()

    return lambda app: app.add_api_websocket_route(path, endpoint)


def _included(prefix, add):
    """Adds a router holding `add`'s route, included with `prefix`."""

    def mount(app):
        router = APIRouter()
        add(router)
        app.include_router(router, prefix=prefix)

    return mount


def _nested(app):
    inner, outer = APIRouter(), APIRouter(prefix="/channels")
    _http("/hook")(inner)
    outer.include_router(inner, prefix="/nested")
    app.include_router(outer)


def _sub_application(at, path):
    def mount(app):
        sub = FastAPI()
        _http(path)(sub)
        app.mount(at, sub)

    return mount


def _app(channel=None, student=None, settings=None):
    app = serve(
        Registry(), channels=[_Channel(channel)] if channel else None, settings=settings or Settings()
    )
    if student:
        student(app)
    return app


def _send(app, method, path, headers, root_path=""):
    client = TestClient(app, base_url=LOOPBACK, root_path=root_path, follow_redirects=False)
    body = {"content": b"{}"} if method == "POST" else {}
    # A full URL, so that the client keeps the path as it is written.
    return client.request(method, f"{LOOPBACK}{root_path}{path}", headers=headers, **body)


def _handshake(app, path, headers, root_path=""):
    """The text the route sends, or the status of the refusal."""
    client = TestClient(app, base_url=LOOPBACK, root_path=root_path)
    try:
        with client.websocket_connect(
            f"ws://127.0.0.1:8765{root_path}{path}", headers=headers
        ) as websocket:
            return websocket.receive_text()
    except WebSocketDenialResponse as refusal:
        return refusal.status_code


# FastAPI 0.137.0 to 0.143.0 cannot list every route of an included router with its full path, so
# those are checked under /channels/ too (D51 accepts it): all of them before 0.137.2, which
# brought `iter_route_contexts`; before 0.143.1, which fixed the path it gives, every kind but
# FastAPI's own HTTP routes (WebSocket routes here).
_FASTAPI = tuple(int(part) for part in re.findall(r"\d+", fastapi.__version__)[:3])
needs_listing = pytest.mark.skipif(
    (0, 137, 0) <= _FASTAPI < (0, 137, 2), reason="this FastAPI cannot list included routes"
)
needs_websocket_path = pytest.mark.skipif(
    (0, 137, 0) <= _FASTAPI < (0, 143, 1), reason="this FastAPI lists no path for these routes"
)


# --- channel routes stay exempt ----------------------------------------------------------


@AUTH
@ROOTS
@pytest.mark.parametrize("kind", FOREIGN)
@pytest.mark.parametrize(
    ("mount", "path"),
    [
        pytest.param(_http("/channels/demo"), "/channels/demo", id="route"),
        pytest.param(_http("/channels/{tenant}"), "/channels/abc", id="parameter"),
        pytest.param(
            _included("/channels/demo", _http("/hook")),
            "/channels/demo/hook",
            id="included-router",
            marks=needs_listing,
        ),
        pytest.param(_nested, "/channels/nested/hook", id="nested-router", marks=needs_listing),
        pytest.param(_sub_application("/channels/demo", "/x"), "/channels/demo/x", id="sub-app"),
        pytest.param(_sub_application("/channels", "/x"), "/channels/x", id="sub-app-at-channels"),
    ],
)
def test_a_custom_channels_http_route_stays_exempt(mount, path, kind, root_path, settings):
    app = _app(channel=mount, settings=settings())

    assert _send(app, "POST", path, FOREIGN[kind], root_path).status_code == 200


@AUTH
@ROOTS
@pytest.mark.parametrize("kind", FOREIGN)
@pytest.mark.parametrize(
    ("mount", "path", "text"),
    [
        pytest.param(_websocket("/channels/live"), "/channels/live", "/channels/live", id="route"),
        pytest.param(
            _included("/channels/demo", _websocket("/live")),
            "/channels/demo/live",
            "/live",
            id="included-router",
            marks=needs_websocket_path,
        ),
    ],
)
def test_a_custom_channels_websocket_stays_exempt(
    mount, path, text, kind, root_path, settings
):
    app = _app(channel=mount, settings=settings())

    assert _handshake(app, path, FOREIGN[kind], root_path) == text


@pytest.mark.parametrize("student", [None, _http("/{a}/{b}", ["PUT"])], ids=["alone", "beside-wider"])
@pytest.mark.parametrize("kind", FOREIGN)
def test_the_wrong_method_on_a_channel_path_gets_the_channels_405(kind, student):
    app = _app(channel=_http("/channels/demo"), student=student)

    assert _send(app, "GET", "/channels/demo", FOREIGN[kind]).status_code == 405


@pytest.mark.parametrize("kind", FOREIGN)
def test_a_channel_route_added_after_serve_stays_exempt(kind):
    app = _app()
    # The first request fixes the application's middleware; a route may still follow it.
    assert _send(app, "POST", "/channels/late", JSON).status_code == 404
    _Channel(_http("/channels/late")).mount(app)

    assert _send(app, "POST", "/channels/late", FOREIGN[kind]).status_code == 200


@pytest.mark.parametrize("kind", FOREIGN)
def test_a_channel_route_stays_exempt_beside_a_students_wider_route(kind):
    app = _app(channel=_http("/channels/demo"), student=_http("/{a}/{b}"))

    assert _send(app, "POST", "/channels/demo", FOREIGN[kind]).json() == {
        "declared": "/channels/demo"
    }


@pytest.mark.parametrize("base_url", [LOOPBACK, "http://192.168.1.5:8765"], ids=["loopback", "lan"])
@pytest.mark.parametrize("kind", FOREIGN)
def test_the_shipped_channels_still_answer_beside_a_students_wider_route(kind, base_url):
    app, line, telegram, discord, signing_key = _app_with_channels()
    _http("/{a}/{b}")(app)
    _http("/{a}/{b}/{c}")(app)
    requests = _channel_requests(signing_key)
    unsigned = [{}, {}, {"X-Signature-Ed25519": "00" * 64, "X-Signature-Timestamp": "1700000000"}]

    with TestClient(app, base_url=base_url) as client:
        good = [
            client.post(path, content=body, headers={**FOREIGN[kind], **signature}).status_code
            for path, body, signature in requests
        ]
        bad = [
            client.post(path, content=body, headers={**FOREIGN[kind], **headers}).status_code
            for (path, body, _), headers in zip(requests, unsigned, strict=True)
        ]

    assert good == [200, 200, 200]
    assert line.receive()["destination"] == "U1"
    assert telegram.receive() == {"update_id": 1}
    assert discord.receive()["type"] == 2
    assert bad == [401, 401, 401]


# --- other routes that answer under /channels/ are checked -------------------------------

REFUSED = {
    ("auth-none", "origin"): (403, {"detail": "Origin not allowed"}),
    ("auth-none", "host"): (400, {"detail": "Host not allowed"}),
    ("auth-none", "relayed"): (403, {"detail": "Remote access requires authentication"}),
    ("auth-bearer", "origin"): (403, {"detail": "Origin not allowed"}),
    ("auth-bearer", "host"): (400, {"detail": "Host not allowed"}),
    ("auth-bearer", "relayed"): (400, {"detail": "Host not allowed"}),
}
SETTINGS = {"auth-none": Settings, "auth-bearer": _bearer}
CASES = pytest.mark.parametrize(("auth", "kind"), REFUSED)


def _answer(response):
    is_json = response.headers.get("content-type", "").startswith("application/json")
    return response.status_code, response.json() if is_json else response.text


def _records(caplog):
    return [r.getMessage() for r in caplog.records if r.getMessage().startswith("refused ")]


@ROOTS
@CASES
def test_a_parameterised_first_segment_is_refused_as_on_any_other_path(
    auth, kind, root_path, caplog
):
    caplog.set_level(logging.WARNING, logger="cantus.serve")
    ran = []
    app = _app(student=_http("/{agent}/run", ran=ran), settings=SETTINGS[auth]())

    elsewhere = _answer(_send(app, "POST", "/bot/run", FOREIGN[kind], root_path))
    under_channels = _answer(_send(app, "POST", "/channels/run", FOREIGN[kind], root_path))

    assert under_channels == elsewhere == REFUSED[auth, kind]
    assert ran == []
    first, second = _records(caplog)
    assert f'POST "{root_path}/channels/run"' in second
    assert second.replace("/channels/run", "/bot/run") == first


def test_a_students_route_that_needs_a_credential_answers_401_on_both_paths():
    app = _app(
        student=_http("/{agent}/run", dependencies=[Depends(require_auth)]), settings=_bearer()
    )

    statuses = [
        _send(app, "POST", path, RELAYED).status_code for path in ("/bot/run", "/channels/run")
    ]

    assert statuses == [401, 401]


def test_a_plain_local_request_still_reaches_the_students_route():
    app = _app(student=_http("/{agent}/run"))

    assert _send(app, "POST", "/channels/run", JSON).status_code == 200


@pytest.fixture
def site(tmp_path):
    """A folder of files to serve."""
    (tmp_path / "index.html").write_text("page at the root")
    (tmp_path / "channels").mkdir()
    (tmp_path / "channels" / "page.txt").write_text("page under channels")
    return tmp_path


def _static(directory):
    return lambda app: app.mount("/", StaticFiles(directory=directory, html=True))


def _frontend(path, directory):
    def add(app):
        if not hasattr(app, "frontend"):
            pytest.skip("this FastAPI has no app.frontend")
        app.frontend(path, directory=str(directory))

    return add


@CASES
@pytest.mark.parametrize(
    "path",
    [
        "/channels/..%2Findex.html",
        "/channels/%2e%2e%2findex.html",
        "/channels//page.txt",
        "/channels/page.txt",
    ],
)
def test_a_static_mount_at_the_root_is_checked_under_channels(path, auth, kind, site, caplog):
    caplog.set_level(logging.WARNING, logger="cantus.serve")
    app = _app(student=_static(site), settings=SETTINGS[auth]())

    assert _send(app, "GET", path, JSON).status_code == 200  # the path does reach a file
    assert _answer(_send(app, "GET", path, FOREIGN[kind])) == REFUSED[auth, kind]
    assert len(_records(caplog)) == 1


@CASES
@pytest.mark.parametrize(
    ("student", "path"),
    [
        (_http("/{path:path}"), "/channels/a/b"),
        (_http("/{path:path}"), "/channels//run"),
        (_sub_application("/", "/{a}/x"), "/channels/x"),
        (_sub_application("/", "/channels/x"), "/channels/x"),
        (_included("/{agent}", _http("/run")), "/channels/run"),
    ],
    ids=["catch-all", "double-slash", "root-sub-app", "root-sub-app-own-channels", "included"],
)
def test_other_routes_that_answer_under_channels_are_checked(student, path, auth, kind, caplog):
    caplog.set_level(logging.WARNING, logger="cantus.serve")
    app = _app(student=student, settings=SETTINGS[auth]())

    assert _send(app, "POST", path, JSON).status_code == 200  # the path does reach the route
    assert _answer(_send(app, "POST", path, FOREIGN[kind])) == REFUSED[auth, kind]
    (record,) = _records(caplog)
    assert f'POST "{path}"' in record


@pytest.mark.parametrize("kind", FOREIGN)
def test_the_app_mounted_in_another_application_checks_the_same_paths(kind):
    parent = FastAPI()
    parent.mount(
        "/api", _app(channel=_http("/channels/demo"), student=_http("/{agent}/run"))
    )

    refused = _send(parent, "POST", "/api/channels/run", FOREIGN[kind])
    exempt = _send(parent, "POST", "/api/channels/demo", FOREIGN[kind])

    assert _answer(refused) == REFUSED["auth-none", kind]
    assert exempt.status_code == 200


@CASES
def test_a_students_route_on_a_channel_path_with_another_method_is_checked(auth, kind, site):
    wider = _app(
        channel=_http("/channels/demo"), student=_http("/{a}/{b}", ["GET"]), settings=SETTINGS[auth]()
    )
    mounted = _app(
        channel=_http("/channels/demo"), student=_static(site), settings=SETTINGS[auth]()
    )

    assert _answer(_send(wider, "GET", "/channels/demo", FOREIGN[kind])) == REFUSED[auth, kind]
    assert _answer(_send(mounted, "GET", "/channels/demo", FOREIGN[kind])) == REFUSED[auth, kind]


class _RaisingMatcher(BaseRoute):
    path = "/channels/broken"

    def matches(self, scope):
        raise LookupError("matcher failed")


class _NoPath(BaseRoute):
    """A route that answers everything and says nothing about where it is declared."""

    def matches(self, scope):
        return Match.FULL, {}

    async def handle(self, scope, receive, send):
        await send({"type": "http.response.start", "status": 200, "headers": []})
        await send({"type": "http.response.body", "body": b"{}"})


@pytest.mark.parametrize("route", [_RaisingMatcher, _NoPath])
@CASES
def test_a_route_that_cannot_be_placed_is_checked(route, auth, kind, caplog):
    caplog.set_level(logging.DEBUG, logger="cantus.serve")
    app = _app(student=lambda app: app.router.routes.append(route()), settings=SETTINGS[auth]())

    assert _answer(_send(app, "POST", "/channels/x", FOREIGN[kind])) == REFUSED[auth, kind]
    # The refusal would hide the matcher's error, so its type is logged, without its message.
    debug = [r.getMessage() for r in caplog.records if r.levelno == logging.DEBUG]
    failed = "route lookup for a /channels/ path failed: LookupError"
    assert debug == ([failed] if route is _RaisingMatcher else [])


@ROOTS
@CASES
def test_a_websocket_behind_a_parameter_is_refused_as_on_any_other_path(
    auth, kind, root_path, caplog
):
    caplog.set_level(logging.WARNING, logger="cantus.serve")
    app = _app(student=_websocket("/{room}/ws"), settings=SETTINGS[auth]())

    elsewhere = _handshake(app, "/bot/ws", FOREIGN[kind], root_path)
    under_channels = _handshake(app, "/channels/ws", FOREIGN[kind], root_path)

    assert under_channels == elsewhere == REFUSED[auth, kind][0]
    first, second = _records(caplog)
    assert f'WEBSOCKET "{root_path}/channels/ws"' in second
    assert second.replace("/channels/ws", "/bot/ws") == first


@CASES
def test_a_websocket_on_an_included_router_behind_a_parameter_is_checked(auth, kind):
    app = _app(student=_included("/{room}", _websocket("/ws")), settings=SETTINGS[auth]())

    assert _handshake(app, "/channels/ws", JSON) == "/ws"
    assert _handshake(app, "/channels/ws", FOREIGN[kind]) == REFUSED[auth, kind][0]


def test_without_the_denial_extension_the_websocket_under_channels_is_closed_with_1008():
    import asyncio

    app = _app(student=_websocket("/{room}/ws"))
    scope = {
        "type": "websocket",
        "asgi": {"version": "3.0"},
        "scheme": "ws",
        "path": "/channels/ws",
        "raw_path": b"/channels/ws",
        "root_path": "",
        "query_string": b"",
        "headers": [(b"host", b"127.0.0.1:8765"), (b"origin", b"http://evil.example:9")],
        "server": ("127.0.0.1", 8765),
        "client": ("127.0.0.1", 50000),
        "subprotocols": [],
    }
    sent = []

    async def receive():
        return {"type": "websocket.connect"}

    async def send(message):
        sent.append(message)

    asyncio.run(app(scope, receive, send))

    assert sent == [{"type": "websocket.close", "code": 1008, "reason": ""}]


# --- a path under /channels/ that no route serves (D52) ----------------------------------


@CASES
@pytest.mark.parametrize(
    ("path", "local_status"), [("/channels/nope", 404), ("/channels/demo/", 307)]
)
def test_a_path_under_channels_that_no_route_serves_is_checked(
    path, local_status, auth, kind, caplog
):
    caplog.set_level(logging.WARNING, logger="cantus.serve")
    app = _app(channel=_http("/channels/demo"), settings=SETTINGS[auth]())

    assert _send(app, "POST", path, JSON).status_code == local_status
    assert _answer(_send(app, "POST", path, FOREIGN[kind])) == REFUSED[auth, kind]
    (record,) = _records(caplog)
    assert f'POST "{path}"' in record


@CASES
def test_a_frontend_at_the_root_is_checked_under_channels(auth, kind, site):
    app = _app(
        student=_frontend("/", site), settings=SETTINGS[auth]()
    )

    assert _send(app, "GET", "/channels/page.txt", JSON).text == "page under channels"
    assert _answer(_send(app, "GET", "/channels/page.txt", FOREIGN[kind])) == REFUSED[auth, kind]


# --- the lookup itself -------------------------------------------------------------------


class _WritingMatcher(BaseRoute):
    """Matches nothing, and writes into the scope it is given."""

    def __init__(self, seen):
        self._seen = seen

    def matches(self, scope):
        self._seen.append(("lookup-ran" in scope, scope["path"]))
        scope["lookup-ran"] = True
        return Match.NONE, {}


def test_the_lookup_runs_on_a_copy_and_only_for_paths_under_channels():
    seen = []

    def mount(app):
        app.router.routes.insert(0, _WritingMatcher(seen))
        _http("/channels/demo")(app)

    app = _app(channel=mount, student=_http("/{agent}/run"))

    assert _send(app, "POST", "/channels/demo", JSON).status_code == 200
    # The guard's lookup, then routing: routing does not see what the lookup wrote.
    assert seen == [(False, "/channels/demo")] * 2

    seen.clear()
    assert _send(app, "POST", "/bot/run", JSON).status_code == 200
    assert seen == [(False, "/bot/run")]


class _PickyRouter(APIRouter):
    """A student's router that takes only requests with its platform's header."""

    def matches(self, scope):
        if not any(name == b"x-platform" for name, _ in scope["headers"]):
            return Match.NONE, {}
        return super().matches(scope)


def _picky(app):
    router = _PickyRouter()
    _http("/hook", declared="/channels/demo/hook")(router)
    app.include_router(router, prefix="/channels/demo")


def _authed(path):
    return _http(path, dependencies=[Depends(require_auth)])


def _in_order(*parts):
    """Adds several routes, the first one first."""

    def add(app):
        for part in parts:
            part(app)

    return add


STATIC = "static files at /"  # a student's part that needs the folder of the test

# shape: (what the channel mounts, what the student adds, method, path)
SHAPES = {
    "parameter": (None, _http("/{agent}/run"), "POST", "/channels/run"),
    "parameter-get": (None, _http("/{agent}/run", ["GET"]), "GET", "/channels/run"),
    "parameter-require-auth": (None, _authed("/{agent}/run"), "POST", "/channels/run"),
    "catch-all": (None, _http("/{path:path}"), "POST", "/channels/a/b"),
    "catch-all-double-slash": (None, _http("/{path:path}"), "POST", "/channels//run"),
    "websocket": (None, _websocket("/{room}/ws"), "WS", "/channels/ws"),
    "included": (
        None,
        _included("/{agent}", _http("/run", declared="/{agent}/run")),
        "POST",
        "/channels/run",
    ),
    "included-websocket": (
        None,
        _included("/{room}", _websocket("/ws", declared="/{room}/ws")),
        "WS",
        "/channels/ws",
    ),
    "static-traversal": (None, STATIC, "GET", "/channels/..%2Findex.html"),
    "static-encoded-dots": (None, STATIC, "GET", "/channels/%2e%2e%2findex.html"),
    "static-own-folder": (None, STATIC, "GET", "/channels/page.txt"),
    "root-sub-app": (None, _sub_application("/", "/{a}/x"), "POST", "/channels/x"),
    "root-sub-app-own-channels": (
        _sub_application("/", "/channels/x"),
        None,
        "POST",
        "/channels/x",
    ),
    "other-method": (
        _http("/channels/demo"),
        _http("/{a}/{b}", ["GET"]),
        "GET",
        "/channels/demo",
    ),
    "student-before-the-channel": (
        None,
        _in_order(_http("/{a}/{b}"), _http("/channels/demo")),
        "POST",
        "/channels/demo",
    ),
    # Declared paths that resemble /channels/ but are not under it.
    "channels-without-a-slash": (None, _http("/channels{rest:path}"), "POST", "/channels/run"),
    "route-at-channels": (None, _http("/channels"), "POST", "/channels"),
    "look-alike": (None, _http("/channelsx/run"), "POST", "/channelsx/run"),
    "look-alike-mount": (
        None,
        lambda app: _mounted_with_declared(app, "/channelsx", "/run"),
        "POST",
        "/channelsx/run",
    ),
    "below-a-channel": (
        _http("/channels/demo"),
        _http("/{a}/{b}/run"),
        "POST",
        "/channels/demo/run",
    ),
    "router-with-its-own-matcher": (
        _picky,
        _http("/{a}/{b}/{c}"),
        "POST",
        "/channels/demo/hook",
    ),
    "channel": (_http("/channels/demo"), None, "POST", "/channels/demo"),
    "channel-parameter": (_http("/channels/{t}"), None, "POST", "/channels/abc"),
    "channel-beside-wider": (
        _http("/channels/demo"),
        _http("/{a}/{b}"),
        "POST",
        "/channels/demo",
    ),
    "channel-websocket": (_websocket("/channels/live"), None, "WS", "/channels/live"),
    "channel-included": (
        _included("/channels/demo", _http("/hook", declared="/channels/demo/hook")),
        None,
        "POST",
        "/channels/demo/hook",
    ),
    "channel-included-websocket": (
        _included("/channels/demo", _websocket("/live", declared="/channels/demo/live")),
        None,
        "WS",
        "/channels/demo/live",
    ),
    "channel-sub-app": (
        lambda app: _mounted_with_declared(app, "/channels/demo", "/x"),
        None,
        "POST",
        "/channels/demo/x",
    ),
    "added-after-serve": (None, _http("/channels/late"), "POST", "/channels/late"),
}
# D51 accepts that these are checked although a channel put them under /channels/.
ACCEPTED_REFUSALS = {"root-sub-app-own-channels"}
LISTED = {"channel-included": needs_listing, "channel-included-websocket": needs_websocket_path}


def _mounted_with_declared(app, at, path):
    sub = FastAPI()
    _http(path, declared=at + path)(sub)
    app.mount(at, sub)


@pytest.mark.parametrize(
    "shape",
    [pytest.param(s, marks=LISTED[s]) if s in LISTED else s for s in SHAPES],
)
def test_the_guard_agrees_with_the_route_that_really_runs(shape, site):
    """The route that answers a permitted request decides whether a foreign one is exempt.

    `declared` comes from the handler that ran, so a FastAPI version that chooses its routes in
    another way than the guard's lookup makes this fail. A static file names its mount by its text.
    `app.frontend` and the preflight, which no such handler answers, have tests of their own.
    """
    channel, student, method, path = SHAPES[shape]
    app = _app(channel=channel, student=_static(site) if student is STATIC else student)

    if method == "WS":
        declared = _handshake(app, path, JSON)
        exempt = _handshake(app, path, FOREIGN_ORIGIN) != 403
    else:
        permitted = _send(app, method, path, JSON)
        assert permitted.status_code == 200
        if student is STATIC:
            assert permitted.text in ("page at the root", "page under channels")
            declared = "/"
        else:
            declared = permitted.json()["declared"]
        exempt = _send(app, method, path, FOREIGN_ORIGIN).status_code != 403

    expected = declared.startswith("/channels/") and shape not in ACCEPTED_REFUSALS
    assert exempt is expected, f"the route that ran is declared at {declared}"


@pytest.mark.parametrize("kind", FOREIGN)
def test_a_channels_own_frontend_is_checked(kind, site):
    app = _app(channel=_frontend("/channels/demo", site))

    assert _send(app, "GET", "/channels/demo/index.html", JSON).text == "page at the root"
    refused = _send(app, "GET", "/channels/demo/index.html", FOREIGN[kind])
    assert _answer(refused) == REFUSED["auth-none", kind]


def test_a_preflight_for_a_channel_is_checked_when_routing_would_pick_another_route(tmp_path):
    """The channel's route matches the path but not `OPTIONS`, so another route can win (D51).

    A mount at the root does, whatever its place, because it matches every method; a route that
    does not take `OPTIONS` either wins when it was added first.
    """
    from starlette.middleware.cors import CORSMiddleware

    origin = FOREIGN_ORIGIN["origin"]
    preflight = {"origin": origin, "access-control-request-method": "POST"}

    def cors(app):
        app.add_middleware(CORSMiddleware, allow_origins=[origin], allow_methods=["POST"])

    def cors_and_mount(app):
        cors(app)
        app.mount("/", StaticFiles(directory=tmp_path))

    def status(student, settings=None):
        app = _app(channel=_http("/channels/chat"), student=student, settings=settings)
        return _send(app, "OPTIONS", "/channels/chat", preflight).status_code

    def preflight_when(*parts):
        app = _app(channel=_in_order(*parts), student=cors)
        return _send(app, "OPTIONS", "/channels/chat", preflight).status_code

    # Neither route takes OPTIONS, so the first one that matches the path decides.
    chat, wider = _http("/channels/chat"), _http("/{a}/{b}", ["GET"])
    assert preflight_when(chat, wider) == 200
    assert preflight_when(wider, chat) == 403

    assert status(cors) == 200
    assert status(cors_and_mount) == 403
    assert status(cors_and_mount, Settings(allowed_origins=[origin])) == 200
