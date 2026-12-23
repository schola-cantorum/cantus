"""Chain experiments in process: apps built by serve(), called with constructed ASGI scopes.

`server` is the connection address the guard reads. K ids are those of review/chain-analysis.md.
"""

import asyncio
import base64
import hashlib
import hmac
import io
import json
import logging
import pathlib
import tempfile
import warnings

from fastapi import Depends
from pydantic import BaseModel, SecretStr
from starlette.staticfiles import StaticFiles
from starlette.testclient import TestClient

from cantus import Registry, register_tool, tool
from cantus.config import AuthMode, Settings
from cantus.serve import serve
from cantus.serve.channels.line import LineWebhookChannel
from cantus.serve.security import require_auth

warnings.simplefilter("ignore")


logging.getLogger("cantus.serve").setLevel(logging.CRITICAL)
TOK = "tok-chain-test-0123456789"
RAN = []


def app(**kw):
    reg = Registry()

    def add(a: int, b: int) -> int:
        """add"""
        RAN.append((a, b))
        return a + b

    register_tool(add, registry=reg)
    s = Settings(**kw)
    a = serve(reg, settings=s)

    @a.get("/mine")
    def mine():
        return {"mine": "student data"}

    @a.post("/mine-post")
    def minep():
        RAN.append("mine-post")
        return {"ran": True}

    @a.get("/mine-auth", dependencies=[Depends(require_auth)])
    def m2():
        return {"mine": "gated"}

    @a.post("/channels/mine")
    def ch():
        RAN.append("channels-mine")
        return {"ran": True}

    return a


async def req(a, method, path, headers=(), body=b"", server=("127.0.0.1", 8765)):
    sent = []
    done = False

    async def receive():
        nonlocal done
        if done:
            return {"type": "http.disconnect"}
        done = True
        return {"type": "http.request", "body": body, "more_body": False}

    async def send(m):
        sent.append(m)

    scope = {
        "type": "http",
        "asgi": {"version": "3.0"},
        "http_version": "1.1",
        "method": method,
        "scheme": "http",
        "path": path,
        "raw_path": path.encode(),
        "query_string": b"",
        "root_path": "",
        "server": server,
        "client": ("9.9.9.9", 1),
        "headers": [(k.lower().encode(), v.encode()) for k, v in headers],
    }
    await a(scope, receive, send)
    return sent[0]["status"], b"".join(m.get("body", b"") for m in sent[1:])[:90].decode()


J = ("Content-Type", "application/json")
ADD = json.dumps({"a": 1, "b": 2}).encode()


def show(id_, label, a, *args, **kw):
    n = len(RAN)
    st, b = asyncio.run(req(a, *args, **kw))
    print(f"{id_:5} {st} ran={RAN[n:]} | {label} | {b}")


EVIL = ("Host", "evil.example:8765")
XFF = ("X-Forwarded-For", "1.2.3.4")
EO = ("Origin", "http://evil.example:8765")
LAN = ("192.168.1.20", 8765)
LH = ("Host", "127.0.0.1:8765")
none = app()
bear = app(auth_mode="bearer", bearer_token=TOK)
AUTH = ("Authorization", f"Bearer {TOK}")
BAD = ("Authorization", "Bearer wrong")
print("== K12 token guessing by a rebinding page that marks itself relayed (auth on)")
show("K12", "rebind GET /tools, XFF, no cred", bear, "GET", "/tools", [EVIL, XFF])
show("K12", "rebind GET /tools, XFF, wrong token", bear, "GET", "/tools", [EVIL, XFF, BAD])
show("K12", "rebind GET /tools, XFF, right token", bear, "GET", "/tools", [EVIL, XFF, AUTH])
show("K12", "rebind GET /tools, no XFF, right token", bear, "GET", "/tools", [EVIL, AUTH])
show(
    "K12",
    "rebind POST /tools/add, XFF, right token, own Origin",
    bear,
    "POST",
    "/tools/add",
    [EVIL, XFF, AUTH, J, EO],
    ADD,
)
print("== K11 opt-out on a non-loopback address")
oo = app(host="0.0.0.0", allow_unauthenticated_remote=True)
show("K11", "rebind to LAN IP: POST tool", oo, "POST", "/tools/add", [EVIL, EO, J], ADD, server=LAN)
show(
    "K11",
    "cross-site text/plain to LAN IP",
    oo,
    "POST",
    "/tools/add",
    [("Host", "192.168.1.20:8765"), EO, ("Content-Type", "text/plain")],
    ADD,
    server=LAN,
)
show(
    "K11",
    "cross-site POST to student's non-tool route on LAN IP",
    oo,
    "POST",
    "/mine-post",
    [("Host", "192.168.1.20:8765"), EO],
    server=LAN,
)
show("K11", "same app, rebind to loopback", oo, "POST", "/tools/add", [EVIL, EO, J], ADD)
show("K11", "same app, rebind to loopback + XFF", oo, "POST", "/tools/add", [EVIL, EO, J, XFF], ADD)
print("== K10 auth on, 0.0.0.0, public dashboards / own route; page rebinds to LAN IP")
d = app(
    host="0.0.0.0",
    auth_mode="bearer",
    bearer_token=TOK,
    dashboard_requires_auth=False,
    introspection_requires_auth=False,
)
for p in (
    "/events",
    "/sessions",
    "/tools",
    "/introspection",
    "/introspection/workflows",
    "/mine",
    "/openapi.json",
):
    show("K10", "rebind LAN, no cred " + p, d, "GET", p, [EVIL], server=LAN)
    show("K10", "rebind loopback+XFF, no cred " + p, d, "GET", p, [EVIL, XFF])
print("== K9 unmarked relay (byte forwarder, ssh -R): loopback, no forwarding header, attacker chooses Host")
show("K9", "auth none, Host localhost, JSON", none, "POST", "/tools/add", [("Host", "localhost"), J], ADD)
show(
    "K9",
    "auth none, Host = relay's public name",
    none,
    "POST",
    "/tools/add",
    [("Host", "relay.example"), J],
    ADD,
)
show(
    "K9", "auth bearer, Host localhost, no cred", bear, "POST", "/tools/add", [("Host", "localhost"), J], ADD
)
print("== K10 auth on + tunnel name in allowed_hosts: own routes")
t = app(auth_mode="bearer", bearer_token=TOK, allowed_hosts=["x.trycloudflare.com"])
T = ("Host", "x.trycloudflare.com")
show("K10", "tunnel GET /mine", t, "GET", "/mine", [T, XFF])
show("K10", "tunnel POST /mine-post", t, "POST", "/mine-post", [T, XFF])
show("K10", "tunnel GET /mine name not listed", bear, "GET", "/mine", [T, XFF])
show("K10", "tunnel GET /mine-auth", t, "GET", "/mine-auth", [T, XFF])
show(
    "K10",
    "attacker sends Host: localhost through tunnel that keeps it, name not listed",
    bear,
    "GET",
    "/mine",
    [("Host", "localhost"), XFF],
)
print("== K1 own route under /channels/")
show("K1", "auth none, LAN, cross-site", none, "POST", "/channels/mine", [EVIL, EO], server=LAN)
print("== K1 doc routes")
c = app(docs_url="/channels")
show("K1", "docs_url=/channels GET /channels/ from LAN auth none", c, "GET", "/channels/", [EVIL], server=LAN)
show("K1", "follow to /channels", c, "GET", "/channels", [EVIL], server=LAN)


REL = [("Host", "demo.example"), XFF]


def bapp(**kw):
    a = app(**kw)

    @a.post("/{bot}/ask")
    def ask(bot: str):
        RAN.append(("ask", bot))
        return {"bot": bot}

    @a.post("/{bot}/askauth", dependencies=[Depends(require_auth)])
    def ask2(bot: str):
        RAN.append(("askauth", bot))
        return {"bot": bot}

    d = pathlib.Path(tempfile.mkdtemp())
    (d / "index.html").write_text("STATIC")
    a.mount("/", StaticFiles(directory=d))
    return a


print("== K1 parameterised route / root mount reached through /channels/")
for nm, kw in (("none", {}), ("bearer", dict(auth_mode="bearer", bearer_token=TOK))):
    a = bapp(**kw)
    show("K1", nm + " relay POST /mybot/ask", a, "POST", "/mybot/ask", REL)
    show("K1", nm + " relay POST /channels/ask", a, "POST", "/channels/ask", REL)
    show(
        "K1",
        nm + " LAN  POST /channels/ask",
        a,
        "POST",
        "/channels/ask",
        [("Host", "192.168.1.20")],
        server=LAN,
    )
    show("K1", nm + " rebind/cross-site loopback POST /channels/ask", a, "POST", "/channels/ask", [EVIL, EO])
    show(
        "K1",
        nm + " LAN  POST /channels/askauth (require_auth)",
        a,
        "POST",
        "/channels/askauth",
        [("Host", "192.168.1.20")],
        server=LAN,
    )
    show("K1", nm + " relay GET /index.html", a, "GET", "/index.html", REL)
    show("K1", nm + " relay GET /channels/../index.html", a, "GET", "/channels/../index.html", REL)
print("== K14 auth switched on after build of an opt-out app")
a = app(host="0.0.0.0", allow_unauthenticated_remote=True)

a.state.settings.auth_mode = AuthMode.BEARER
a.state.settings.bearer_token = SecretStr(TOK)
show("K14", "LAN POST tool, no cred", a, "POST", "/tools/add", [("Host", "192.168.1.20"), J], ADD, server=LAN)
show("K14", "permissions", a, "GET", "/introspection/permissions", [LH])
print("== K14 dependency_overrides left in")
a = app(host="0.0.0.0", auth_mode="bearer", bearer_token=TOK)
a.dependency_overrides[require_auth] = lambda: None
show("K14", "LAN POST tool, no cred", a, "POST", "/tools/add", [("Host", "192.168.1.20"), J], ADD, server=LAN)
print("== K12 placeholder token")
a = app(auth_mode="bearer", bearer_token="<token>")
show("K12", "<token>", a, "POST", "/tools/add", [LH, J, ("Authorization", "Bearer <token>")], ADD)


class P:
    def __init__(s, x):
        s.x = x

    def load(s):
        return s.x


ev = [{"type": "ToolObservation", "args": {"pw": "SENTINEL"}}]
print("== K8 /health opened for monitoring also opens /events with raw values")
a = app(
    host="0.0.0.0",
    auth_mode="bearer",
    bearer_token=TOK,
    dashboard_requires_auth=False,
    allowed_hosts=["demo.example"],
)
a.state.event_persistence = P(ev)
show("K8", "LAN, foreign Host, no cred", a, "GET", "/events", [EVIL], server=LAN)
show("K8", "relay, listed name, no cred", a, "GET", "/events", [("Host", "demo.example"), XFF])
show("K8", "relay, unlisted name", a, "GET", "/events", [EVIL, XFF])
g = app(host="0.0.0.0", auth_mode="bearer", bearer_token=TOK)
g.state.event_persistence = P(ev)
show("K8", "control: flag at default, LAN, no cred", g, "GET", "/events", [EVIL], server=LAN)
print("== K9 advice text and what following it opens")

h = logging.StreamHandler(buf := io.StringIO())
L = logging.getLogger("cantus.serve")
L.addHandler(h)
L.setLevel(logging.WARNING)
show(
    "K9",
    "auth none, unmarked relay keeps public name",
    none,
    "POST",
    "/tools/add",
    [("Host", "demo.example"), J],
    ADD,
)
print("   log:", buf.getvalue().strip())
buf.truncate(0)
buf.seek(0)
n2 = app(allowed_hosts=["demo.example"])
show("K9", "after following it", n2, "POST", "/tools/add", [("Host", "demo.example"), J], ADD)
buf.truncate(0)
buf.seek(0)
show("K10", "auth on, tunnel, own route", bear, "GET", "/mine", [("Host", "demo.example"), XFF])
print("   log:", buf.getvalue().strip())
L.setLevel(logging.CRITICAL)
print("== K12 weak token on a 0.0.0.0 server, page rebound to the LAN IP")
w = app(host="0.0.0.0", auth_mode="bearer", bearer_token="<token>")
C = ("Authorization", "Bearer <token>")
show("K12", "LAN IP POST with page Origin", w, "POST", "/tools/add", [EVIL, EO, J, C], ADD, server=LAN)
show("K12", "loopback+XFF POST with page Origin", w, "POST", "/tools/add", [EVIL, EO, J, C, XFF], ADD)
print("== K15 attacker's names added to both lists, auth none")
for kw in (
    dict(allowed_hosts=["evil.example"]),
    dict(allowed_origins=["http://evil.example:8765"]),
    dict(allowed_hosts=["evil.example"], allowed_origins=["http://evil.example:8765"]),
):
    show("K15", str(kw), app(**kw), "POST", "/tools/add", [EVIL, EO, J], ADD)
print("== K16 no-Origin GET (image tag) reaches a student's GET route, auth on")
show("K16", "GET /mine, loopback Host, no Origin", bear, "GET", "/mine", [LH])
print("== K17 framing headers on /docs")


async def hd(a):
    out = []

    async def rc():
        return {"type": "http.request", "body": b"", "more_body": False}

    async def sd(m):
        out.append(m)

    await a(
        {
            "type": "http",
            "asgi": {"version": "3.0"},
            "http_version": "1.1",
            "method": "GET",
            "scheme": "http",
            "path": "/docs",
            "raw_path": b"/docs",
            "query_string": b"",
            "root_path": "",
            "server": ("127.0.0.1", 8765),
            "client": ("x", 1),
            "headers": [(b"host", b"127.0.0.1:8765")],
        },
        rc,
        sd,
    )
    return out[0]["status"], [k.decode() for k, _ in out[0]["headers"]]


print("  ", asyncio.run(hd(none)))
print("== K19 webhook replay (LINE)")

ch = LineWebhookChannel("s", "t")
r = Registry()
la = serve(r, channels=[ch], settings=Settings())
body = b'{"events":[{"type":"message","timestamp":1}]}'
sig = base64.b64encode(hmac.new(b"s", body, hashlib.sha256).digest()).decode()
for i in range(2):
    show(
        "K19",
        f"same signed body, time {i + 1}",
        la,
        "POST",
        "/channels/line",
        [("X-Line-Signature", sig), EVIL],
        body,
    )
print("== K13 hook written the supported way, over HTTP")
HOOK = []


def guard(*a, **k):
    HOOK.append(1)
    raise RuntimeError("blocked by the student's check")


def cat(a: int, b: int) -> int:
    "c"
    return a + b


reg = Registry()
t = tool(pre_hook=guard)(cat)
register_tool(t, registry=reg)
print("  hook attached:", t._pre_hook is guard)
s2 = serve(reg, settings=Settings(auth_mode="bearer", bearer_token=TOK))
show(
    "K13",
    "token, wrong types",
    s2,
    "POST",
    "/tools/cat",
    [LH, J, AUTH],
    json.dumps({"a": "x", "b": "y"}).encode(),
)
print("  hook calls over HTTP:", len(HOOK))
print("== K15 only allowed_hosts gains the attacker's name, auth none")
a = app(allowed_hosts=["evil.example"])
for p in ("/introspection", "/tools", "/events"):
    show("K15", "rebind GET, no Origin " + p, a, "GET", p, [EVIL])
print("== K14 what the operator sees after switching auth on late")

a = app(host="0.0.0.0", allow_unauthenticated_remote=True)
a.state.settings.auth_mode = AuthMode.BEARER
a.state.settings.bearer_token = SecretStr(TOK)

print("  ", TestClient(a, base_url="http://127.0.0.1:8765").get("/introspection/permissions").json())
print("== N2 auth on, 0.0.0.0, cross-site simple POST to own route on the LAN address")
show(
    "N2",
    "no Host/Origin match, no cred",
    app(host="0.0.0.0", auth_mode="bearer", bearer_token=TOK),
    "POST",
    "/mine-post",
    [("Host", "192.168.1.20:8765"), EO],
    server=LAN,
)
print("== K1 a parameterised route that takes a JSON body")


class Question(BaseModel):
    text: str


for name, kw in (("none", {}), ("bearer", dict(auth_mode="bearer", bearer_token=TOK))):
    a = app(**kw)

    @a.post("/{agent}/question")
    def question(agent: str, q: Question):
        RAN.append(("question", agent))
        return {"agent": agent}

    body = b'{"text":"hi"}'
    plain = ("Content-Type", "text/plain")
    show("K1", name + " cross-site text/plain", a, "POST", "/channels/question", [LH, EO, plain], body)
    show("K1", name + " rebound page, JSON", a, "POST", "/channels/question", [EVIL, EO, J], body)
