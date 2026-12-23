# Migrating cantus v0.7.0 → v0.7.1

> **This patch release breaks things.** `cantus serve` now refuses requests it answered in 0.7.0:
> requests from other machines or through a tunnel without authentication, web pages on another
> origin, tool calls that are not `application/json`, and unknown `Host` names. It also refuses to
> start on a public address without authentication. Pins such as `~=0.7.0`, `>=0.7` and
> `cantus-agent[serve]>=0.7.0` receive this release. To stay where you are, pin the exact version:
> `pip install "cantus-agent==0.7.0"`. 0.7.0 keeps the weaknesses this release closes, which its
> [changelog entry](../../CHANGELOG.md) lists as C2, OQ-017, OQ-018 and OQ-020: a web page open in
> your browser can run your tools, a public address starts without authentication, the
> documentation routes stay open, and a client can disturb `cantus tui`.

If you only use `Agent`, tools, memory or the model providers, only [I1](#install-hints-read-differently-i1)
can affect you. If you run `cantus serve` as the quickstart shows (loopback, `--auth-mode bearer`,
`curl` with a JSON header), nothing you type changes.

## How to read this guide

Each entry is a heading ending in an ID in parentheses; the [index](#index) lists them all. S
entries are about starting the server, R about local and remote requests, H about the `Host` and
`Origin` checks, J about tool calls, M about routes and middleware you add, W about WebSockets, D
about the documentation routes, C about channels, L about the log, X about tests, I about install
hints and T about the terminal UI's Python API.

An entry with code shows five blocks: code that worked on 0.7.0 (`before`), what 0.7.0 printed for
it, what 0.7.1 prints for the same code, the changed code (`after`), and what 0.7.1 prints for that.
The 0.7.0 output was checked once, when this guide was written; the 0.7.1 outputs are checked by a
test. The examples need `pip install "cantus-agent[serve]==0.7.1"` and use FastAPI's `TestClient`,
so no server has to run. The shell commands are for bash (macOS, Linux, or Git Bash on Windows).
What each check does in full is on the
[`cantus.serve` page](https://github.com/schola-cantorum/cantus/blob/main/docs/site/protocols/serve.md).

## Starting the server

### A public address needs authentication (S1)

`serve()`, and so `cantus serve`, raises `ValueError` when `host` is not a loopback address and
`auth_mode` is `none`. That covers `0.0.0.0`, an empty string (which binds every address) and every
name other than `localhost`, whatever the name resolves to. The CLI prints the message after
`cantus serve: error:` and exits with status 1.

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

```text output
built
```

```text refused
ValueError: host '0.0.0.0' is not a loopback address and auth_mode is none
```

```python after
from cantus.config import Settings
from cantus.core.registry import Registry
from cantus.serve import serve

serve(
    Registry(),
    settings=Settings(host="0.0.0.0", auth_mode="bearer", bearer_token="<token>"),
)
print("built")
```

```text output
built
```

With the CLI, set a token and turn authentication on:

<!-- guide:exempt: starts a server that keeps running -->
```bash
export CANTUS_SERVE_BEARER_TOKEN=$(openssl rand -hex 32)
cantus serve --host 0.0.0.0 --auth-mode bearer --registry-import mytools.app:registry
```

To run an open server on purpose, on a network you trust, set the opt-out:
`allow_unauthenticated_remote=True`, `CANTUS_SERVE_ALLOW_UNAUTHENTICATED_REMOTE=true` or
`--allow-unauthenticated-remote`. Everyone who can reach the server can then run every tool, and
cantus warns about it at each start. The opt-out also lets the requests of [R1](#remote-requests-need-authentication-r1)
through; it does not switch off the other checks.

### Documentation URLs must be fixed and outside `/channels/` (S2)

`serve()` raises `ValueError`, in every auth mode, when `docs_url`, `openapi_url` or `redoc_url`
starts with `/channels/` or contains `{`. Paths under `/channels/` skip the checks of this release.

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

```text output
built
```

```text refused
ValueError: docs_url='/channels/docs'
```

```python after
from cantus.config import Settings
from cantus.core.registry import Registry
from cantus.serve import serve

serve(Registry(), settings=Settings(docs_url="/api-docs"))
print("built")
```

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

```text output
200 hi
```

```text refused
403 Remote access requires authentication
```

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

```text output
200 hi
```

### Unix sockets count as remote (R2)

<!-- guide:prose: needs a server that listens on a Unix socket -->

uvicorn reports a Unix socket as an address that is not loopback, so with `auth_mode` `none` every
request to `uvicorn --uds` gets `403 Remote access requires authentication`, whatever its `Host`.
Turn authentication on. With it on, a tool route needs the credential and nothing else changes; a
route that needs none (one you opened with `dashboard_requires_auth=False`, for example) answers a
`Host` that is not allowed with `400 Host not allowed`, as in [R3](#open-routes-behind-a-relay-check-the-host-name-r3).

### Open routes behind a relay check the `Host` name (R3)

With authentication on, a request that a relay marked still reaches every route that lists
`require_auth`, whatever its `Host`. A route without it (opened by `dashboard_requires_auth=False`
or `introspection_requires_auth=False`, a path that matches nothing, a WebSocket route, a route with
`require_auth` attached another way) now answers `400 Host not allowed` unless the request carries a
valid credential or its `Host` is allowed. A monitor that polls `/health` through a tunnel meets
this. Send the credential, or add the relay's public name to `allowed_hosts`.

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

```text output
200 ok
```

```text refused
400 Host not allowed
```

```python after
from fastapi.testclient import TestClient

from cantus.config import Settings
from cantus.core.registry import Registry
from cantus.serve import serve

settings = Settings(
    auth_mode="bearer",
    bearer_token="<token>",
    dashboard_requires_auth=False,
    allowed_hosts=["demo.example.com"],
)
client = TestClient(serve(Registry(), settings=settings), base_url="http://127.0.0.1:8765")
relayed = {"Host": "demo.example.com", "CF-Connecting-IP": "203.0.113.7"}
answer = client.get("/health", headers=relayed)
print(answer.status_code, answer.json().get("status") or answer.json()["detail"])
```

```text output
200 ok
```

## The `Host` and `Origin` checks

### A local request must name the server by an allowed host (H1)

A local request needs exactly one `Host` header that names `localhost`, a loopback IP address
(`127.0.0.1`, `[::1]`) or an entry of the new setting `allowed_hosts`; the port does not matter.
Anything else gets `400 Host not allowed`. If you mapped a name of your own to this machine, list it
in `allowed_hosts` (`CANTUS_SERVE_ALLOWED_HOSTS='["dev.local"]'`).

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

```text output
200 hi
```

```text refused
400 Host not allowed
```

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

```text output
200 hi
```

These spellings of the local machine are refused too: `0.0.0.0` (the address uvicorn prints for
`--host 0.0.0.0`; open `http://127.0.0.1:8765` instead), `foo.localhost`, `127.1`, `localhost.` with
a trailing dot, and an IPv6 address without brackets. The first three can be put in `allowed_hosts`;
a name with a trailing dot cannot.

### A web page must come from an allowed origin (H2)

A request that carries an `Origin` header, which browsers add, must come from the server's own
origin (`http://localhost:<port>` or `http://127.0.0.1:<port>`, with the port the request arrived
on) or from an entry of the new setting `allowed_origins`. Anything else gets
`403 Origin not allowed`, and a valid credential does not change that. Clients that send no `Origin`
(`curl`, Python) are not affected.

These pages stop working until you list their origin: a page on another local port (a front-end dev
server, a notebook), the server's own pages through a port forwarded to another port, over TLS, or
under an `allowed_hosts` name, and a page opened through a tunnel. A page opened from a file
(`file://`) or a browser extension cannot be listed: serve the page over HTTP.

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

```text output
200 hi
```

```text refused
403 Origin not allowed
```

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

```text output
200 hi
```

List only the origin of a page you wrote and serve yourself. The server adds no CORS headers: a page
on another origin also needs CORS middleware of your own, as before ([M2](#corsmiddleware-origins-go-in-allowed_origins-too-m2)).

## Tool calls

### Tool calls must be `application/json` (J1)

A `POST` under `/tools/`, or under the v0.6 path `/skills/`, needs exactly one `Content-Type` header
whose type is `application/json`. Anything else gets `415 Content-Type must be application/json` and
no tool runs.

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

```text output
200 hi
```

```text refused
415 Content-Type must be application/json
```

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

```text output
200 hi
```

With `curl`, add the header `Content-Type: application/json`:

<!-- guide:exempt: needs the running server of your own registry -->
```bash
curl http://127.0.0.1:8765/tools/echo \
  -H "Content-Type: application/json" \
  -d '{"value": "hi"}'
```

- Call a tool without arguments with the body `{}`. A `POST` with no body and no `Content-Type` now
  gets `415`; it was a `500`.
- A `POST` route of your own under `/tools/` or `/skills/` takes JSON only as well. Move a route that
  takes a form or a file to another path.
- The check runs before authentication: with a wrong body type and no credential, the answer is
  `415`, not `401`. A client that looks for `401` to ask for a token has to send JSON first.

## Routes and middleware of your own

### The checks run before your middleware and cover routes added later (M1)

<!-- guide:prose: describes an order, each check has its own entry with code -->

The checks run before any middleware you add with `app.add_middleware`, so your middleware (a
request log, a counter, a rate limit) never sees a refused request; the refusals are in the server
log ([L1](#refused-requests-are-logged-l1)). They also cover the routes you add after `serve()`
returns. Under `/channels/` no check runs. A route of your own that a remote client calls needs
authentication of its own when the server runs with it on: add
`dependencies=[Depends(require_auth)]`, with `require_auth` from `cantus.serve`.

### `CORSMiddleware` origins go in `allowed_origins` too (M2)

If you added `CORSMiddleware` so that a page on another origin can call your tools, that page now
gets `403 Origin not allowed`, for the preflight and for the call, because the check runs first. Put
the same origins in `allowed_origins`.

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

```text output
200 hi
```

```text refused
403 Origin not allowed
```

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

```text output
200 hi
```

### WebSocket handshakes are checked (W1)

A WebSocket route of your own gets the same checks as an HTTP route. A refused handshake is answered
with `403`, or `400` for the `Host` check. An ASGI server without the WebSocket denial-response
extension closes the connection with code `1008` instead. The way out is the one for the check that
refused it: authentication for a remote client, `allowed_hosts` for a name, `allowed_origins` for a
page. `require_auth` cannot serve a WebSocket route, so check a credential in the route yourself.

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

```text output
hello
```

```text refused
403 Origin not allowed
```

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

```text output
hello
```

### The documentation routes need the credential (D1)

With `auth_mode` `bearer` or `api-key`, `/docs`, `/openapi.json`, `/redoc` and
`/docs/oauth2-redirect` (or the paths you moved them to) answer `401` without a valid credential,
whatever `dashboard_requires_auth` and `introspection_requires_auth` are. A browser does not send the
credential, so it can no longer open `/docs` on such a server. Read the schema with the credential:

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

```text output
200 /tools/echo
```

```text refused
401 Authentication required
```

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

```text output
200 /tools/echo
```

To use the Swagger UI in a browser, run the server on loopback with `auth_mode` `none` while you
develop.

### Custom webhook channels belong under `/channels/` (C1)

The checks skip every path under `/channels/`, where the channels cantus ships mount, because each
verifies its platform's signature or secret. A `WebhookChannel` you wrote that mounts somewhere else
is now checked like any other route, so a platform's request through a tunnel is refused. Mount it
under `/channels/`, and verify every request in the channel: nothing else does there.

```python before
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

    async def handle(self) -> dict:
        return {"detail": "received"}  # a real channel verifies the request first


client = TestClient(
    serve(Registry(), channels=[DemoChannel()]), base_url="http://127.0.0.1:8765"
)
answer = client.post("/hooks/demo", headers={"X-Forwarded-For": "203.0.113.7"})
print(answer.status_code, answer.json()["detail"])
```

```text output
200 received
```

```text refused
403 Remote access requires authentication
```

```python after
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

    async def handle(self) -> dict:
        return {"detail": "received"}  # a real channel verifies the request first


client = TestClient(
    serve(Registry(), channels=[DemoChannel()]), base_url="http://127.0.0.1:8765"
)
answer = client.post("/channels/demo", headers={"X-Forwarded-For": "203.0.113.7"})
print(answer.status_code, answer.json()["detail"])
```

```text output
200 received
```

### Refused requests are logged (L1)

<!-- guide:prose: nothing stops working, for people who watch the log -->

Each refusal writes one `WARNING` record to the `cantus.serve` logger. It starts with
`refused remote:`, `refused host:`, `refused origin:` or `refused media-type:`, followed by the
method, the path in quotes and the values that decided. The values come from the request, so an
attacker can choose them, and the records are not rate-limited: if you alert on warnings, or store
the log somewhere that charges by size, add a rule for these. The opt-out of
[S1](#a-public-address-needs-authentication-s1) writes one `WARNING` there too when an app is built.

## Tests

### Test clients need a loopback base URL (X1)

`TestClient`'s default base URL is `http://testserver`, which is not a loopback address, so its
requests count as remote: with `auth_mode` `none` they get
`403 Remote access requires authentication`. Use `localhost` or a loopback IP address. The same
holds for `httpx.ASGITransport`, where the base URL's host decides in the same way.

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

```text output
200 hi
```

```text refused
403 Remote access requires authentication
```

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

```text output
200 hi
```

- Never use an `allowed_hosts` name as the base URL: that makes the request remote. Keep the
  loopback base URL and send the name as a header, `headers={"Host": "dev.local"}`.
- `client.websocket_connect("/ws")` ignores the base URL and connects to `testserver`. Give it the
  full address: `client.websocket_connect("ws://127.0.0.1:8765/ws")`.
- A test that sends an `Origin` for the server's own page uses the port of the base URL.
- With authentication on, a test on `testserver` still reaches the tool routes with a credential,
  but gets `400 Host not allowed` from a route that needs none.

## Install hints and the terminal UI

### Install hints read differently (I1)

<!-- guide:prose: the texts appear only when an extra is missing -->

Every message about a missing extra now names the package you install and quotes it, with the
command for a uv environment:

```text
pip install "cantus-agent[serve]" (in a uv environment: uv pip install "cantus-agent[serve]")
```

No message contains `pip install cantus[serve]` any more; that names another package. `cantus serve`
and `cantus tui` print `cantus serve: error: the serve extra is not installed. Run: …` and
`cantus tui: error: the tui extra is not installed. Run: …`. Code or tests that match the old text
have to change; the exception types are the same.

### `FetchResult` has a `status`, and `error` says more (T1)

<!-- guide:prose: needs a client connected to a running server -->

This entry and the three below concern code that imports from `cantus.tui`; the `cantus tui` command
needs no change.

- `FetchResult.error` is now `HTTP 401: Authentication required` where it was `HTTP 401`: the
  answer's `detail` follows the status. An answer that is not JSON gives `invalid JSON` without the
  parser's message, and a run id that cannot be in a URL gives `invalid run id`. More values may
  follow, so do not compare the text. Read the new field `status`, the HTTP status or `None` when
  there was no answer.
- `status` takes part in equality: `result == FetchResult(ok=True, data={})` is now `False` for a
  fetched result, whose `status` is `200`. Compare `result.ok` and `result.data`.

### Text helpers and panes hold plain, escaped text (T2)

<!-- guide:prose: a change of meaning, the calls stay the same -->

`short_id()`, `format_step()`, `format_replay()`, `format_inspector_header()` and
`format_dataflow()` in `cantus.tui.widgets`, and the `.body` of the text panes, now hold the text
shown on screen: control and format characters from the server are written as `\x1b` or `\u202e`.
The text is no Textual markup. Display it with `textual.content.Content(text)` or `rich.text.Text(text)`,
do not pass it on as markup, and do not compare it with raw values from the server.

### Tables hold `Text` cells and have no row keys (T3)

<!-- guide:prose: needs a running Textual application -->

`SessionsPane`, `ToolsPane` and `QueuePane` are `DataTable[Text]` (they were `DataTable[str]`): read
a cell with `cell.plain`. Rows no longer use the run id, tool name or channel name as their key,
because a server can send the same one twice, so `get_row(run_id)` fails. Find a session with
`SessionsPane.current_run_id()` or `current_session()`.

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
