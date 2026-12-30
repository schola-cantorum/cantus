# `cantus.serve` core

`cantus.serve` is the HTTP entry point for cantus. It takes the tool registry you have already built and exposes it over plain HTTP/JSON. Call `serve(registry)` and you get back a configured FastAPI app, ready to run under uvicorn (or any ASGI server).

This page covers, in order:

- the [quick start](#quick-start) and the [settings](#configuration);
- [authentication](#authentication), and the checks that run before a request reaches a route: [local or remote](#local-and-remote-requests), [`Host`](#host-check), [`Origin`](#origin-check) and, for tool calls, [JSON only](#json-only). Routes declared under `/channels/` meet none of them;
- [testing your server](#testing-your-server) without starting it;
- the read-only [dashboard](#dashboard-endpoints) and [introspection](#introspection-endpoints) endpoints;
- the [Channel Protocol](#channel-protocol) and its in-process stub, `LocalMockReceiver`.

> An opt-in auth gate and `SecretStr` token loading are described below under [Authentication](#authentication). The real channel implementations (LINE / Telegram / Discord / Google Chat) ship as part of the channel-gateway work; see each cookbook for the wiring details ([`../channels/line.md`](../channels/line.md), [`../channels/telegram.md`](../channels/telegram.md), [`../channels/discord.md`](../channels/discord.md), [`../channels/google-chat.md`](../channels/google-chat.md)). The read-only runtime observability layer is described under [Introspection endpoints](#introspection-endpoints). Terminating HTTPS is still left to an upstream reverse proxy or tunnel.

## Quick start

Install the serve extras. FastAPI, uvicorn, and pydantic-settings sit behind a lazy import gate, so if they are not installed, `import cantus.serve` raises an `ImportError` telling you to run `pip install "cantus-agent[serve]"` (in a uv environment, `uv pip install "cantus-agent[serve]"`):

```bash
pip install "cantus-agent[serve]"
```

Here is a minimal example. Put a tool in a `Registry` and pass it to `serve()` together with the settings:

```python
from cantus import tool
from cantus.config import Settings
from cantus.core.registry import Registry
from cantus.serve import serve

@tool
def my_tool(value: str) -> str:
    """Return the text it was given."""
    return value

registry = Registry(tools=[my_tool])
settings = Settings()
app = serve(registry, settings=settings)
```

`serve()` builds the app and binds nothing. Start it with uvicorn, giving uvicorn the host and port of the same `settings`: `serve()` checks that host ([local and remote requests](#local-and-remote-requests)), and cannot see an address you pass to uvicorn alone.

<!-- vv:skip: starts a server that keeps running -->
```python
import uvicorn

uvicorn.run(app, host=settings.host, port=settings.port)
```

Once it is up, hit the health endpoint:

```bash
curl http://127.0.0.1:8765/health
```

Expected response:

```json
{"status":"ok","cantus_version":"0.7.3"}
```

Every tool in the registry is automatically mounted at `POST /tools/{spec_for_llm.name}`. Arguments go in the JSON body, and the response shape is `{"result": <jsonable>}`. The Swagger UI is mounted at `/docs` by default, the OpenAPI JSON at `/openapi.json`, and ReDoc at `/redoc`. Each tool's `args_schema` is projected straight into the `requestBody.application/json.schema` of its endpoint, so a student can open the Swagger UI and see exactly how to call any tool. With `auth_mode` `bearer` or `api-key` these three routes need the credential, which a browser does not send: see [documentation routes](#documentation-routes).

A call over HTTP runs only the tool's body. The arguments are not checked against `args_schema`, and the tool's `pre_hook` and `post_hook` do not run: an `Agent` does those steps when it calls a tool (see the [Tool page](./tool.md)). A value of the wrong type reaches your function as it was sent, and a missing required argument, or one your function does not take, gets `500`. Do not rely on a hook to check or block a call that comes over HTTP; put the check inside the function.

During the alias period the v0.6 route paths still answer, with deprecation headers; see the [Tool page's migration section](./tool.md#migrating-from-skill).

## Configuration

`cantus.config.Settings` is a subclass of `pydantic_settings.BaseSettings` with the env prefix `CANTUS_SERVE_`. The fields and their defaults are:

| Field | Type | Default | Purpose |
| --- | --- | --- | --- |
| `host` | `str` | `"127.0.0.1"` | Host that uvicorn binds to; the default opens localhost only |
| `port` | `int` | `8765` | Port that uvicorn binds to |
| `dashboard` | `bool` | `True` | Whether to enable the `/tools`, `/health`, and `/events` dashboard endpoints |
| `introspection` | `bool` | `True` | Whether to mount the read-only `/introspection/*` endpoints |
| `introspection_requires_auth` | `bool` | `True` | When `auth_mode != NONE`, whether `/introspection/*` also requires auth |
| `docs_url` | `str \| None` | `"/docs"` | Mount path for the Swagger UI; set to `None` to disable. A fixed path outside `/channels/`: see [documentation routes](#documentation-routes) |
| `openapi_url` | `str \| None` | `"/openapi.json"` | Path for the OpenAPI JSON; set to `None` to disable. A fixed path outside `/channels/`, as for `docs_url` |
| `redoc_url` | `str \| None` | `"/redoc"` | Path for ReDoc; set to `None` to disable. A fixed path outside `/channels/`, as for `docs_url` |
| `auth_mode` | `AuthMode` | `AuthMode.NONE` | Authentication mode. Three enum values: `"none"` / `"bearer"` / `"api-key"`. The default `NONE` keeps the original no-auth behavior |
| `api_key` | `SecretStr \| None` | `None` | Token for api-key mode (loaded from env and wrapped in `SecretStr`, so `repr`, JSON dumps, and the OpenAPI schema never leak it) |
| `bearer_token` | `SecretStr \| None` | `None` | Token for bearer mode; same `SecretStr` behavior as above |
| `dashboard_requires_auth` | `bool` | `True` | When `auth_mode != NONE`, whether the `/tools`, `/health`, and `/events` dashboard endpoints also require auth. Set `False` to let a monitoring system poll them anonymously |
| `allow_unauthenticated_remote` | `bool` | `False` | Opt-out: with `auth_mode` `none`, lets `serve()` build an app for a `host` that is not loopback and lets requests from other machines run tools. No effect with auth on. See [the opt-out](#local-and-remote-requests) |
| `allowed_hosts` | `list[str]` | `[]` | Extra names a request may give in `Host`: host names or IP literals, without a port and without `*`. See [the `Host` check](#host-check) |
| `allowed_origins` | `list[str]` | `[]` | Extra origins a browser page may send requests from: `http://host[:port]` or `https://host[:port]`, without a path, `*` or `null`. See [the `Origin` check](#origin-check) |

In an environment variable, the two lists are written as JSON: `CANTUS_SERVE_ALLOWED_HOSTS='["dev.local"]'`. A value a field does not accept (an `allowed_hosts` entry with a port, a list that is not JSON, `maybe` for a `bool`) makes `Settings()` raise a `ValueError`; `cantus serve` prints `cantus serve: error: invalid settings: …` and exits with status 1.

`Settings` also carries one `channel_*` field per platform credential (LINE, Telegram, Discord, Google Chat); each channel page lists the ones it reads.

In the default case you do not need to pass any arguments:

```python
from cantus.config import Settings

settings = Settings()
assert settings.host == "127.0.0.1"
assert settings.port == 8765
assert settings.dashboard is True
```

To override a field from the environment, uppercase the field name and add the `CANTUS_SERVE_` prefix. pydantic handles type coercion automatically (string to int / bool):

```bash
export CANTUS_SERVE_PORT=9999
export CANTUS_SERVE_DASHBOARD=false
```

<!-- vv:skip: reads the variables exported in the shell block above -->
```python
from cantus.config import Settings

settings = Settings()
assert settings.port == 9999        # int, not "9999"
assert settings.dashboard is False  # bool, not "false"
```

Or set a field in code, and pass that one object to `serve()`:

```python
settings = Settings(port=9999)
app = serve(registry, settings=settings)
```

`serve()` binds nothing, so give uvicorn the `host` and `port` of the same `settings` object, as in the [quick start](#quick-start). A second `Settings()` in either place could disagree with the first, and the startup check would then have looked at an address the server does not use.

> `Settings` does **not** read a `.env` file (`env_file` is deliberately left off). Although the `SecretStr` token fields are loaded at startup, the load path still goes through env variables only; `.env` file support is out of scope here.

## Authentication

The auth gate fills in the piece that was deliberately deferred from the first serve release. It is **opt-in** by default (`auth_mode = AuthMode.NONE`), so code written before the auth gate still starts on loopback without a change. What it accepts on loopback is narrower now, with or without auth: a tool call must be [JSON](#json-only), and an unknown [`Host`](#host-check) or a web page on another [`Origin`](#origin-check) is refused. Without auth, so are a non-loopback `host` and [remote requests](#local-and-remote-requests), which include those of a `TestClient` with its [default base URL](#testing-your-server). The quick start at the top of this page keeps that default on loopback, and so does the Google Chat cookbook, which pulls from Pub/Sub and opens no tunnel; the desktop quickstart and the LINE, Telegram and Discord cookbooks start with bearer auth, as the table below advises. To turn the gate on, set two env variables.

### Three auth modes

| `CANTUS_SERVE_AUTH_MODE` | Header expected | Token env variable | When to use |
| --- | --- | --- | --- |
| `none` (default) | (none) | — | The default, kept so that older code still starts. Not advised even on loopback: nothing but the [`Host`](#host-check) and [`Origin`](#origin-check) checks and the [JSON-only rule](#json-only) stands between a web page open in your browser and your tools, and they cover browser pages only, not other programs on the machine |
| `bearer` | `Authorization: Bearer <token>` | `CANTUS_SERVE_BEARER_TOKEN` | Standard RFC 6750 Bearer. Advised even on loopback. Behind any relay (tunnel, reverse proxy, container or Colab port proxy), always use this mode or `api-key`. A relay that marks what it forwards (Cloudflare Tunnel does) gets `403` without auth, but one that does not (nginx's default `proxy_pass`) looks like a local request, and is served if it rewrites `Host` to loopback |
| `api-key` | `X-API-Key: <token>` | `CANTUS_SERVE_API_KEY` | Internal systems / monitoring scripts / cases where you would rather not use the Authorization header |

### Quick start — enabling bearer

```bash
export CANTUS_SERVE_AUTH_MODE=bearer
export CANTUS_SERVE_BEARER_TOKEN=$(openssl rand -hex 32)
```

Then run the two Python blocks of the [quick start](#quick-start) in the same shell: `Settings()` reads the variables you exported.

If your computer uses a proxy, first do what the last paragraph under [enabling api-key](#enabling-api-key) says, whatever your version of cantus. Otherwise `curl` can send the token to the proxy.

Calling it:

```bash
# No token: 401
curl http://127.0.0.1:8765/tools/my_tool \
  -H "Content-Type: application/json" \
  -d '{"value":"hi"}'
# {"detail":"Authentication required"}

# Correct token: 200
curl http://127.0.0.1:8765/tools/my_tool \
  -H "Authorization: Bearer $CANTUS_SERVE_BEARER_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{"value":"hi"}'
# {"result":"hi"}
```

### Quick start — enabling api-key {#enabling-api-key}

```bash
export CANTUS_SERVE_AUTH_MODE=api-key
export CANTUS_SERVE_API_KEY=$(openssl rand -hex 32)
```

Pass the `X-API-Key` header when you call:

```bash
curl http://127.0.0.1:8765/tools/my_tool \
  -H "X-API-Key: $CANTUS_SERVE_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{"value":"hi"}'
```

A tool call must say its body is JSON; `curl -d` alone sends a form type and gets `415` (see [Tool calls take JSON only](#json-only)).

The calls that carry a token use `127.0.0.1` rather than `localhost`. `localhost` can also mean the IPv6 address `::1`, and `curl` on macOS tries that first: another program on the computer that listens on `[::1]:8765` then receives the token, and can pass the call on to your server so that the answer looks normal. If `http_proxy` (lowercase only), `ALL_PROXY` or `all_proxy` is set, `curl` sends the request to that proxy, token included, even for `127.0.0.1`. To prevent that, first run `export NO_PROXY=localhost,127.0.0.1 no_proxy=localhost,127.0.0.1` in the same terminal (bash or zsh); it sets both names because an existing lowercase `no_proxy` wins, and it replaces an earlier value in this terminal only. For a server on another computer, add its host to both values, an IPv6 address without its brackets, and use `https://`: over `http://` everyone on the way can read the token, and whoever has it can run every tool. `curl` does not warn you.

### Whether the dashboard requires auth

The default is `dashboard_requires_auth = True`: when `auth_mode != NONE`, the three dashboard endpoints `/tools`, `/health`, and `/events` also require authentication. The reasoning is that the tool list and health status the dashboard exposes are reconnaissance information in their own right.

If you want to let a monitoring system such as Prometheus or Grafana poll `/health` anonymously, turn it off explicitly:

```bash
export CANTUS_SERVE_DASHBOARD_REQUIRES_AUTH=false
```

With it off, `/tools`, `/health`, and `/events` return 200 to anonymous requests, provided the request names an allowed host wherever the [`Host` check](#host-check) applies, while `POST /tools/<name>` still requires a token.

### Fail-fast on a missing token {#fail-fast-on-a-missing-token}

If you set `CANTUS_SERVE_AUTH_MODE=bearer` but forget to set `CANTUS_SERVE_BEARER_TOKEN` (or set api-key mode but forget `CANTUS_SERVE_API_KEY`), `serve()` raises `ValueError` while building the app. The message contains the literal `BEARER_TOKEN` / `API_KEY`, so a forgotten token cannot leave auth off unnoticed. The check covers this direction only: a token without `CANTUS_SERVE_AUTH_MODE` or `--auth-mode` leaves auth off, and no message says that the token is not used.

> ⚠️ **Production warning**: `auth_mode` defaults to `NONE` to keep the upgrade path backward compatible, **not** because that is a sensible production default. Once you expose cantus serve beyond loopback (binding `0.0.0.0`, attaching a tunnel, deploying to a cloud VM), you **must** switch `auth_mode` to `bearer` or `api-key` and set a high-entropy token (at least 32 random bytes). `cantus serve` acts as a second line of defense: it refuses to start on a non-loopback host while `auth_mode=NONE`, and it answers `403` to requests from other machines or through a relay that marks them; see [Local and remote requests](#local-and-remote-requests). Loopback is not a boundary against your own browser either: a web page you have open can send requests to `127.0.0.1`. The [`Origin` check](#origin-check) and the [JSON-only rule](#json-only) refuse the ones that would run a tool, but they are a second line: turn on bearer auth even when the server binds loopback only.
>
> Keep auth on, but it does not stop every known problem. When neither `httptools` nor `zttp` is installed, uvicorn parses HTTP with `h11`. The `serve` extra installs neither. One malformed request from anyone who can reach the port can then stall the whole server for a few seconds to more than ten, longer if it is repeated, before cantus checks anything. The sender needs no token, and everyone else waits. Many requests with very long headers, also without a token, can make the server hold a lot of memory: in our tests on macOS, about 600 MB, and 2 GB or more when there were more requests with longer headers. On Linux only the first of these two tests was tried, in one container that ran uvicorn and `h11` but not `cantus serve` itself, and the memory did not grow noticeably; Windows was not tested. Installing `httptools` or `zttp` was not tested as a way around either problem. Do not open the port to a network you do not trust, and close a tunnel when you are done with it. If you mount a LINE or Discord channel, a large webhook request makes the server hold a lot of memory as well: it reads the whole request, without a size limit, before it checks the signature. A web page you have open may be able to send one too (not tested in a browser), so mount only the channels you use, and stop a server you are not using. The known issues of 0.7.1 in the [changelog](../changelog.md) have the details, in Traditional Chinese; version 0.7.3 still has these problems.
>
> In 0.7.2 and earlier, the message of a failed start or of a Discord connection error can hold the password from the address of a proxy. If you shared one, change that password.

### A proxy or certificates that cannot be used {#proxy-or-certificates}

`cantus serve` reads the proxy settings and `SSL_CERT_FILE` at every start, also without a channel, because it builds the HTTP client that the channels share. When they cannot be used, from version 0.7.3 on it prints one line and exits with status 1. The line does not repeat your setting, because the address of a proxy can hold a password. Version 0.7.2 and earlier print a long error report instead and exit with status 3. All this goes for the client that cantus builds: when your registry or channel module builds an HTTP or model client of its own and that fails, the text of that library's error is shown, and it can hold the password, so read it before you share it.

| Message | Common causes |
| --- | --- |
| `cantus serve: error: the proxy settings cannot be used; check HTTP_PROXY, HTTPS_PROXY, ALL_PROXY and NO_PROXY, also in lower case, and the proxy settings of the system` | The address has no `@` and host after the password; the password holds a `/`, `?` or `#`, which are written as `%2F`, `%3F` and `%23` there; the port is not a number; a SOCKS proxy (`socks5://`) without the Python package it needs, which `pip install socksio` adds; `socks4://`; `fe80::/10` or `[::1]` in `NO_PROXY`. If the server needs no proxy, unset the variable, in both spellings |
| `cantus serve: error: the certificates cannot be loaded; check SSL_CERT_FILE and SSL_CERT_DIR` | The path in `SSL_CERT_FILE` is wrong (older versions of the package `httpx` ignore that), or the file holds no certificate or cannot be read. Correct the variable or unset it |

If you run the application with uvicorn yourself, the same sentence ends uvicorn's error report, after `RuntimeError:`.

From version 0.7.3 on, the log of cantus and its channels at level `INFO` and above holds no password of a proxy and no token of a channel. In version 0.7.2 or older, a log at `INFO` can hold the Telegram bot token or a Discord interaction token, and an error of `send()` the LINE or Discord token: do not share them, and replace a token that you have shared. At `DEBUG` the libraries log what they send, tokens included, so do not share such a log. A channel's `last_error` keeps the error of the library with its full text, so read it before you share it.

### Local and remote requests {#local-and-remote-requests}

The server sorts every request into **local** or **remote** before routing. A request is remote when it arrived on an address that is not loopback (another machine reached a server bound to `0.0.0.0`), or when it carries a header that a relay adds: `Forwarded`, `X-Forwarded-For`, `X-Real-IP`, `CF-Connecting-IP`, `Via`, `X-Forwarded-Host` or `X-Forwarded-Proto`. Everything else is local. With `auth_mode=none`, a remote request gets `403 {"detail":"Remote access requires authentication"}` and no tool runs; only a route declared under `/channels/` still answers it (see below). With `bearer` or `api-key` it needs a credential where its route requires one, as before. A per-route flag still applies: with `dashboard_requires_auth=false`, `/tools`, `/health` and `/events` need no credential; a request that reaches them through a relay must then name an allowed host (see [the `Host` check](#host-check)).

- **Relays.** Any relay in front of the server needs auth on. Cloudflare Tunnel adds `CF-Connecting-IP` and `X-Forwarded-For` (measured in 2026-12), so its requests count as remote. Whether requests through other relays are refused, Colab and Codespaces port proxies among them, has not been verified against a cantus server: do not count on the refusal there. nginx's default `proxy_pass` adds none of these headers, and neither do `ssh -R`, `socat` or `kubectl port-forward`, so their requests look local and meet the [`Host` check](#host-check) instead: turn auth on rather than relying on either. The same goes for a server on a Unix socket: whether its requests count as remote depends on what the ASGI server reports, so turn auth on. When the reported address is neither a loopback address nor the IP address of a remote connection (for example a socket path, a name, `0.0.0.0` or a malformed value), the request is remote but still meets the `Host` check, under the same rule as a request through a relay: on an app built with auth on it is exempt only if it carries a credential or its route demands one.
- **A shared machine.** The server cannot tell the users of its own machine apart: a request to `127.0.0.1` is local whoever sends it. On a lab server, a hosted notebook or any other machine you share, everyone logged in can call your tools: turn auth on there, even though the server binds loopback only. Others may also see the command line of a running `curl`, token included; put the header in a file only you can read and pass it with `-H @file`. Write `127.0.0.1` rather than `localhost` in such a command, or [another program can receive the token](#enabling-api-key). The same happens after your server has stopped, if another program takes its port: `curl`, or a `cantus tui` that is still running, sends the token to that program. Quit `cantus tui` before you stop the server, and set a new token when you start the server again.
- **Startup refusal.** `serve()`, and so `cantus serve`, raises `ValueError` when `host` is not a loopback address and `auth_mode` is `none`. The message tells you to turn auth on, and only then names the opt-out.
- **The opt-out.** To run an open server on purpose (a trusted classroom network), set `allow_unauthenticated_remote`: `cantus serve --allow-unauthenticated-remote`, or `CANTUS_SERVE_ALLOW_UNAUTHENTICATED_REMOTE=true`. The server then starts on any host and lets remote requests through without auth; a request through a relay that marks itself must still name an allowed host (see [the `Host` check](#host-check)) and, if it carries an `Origin`, come from an allowed origin (see [the `Origin` check](#origin-check)). `serve()` emits a `UserWarning` and a `WARNING` record on the `cantus.serve` logger, and `cantus serve` prints the same text once on stderr instead (under the CLI it does not go to the log): other machines, and web pages through DNS rebinding, can run every tool. When `serve()` builds the app with auth on, the opt-out has no effect. The flag can only switch the opt-out on; to switch off a value your shell inherited, run `unset CANTUS_SERVE_ALLOW_UNAUTHENTICATED_REMOTE`. Turning auth off or setting the opt-out on `app.state.settings` after `serve()` returns does not let remote requests in.
- **Routes declared under `/channels/`** are not checked, WebSockets included: they belong to channels, and each channel verifies its platform's signature or secret itself. What counts is the route that answers, not the path alone. A catch-all, an application mounted at `/` or a route of yours such as `/{agent}/run` answers under `/channels/` too, and is checked there as on any other path. So is a path there that no route answers: give the platform the exact URL that a channel's route answers, because one that needs a redirect to get there (a trailing slash missing or extra) can be refused. Do not declare routes of your own under `/channels/`: these checks do not apply to them. A channel you write that mounts somewhere else (for example `/hooks/x`) is checked like every other route.
- **A channel of your own** declares its routes under `/channels/`: with `add_api_route`, with `include_router`, or in an application mounted there. Anyone who can reach the server can reach what you put there, including a mounted application's own `/docs` and `/openapi.json`, so verify every request and serve only files that may be public. Some routes are checked although they answer there, for example one inside an application mounted at `/`, files served with `app.frontend`, and, on FastAPI 0.137.0 to 0.143.0, some or all routes added with `include_router`. A browser's preflight (`OPTIONS`) can be checked as well: when the channel's route does not accept `OPTIONS`, and the same path is also matched by an application mounted at `/` (whatever methods it takes) or by a route declared outside `/channels/` that accepts `OPTIONS` or was added before the channel's route. Move that mount; name that route's methods without `OPTIONS` and add it after the channel's route. If you cannot, put the page's origin in [`allowed_origins`](#origin-check); if the page also calls through a tunnel, auth has to be on (unless the opt-out is set) and the public name in `allowed_hosts`, which opens every route without `require_auth` to anyone who knows that name.
- **Routes you add yourself.** With auth on, a remote request to a route is stopped by that route's own auth dependency; a request through a relay that reaches a route without one must also name an allowed host. A route you add after `serve()` returns, or a channel mounted outside `/channels/`, has no auth dependency: add `dependencies=[Depends(require_auth)]` to the route (`require_auth` is in `cantus.serve`) or verify its requests yourself. Written that way on an HTTP route, a missing credential gets `401` through a relay too (`require_auth` cannot serve a WebSocket route); attached any other way (as a parameter, or, on current FastAPI versions, on `include_router`), the route still checks the credential, but a request through a relay without one may get `400 Host not allowed` first.
- **Middleware you add with `app.add_middleware`** runs after the checks, so it never sees a refused request. A `CORSMiddleware` therefore cannot answer for an origin the server refuses, preflights included: put each origin you allow there in [`allowed_origins`](#origin-check) as well, and never allow `*`. Middleware wrapped around the application from outside, as in `CORSMiddleware(app, ...)`, runs before the checks. The checks judge the path, method and headers as they arrived: if a middleware of yours changes them afterwards, the request can end up at another route, where the checks would have refused it. Put such a middleware outside the application, which you can do when you start uvicorn yourself. For a request under `/channels/`, a route or router class that overrides `matches()` can also lead to an unchecked route: inside a router added with `include_router`, on current FastAPI versions, the checks do not ask that method which route of the router answers, so the route that answers can be a different one from the one they judged. Do not use such a class for a channel's routes, nor anywhere in a router that holds them, nested routers included.
- **An application of your own.** The checks belong to the application `serve()` returns. `register_dashboard_routes` (in `cantus.serve.dashboard`) and `register_introspection_routes` (in `cantus.serve`), called on a FastAPI application you built yourself, add their routes without any of these checks and without authentication. Passing `dependencies=[Depends(require_auth)]` adds the credential check only, and it needs your `Settings` in `app.state.settings`; most introspection routes also read `app.state.session_tracker` or `app.state.channels`. Use `serve()` unless you have a reason not to. Do not pass the router of the application `serve()` returns to `include_router` of another one: the checks do not come along. Often the server then fails to start, but if the outer application sets `app.state.channels`, or uvicorn runs with `--lifespan off`, it starts, and with `auth_mode=none` a web page on another site can run every tool. If you mount the application `serve()` returns inside another one, its own routes stay checked, but the outer application's routes are not. The startup work of the mounted application (realtime channels, the channels' HTTP client) does not run.
- **The log.** Each refusal writes one `WARNING` record to the `cantus.serve` logger, for example `refused remote: POST "/tools/add" address="192.168.1.5:8765" forwarding="none"`. A refused WebSocket handshake gets the same answer as an HTTP request (`403`, or `400` from the `Host` check); an ASGI server without the WebSocket denial-response extension closes it with code 1008 instead. The checks run in a fixed order and only the first that fails answers and writes a record: the remote gate (`403`), the [`Host` check](#host-check) (`400`), the [`Origin` check](#origin-check) (`403`), the [JSON-only rule](#json-only) (`415`), and after them the route's own authentication (`401`).

### The `Host` check {#host-check}

A **local** request must name the server by `localhost`, a loopback IP address (`127.0.0.1`, `[::1]`) or an entry of `allowed_hosts`; the port is ignored and case does not matter. Anything else, a missing `Host` header or more than one, gets `400 {"detail":"Host not allowed"}` and no tool runs. This is what stops DNS rebinding: a page that points its own domain name at `127.0.0.1` sends that domain name as `Host`. Every path is covered, unregistered ones and WebSocket handshakes included; only what a route declared under `/channels/` answers is left out. The check does not depend on `auth_mode`.

- **`allowed_hosts`.** A list of extra names for this machine, for example `Settings(allowed_hosts=["dev.local"])` or `CANTUS_SERVE_ALLOWED_HOSTS='["dev.local"]'` (a JSON list). An entry is a host name or an IP literal without a port; an IPv6 literal may be written with or without brackets, and a name is ASCII, so an internationalised name is written in its `xn--` form. `*`, a trailing dot, a port and a zone identifier are rejected when `Settings` is built, and `serve()` raises `ValueError` for a value assigned afterwards that is not a list of valid entries. Set it before `serve()`: an entry added to `app.state.settings` afterwards is ignored. Add only names you set up yourself, because the `host` in a refusal record can be an attacker page's domain. Prefer a name you map in your own hosts file: anyone on the same network can answer a lookup for a `.local` name such as the `dev.local` above. It is not a browser origin (a page served under one of these names also needs its origin in [`allowed_origins`](#origin-check)), and it is not a way to open a tunnel: with `auth_mode=none`, adding a relay's public name lets in every request that names it whenever the relay does not mark its requests, or the opt-out is set.
- **`0.0.0.0`.** `http://0.0.0.0:8765`, the address uvicorn prints for `--host 0.0.0.0`, is refused like any other name. On the machine that runs the server, open `http://127.0.0.1:8765`; `cantus serve` prints the address to open on stderr when it binds `0.0.0.0` or `::` (`http://[::1]:8765` for `::`), unless you put the bind address in `allowed_hosts`.
- **Requests through a relay.** A request that is remote only because of a relay's header (it arrived on loopback) skips the `Host` check when it carries a valid credential, or when its route lists `require_auth` in its own `dependencies`; in the second case a missing credential gets the route's `401`. Otherwise it meets the check, and a foreign `Host` gets `400`. So through Cloudflare Tunnel, a route that needs no credential (one opened by `dashboard_requires_auth=false` or `introspection_requires_auth=false`, every route under the opt-out, a path that matches nothing or a method that matches none, such as a browser's `OPTIONS` preflight, a WebSocket route) answers `400` unless the request carries a credential or the tunnel's host name is in `allowed_hosts` (under the opt-out there is no credential to send, so only `allowed_hosts` applies). On Colab the port proxy's `Host` is an internal name that changes with each runtime (measured in 2026-12), so send a credential there. The reason for the rule: a page using DNS rebinding can add `X-Forwarded-For` to its own requests, so that header alone must not switch the check off.
- **What it does not cover.** A request that arrived on another IP address of the machine (not loopback) skips the check, so on a server bound to `0.0.0.0` a route that needs no credential can still be read by a rebinding page that points at the machine's LAN address: keep auth on and the per-route flags at their defaults there. A relay that rewrites `Host` to loopback (nginx's default `proxy_pass`) passes the check, and one that keeps the public name without marking its requests gets `400`: for both, turn auth on first, and add the public name to `allowed_hosts` only after that, if the second case needs it. A server published from a container or a VM (for example `docker run -p 127.0.0.1:8765:8765`) sees the container's address, not loopback. Its requests are remote: without auth and without the opt-out they get `403`, and they skip the check as well. The check stops a page from reading answers through DNS rebinding; requests a page sends from its own site are the business of the [`Origin` check](#origin-check).
- **It is not access control.** The check is about what a browser page can do. A client that chooses its own `Host` (anyone who reaches the server through a reverse proxy or TCP tunnel that passes `Host` along) can send `Host: localhost` and pass, so a relay still needs auth on. And with auth on, a page can still try tokens through a request it marks as relayed, getting `401` for each wrong one: use a long random token, as the quickstart generates.
- **The log.** `refused host: POST "/tools/add" host="attacker.example:8765" forwarding="none" advice="open http://localhost:8765 or http://127.0.0.1:8765; a name of your own for this machine can go in allowed_hosts"`. A missing header is written `<missing>`, a repeated one `<duplicate:2>` followed by its first value, and a value that itself begins with `<` is written with `\x3c`. A request that carries a relay's header gets `advice="this request came through a relay: send a credential, turning authentication on first if it is off; add the relay's host name to allowed_hosts only with authentication on"`.

What a request gets when the app was built with auth on, a relay on this machine marked it (it arrived on loopback), and its `Host` is not an allowed name. With `auth_mode=none` it gets `403`, or `400` under the opt-out; a request the relay did not mark is local and gets `400` whatever it carries; one that arrived on another IP address of the machine is not checked at all. The table is about the `Host` check alone: before the route answers, a request that carries an `Origin` must also pass [the `Origin` check](#origin-check) (`403`), and a tool call must be JSON (`415`):

| The route | No credential | Valid credential |
|---|---|---|
| lists `require_auth` in its own `dependencies` (every tool route, the documentation routes, and the dashboard and introspection routes while their flags are on) | `401` from the route | served |
| has `require_auth` attached another way, needs no credential, is a WebSocket route, or does not exist | `400 Host not allowed` | passed on to the app |

The first row does not apply while `require_auth` is replaced through `app.dependency_overrides`.

### The `Origin` check {#origin-check}

A browser adds an `Origin` header to every `POST` and every WebSocket handshake a page sends, and to a `fetch` to another site that asks to read the answer (CORS mode, the default). A request that carries one must come from one of the server's **own origins** or from an entry of `allowed_origins`; anything else gets `403 {"detail":"Origin not allowed"}` and no tool runs. This is what stops a page on some other site from calling a server on your machine. "Another site" on this page means another origin: a different scheme, host or port, so a page on another port of this machine counts too. A request without an `Origin` header (`curl`, a Python client, a channel platform) is not affected; neither is a plain cross-site `GET` or `HEAD` (an image tag, a link, a `no-cors` fetch), which carries none: it cannot read the answer, though it can tell whether one came, and no `GET` route of cantus runs a tool. The check covers every method and every path, WebSocket handshakes included, except what a route declared under `/channels/` answers; a request that arrived on another IP address of the machine skips it (see below). It does not depend on `auth_mode`: a valid credential does not exempt a request.

- **Own origins.** `http://localhost:<port>` and `http://<loopback IP>:<port>` (`http://127.0.0.1:8765`, `http://[::1]:8765`), where `<port>` is the port the request arrived on. They are what the Swagger UI at `/docs` sends from "Try it out". They come from the connection, never from the request's `Host`, so a name you put in `allowed_hosts` is not an own origin. Whatever runs script in a page on an own origin is fully trusted, so three things share that trust: another program that serves pages on the same port of a different loopback address; a page that another program served on this port earlier and is still open, or a service worker it registered (use a port nothing else uses); and the `/docs` and `/redoc` pages themselves, which load their scripts from a CDN and render every tool's description. The same goes for an HTML page of your own on this server: if it writes what it receives into the page without escaping it, a page on another site can open it with a script in that input, and the script calls your tools as the server's own page. Escape the input with Python's `html.escape`, and turn auth on: in our test in headless Chromium the tool ran with `auth_mode=none` and not with `bearer`. Never write the token into a page either, because a script in the page can read it. If you register tools whose descriptions come from somewhere you do not trust, set `redoc_url` to `None` (`/redoc` may render HTML in a description); to do without the CDN scripts as well, set `docs_url` to `None` too.
- **`allowed_origins`.** A list of extra origins, for example `Settings(allowed_origins=["http://localhost:5173"])` or `CANTUS_SERVE_ALLOWED_ORIGINS='["http://localhost:5173"]'` (a JSON list). An entry is `http://host[:port]` or `https://host[:port]`: no path and no trailing `/`, no `*`, no `null`, a name in ASCII (`xn--` form for an internationalised name), and an IPv6 host in brackets. Entries are compared as origins, so case does not matter and `:80` (for `http`) or `:443` (for `https`) may be left out. Invalid entries are rejected when `Settings` is built, and `serve()` raises `ValueError` for a value assigned afterwards that is not a list of valid entries. Set it before `serve()`: an entry added to `app.state.settings` afterwards is ignored. Add only the origin of a page you wrote and serve yourself. Never add a shared domain such as `https://<name>.github.io`, a notebook host or a port-proxy domain: every page that domain serves, from anyone, would be let through. A plain-`http` origin that is not loopback can be imitated by someone on the same network, and a `.local` name can be answered by anyone there: prefer a name you map in your own hosts file, as for `allowed_hosts`, and `https` for a page served from another machine.
- **It adds no CORS headers.** An entry lets a request through this check and nothing more. A page on another origin still cannot send JSON or read an answer unless you add CORS middleware of your own (the browser asks first with an `OPTIONS` preflight, which the server answers `405`). If you do add it, never allow every origin: for a request that skips this check (below), the missing CORS headers are what kept other pages out.
- **Which requests meet it.** Local requests, and remote requests that did not arrive on another IP address of the machine: those remote only because of a relay's header, and those whose reported address is a socket path, a name, `0.0.0.0`, `::` or a malformed value. So a rebinding page that marks its own request as relayed and has guessed your token still cannot run a tool: its `POST` carries its own origin. A browser page you open through a tunnel sends the tunnel's origin: put that origin in `allowed_origins` (and under the opt-out its host name in `allowed_hosts`). A request that arrived on another IP address of the machine skips the check and relies on auth: a server bound to `0.0.0.0`, one published from a container or a VM (it sees the container's address, as the [`Host` check](#host-check) explains), one behind a relay on another machine. Under the opt-out there is no auth to rely on: only the [JSON-only rule](#json-only) and the missing CORS headers stand in front of a page on another site, and a DNS-rebinding page can run every tool. A WebSocket route of your own on such a server must check `Origin` or a credential itself, because a browser sends a cross-site WebSocket handshake without asking first.
- **The log.** `refused origin: POST "/tools/add" origin="http://localhost:8899" advice="a web page at this origin sent the request; if the page is yours, add its origin to allowed_origins (a page on another origin also needs CORS middleware of your own); otherwise nothing needs changing"`. The value in the record can be an attacker's page, so add it only if you recognise it as yours. A page without a usable origin (`null`, an extension) gets `advice="the page has no origin that allowed_origins can name; if it is yours, serve it over http and add that origin; otherwise nothing needs changing"`, and a value no browser sends (empty, malformed, more than one header) gets `advice="this is not an Origin a browser sends; a client of your own should send none"`.

What a page of your own gets, and the way out:

| The page | What happens | Way out |
| --- | --- | --- |
| The Swagger UI at `http://127.0.0.1:8765/docs` or `http://localhost:8765/docs` | works with `auth_mode=none` | with auth on the page itself needs the credential, which a browser does not send: [documentation routes](#documentation-routes) |
| A page on another local port (`http://localhost:8899`, a notebook on `:8888`) | `403` | `allowed_origins`, plus CORS middleware of your own |
| A front-end dev server that proxies to cantus (Vite on `http://localhost:5173`) | `403` | `allowed_origins=["http://localhost:5173"]`; no CORS setup is needed, the browser sees one origin |
| The server's pages through local port forwarding to another port (`ssh -o ExitOnForwardFailure=yes -L 127.0.0.1:9000:127.0.0.1:8765 you@machine`), opened at `http://127.0.0.1:9000`; only for a computer that nobody else uses, and with authentication on ([why](../tui.md#the-three-authentication-modes)) | with `auth_mode=none` the page loads and its `POST` gets `403`; with authentication on, the browser gets `401` ([documentation routes](#documentation-routes)) | with authentication on, use `curl` with the credential ([documentation routes](#documentation-routes)); `allowed_origins=["http://127.0.0.1:9000"]` only cures the `403` |
| uvicorn serving TLS (`https://localhost:8765`) | the page loads; its `POST` gets `403`, because own origins are `http` only | `allowed_origins=["https://localhost:8765"]` |
| The server's pages under an `allowed_hosts` name (`http://dev.local:8765`), or `http://0.0.0.0:8765` with `0.0.0.0` in `allowed_hosts` | the page loads; its `POST` gets `403` | put the origin in `allowed_origins` as well: the two lists are separate |
| A page opened from a file (`file://`, which sends `Origin: null`), a browser extension | `403` | none: serve the page over HTTP and list that origin |

### Tool calls take JSON only {#json-only}

A `POST` to a tool route must carry exactly one `Content-Type` header whose media type is `application/json` (any case; parameters such as `; charset=utf-8` are fine). Anything else gets `415 {"detail":"Content-Type must be application/json"}` and no tool runs: no header at all, `text/plain`, a form type, `text/json`, `application/vnd.api+json`. The rule applies to local and remote requests alike, and to a tool name that does not exist. The reason: a browser lets a page on another site send `text/plain` or a form to your server without asking first; for `application/json` it asks first with a preflight, which the server does not grant.

- **`curl`.** `curl -d '{...}'` alone sends a form type. Add `-H "Content-Type: application/json"`, as every example on this page does.
- **A tool without arguments** is still called with a JSON body: `{}`. A `POST` with no body and no `Content-Type` gets `415`.
- **Before authentication.** With auth on, a request with no credential and a non-JSON body gets `415`, not `401`: the check runs before routing.
- **Routes of your own.** The rule covers every `POST` under `/tools/` and its v0.6 alias. A route you add elsewhere is not covered: if it changes anything, parse its body as JSON only, and check the `Content-Type` yourself. Never let a `GET` route change anything or run a tool or an agent: a cross-site `GET` carries no `Origin`, so no check here stops it.
- **The log.** `refused media-type: POST "/tools/add" content-type="text/plain" advice="send the header Content-Type: application/json; with curl, add it with -H"`. A missing header is written `<missing>`.

### Documentation routes need the credential {#documentation-routes}

With `auth_mode` `bearer` or `api-key`, FastAPI's documentation routes `/docs`, `/openapi.json` and `/redoc`, and the Swagger UI's OAuth2 redirect page `/docs/oauth2-redirect`, need the same credential as the tool routes. Without it, or with a wrong one, each answers `401`, to `GET` and `HEAD` alike (a `GET` gets the body `{"detail":"Authentication required"}`), whatever `dashboard_requires_auth` and `introspection_requires_auth` are. `/introspection/permissions` lists, in `gated_routes`, the ones that exist. With `dashboard_requires_auth=false` or `introspection_requires_auth=false`, `/tools` or `/introspection/tools` still gives the same tool data without a credential. With `auth_mode=none` the documentation routes answer without a credential, as every other route does then.

A browser does not send the credential, so with auth on it cannot open `/docs` or `/redoc`: it shows the `401` body. Read the schema, which lists every tool's name, description and argument schema, with `curl` ([on a computer with a proxy, read this first](#enabling-api-key)):

```bash
curl -H "Authorization: Bearer $CANTUS_SERVE_BEARER_TOKEN" http://127.0.0.1:8765/openapi.json
```

With `api-key`, send `-H "X-API-Key: $CANTUS_SERVE_API_KEY"` instead.

- **Other paths.** `docs_url`, `openapi_url` and `redoc_url` move the three routes, and the moved routes need the credential the same way. The redirect page stays at `/docs/oauth2-redirect` whatever `docs_url` is; it exists while `docs_url` and `openapi_url` are both set.
- **A fixed path outside `/channels/`.** A `docs_url`, `openapi_url` or `redoc_url` that starts with `/channels/`, or that contains a `{` (the mark of a path parameter), is refused when the server is built: `serve()` raises `ValueError`, and `cantus serve` prints the error and exits with status 1. A documentation route has a fixed path, so a parameter is not accepted. Routes declared under `/channels/` skip the remote gate and the `Host` and `Origin` checks ([local and remote requests](#local-and-remote-requests)). With `auth_mode=none`, a documentation route there could be read by remote requests that the other routes refuse, and by a web page using DNS rebinding.
- **Through a relay.** With auth on, a request through a relay without a credential gets the route's `401`; with a valid one it is served whatever its `Host` ([the `Host` check](#host-check)). A request that carries an `Origin` must still pass [the `Origin` check](#origin-check).
- **A FastAPI version cantus does not know.** With auth on, `serve()` raises `RuntimeError` if the documentation routes it finds on the new application are not the ones the settings call for. A FastAPI upgrade that registers these routes under other paths then stops the server at startup, where it would otherwise leave a route without the credential check. `cantus serve` prints the message as one `cantus serve: error: …` line and exits with status 1.

Switch the routes off for everyone with `Settings(docs_url=None, openapi_url=None, redoc_url=None)`, or, in bash, by setting the three variables to empty values before `cantus serve`:

```bash
export CANTUS_SERVE_DOCS_URL=
export CANTUS_SERVE_OPENAPI_URL=
export CANTUS_SERVE_REDOC_URL=
```

A request that passes the checks above then gets `404` from each route; with `openapi_url` off, `/docs` and `/redoc` are off too. Only the bash form is shown: in PowerShell and cmd, an empty assignment can delete the variable instead of setting it empty, and that case has not been verified.

### Design notes

- **Constant-time compare**: token comparison uses `hmac.compare_digest` to prevent a timing oracle from guessing a token prefix. A plain `==` comparison can short-circuit in some Python implementations and leak the length difference.
- **401 does not distinguish a missing token from a wrong one**: every authentication failure (missing header, wrong token, malformed format, unknown mode) returns HTTP 401 with the byte-identical body `{"detail": "Authentication required"}`. A differentiated error message would help an attacker tell "did I find the right header name?" from "did I guess the token content?", which is the analog of username enumeration.
- **`SecretStr` does not leak**: the `api_key` and `bearer_token` fields are typed as `pydantic.SecretStr`. pydantic's built-in masking guarantees that `repr(settings)`, `settings.model_dump_json()`, `serve(registry).openapi()`, and any log line `cantus.serve` produces never contain the plaintext token (tests verify this with a chain of four `assert "<token>" not in <surface>` assertions).
- **`cantus-agent[security]` extras**: a documentary alias whose dependency closure is identical to `cantus-agent[serve]` (no new third-party packages, and no break to the existing `[tool.uv]` `conflicts` pairs). Downstream can write `pip install "cantus-agent[security]"` to express install intent.

## Testing your server {#testing-your-server}

You can send requests to the app without starting a server. FastAPI's `TestClient` calls it in the same process, with `registry` from the [quick start](#quick-start):

```python
from fastapi.testclient import TestClient

from cantus.config import Settings
from cantus.serve import serve

test_app = serve(registry, settings=Settings(auth_mode="none"))
client = TestClient(test_app, base_url="http://127.0.0.1:8765")

def call(label, headers=None):
    headers = {"Content-Type": "application/json", **(headers or {})}
    answer = client.post("/tools/my_tool", content='{"value": "hi"}', headers=headers)
    body = answer.json()
    print(f"{label}: {answer.status_code} {body.get('result') or body['detail']}")

call("allowed")
call("foreign Host", {"Host": "attacker.example"})
call("foreign Origin", {"Origin": "https://attacker.example"})
call("wrong type", {"Content-Type": "text/plain"})
call("relayed", {"X-Forwarded-For": "203.0.113.7"})
```

You should see:

```text
allowed: 200 hi
foreign Host: 400 Host not allowed
foreign Origin: 403 Origin not allowed
wrong type: 415 Content-Type must be application/json
relayed: 403 Remote access requires authentication
```

The first call is an ordinary local one. The other four are the refusals described under [Authentication](#authentication): the [`Host` check](#host-check), the [`Origin` check](#origin-check), the [JSON-only rule](#json-only) and the [remote gate](#local-and-remote-requests). Each refusal is also a `WARNING` record of the `cantus.serve` logger; unless you configured logging, Python prints its text on stderr, starting with `refused`. Two warnings there need no action: `serve()` without auth says that `/introspection` is readable, and Starlette may say that using `httpx` with its test client is deprecated.

- **The base URL must be `localhost` or a loopback IP address**, as in `base_url="http://127.0.0.1:8765"`. The server takes the address a request arrived on from the base URL, so with `TestClient`'s default, `http://testserver`, every request counts as remote: with `auth_mode` `none` it gets `403`, or `400` for its `Host` if you set the opt-out. With auth on, the tool routes answer it as usual, but a route that needs no credential gives `400` unless the request carries a valid one. The same goes for `httpx.ASGITransport`. `client.websocket_connect("/ws")` ignores the base URL and uses `testserver`: give it the full address, `ws://127.0.0.1:8765/ws`.
- **To test an `allowed_hosts` name**, keep the loopback base URL and send the name as a header: `headers={"Host": "dev.local"}`. The name as the base URL makes the request remote.
- **To test an own origin**, send an `Origin` with the port of the base URL, here `http://127.0.0.1:8765`.

## Dashboard endpoints

When `Settings.dashboard is True` (the default), `serve()` mounts the three extra read-only endpoints below.

With auth on, they need the credential too, unless you set `dashboard_requires_auth` to false; without it they answer `401`. Add the header to the examples below: `-H "Authorization: Bearer $CANTUS_SERVE_BEARER_TOKEN"`, or with `api-key` `-H "X-API-Key: $CANTUS_SERVE_API_KEY"`. On a computer with a proxy, [read this first](#enabling-api-key).

### `GET /tools`

Returns the `spec_for_llm()` output for every tool in the registry, typed as `list[dict]`. Each entry has the three-key shape `{"name", "description", "args_schema"}`:

```bash
curl http://127.0.0.1:8765/tools
```

```json
[
  {"name": "search_book", "description": "...", "args_schema": {"type": "object", "properties": {"title": {"type": "string"}}, "required": ["title"]}},
  {"name": "summarize",   "description": "...", "args_schema": {...}}
]
```

### `GET /health`

A liveness probe; the response is always a two-key dict:

```json
{"status": "ok", "cantus_version": "0.7.3"}
```

`cantus_version` is the runtime-resolved `cantus.__version__`. CI and monitoring can use this string to confirm which cantus version is deployed.

### `GET /events`

Returns the most recent events from the EventStream persistence layer, oldest-first within the page. It accepts two query parameters:

| Query param | Type | Default | Max |
| --- | --- | --- | --- |
| `limit` | `int` | `100` | `1000` |
| `offset` | `int` | `0` | — |

```bash
curl 'http://127.0.0.1:8765/events?limit=20&offset=0'
```

If the EventStream is not configured or no events have been recorded yet, the endpoint returns an empty list `[]` with HTTP `200` (**not** `404`).

`serve()` does not wire a persistence layer for you. Attach one to the app after building it, otherwise the endpoint always answers `[]`:

```python
from cantus import JsonLinesPersistence
from cantus.serve import serve

app = serve(registry)
app.state.event_persistence = JsonLinesPersistence("events.jsonl")
```

The endpoint returns each event as your code stored it, with nothing redacted: if you store an agent's events, the arguments and results of its tools are in the answer (`serve()` adds nothing to this store itself, not even for tool calls over HTTP). With `auth_mode=none` or `dashboard_requires_auth=false`, a request needs no credential to read them.

### Turning the dashboard off

Pass `Settings(dashboard=False)` and all three endpoints become `404`, while every tool invoke endpoint (`POST /tools/<name>`) is **unaffected**:

```python
from cantus.config import Settings

app = serve(registry, settings=Settings(dashboard=False))
# GET /tools  -> 404
# GET /health  -> 404
# GET /events  -> 404
# POST /tools/search_book -> 200 (as usual)
```

### Reserved paths: tool names cannot collide

The names `tools`, `health`, and `events` are reserved for the dashboard (the alias period reserves one more name, listed in the [Tool page's migration section](./tool.md#migrating-from-skill)). If any tool in the registry has a `spec_for_llm()["name"]` equal to one of these reserved names, `serve(...)` raises `ValueError` during app build, with a message containing the literal `"reserved dashboard path"`. Two more names are reserved the same way: `channels` (`"reserved channel path"`) and `introspection` (`"reserved introspection path"`).

```python
@tool
def health() -> str:
    """A name the dashboard reserves."""
    return "fine"

try:
    serve(Registry(tools=[health]))
except ValueError as error:
    print("ValueError:", error)
```

It prints `ValueError: Tool name 'health' collides with a reserved dashboard path (reserved dashboard path)`.

This guard **fires in both** the `dashboard=True` and `dashboard=False` cases — the reserved paths are constant and do not float with the setting.

## Introspection endpoints

When `Settings.introspection is True` (the default), `serve()` mounts an extra group of read-only `/introspection/*` endpoints that project cantus's existing runtime state (the tool registry, auth configuration, attached channels, and EventStream) into a stable JSON read-model. It **observes only** and never changes any registry, settings, session, channel, or event-stream state. It runs in parallel with the dashboard and each toggles **independently**.

| Endpoint | Contents |
| --- | --- |
| `GET /introspection/tools` | The `spec_for_llm()` projection of every tool in the registry |
| `GET /introspection/sessions` | The most recently dispatched runs (a bounded, read-only `SessionTracker`) |
| `GET /introspection/permissions` | The auth settings (`auth_mode` and the two `*_requires_auth` flags, which have no effect while `auth_mode` is `none`) and the list of paths that need a credential now; **never** the token values |
| `GET /introspection/queues` | The queue depth of each channel (a channel without this capability is listed with `depth=null`) |
| `GET /introspection/workflows/{run_id}` | The Action/Observation step trace for a single run (see the redaction contract below) |
| `GET /introspection/dataflow` | The static component topology derived from the registry plus channels (nodes plus edges) |
| `GET /introspection` | A roll-up of the slices above (excluding the per-run workflows) |

### Enabling and auth gating

`/introspection` is controlled by two flags, each independent of the dashboard:

- `introspection` (default `True`): whether to mount the whole group of endpoints. With `Settings(introspection=False)`, they all return `404`, while the dashboard and tool invoke endpoints are unaffected.
- `introspection_requires_auth` (default `True`): when `auth_mode != NONE`, whether the whole `/introspection/*` group (**including** `/introspection/workflows/{run_id}`) is wrapped with `require_auth`. Set `False` to allow anonymous reads, matching the behavior of `dashboard_requires_auth`.

> ⚠️ **The `auth_mode=none` config cliff**: when `auth_mode` is `none` (the default), there is no authentication to apply, so `introspection_requires_auth` (and `dashboard_requires_auth`) **are ignored** and `/introspection` is readable by every local request (and by remote ones too if you set the opt-out, where a request through a relay must still pass the [`Host` check](#host-check); otherwise remote requests get `403`). In this situation (`auth_mode=none` and `introspection` enabled), `serve()` emits a `UserWarning` during app build stating that `/introspection` is currently accessible without authentication (the message **contains no** token). Once you expose the server beyond loopback (binding `0.0.0.0`, attaching a tunnel), switch `auth_mode` to `bearer` or `api-key` and introspection is protected along with everything else. The same holds on loopback: a web page open in your browser can send requests to a server on `127.0.0.1`. It cannot read `/introspection` (a browser does not let a page read another site's answers, and the [`Host` check](#host-check) closes the way around that through DNS rebinding) and a request it sends cannot run a tool (the [`Origin` check](#origin-check) and the [JSON-only rule](#json-only)), but any other program on the machine can do both. While auth is off, a web page may still get around these checks. For example, the server sends no header against framing, so a page can put `/docs` in an iframe and may trick you into clicking there (the click itself was not tested). It can also use a page of your own that writes its input into HTML unescaped; for this and other cases see [own origins](#origin-check). With auth on, `/docs` answers `401` and a call without the credential runs no tool.

### The workflow-trace summary redaction contract

`GET /introspection/workflows/{run_id}` projects that run's EventStream into ordered steps, each with four fields: `index`, `kind`, `type`, and `summary`. The `summary` is a **structural projection that carries no values**:

- `CallToolAction` → the tool name plus a sorted list of argument **key names** (no argument values)
- `ToolObservation` → the tool name plus the result **type name** (no result value)
- `ToolErrorObservation` → the tool name only (no exception type, no exception message)
- other types → the event type name (no field values)

Argument values, result values, and raw exception messages can carry secrets or PII, so none of them are projected; the step's `kind`, `type`, and ordering stay intact. An unknown `run_id` returns `404`. The TUI Inspector (`cantus tui`, see [`docs/tui.md`](../tui.md)) shows what the server sends; `cantus serve` sends only the redacted summary.

## Channel Protocol

`cantus.serve.channel.Channel` is a `typing.Protocol` decorated with `@typing.runtime_checkable`, so downstream code can use `isinstance(obj, Channel)` for duck-typing checks. The Protocol specifies only two methods:

```python
from typing import Protocol, runtime_checkable

@runtime_checkable
class Channel(Protocol):
    def receive(self) -> dict: ...
    def send(self, message: dict) -> None: ...
```

Any class that provides both methods automatically conforms; it does **not** need to inherit from a `Channel` ABC (this follows the `typing.Protocol` style adopted in the protocol reorganization).

### `LocalMockReceiver` — in-process FIFO test stub

`cantus.serve.channel` ships one in-process stub: `LocalMockReceiver`, a pure in-memory `collections.deque[dict]` FIFO queue with no external dependencies and no network I/O. It exists for smoke tests: pytest uses it to check that `serve(...)` composes with the Memory protocol and the agent layer without one stepping on another. It is **not for production use**.

```python
from cantus.serve.channel import LocalMockReceiver

ch = LocalMockReceiver()
ch.send({"a": 1})
ch.send({"a": 2})

assert ch.receive() == {"a": 1}   # FIFO, the left side pops first
assert ch.receive() == {"a": 2}

try:
    ch.receive()
except IndexError as error:
    print("IndexError:", error)  # LocalMockReceiver queue is empty
```

Passing `send()` a non-dict (including `None`, `str`, or a list) raises `TypeError("LocalMockReceiver.send expects dict ...")`.

### `app.state.channels` — getting the channel list

When you pass channels via the `channels=[...]` keyword to `serve(...)`, they are stored as-is on the FastAPI app's `app.state.channels`. Host code can inspect them or wire up an out-of-band consumer after the server starts, with no need to re-run `serve(...)`:

```python
from cantus.serve.channel import LocalMockReceiver

ch = LocalMockReceiver()
app = serve(registry, channels=[ch])

assert app.state.channels == [ch]
```

### Real channel implementations

The real channel implementations for LINE, Telegram, Discord, and Google Chat ship as part of the channel-gateway work (the earlier serve release defined only the Protocol plus the in-memory stub). For each platform's wiring (webhook / WebSocket / Pub/Sub, signature verification, outbound replies) and operational steps, see the matching cookbook:

- [`../channels/line.md`](../channels/line.md), [`../channels/telegram.md`](../channels/telegram.md) (webhook gateway)
- [`../channels/discord.md`](../channels/discord.md) (WebSocket Gateway; Ed25519 interactions over HTTP, which it cannot reply to yet)
- [`../channels/google-chat.md`](../channels/google-chat.md) (Pub/Sub; receives messages, cannot reply yet)

All four adapters satisfy the same two-method `Channel` Protocol shown above — the shape has not changed since the first serve release. Adding a new adapter means writing a class with `receive` and `send`; it never touches the Protocol.
