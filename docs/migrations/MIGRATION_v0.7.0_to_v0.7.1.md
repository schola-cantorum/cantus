# Migrating cantus v0.7.0 → v0.7.1

> **This patch release breaks things.** `cantus serve` now refuses requests it answered in 0.7.0:
> requests from other machines or through a tunnel without authentication, web pages on another
> origin, tool calls that are not `application/json`, and unknown `Host` names. It refuses to start
> on a public address without authentication. With authentication on, a browser can no longer open
> `/docs`. Tests that use `TestClient` with its default base URL can fail. Pins such as `~=0.7.0`,
> `>=0.7` and `cantus-agent[serve]>=0.7.0` receive this release.
>
> To stay where you are, pin the exact version, `cantus-agent==0.7.0` (with your extras:
> `pip install "cantus-agent[serve]==0.7.0"`). 0.7.0 keeps the weaknesses this release closes, which
> its [changelog entry](../../CHANGELOG.md) lists as C2, OQ-017, OQ-018 and OQ-020: a web page open
> in your browser can run your tools, a public address starts without authentication, the
> documentation routes stay open, and a client can disturb `cantus tui`. If you stay, keep the
> server on loopback and start it with `--auth-mode bearer`. When 0.7.0 tells you to install
> `cantus[...]`, install `"cantus-agent[...]==0.7.0"` instead, with the quotes: `cantus` on PyPI is
> another project.

If you only use `Agent`, tools, memory or the model providers, only [I1](#install-hints-read-differently-i1)
can affect you. If you start `cantus serve` as the quickstart shows, on loopback with
`--auth-mode bearer`, the command stays the same. Check three things: a `curl` call that sends a body
needs a JSON header ([J1](#tool-calls-must-be-applicationjson-j1)), a browser can no longer open
`/docs` ([D1](#the-documentation-routes-need-the-credential-d1)), and a web page of your own may need
to be listed ([H2](#a-web-page-must-come-from-an-allowed-origin-h2)).

## How to read this guide

Each entry is a heading ending in an ID in parentheses; the [index](#index) lists them all. S
entries are about starting the server, R about local and remote requests, H about the `Host` and
`Origin` checks, J about tool calls, M about routes and middleware you add, W about WebSockets, D
about the documentation routes, C about channels, L about the log, X about tests, I about install
hints and T about the terminal UI's Python API.

An entry with code shows five blocks: code that worked on 0.7.0, what 0.7.0 printed for it, what
0.7.1 prints for the same code, the changed code, and what 0.7.1 prints for that.
The 0.7.0 output was checked once, when this guide was written; the 0.7.1 outputs are checked by a
test. The examples need `pip install "cantus-agent[serve]==0.7.1"` and use FastAPI's `TestClient`,
so no server has to run. `<token>` and `<secret>` stand for a long random value of your own: a
server started with the literal text would accept what anyone can read on this page. The shell
commands are for bash (macOS, Linux, or Git Bash on Windows).
What each check does in full is on the
[`cantus.serve` page](https://github.com/schola-cantorum/cantus/blob/v0.7.1/docs/site/protocols/serve.md).

## Starting the server

### A public address needs authentication (S1)

`serve()`, and so `cantus serve`, raises `ValueError` when `host` is not a loopback address and
`auth_mode` is `none`. That covers `0.0.0.0`, an empty string (which binds every address) and every
name other than `localhost`, whatever the name resolves to. The CLI prints the message after
`cantus serve: error:` and exits with status 1.

If only this machine uses the server, bind `127.0.0.1`, the default. If other machines connect to it,
directly or through a tunnel, turn authentication on, as the changed code below does. A tunnel such as
`cloudflared` connects to `127.0.0.1`, so with one you need authentication
([R1](#remote-requests-need-authentication-r1)) but no public address.

**Before (code for v0.7.0):**

```python before
from cantus.config import Settings
from cantus.core.registry import Registry
from cantus.serve import serve

try:
    serve(Registry(), settings=Settings(host="0.0.0.0"))
    print("built")
except ValueError as error:
    print("ValueError:", str(error).split(", so")[0])
```

What v0.7.0 prints:

```text output
built
```

What v0.7.1 prints for the same code:

```text refused
ValueError: host '0.0.0.0' is not a loopback address and auth_mode is none
```

**After (v0.7.1):**

```python after
import secrets

from cantus.config import Settings
from cantus.core.registry import Registry
from cantus.serve import serve

token = secrets.token_urlsafe(32)  # give it to the people who may call your tools
serve(Registry(), settings=Settings(host="0.0.0.0", auth_mode="bearer", bearer_token=token))
print("built")
```

What v0.7.1 prints:

```text output
built
```

With the CLI, set a token and turn authentication on:

<!-- guide:exempt: starts a server that keeps running -->
```bash
export CANTUS_SERVE_BEARER_TOKEN=$(openssl rand -hex 32)
cantus serve --host 0.0.0.0 --auth-mode bearer --registry-import mytools.app:registry
```

The token travels in plain text over HTTP. On a network you do not trust, put a tunnel or a proxy
with TLS in front. Authentication does not stop every known problem: someone who can reach the port
can stall the server or make it hold a lot of memory without the token, perhaps through a tunnel too
(not tested), so close a tunnel when you are done with it. The
[`cantus.serve` page](https://github.com/schola-cantorum/cantus/blob/v0.7.1/docs/site/protocols/serve.md)
says more, under "Fail-fast on a missing token".

To run an open server on purpose, on a network you trust, set the opt-out:
`allow_unauthenticated_remote=True`, `CANTUS_SERVE_ALLOW_UNAUTHENTICATED_REMOTE=true` or
`--allow-unauthenticated-remote`. cantus warns about it at each start, for good reason:

- Everyone who can reach the server can run every tool. So can a web page that someone on that
  network has open, through DNS rebinding: a request that arrives on another IP address of this
  machine meets neither the `Host` nor the `Origin` check.
- A tunnel or proxy on this machine that marks its requests and keeps the public `Host` name gets
  `400 Host not allowed` until that name is in `allowed_hosts`; then anyone who knows the name can
  run every tool. One that rewrites `Host` to a loopback name is let through at once. Use
  authentication there.

### Documentation URLs must be fixed and outside `/channels/` (S2)

`serve()` raises `ValueError`, in every auth mode, when `docs_url`, `openapi_url` or `redoc_url`
starts with `/channels/` or contains `{`. Routes declared under `/channels/` skip the checks of this
release, and a documentation route has a fixed path.

**Before (code for v0.7.0):**

```python before
from cantus.config import Settings
from cantus.core.registry import Registry
from cantus.serve import serve

try:
    serve(Registry(), settings=Settings(docs_url="/channels/docs"))
    print("built")
except ValueError as error:
    print("ValueError:", str(error).split(" ")[0])
```

What v0.7.0 prints:

```text output
built
```

What v0.7.1 prints for the same code:

```text refused
ValueError: docs_url='/channels/docs'
```

**After (v0.7.1):**

```python after
from cantus.config import Settings
from cantus.core.registry import Registry
from cantus.serve import serve

serve(Registry(), settings=Settings(docs_url="/api-docs"))
print("built")
```

What v0.7.1 prints:

```text output
built
```

## Local and remote requests

### Remote requests need authentication (R1)

Every request is now local or remote. It is remote when it arrived on an address that is not
loopback, or when it carries a header that a relay adds: `Forwarded`, `X-Forwarded-For`,
`X-Real-IP`, `CF-Connecting-IP`, `Via`, `X-Forwarded-Host` or `X-Forwarded-Proto`. With `auth_mode`
`none`, a remote request gets `403 Remote access requires authentication` and no tool runs.

This stops clients on your LAN, and clients that come through a tunnel or a reverse proxy that adds
one of those headers (Cloudflare Tunnel does), or through a container's published port. A relay
that adds none of them (nginx's default `proxy_pass`, `ssh -R`) looks local, so do not count on the
refusal there. On Colab, Codespaces and other hosted notebooks, turn authentication on as well:
whether the server refuses requests from their port proxies has not been verified.

Turning authentication on opens the server to remote requests, and only the routes cantus adds ask
for the credential. A route of your own answers everyone who can reach it until you give it
`require_auth` ([M1](#the-checks-run-before-your-middleware-and-cover-routes-added-later-m1)).

**Before (code for v0.7.0):**

```python before
from fastapi.testclient import TestClient

from cantus import tool
from cantus.core.registry import Registry
from cantus.serve import serve


@tool
def echo(value: str) -> str:
    """Return the text it was given."""
    return value


client = TestClient(serve(Registry(tools=[echo])), base_url="http://127.0.0.1:8765")
answer = client.post(
    "/tools/echo", json={"value": "hi"}, headers={"X-Forwarded-For": "203.0.113.7"}
)
print(answer.status_code, answer.json().get("result") or answer.json()["detail"])
```

What v0.7.0 prints:

```text output
200 hi
```

What v0.7.1 prints for the same code:

```text refused
403 Remote access requires authentication
```

**After (v0.7.1):**

```python after
from fastapi.testclient import TestClient

from cantus import tool
from cantus.config import Settings
from cantus.core.registry import Registry
from cantus.serve import serve


@tool
def echo(value: str) -> str:
    """Return the text it was given."""
    return value


settings = Settings(auth_mode="bearer", bearer_token="<token>")
app = serve(Registry(tools=[echo]), settings=settings)
client = TestClient(app, base_url="http://127.0.0.1:8765")
answer = client.post(
    "/tools/echo",
    json={"value": "hi"},
    headers={"X-Forwarded-For": "203.0.113.7", "Authorization": "Bearer <token>"},
)
print(answer.status_code, answer.json().get("result") or answer.json()["detail"])
```

What v0.7.1 prints:

```text output
200 hi
```

### Unix sockets count as remote (R2)

<!-- guide:prose: needs a server that listens on a Unix socket -->

uvicorn reports a Unix socket as an address that is not loopback, so with `auth_mode` `none` every
request to `uvicorn --uds` gets `403 Remote access requires authentication`, whatever its `Host`.
Turn authentication on. With it on, a tool route needs the credential. A route that needs none (one
you opened with `dashboard_requires_auth=False`, for example) answers a `Host` that is not allowed
with `400 Host not allowed`, unless the request carries a valid credential, as in
[R3](#open-routes-behind-a-relay-check-the-host-name-r3). A web page behind such a socket needs its
origin in `allowed_origins` ([H2](#a-web-page-must-come-from-an-allowed-origin-h2)): a socket has no
port, so the server has no origin of its own there.

### Open routes behind a relay check the `Host` name (R3)

With authentication on, a request that a relay marked and that matches a route listing
`require_auth` still reaches it, whatever its `Host`. Any other request the relay marked, if it
arrived on loopback (to a route opened by `dashboard_requires_auth=False` or
`introspection_requires_auth=False`, a path or a method that matches nothing, such as a browser's
`OPTIONS` preflight, a WebSocket route, a route with `require_auth` attached another way) now gets
`400 Host not allowed` unless the request carries a valid credential or its `Host` is allowed. A
monitor that polls `/health` through a tunnel meets this. Send the credential, as the changed code
below does.

**Before (code for v0.7.0):**

```python before
from fastapi.testclient import TestClient

from cantus.config import Settings
from cantus.core.registry import Registry
from cantus.serve import serve

settings = Settings(
    auth_mode="bearer", bearer_token="<token>", dashboard_requires_auth=False
)
client = TestClient(serve(Registry(), settings=settings), base_url="http://127.0.0.1:8765")
relayed = {"Host": "demo.example.com", "CF-Connecting-IP": "203.0.113.7"}
answer = client.get("/health", headers=relayed)
print(answer.status_code, answer.json().get("status") or answer.json()["detail"])
```

What v0.7.0 prints:

```text output
200 ok
```

What v0.7.1 prints for the same code:

```text refused
400 Host not allowed
```

**After (v0.7.1):**

```python after
from fastapi.testclient import TestClient

from cantus.config import Settings
from cantus.core.registry import Registry
from cantus.serve import serve

settings = Settings(
    auth_mode="bearer", bearer_token="<token>", dashboard_requires_auth=False
)
client = TestClient(serve(Registry(), settings=settings), base_url="http://127.0.0.1:8765")
relayed = {"Host": "demo.example.com", "CF-Connecting-IP": "203.0.113.7"}
credential = {"Authorization": "Bearer <token>"}
answer = client.get("/health", headers={**relayed, **credential})
print(answer.status_code, answer.json().get("status") or answer.json()["detail"])
```

What v0.7.1 prints:

```text output
200 ok
```

If the monitor cannot send a header, add the relay's public name to `allowed_hosts`. That opens every
route that needs no credential to anyone who knows the name: with `dashboard_requires_auth=False`
these are `/health`, `/tools` with its v0.6 alias, and `/events`, which returns recorded events if you
attached a persistence layer. Routes of your own without `require_auth` are opened too.

## The `Host` and `Origin` checks

### A local request must name the server by an allowed host (H1)

A local request needs exactly one `Host` header that names `localhost`, a loopback IP address
(`127.0.0.1`, `[::1]`) or an entry of the new setting `allowed_hosts`; the port does not matter.
Anything else gets `400 Host not allowed`. If you mapped a name of your own to this machine, list it
in `allowed_hosts` (`CANTUS_SERVE_ALLOWED_HOSTS='["dev.local"]'`), and map it in your own hosts file:
anyone on the network can answer for a `.local` name. A request that arrives on another
IP address of the machine is remote and skips this check.

**Before (code for v0.7.0):**

```python before
from fastapi.testclient import TestClient

from cantus import tool
from cantus.core.registry import Registry
from cantus.serve import serve


@tool
def echo(value: str) -> str:
    """Return the text it was given."""
    return value


client = TestClient(serve(Registry(tools=[echo])), base_url="http://127.0.0.1:8765")
answer = client.post("/tools/echo", json={"value": "hi"}, headers={"Host": "dev.local:8765"})
print(answer.status_code, answer.json().get("result") or answer.json()["detail"])
```

What v0.7.0 prints:

```text output
200 hi
```

What v0.7.1 prints for the same code:

```text refused
400 Host not allowed
```

**After (v0.7.1):**

```python after
from fastapi.testclient import TestClient

from cantus import tool
from cantus.config import Settings
from cantus.core.registry import Registry
from cantus.serve import serve


@tool
def echo(value: str) -> str:
    """Return the text it was given."""
    return value


settings = Settings(allowed_hosts=["dev.local"])
app = serve(Registry(tools=[echo]), settings=settings)
client = TestClient(app, base_url="http://127.0.0.1:8765")
answer = client.post("/tools/echo", json={"value": "hi"}, headers={"Host": "dev.local:8765"})
print(answer.status_code, answer.json().get("result") or answer.json()["detail"])
```

What v0.7.1 prints:

```text output
200 hi
```

These spellings of the local machine are refused too: `0.0.0.0` (the address uvicorn prints for
`--host 0.0.0.0`; open `http://127.0.0.1:8765` instead), `foo.localhost`, `127.1`, `localhost.` with
a trailing dot, and an IPv6 address without brackets. The first three can be put in `allowed_hosts`.
A name with a trailing dot cannot: leave the dot out. Write an IPv6 address with brackets,
`http://[::1]:8765`.

### A web page must come from an allowed origin (H2)

A request that carries an `Origin` header, which browsers add, must come from the server's own
origin (`http://localhost:<port>`, `http://127.0.0.1:<port>` or `http://[::1]:<port>`, with the port
the request arrived on) or from an entry of the new setting `allowed_origins`. Anything else gets
`403 Origin not allowed`, and a valid credential does not change that. Clients that send no `Origin`
(`curl`, Python) are not affected. A request that arrives on another IP address of the machine, as
on a server bound to `0.0.0.0`, skips this check: only authentication protects the server there.

These pages stop working until you list their origin: a page on another local port (a front-end dev
server, a notebook), the server's own pages through a port forwarded to another port, over TLS, or
under an `allowed_hosts` name, and a page opened through a tunnel. A page opened from a file
(`file://`) cannot be listed: serve it over HTTP. Neither can a browser extension: use a page of your
own.

**Before (code for v0.7.0):**

```python before
from fastapi.testclient import TestClient

from cantus import tool
from cantus.core.registry import Registry
from cantus.serve import serve


@tool
def echo(value: str) -> str:
    """Return the text it was given."""
    return value


client = TestClient(serve(Registry(tools=[echo])), base_url="http://127.0.0.1:8765")
answer = client.post(
    "/tools/echo", json={"value": "hi"}, headers={"Origin": "http://localhost:5173"}
)
print(answer.status_code, answer.json().get("result") or answer.json()["detail"])
```

What v0.7.0 prints:

```text output
200 hi
```

What v0.7.1 prints for the same code:

```text refused
403 Origin not allowed
```

**After (v0.7.1):**

```python after
from fastapi.testclient import TestClient

from cantus import tool
from cantus.config import Settings
from cantus.core.registry import Registry
from cantus.serve import serve


@tool
def echo(value: str) -> str:
    """Return the text it was given."""
    return value


settings = Settings(allowed_origins=["http://localhost:5173"])
app = serve(Registry(tools=[echo]), settings=settings)
client = TestClient(app, base_url="http://127.0.0.1:8765")
answer = client.post(
    "/tools/echo", json={"value": "hi"}, headers={"Origin": "http://localhost:5173"}
)
print(answer.status_code, answer.json().get("result") or answer.json()["detail"])
```

What v0.7.1 prints:

```text output
200 hi
```

List only the origin of a page you wrote and serve yourself. Never list a shared domain, a hosted
notebook's domain or a port proxy's: every page there, from anyone, would be let through. Remove a
tunnel's origin when the tunnel is gone. The server adds no CORS headers: a page
on another origin also needs CORS middleware of your own, as before ([M2](#corsmiddleware-origins-go-in-allowed_origins-too-m2)).

## Tool calls

### Tool calls must be `application/json` (J1)

A `POST` under `/tools/`, or under the v0.6 path `/skills/`, needs exactly one `Content-Type` header
whose type is `application/json`. Anything else gets `415 Content-Type must be application/json` and
no tool runs.

**Before (code for v0.7.0):**

```python before
from fastapi.testclient import TestClient

from cantus import tool
from cantus.core.registry import Registry
from cantus.serve import serve


@tool
def echo(value: str) -> str:
    """Return the text it was given."""
    return value


client = TestClient(serve(Registry(tools=[echo])), base_url="http://127.0.0.1:8765")
answer = client.post(
    "/tools/echo",
    content='{"value": "hi"}',
    headers={"Content-Type": "application/x-www-form-urlencoded"},  # what `curl -d` sends
)
print(answer.status_code, answer.json().get("result") or answer.json()["detail"])
```

What v0.7.0 prints:

```text output
200 hi
```

What v0.7.1 prints for the same code:

```text refused
415 Content-Type must be application/json
```

**After (v0.7.1):**

```python after
from fastapi.testclient import TestClient

from cantus import tool
from cantus.core.registry import Registry
from cantus.serve import serve


@tool
def echo(value: str) -> str:
    """Return the text it was given."""
    return value


client = TestClient(serve(Registry(tools=[echo])), base_url="http://127.0.0.1:8765")
answer = client.post(
    "/tools/echo",
    content='{"value": "hi"}',
    headers={"Content-Type": "application/json"},  # `json={"value": "hi"}` does the same
)
print(answer.status_code, answer.json().get("result") or answer.json()["detail"])
```

What v0.7.1 prints:

```text output
200 hi
```

With `curl`, add the header `Content-Type: application/json`. If the server runs with
`--auth-mode bearer`, as in the quickstart, the call also needs
`-H "Authorization: Bearer $CANTUS_SERVE_BEARER_TOKEN"`, as before:

<!-- guide:exempt: needs the running server of your own registry -->
```bash
curl http://127.0.0.1:8765/tools/echo \
  -H "Content-Type: application/json" \
  -d '{"value": "hi"}'
```

- Call a tool without arguments with the body `{}`. A `POST` with no body and no `Content-Type` now
  gets `415`; it was a `500`.
- A `POST` route of your own under `/tools/` or `/skills/` takes JSON only as well. Move a route that
  takes a form or a file to another path outside `/channels/`, and give it `require_auth`.
- The check runs before authentication: with a wrong body type and no credential, the answer is
  `415`, not `401`. A client that looks for `401` to ask for a token has to send JSON first.

## Routes and middleware of your own

### The checks run before your middleware and cover routes added later (M1)

<!-- guide:prose: states an order and a duty, there is no old call to replace -->

The checks run before any middleware you add with `app.add_middleware`, so your middleware (a
request log, a counter, a rate limit) never sees a refused request; the refusals are in the server
log ([L1](#refused-requests-are-logged-l1)). They also cover the routes you add after `serve()`
returns, and a route such as `/{agent}/run` when it answers under `/channels/`. Only routes declared
under `/channels/` are not checked.

The checks do not ask for the credential; the routes do. With authentication on, a route of your own
without `require_auth` can be called by anyone who can reach the server: add
`dependencies=[Depends(require_auth)]` to it, with `require_auth` from `cantus.serve`. Do not let a
`GET` route change anything or run a tool: a web page can send a `GET` without an `Origin`, so no
check stops it.

### `CORSMiddleware` origins go in `allowed_origins` too (M2)

If you added `CORSMiddleware` so that a page on another origin can call your tools, that page now
gets `403 Origin not allowed`, for the preflight and for the call, because the check runs first. Put
the same origins in `allowed_origins`.

`allowed_origins` does not accept `*`. If your middleware says `allow_origins=["*"]`, replace it in
both places by the origins you use: on a server that other machines can reach, `*` lets every web
page read the answers and, without authentication, run your tools. If the page calls the server
through a tunnel or proxy, put the public name in `allowed_hosts` too, because a preflight carries
no credential. That also opens every route without `require_auth` to anyone who knows the name
([R3](#open-routes-behind-a-relay-check-the-host-name-r3)).

**Before (code for v0.7.0):**

```python before
from fastapi.testclient import TestClient
from starlette.middleware.cors import CORSMiddleware

from cantus import tool
from cantus.core.registry import Registry
from cantus.serve import serve


@tool
def echo(value: str) -> str:
    """Return the text it was given."""
    return value


app = serve(Registry(tools=[echo]))
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173"],
    allow_methods=["*"],
    allow_headers=["*"],
)
client = TestClient(app, base_url="http://127.0.0.1:8765")
answer = client.post(
    "/tools/echo", json={"value": "hi"}, headers={"Origin": "http://localhost:5173"}
)
print(answer.status_code, answer.json().get("result") or answer.json()["detail"])
```

What v0.7.0 prints:

```text output
200 hi
```

What v0.7.1 prints for the same code:

```text refused
403 Origin not allowed
```

**After (v0.7.1):**

```python after
from fastapi.testclient import TestClient
from starlette.middleware.cors import CORSMiddleware

from cantus import tool
from cantus.config import Settings
from cantus.core.registry import Registry
from cantus.serve import serve


@tool
def echo(value: str) -> str:
    """Return the text it was given."""
    return value


app = serve(Registry(tools=[echo]), settings=Settings(allowed_origins=["http://localhost:5173"]))
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173"],
    allow_methods=["*"],
    allow_headers=["*"],
)
client = TestClient(app, base_url="http://127.0.0.1:8765")
answer = client.post(
    "/tools/echo", json={"value": "hi"}, headers={"Origin": "http://localhost:5173"}
)
print(answer.status_code, answer.json().get("result") or answer.json()["detail"])
```

What v0.7.1 prints:

```text output
200 hi
```

### WebSocket handshakes are checked (W1)

A WebSocket route of your own gets the same checks as an HTTP route. A refused handshake is answered
with `403`, or `400` for the `Host` check. An ASGI server without the WebSocket denial-response
extension closes the connection with code `1008` instead. The way out is the one for the check that
refused it: authentication for a remote client, `allowed_hosts` for a name, `allowed_origins` for a
page. `require_auth` cannot serve a WebSocket route: check a credential in the route yourself, or
anyone who can reach a server with authentication on can connect.

**Before (code for v0.7.0):**

```python before
from fastapi.testclient import TestClient
from starlette.testclient import WebSocketDenialResponse
from starlette.websockets import WebSocket

from cantus.core.registry import Registry
from cantus.serve import serve

app = serve(Registry())


@app.websocket("/ws")
async def greet(socket: WebSocket) -> None:
    await socket.accept()
    await socket.send_text("hello")
    await socket.close()


client = TestClient(app)
page = {"Origin": "http://localhost:5173"}
try:
    with client.websocket_connect("ws://127.0.0.1:8765/ws", headers=page) as connection:
        print(connection.receive_text())
except WebSocketDenialResponse as refused:
    print(refused.status_code, refused.json()["detail"])
```

What v0.7.0 prints:

```text output
hello
```

What v0.7.1 prints for the same code:

```text refused
403 Origin not allowed
```

**After (v0.7.1):**

```python after
from fastapi.testclient import TestClient
from starlette.testclient import WebSocketDenialResponse
from starlette.websockets import WebSocket

from cantus.config import Settings
from cantus.core.registry import Registry
from cantus.serve import serve

app = serve(Registry(), settings=Settings(allowed_origins=["http://localhost:5173"]))


@app.websocket("/ws")
async def greet(socket: WebSocket) -> None:
    await socket.accept()
    await socket.send_text("hello")
    await socket.close()


client = TestClient(app)
page = {"Origin": "http://localhost:5173"}
try:
    with client.websocket_connect("ws://127.0.0.1:8765/ws", headers=page) as connection:
        print(connection.receive_text())
except WebSocketDenialResponse as refused:
    print(refused.status_code, refused.json()["detail"])
```

What v0.7.1 prints:

```text output
hello
```

### The documentation routes need the credential (D1)

With `auth_mode` `bearer` or `api-key`, `/docs`, `/openapi.json`, `/redoc` and
`/docs/oauth2-redirect` (or the paths you moved them to) answer `401` without a valid credential,
whatever `dashboard_requires_auth` and `introspection_requires_auth` are. A browser does not send the
credential, so it can no longer open `/docs` on such a server. Read the schema with the credential:

**Before (code for v0.7.0):**

```python before
from fastapi.testclient import TestClient

from cantus import tool
from cantus.config import Settings
from cantus.core.registry import Registry
from cantus.serve import serve


@tool
def echo(value: str) -> str:
    """Return the text it was given."""
    return value


settings = Settings(auth_mode="bearer", bearer_token="<token>")
app = serve(Registry(tools=[echo]), settings=settings)
client = TestClient(app, base_url="http://127.0.0.1:8765")
answer = client.get("/openapi.json")
print(answer.status_code, answer.json().get("detail") or sorted(answer.json()["paths"])[-1])
```

What v0.7.0 prints:

```text output
200 /tools/echo
```

What v0.7.1 prints for the same code:

```text refused
401 Authentication required
```

**After (v0.7.1):**

```python after
from fastapi.testclient import TestClient

from cantus import tool
from cantus.config import Settings
from cantus.core.registry import Registry
from cantus.serve import serve


@tool
def echo(value: str) -> str:
    """Return the text it was given."""
    return value


settings = Settings(auth_mode="bearer", bearer_token="<token>")
app = serve(Registry(tools=[echo]), settings=settings)
client = TestClient(app, base_url="http://127.0.0.1:8765")
answer = client.get("/openapi.json", headers={"Authorization": "Bearer <token>"})
print(answer.status_code, answer.json().get("detail") or sorted(answer.json()["paths"])[-1])
```

What v0.7.1 prints:

```text output
200 /tools/echo
```

With `curl`, add `-H "Authorization: Bearer $CANTUS_SERVE_BEARER_TOKEN"`, or with `api-key`
`-H "X-API-Key: $CANTUS_SERVE_API_KEY"`.

The Swagger UI works in a browser only with `auth_mode` `none`. Use that for a short look at your
tools, on loopback, on a computer only you use and with no tunnel or proxy in front, and turn
authentication on again afterwards.

### Custom webhook channels belong under `/channels/` (C1)

The checks skip the routes declared under `/channels/`, where the channels cantus ships mount,
because each verifies its platform's signature or secret. A `WebhookChannel` you wrote that mounts
somewhere else is now checked like any other route, so a platform's request through a tunnel is
refused. Mount it under `/channels/`, change the webhook URL you registered at the platform to the
exact URL that the new route answers (one that needs a redirect to get there, because a trailing
slash is missing or extra, can be refused), and verify every request in the channel, as `handle`
does here: nothing else does there. Declare the route as below; "A channel of your own",
under "Local and remote requests" on the
[`cantus.serve` page](https://github.com/schola-cantorum/cantus/blob/v0.7.1/docs/site/protocols/serve.md)
names routes that are checked even under `/channels/`.

**Before (code for v0.7.0):**

```python before
import hmac

from fastapi import HTTPException, Request
from fastapi.testclient import TestClient

from cantus.core.registry import Registry
from cantus.serve import serve


class DemoChannel:
    def receive(self) -> dict:
        return {}

    def send(self, message: dict) -> None:
        pass

    def mount(self, app) -> None:
        app.add_api_route("/hooks/demo", self.handle, methods=["POST"])

    async def handle(self, request: Request) -> dict:
        sent = request.headers.get("X-Demo-Secret", "")
        if not hmac.compare_digest(sent.encode(), b"<secret>"):
            raise HTTPException(status_code=401, detail="wrong secret")
        return {"detail": "received"}


client = TestClient(serve(Registry(), channels=[DemoChannel()]), base_url="http://127.0.0.1:8765")
platform = {"X-Forwarded-For": "203.0.113.7", "X-Demo-Secret": "<secret>"}
answer = client.post("/hooks/demo", headers=platform)
print(answer.status_code, answer.json()["detail"])
```

What v0.7.0 prints:

```text output
200 received
```

What v0.7.1 prints for the same code:

```text refused
403 Remote access requires authentication
```

**After (v0.7.1):**

```python after
import hmac

from fastapi import HTTPException, Request
from fastapi.testclient import TestClient

from cantus.core.registry import Registry
from cantus.serve import serve


class DemoChannel:
    def receive(self) -> dict:
        return {}

    def send(self, message: dict) -> None:
        pass

    def mount(self, app) -> None:
        app.add_api_route("/channels/demo", self.handle, methods=["POST"])

    async def handle(self, request: Request) -> dict:
        sent = request.headers.get("X-Demo-Secret", "")
        if not hmac.compare_digest(sent.encode(), b"<secret>"):
            raise HTTPException(status_code=401, detail="wrong secret")
        return {"detail": "received"}


client = TestClient(serve(Registry(), channels=[DemoChannel()]), base_url="http://127.0.0.1:8765")
platform = {"X-Forwarded-For": "203.0.113.7", "X-Demo-Secret": "<secret>"}
answer = client.post("/channels/demo", headers=platform)
print(answer.status_code, answer.json()["detail"])
```

What v0.7.1 prints:

```text output
200 received
```

### Refused requests are logged (L1)

<!-- guide:prose: nothing stops working, so there is no code to change -->

Each refusal writes one `WARNING` record to the `cantus.serve` logger. It starts with
`refused remote:`, `refused host:`, `refused origin:` or `refused media-type:`, followed by the
method, the path in quotes and the values that decided. The values come from the request, so an
attacker can choose them, and the records are not rate-limited: if you alert on warnings, or store
the log somewhere that charges by size, add a rule for these. With the opt-out of
[S1](#a-public-address-needs-authentication-s1), `serve()` writes one `WARNING` there too; under
`cantus serve` that text goes to stderr instead.

## Tests

### Test clients need a loopback base URL (X1)

`TestClient`'s default base URL is `http://testserver`, which is not a loopback address, so its
requests count as remote: with `auth_mode` `none` they get
`403 Remote access requires authentication`, and with the opt-out `400 Host not allowed`. Use
`localhost` or a loopback IP address. The same
holds for `httpx.ASGITransport`, where the base URL's host decides in the same way.

**Before (code for v0.7.0):**

```python before
from fastapi.testclient import TestClient

from cantus import tool
from cantus.core.registry import Registry
from cantus.serve import serve


@tool
def echo(value: str) -> str:
    """Return the text it was given."""
    return value


client = TestClient(serve(Registry(tools=[echo])))
answer = client.post("/tools/echo", json={"value": "hi"})
print(answer.status_code, answer.json().get("result") or answer.json()["detail"])
```

What v0.7.0 prints:

```text output
200 hi
```

What v0.7.1 prints for the same code:

```text refused
403 Remote access requires authentication
```

**After (v0.7.1):**

```python after
from fastapi.testclient import TestClient

from cantus import tool
from cantus.core.registry import Registry
from cantus.serve import serve


@tool
def echo(value: str) -> str:
    """Return the text it was given."""
    return value


client = TestClient(serve(Registry(tools=[echo])), base_url="http://127.0.0.1:8765")
answer = client.post("/tools/echo", json={"value": "hi"})
print(answer.status_code, answer.json().get("result") or answer.json()["detail"])
```

What v0.7.1 prints:

```text output
200 hi
```

- Never use an `allowed_hosts` name as the base URL: that makes the request remote. Keep the
  loopback base URL and send the name as a header, `headers={"Host": "dev.local"}`.
- `client.websocket_connect("/ws")` ignores the base URL and connects to `testserver`. Give it the
  full address: `client.websocket_connect("ws://127.0.0.1:8765/ws")`.
- A test that sends an `Origin` for the server's own page uses the port of the base URL.
- With authentication on, a test on `testserver` still reaches the tool routes with a credential,
  but without one gets `400 Host not allowed` from a route that needs none.

## Install hints and the terminal UI

### Install hints read differently (I1)

<!-- guide:prose: the texts appear only when an extra is missing -->

Every message that cantus itself prints about a missing extra now names the package you install and
quotes it, with the command for a uv environment. The `openai`, `anthropic`, `google`, `groq` and
`nvidia` providers have no such message, as before: without the SDK, the first call fails with
Python's own import error.

```text
pip install "cantus-agent[serve]" (in a uv environment: uv pip install "cantus-agent[serve]")
```

No message contains `pip install cantus[serve]` any more; that names another package. `cantus serve`
and `cantus tui` print `cantus serve: error: the serve extra is not installed. Run: …` and
`cantus tui: error: the tui extra is not installed. Run: …`. Code or tests that match the old text
have to change; the exception types are the same.

### `FetchResult` has a `status`, and `error` says more (T1)

<!-- guide:prose: needs a client connected to a running server -->

This entry and the three below concern code that imports from `cantus.tui`. The options of the
`cantus tui` command are the same, but the server it reads follows the entries above. If you had to
turn authentication on, add `--auth-mode bearer` and set `CANTUS_SERVE_BEARER_TOKEN`, or
`--auth-mode api-key` and `CANTUS_SERVE_API_KEY`; a LAN address or a tunnel URL then works as before
(a tunnel that keeps its public name in `Host` and does not mark its requests also needs that name
in `allowed_hosts`). On the server's own machine use `127.0.0.1` in `--url`, not `0.0.0.0`; a name
of your own has to be in `allowed_hosts`. Do not write `localhost` when you send a credential:
another program listening on `[::1]` at the same port can receive it. With an `http://` URL, a proxy
set in your environment or system settings can receive it as well; the
[TUI page](../site/tui.md#the-three-authentication-modes) says how to prevent that.

- `FetchResult.error` is now `HTTP 401: Authentication required` where it was `HTTP 401`: the
  answer's `detail` follows the status. An answer that is not JSON gives `invalid JSON` without the
  parser's message, and a run id that cannot be in a URL gives `invalid run id`. More values may
  follow, so do not compare the text. Read the new field `status`, the HTTP status or `None` when
  there was no answer.
- `status` takes part in equality: `result == FetchResult(ok=True, data={})` is now `False` for a
  fetched result, whose `status` is `200`. Compare `result.ok` and `result.data`.

### Text helpers and panes hold plain, escaped text (T2)

<!-- guide:prose: the calls stay the same, only what the text means changes -->

`short_id()`, `format_step()`, `format_replay()`, `format_inspector_header()` and
`format_dataflow()` in `cantus.tui.widgets`, and the `.body` of the text panes, now hold the text
shown on screen: control and format characters from the server are written as `\x1b` or `\u202e`.
The text is no Textual markup. Display it with `textual.content.Content(text)` or `rich.text.Text(text)`,
do not pass it on as markup, and do not compare it with raw values from the server.

### Tables hold `Text` cells and have no row keys (T3)

<!-- guide:prose: needs a running Textual application -->

`SessionsPane`, `ToolsPane` and `QueuePane` are `DataTable[Text]` (they were `DataTable[str]`): read
a cell with `cell.plain`. The rows of `SessionsPane` no longer use the run id as their key, because a
server can send the same one twice, so `get_row(run_id)` fails. For the selected session use
`current_run_id()` or `current_session()`; to find one by its id, search the list you passed to
`update_sessions()`, whose order the rows keep.

### `update_health(reachable=...)` means "something answered" (T4)

<!-- guide:prose: matters only to code that drives the pane itself -->

If you call `HealthPane.update_health()` yourself, `reachable` is now true when the server answered
at least one of the two endpoints, whatever the status. In 0.7.0 the TUI passed true only when both
succeeded. Pass the new optional arguments `snapshot_problem` and `health_problem` to show why one of
them gave no data.

## Index

- [S1](#a-public-address-needs-authentication-s1): A public address needs authentication
- [S2](#documentation-urls-must-be-fixed-and-outside-channels-s2): Documentation URLs must be fixed and outside `/channels/`
- [R1](#remote-requests-need-authentication-r1): Remote requests need authentication
- [R2](#unix-sockets-count-as-remote-r2): Unix sockets count as remote
- [R3](#open-routes-behind-a-relay-check-the-host-name-r3): Open routes behind a relay check the `Host` name
- [H1](#a-local-request-must-name-the-server-by-an-allowed-host-h1): A local request must name the server by an allowed host
- [H2](#a-web-page-must-come-from-an-allowed-origin-h2): A web page must come from an allowed origin
- [J1](#tool-calls-must-be-applicationjson-j1): Tool calls must be `application/json`
- [M1](#the-checks-run-before-your-middleware-and-cover-routes-added-later-m1): The checks run before your middleware and cover routes added later
- [M2](#corsmiddleware-origins-go-in-allowed_origins-too-m2): `CORSMiddleware` origins go in `allowed_origins` too
- [W1](#websocket-handshakes-are-checked-w1): WebSocket handshakes are checked
- [D1](#the-documentation-routes-need-the-credential-d1): The documentation routes need the credential
- [C1](#custom-webhook-channels-belong-under-channels-c1): Custom webhook channels belong under `/channels/`
- [L1](#refused-requests-are-logged-l1): Refused requests are logged
- [X1](#test-clients-need-a-loopback-base-url-x1): Test clients need a loopback base URL
- [I1](#install-hints-read-differently-i1): Install hints read differently
- [T1](#fetchresult-has-a-status-and-error-says-more-t1): `FetchResult` has a `status`, and `error` says more
- [T2](#text-helpers-and-panes-hold-plain-escaped-text-t2): Text helpers and panes hold plain, escaped text
- [T3](#tables-hold-text-cells-and-have-no-row-keys-t3): Tables hold `Text` cells and have no row keys
- [T4](#update_healthreachable-means-something-answered-t4): `update_health(reachable=...)` means "something answered"
