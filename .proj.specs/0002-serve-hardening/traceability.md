# Traceability: serve hardening

This file is the single source of truth for the epic. `spec.en.md` is derived from it: every
acceptance criterion (AC) there is reached from at least one row here, and every row reaches an AC.
Decisions come from the stage-1 grilling confirmed on 2026-12-05 (`requirement.md`), the interface
confirmation at `/to-spec` (S1–S3), and the user's adjudication of review round 1 on 2026-12-05
(the local/remote classification, recorded in `review/round-1.md`, "Adjudication"). Where this
file and the spec disagree, fix this file first.

## 1. Terms used in this epic

| Term | Meaning in this epic |
|---|---|
| **Loopback address** | The hostname `localhost` (any case), or an IP literal for which `ipaddress.ip_address(...).is_loopback` is true (`127.0.0.0/8`, `::1`), or an IPv4-mapped IPv6 literal whose mapped IPv4 address is loopback (`::ffff:127.0.0.1`). IPv6 literals may be written with or without brackets. Nothing is resolved through DNS. |
| **Loopback bind** | `Settings.host` is a loopback address. Any other value, including `0.0.0.0`, `::` and other hostnames, is a **non-loopback bind**. Used only by the startup refusal. |
| **Connection address** | The local address and port of the connection a request arrived on, as the ASGI server reports it in `scope["server"]` (uvicorn: the accepted socket's `getsockname()`). Absent when the server reports none (for example a Unix socket). |
| **Forwarding header** | Any of `Forwarded`, `X-Forwarded-For`, `X-Real-IP`, `CF-Connecting-IP`, compared case-insensitively, with any value. |
| **Remote request** | A request whose connection address is present and not a loopback address, or that carries a forwarding header. |
| **Local request** | Any request that is not remote, including one with no connection address. |
| **Guarded request** | An HTTP or WebSocket request whose path does not start with `/channels/`. The path is the request path before routing, so the definition covers unregistered paths, routes added to the app after `serve()` returns, and a `WebhookChannel` that mounts outside `/channels/`. The `lifespan` scope is not a request and passes through. |
| **Allowed host names** | `localhost`, every loopback IP literal, and every entry of `Settings.allowed_hosts`. Compared with the host name of the `Host` header, port removed, case-insensitively. |
| **Own origins** | `http://<h>:<p>` where `<h>` is `localhost` or a loopback IP literal (IPv6 in brackets) and `<p>` is the connection address's port. None when the connection address is absent. |
| **Allowed origins** | Own origins plus every entry of `Settings.allowed_origins`. Origins are compared after normalising: scheme and host lower-cased, a default port (`:80` for `http`, `:443` for `https`) removed. |
| **Refusal** | A response produced by this epic's guard before routing. No route handler runs, no Tool body runs, and no session is recorded. |
| **Ticket build** | ADR-0018's ticket build: cantus installed from a wheel built from the ticket branch's last commit, used for that ticket's stage 8. |

## 2. Interface shapes

### 2.1 Settings (new fields)

```python
class Settings(BaseSettings):          # env prefix CANTUS_SERVE_
    ...
    allowed_hosts: list[str] = []          # CANTUS_SERVE_ALLOWED_HOSTS='["dev.local"]'
    allowed_origins: list[str] = []        # CANTUS_SERVE_ALLOWED_ORIGINS='["http://dev.local:8765"]'
    allow_unauthenticated_remote: bool = False   # CANTUS_SERVE_ALLOW_UNAUTHENTICATED_REMOTE=true
```

Validation at construction (a `pydantic.ValidationError` naming the field):

- `allowed_hosts` entry: a host name or IP literal; rejected if empty, if it contains `:` other
  than inside an IPv6 literal, `/`, whitespace or `*`.
- `allowed_origins` entry: `scheme://host[:port]` with scheme `http` or `https`; rejected if it is
  `null`, contains `*`, a path (including a trailing `/`), a query, or whitespace.
- A list environment value that is not a JSON list raises pydantic-settings' error at construction.

### 2.2 `serve()` and the CLI

- `serve(registry, *, channels=None, settings=None)` keeps its signature. New: it raises
  `ValueError` when the bind is non-loopback, `auth_mode` is `none` and
  `allow_unauthenticated_remote` is false. The message contains the literal substrings
  `--allow-unauthenticated-remote`, `bearer` and `api-key`.
- When `allow_unauthenticated_remote` is true and `auth_mode` is `none`, `serve()` emits one
  `UserWarning` whose message contains the literal substring
  `allow_unauthenticated_remote is set` and states that other machines and web pages (through DNS
  rebinding) can run every Tool without authentication. With auth on, the field has no effect and
  no such warning is emitted.
- `cantus serve` gains `--allow-unauthenticated-remote` (store-true; it sets the field to true and
  cannot set it to false). A `ValueError` from `serve()` and a settings validation error are both
  printed as `cantus serve: error: <message>` on stderr with exit code 1, without binding.

### 2.3 Refusals

The guard runs on every guarded request before routing. The first failing check answers:

| Order | Applies to | Check | Status | Body `detail` |
|---|---|---|---|---|
| 1 | local | `Host` header present exactly once and its host name is an allowed host name | 400 | `Host not allowed` |
| 2 | local | `Origin` header absent, or present exactly once and an allowed origin (an empty value is not) | 403 | `Origin not allowed` |
| 1 | remote | `auth_mode` is not `none`, or `allow_unauthenticated_remote` is true | 403 | `Remote access requires authentication` |
| 3 | both, `POST` with path under `/tools/` or `/skills/` | `Content-Type` present and its media type, parameters removed and lower-cased, is `application/json` | 415 | `Content-Type must be application/json` |

- Each refusal body is the JSON object `{"detail": "<text above>"}`; it echoes no header value.
- Each refusal writes one log record at level `WARNING` to the logger `cantus.serve`, naming the
  check, the method and path, and the refused value (the `Host` or `Origin` header, the media type,
  or for the remote gate the connection address and the names of the forwarding headers present),
  with control characters escaped and each value cut to 200 characters.
- Authentication (`401 Authentication required`, existing) runs after the guard, in the route's
  dependencies, as today; for a WebSocket request the guard closes the connection with code 1008
  instead of answering.
- A refused request to a legacy `/skills/*` path carries no `Deprecation` or `Link` header: the
  refusal happens before routing (an explicit exception to epic 0001's AC-27).

### 2.4 Documentation routes

With `auth_mode` `bearer` or `api-key`, the routes named by `docs_url`, `openapi_url`,
`redoc_url`, and FastAPI's Swagger OAuth2 redirect route (`<docs_url>/oauth2-redirect`, present
only when `docs_url` is set) require the same authentication as `/tools`, regardless of
`dashboard_requires_auth` and `introspection_requires_auth`. A URL setting that is `None` or the
empty string switches its route off; with `openapi_url` off, `/docs` and `/redoc` are not
registered (as FastAPI does). The re-registered routes are excluded from `/openapi.json` and appear
in `/introspection/permissions`' `gated_routes`. With auth `none` the routes stay as today.

## 3. Matrix: {type × field × boundary} → expected behaviour → AC

Rows are grouped by public test boundary. "—" in the boundary column means the nominal case. Unless
a row says otherwise: the app is built by `serve()` with a registry holding one Tool `add(a, b)` that
records each call; `Settings()` defaults (host `127.0.0.1`, port 8765, auth `none`); requests are
`POST /tools/add` with `Content-Type: application/json` and body `{"a": 1, "b": 2}`, sent through an
in-process HTTP client whose connection address is `127.0.0.1:8765`, with `Host: 127.0.0.1:8765`
and no `Origin`; the expected success is 200 `{"result": 3}` with one recorded call.

### 3.1 Request classification (boundary: HTTP request to the app from `serve()`)

| Row | Type | Field / input | Boundary | Expected behaviour | AC |
|---|---|---|---|---|---|
| TR-01 | request | connection address `192.168.1.5:8765`, auth `none` | remote by address | 403 `Remote access requires authentication`; no call recorded | AC-01 |
| TR-02 | request | connection address `127.0.0.1:8765` with each forwarding header in turn (`Forwarded`, `X-Forwarded-For`, `X-Real-IP`, `CF-Connecting-IP`, any case) | remote by header (tunnels, proxies) | 403 `Remote access requires authentication` each | AC-01 |
| TR-03 | request | connection address `::1`, `127.0.0.2`, `::ffff:127.0.0.1` | other loopback addresses | local; 200 | AC-01 |
| TR-04 | request | no connection address (`scope["server"]` absent) | Unix socket | local; 200 | AC-01 |
| TR-05 | request | remote (TR-01 and TR-02), auth `bearer`, valid token | remote, authenticated | 200; no `Host` or `Origin` check (foreign `Host` and `Origin` accepted) | AC-01 |
| TR-06 | request | remote, auth `bearer`, no token | remote, unauthenticated | 401 `Authentication required` | AC-01 |
| TR-07 | request | remote, auth `none`, `allow_unauthenticated_remote=True` | opt-out | 200 | AC-01 |
| TR-08 | request | remote, auth `bearer` with `dashboard_requires_auth=False`, `GET /tools` without token | existing per-route flag | 200 (the flag applies as today) | AC-01 |

### 3.2 `Host` check, local requests

| Row | Type | Field / input | Boundary | Expected behaviour | AC |
|---|---|---|---|---|---|
| TR-09 | request | `Host` `localhost:8765`, `LOCALHOST:8765`, `127.0.0.1:9000`, `127.0.0.2:8765`, `[::1]:8765`, `127.0.0.1` (no port) | loopback names, any port, case | 200 each | AC-02 |
| TR-10 | request | `Host: attacker.example:8765` | DNS rebinding | 400 `Host not allowed`; no call recorded | AC-02 |
| TR-11 | request | foreign `Host` on `GET /openapi.json`, `/docs`, `/redoc`, `/tools`, `/skills`, `/health`, `/events`, `/introspection`, `/introspection/sessions`, `/introspection/workflows/x`, `/introspection/tools`, `/introspection/skills`, `/introspection/permissions`, `/introspection/queues`, `/introspection/dataflow`, `POST /skills/add`, and an unregistered `GET /nope` | every route kind, unregistered path | 400 each | AC-02 |
| TR-12 | request | no `Host`; two `Host` headers | missing, duplicate (ASGI level) | 400 each | AC-02 |
| TR-13 | settings | `allowed_hosts=["dev.local"]`, `Host: DEV.local:1234` | configured name, any port, case | 200 | AC-02 |
| TR-14 | request | foreign `Host` on `POST /channels/line` (mounted LINE channel), on `/channels/discord/interactions` (mounted Discord channel) | unguarded paths | no `Host` check; the channel's signature check answers as before (401 `Authentication required` for a bad signature) | AC-02 |
| TR-15 | app | a route added with `app.add_api_route("/extra", ...)` after `serve()` returns; a `WebhookChannel` mounting `/hooks/x` | routes outside `/channels/` | guarded: foreign `Host` → 400 | AC-02 |

### 3.3 `Origin` check, local requests

| Row | Type | Field / input | Boundary | Expected behaviour | AC |
|---|---|---|---|---|---|
| TR-16 | request | no `Origin` | non-browser client | 200 | AC-03 |
| TR-17 | request | `Origin` `http://127.0.0.1:8765`, `http://localhost:8765`, `http://[::1]:8765`, `HTTP://LOCALHOST:8765` | own origins (Swagger UI "Try it out"), case | 200 each | AC-03 |
| TR-18 | request | `Origin: http://localhost:8899` | another local port (the C2 probe page) | 403 `Origin not allowed`; no call recorded | AC-03 |
| TR-19 | request | `Origin` `https://evil.example`, `null`, empty value, `https://127.0.0.1:8765`, `http://localhost` (no port); two `Origin` headers | foreign, opaque, empty, scheme, missing port, duplicate | 403 each | AC-03 |
| TR-20 | request | foreign `Origin` on `GET /openapi.json`, `GET /introspection/sessions` and `OPTIONS /tools/add` | read routes, preflight | 403 each | AC-03 |
| TR-21 | request | own `Origin` on `OPTIONS /tools/add` | own preflight | 405 (no CORS handling is added) | AC-03 |
| TR-22 | settings | `allowed_origins=["http://dev.local:8765"]` with `Origin` `http://dev.local:8765` and `HTTP://DEV.LOCAL:8765`; `allowed_origins=["http://dev.local:80"]` with `Origin: http://dev.local` | configured, case, default port | 200 each | AC-03 |
| TR-23 | settings | `allowed_hosts=["dev.local"]`, `allowed_origins=[]`, `Host: dev.local:8765`, `Origin: http://dev.local:8765` | origin equal to the request's own `Host` | 403: own origins come from the connection address, never from the request | AC-03 |
| TR-24 | request | no connection address, `Origin: http://localhost:8765` | own origins undefined | 403 | AC-03 |
| TR-25 | request | foreign `Origin` on `/channels/line` | unguarded path | no `Origin` check | AC-03 |
| TR-26 | request | WebSocket handshake to a guarded path with a foreign `Origin` | WebSocket | connection closed with code 1008 | AC-03 |

### 3.4 Check order, response shape and logging

| Row | Type | Field / input | Boundary | Expected behaviour | AC |
|---|---|---|---|---|---|
| TR-27 | request | local: foreign `Host`, foreign `Origin`, `text/plain`, auth `bearer`, no token | every check fails | 400 | AC-04 |
| TR-28 | request | local: allowed `Host`, foreign `Origin`, `text/plain`, auth `bearer`, no token | `Origin` onward fail | 403 `Origin not allowed` | AC-04 |
| TR-29 | request | local: allowed `Host`, no `Origin`, `text/plain`, auth `bearer`, no token | media type and auth fail | 415 (the guard answers before the auth dependency) | AC-04 |
| TR-30 | request | remote, auth `none`, `text/plain` | remote gate and media type fail | 403 `Remote access requires authentication` | AC-04 |
| TR-31 | request | every refusal of TR-10, TR-18, TR-01, TR-33 | response and log | body is exactly `{"detail": "<text>"}`, no header value echoed; one `WARNING` record on logger `cantus.serve` naming the check, method, path and the escaped, truncated refused value; `/introspection/sessions` gains no entry | AC-04 |
| TR-32 | request | refused `POST /skills/add` | legacy alias | no `Deprecation` or `Link` header | AC-04 |

### 3.5 JSON body required

| Row | Type | Field / input | Boundary | Expected behaviour | AC |
|---|---|---|---|---|---|
| TR-33 | request | `Content-Type: text/plain` with a JSON body | simple cross-site request shape | 415; no call recorded | AC-05 |
| TR-34 | request | no `Content-Type`; empty value; `application/x-www-form-urlencoded`; `multipart/form-data`; `text/json`; `application/vnd.api+json` | missing, form, near-JSON types | 415 each | AC-05 |
| TR-35 | request | `application/json; charset=utf-8`; `Application/JSON` | parameters, case | 200 each | AC-05 |
| TR-36 | request | `POST /skills/add` with `text/plain`; `POST /tools/unknown` with `text/plain` | alias, unknown Tool | 415 each (before routing) | AC-05 |
| TR-37 | request | remote, auth `bearer`, valid token, `text/plain` | remote | 415 | AC-05 |
| TR-38 | request | `POST /channels/line` with its platform content type | unguarded path | no media-type check | AC-05 |

### 3.6 Settings fields (boundary: `cantus.config.Settings`)

| Row | Type | Field / input | Boundary | Expected behaviour | AC |
|---|---|---|---|---|---|
| TR-39 | Settings | the three new fields | not set | `[]`, `[]`, `False` | AC-06 |
| TR-40 | Settings | `CANTUS_SERVE_ALLOWED_HOSTS='["a","b"]'`, `CANTUS_SERVE_ALLOWED_ORIGINS='["http://a:1"]'`, `CANTUS_SERVE_ALLOW_UNAUTHENTICATED_REMOTE=true` | environment | parsed into the fields | AC-06 |
| TR-41 | Settings | `allowed_hosts` entries `""`, `"dev.local:8765"`, `"*"`, `"a b"`, `"a/b"` | invalid host entries | `ValidationError` naming `allowed_hosts` | AC-06 |
| TR-42 | Settings | `allowed_origins` entries `"null"`, `"*"`, `"http://a:1/"`, `"http://a:1/x"`, `"ftp://a"`, `"a:1"` | invalid origin entries | `ValidationError` naming `allowed_origins` | AC-06 |
| TR-43 | Settings | `CANTUS_SERVE_ALLOWED_HOSTS=dev.local` (not JSON) | malformed environment | construction raises; through `cantus serve` the message is printed as `cantus serve: error: ...`, exit 1 | AC-06 |

### 3.7 Startup refusal (boundary: `serve()` and `cantus serve`)

| Row | Type | Field / input | Boundary | Expected behaviour | AC |
|---|---|---|---|---|---|
| TR-44 | `serve()` | `host` in `"0.0.0.0"`, `"::"`, `"192.168.1.5"`, `"myhost"` with auth `none` | non-loopback, unauthenticated | `ValueError` containing `--allow-unauthenticated-remote`, `bearer` and `api-key`; no app returned | AC-07 |
| TR-45 | `serve()` | `host` in `"127.0.0.1"`, `"127.0.0.2"`, `"localhost"`, `"LOCALHOST"`, `"::1"`, `"[::1]"` with auth `none` | loopback | app built, no opt-out warning | AC-07 |
| TR-46 | `serve()` | `host="0.0.0.0"`, auth `bearer` or `api-key` with its token | authenticated | app built, no opt-out warning | AC-07 |
| TR-47 | `serve()` | auth `none`, `allow_unauthenticated_remote=True`, with `host` `"0.0.0.0"` and with `"127.0.0.1"` | opt-out | app built; exactly one `UserWarning` containing `allow_unauthenticated_remote is set` | AC-07 |
| TR-48 | `serve()` | auth `bearer`, `allow_unauthenticated_remote=True` | opt-out with auth | app built; no warning containing that substring | AC-07 |
| TR-49 | CLI | `cantus serve --host 0.0.0.0 --registry-import ...`; and `CANTUS_SERVE_HOST=0.0.0.0` with no `--host` | auth `none` by default | stderr `cantus serve: error:` with TR-44's message; exit 1; no port bound | AC-08 |
| TR-50 | CLI | `--allow-unauthenticated-remote` (with `--host 127.0.0.1`); and `CANTUS_SERVE_ALLOW_UNAUTHENTICATED_REMOTE=true` without the flag | opt-out via flag, via env | the server starts; TR-47's warning text appears on stderr | AC-08 |
| TR-51 | CLI | `cantus serve --help` | help text | lists `--allow-unauthenticated-remote` | AC-08 |

### 3.8 Documentation routes (boundary: HTTP request, local, allowed `Host`)

| Row | Type | Field / input | Boundary | Expected behaviour | AC |
|---|---|---|---|---|---|
| TR-52 | request | auth `bearer` and auth `api-key`, `GET` the four documentation routes without credentials; with a wrong credential | auth on | 401 each | AC-09 |
| TR-53 | request | same with valid credentials | auth on | 200 each | AC-09 |
| TR-54 | settings | auth `bearer` with `dashboard_requires_auth=False` and `introspection_requires_auth=False` | other flags off | the four routes still answer 401 without credentials | AC-09 |
| TR-55 | request | auth `none` | auth off | 200 each | AC-09 |
| TR-56 | settings | `docs_url`, `openapi_url`, `redoc_url` each set to `None` and to `""`, auth on and off | switched off | 404 for that route; with `openapi_url` off, `/docs` and `/redoc` answer 404; the app builds | AC-09 |
| TR-57 | app | auth `bearer` | schema and permissions | `/openapi.json` lists none of the four routes; `/introspection/permissions`' `gated_routes` lists them | AC-09 |

### 3.9 TUI rendering (boundary: `cantus tui` driven by a stubbed client, Textual pilot)

Crafted strings used below: `"]x[/]"`, `"][@click=app.quit]x"`, `"[bold]b[/bold]"`, and
`"\x1b]52;c;aGk=\x07"` (an OSC 52 clipboard write).

| Row | Type | Field / input | Boundary | Expected behaviour | AC |
|---|---|---|---|---|---|
| TR-58 | server data | crafted strings as session `id`, `source`, `status`, `started_at` | Sessions pane | shown literally; no `MarkupError`; clicking does not quit | AC-10 |
| TR-59 | server data | crafted strings as argument keys in a recorded run, and as step `index`, `kind`, `type` and summary | Inspector pane and header | shown literally | AC-10 |
| TR-60 | server data | crafted strings as Tool name, description and `args_schema.properties` keys | Tools pane | shown literally | AC-10 |
| TR-61 | server data | crafted strings as channel name and kind, health version, permissions fields, dataflow node and edge labels | Queue, Health, Permissions, Dataflow panes | shown literally | AC-10 |
| TR-62 | server data | the OSC 52 string in any field above | terminal control characters | every C0 and C1 control character other than newline is shown as a visible `\xNN` escape; nothing is written to the terminal as a control sequence | AC-10 |
| TR-63 | server data | duplicate session ids; a list item that is not an object; `properties` that is not an object; `depth` or `event_count` that is not an integer | malformed structure | the affected row or cell shows `?`; the app keeps running; the next poll still updates every pane | AC-10 |
| TR-64 | client | the server answers 400 or 403 | refused by the guard | the Health pane shows the status and the `detail` text instead of "server unreachable" | AC-10 |

The exported helpers `format_step`, `format_dataflow`, `format_replay` and
`format_inspector_header` keep returning `str`; panes render their output without markup parsing.

### 3.10 Install hints (boundary: messages `cantus/` raises or prints)

| Row | Type | Field / input | Boundary | Expected behaviour | AC |
|---|---|---|---|---|---|
| TR-65 | source | every install hint under `cantus/` raised in any exception type or printed by the CLI, including split string literals, and every docstring that states such a hint | all sites | names `cantus-agent`, written `pip install 'cantus-agent[<extra>]'` (quoted); the test asserts this positively for each site (an explicit list of sites, each checked by triggering the message or by its constant), and a scan finds no `cantus[` outside `cantus-agent[` in `cantus/` | AC-11 |

### 3.11 Documentation and release records (boundary: repository files)

| Row | Type | Field / input | Boundary | Expected behaviour | AC |
|---|---|---|---|---|---|
| TR-66 | pages | `docs/site/protocols/serve.md`, `docs/site/tui.md`, `docs/site/quickstart-desktop.md`, `docs/site/channels/line.md`, `telegram.md`, `discord.md`, each zh-tw mirror, and `docs/quickstart-desktop.md` | statements this epic makes false | none remains: `/docs` "stays public", the server "does not check" `Host`, the quoted old hint message, `curl -d` to a Tool route without `Content-Type: application/json`, TUI through a tunnel without `--auth-mode` | AC-12 |
| TR-67 | page | `docs/site/protocols/serve.md` and its zh-tw mirror | new content | describe local and remote requests, the guarded paths, the four refusals and their log line, the three settings and their validation, the startup refusal and opt-out warning, documentation routes under auth with a `curl` example carrying a token, and how to reach a server through a tunnel, a reverse proxy, a container or a Colab/Codespaces port proxy (each counts as remote, so auth must be on), and that paths under `/channels/` are exempt from every check, so a channel that mounts there must verify its own requests | AC-12 |
| TR-68 | harness | `tests/docs/pages.py` `IN_SCOPE_PAGES` | page runner scope | includes `protocols/serve.md`; blocks that cannot run in CI carry `<!-- vv:skip: <reason> -->`; the page runner and the zh-tw parity check pass | AC-12 |
| TR-69 | records | `CHANGELOG.md` `[Unreleased]` (produced with `/tw-emoji-release-note`) and a migration guide in `docs/migrations/` | contract surface and breaks | name the three settings, the CLI flag, the startup refusal, local/remote classification, the four refusals, documentation routes under auth, the changed install-hint text, and two upgrade steps: in-process test clients must use an allowed host as base URL (the test client's default `testserver` is refused), and `curl` calls must send `Content-Type: application/json` | AC-13 |

### 3.12 Real surfaces (stage 8, ticket build, ADR-0018 as generalised by T-0031)

| Row | Type | Field / input | Boundary | Expected behaviour | AC |
|---|---|---|---|---|---|
| TR-70 | browser | the C2 probe (`reports/c2-browser-probe/attacker.html`, `probe_tools.py`) copied into an empty directory outside the checkout, served from `localhost:8899`, against a real `cantus serve` on its defaults, in a real Chromium; first against v0.7.0, then against the ticket build | cross-site browser request, baseline | v0.7.0: `marker.txt` is created by the `text/plain` request; ticket build: `marker.txt` is not created, and the server log shows `POST /tools/add` and `OPTIONS /tools/add` answered 403 | AC-14 |
| TR-71 | process | a real `cantus serve` on defaults; `curl -H 'Host: attacker.example:8765'` with a JSON body | rebinding shape on a real process | 400 `Host not allowed`; the Tool body does not run | AC-14 |
| TR-72 | process | `cantus serve --host 0.0.0.0` (auth `none`); then `cantus serve --host 127.0.0.1 --allow-unauthenticated-remote` | real CLI | exit 1 with the message and no bind; then the server starts with the warning on stderr | AC-15 |
| TR-73 | process | a script that builds the app with default `Settings` and runs `uvicorn.run(app, host="0.0.0.0", port=8765)` with a Tool that has no side effects; a JSON request from another machine on the LAN, then one from `127.0.0.1` | settings and real bind differ | LAN request: 403 `Remote access requires authentication`; loopback request: 200. The server runs only for this check. | AC-15 |
| TR-74 | terminal | `cantus tui` in a real terminal against a real server whose data holds TR-58–TR-62's crafted strings | real terminal | every pane renders them literally, the terminal clipboard is unchanged, and the TUI keeps running over at least three polls | AC-16 |
| TR-75 | tunnel | a cloudflared quick tunnel to a real `cantus serve` with a LINE channel mounted: `POST /tools/add` (auth `none`); `POST /channels/line` with a bad signature; with auth `bearer`, `cantus tui --url <tunnel> --auth-mode bearer` | tunnel | 403 `Remote access requires authentication`; 401 `Authentication required` from the channel; the TUI shows the server healthy. If Cloudflare's quick-tunnel service is unavailable, the row is recorded as unverified with the service's error and stays open (ADR-0018); closing the epic with it open needs the user's explicit approval. | AC-17 |

## 4. Coverage check

| AC | Rows |
|---|---|
| AC-01 | TR-01, TR-02, TR-03, TR-04, TR-05, TR-06, TR-07, TR-08 |
| AC-02 | TR-09, TR-10, TR-11, TR-12, TR-13, TR-14, TR-15 |
| AC-03 | TR-16, TR-17, TR-18, TR-19, TR-20, TR-21, TR-22, TR-23, TR-24, TR-25, TR-26 |
| AC-04 | TR-27, TR-28, TR-29, TR-30, TR-31, TR-32 |
| AC-05 | TR-33, TR-34, TR-35, TR-36, TR-37, TR-38 |
| AC-06 | TR-39, TR-40, TR-41, TR-42, TR-43 |
| AC-07 | TR-44, TR-45, TR-46, TR-47, TR-48 |
| AC-08 | TR-49, TR-50, TR-51 |
| AC-09 | TR-52, TR-53, TR-54, TR-55, TR-56, TR-57 |
| AC-10 | TR-58, TR-59, TR-60, TR-61, TR-62, TR-63, TR-64 |
| AC-11 | TR-65 |
| AC-12 | TR-66, TR-67, TR-68 |
| AC-13 | TR-69 |
| AC-14 | TR-70, TR-71 |
| AC-15 | TR-72, TR-73 |
| AC-16 | TR-74 |
| AC-17 | TR-75 |
