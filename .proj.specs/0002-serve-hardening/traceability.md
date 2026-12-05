# Traceability: serve hardening

This file is the single source of truth for the epic. `spec.en.md` is derived from it: every
acceptance criterion (AC) there is reached from at least one row here, and every row reaches an AC.
Decisions come from the stage-1 grilling confirmed on 2026-12-05 (`requirement.md`) and from the
seam confirmation at `/to-spec` on 2026-12-05 (S1–S3, recorded in `spec.en.md`, "Further Notes").
Where this file and the spec disagree, fix this file first.

## 1. Terms used in this epic

| Term | Meaning in this epic |
|---|---|
| **Loopback bind** | `Settings.host` is `localhost`, or an IP address for which `ipaddress.ip_address(host).is_loopback` is true (`127.0.0.0/8`, `::1`). Any other value, including `0.0.0.0`, `::` and any other hostname, is a **non-loopback bind**. |
| **Guarded route** | Every route the app built by `serve()` registers except routes under `/channels/` (channel webhooks). Includes `/tools/*`, `/skills/*`, the dashboard routes (`/tools`, `/skills`, `/health`, `/events`), `/introspection/*` and the three documentation routes. |
| **Own origins** | For a loopback bind on port `P`: `http://localhost:P`, `http://127.0.0.1:P`, `http://[::1]:P`. Derived from `Settings` only. |
| **Allowed hosts** | For a loopback bind on port `P`: `localhost:P`, `127.0.0.1:P`, `[::1]:P`, plus every entry of `Settings.allowed_hosts`. An entry is compared with the whole `Host` header value, port included, case-insensitively; no wildcard. Derived from `Settings` only. |
| **Documentation routes** | The routes named by `Settings.docs_url`, `openapi_url` and `redoc_url` (defaults `/docs`, `/openapi.json`, `/redoc`). |
| **Refusal** | A response produced by one of this epic's checks before the route's handler runs; the handler (for a Tool route, the Tool body) does not run. |
| **Installed build** | cantus installed from a wheel built from the epic's last commit before landing, used at stage 8 (ADR-0018). |

## 2. Interface shapes

### 2.1 Settings (new fields)

```python
class Settings(BaseSettings):          # env prefix CANTUS_SERVE_
    ...
    allowed_hosts: list[str] = []          # CANTUS_SERVE_ALLOWED_HOSTS='["dev.local:8765"]'
    allowed_origins: list[str] = []        # CANTUS_SERVE_ALLOWED_ORIGINS='["http://dev.local:8765"]'
    allow_unauthenticated_remote: bool = False   # CANTUS_SERVE_ALLOW_UNAUTHENTICATED_REMOTE=true
```

### 2.2 `serve()` and the CLI

- `serve(registry, *, channels=None, settings=None)` keeps its signature. New: it raises
  `ValueError` when the bind is non-loopback, `auth_mode` is `none` and
  `allow_unauthenticated_remote` is false. The message contains the literal substrings
  `--allow-unauthenticated-remote`, `bearer` and `api-key`.
- `cantus serve` gains `--allow-unauthenticated-remote` (sets the field to true). The existing
  `ValueError` path prints `cantus serve: error: <message>` to stderr and exits 1 without binding.
- With the opt-out set on a non-loopback bind with auth `none`, `serve()` emits a `UserWarning`
  saying the server is reachable from the network without authentication.

### 2.3 Refusals (guarded routes, loopback bind)

Checks run in this order; the first that fails answers and the rest do not run:

| Order | Check | Applies | Status | Body |
|---|---|---|---|---|
| 1 | `Host` is an allowed host | guarded routes, loopback bind | 400 | `{"detail": "Host not allowed"}` |
| 2 | `Origin`, when present, is an own origin or in `allowed_origins` | guarded routes, loopback bind | 403 | `{"detail": "Origin not allowed"}` |
| 3 | Authentication (existing, unchanged) | as today, plus the documentation routes when auth is on | 401 | `{"detail": "Authentication required"}` |
| 4 | `Content-Type` media type is `application/json` | `POST` on `/tools/*` and `/skills/*`, any bind | 415 | `{"detail": "Content-Type must be application/json"}` |

## 3. Matrix: {type × field × boundary} → expected behaviour → AC

Rows are grouped by public test boundary. "—" in the boundary column means the nominal case. Unless
a row says otherwise, the app is built by `serve()` with a registry holding one Tool `add(a, b)`,
`Settings(host="127.0.0.1", port=8765)` and auth `none`, and requests go through an HTTP client
against that app.

### 3.1 `Host` check (boundary: HTTP request to the app from `serve()`)

| Row | Type | Field / input | Boundary | Expected behaviour | AC |
|---|---|---|---|---|---|
| TR-01 | request | `Host: 127.0.0.1:8765` | — | `POST /tools/add` with JSON answers 200 `{"result": 3}` | AC-01 |
| TR-02 | request | `Host: localhost:8765`, `Host: [::1]:8765`, `Host: LOCALHOST:8765` | other loopback names, case | 200 | AC-01 |
| TR-03 | request | `Host: attacker.example:8765` on `POST /tools/add` | DNS rebinding | 400 `Host not allowed`; the Tool body does not run | AC-01 |
| TR-04 | request | foreign `Host` on `GET /openapi.json`, `/docs`, `/redoc`, `/tools`, `/health`, `/events`, `/introspection/sessions`, `POST /skills/add` | every guarded route kind | 400 on each | AC-01 |
| TR-05 | request | `Host: 127.0.0.1:9999`; `Host: 127.0.0.1` | loopback name, wrong or omitted port | 400 each | AC-01 |
| TR-06 | request | no `Host` header | missing | 400 | AC-01 |
| TR-07 | settings | `allowed_hosts=["dev.local:8765"]`, `Host: dev.local:8765` | configured extra host | 200 | AC-01 |
| TR-08 | request | foreign `Host` on a route under `/channels/` (a mounted LINE or Telegram channel) | unguarded route | the `Host` check does not apply; the channel's own signature check decides as today | AC-01 |
| TR-09 | settings | `host="0.0.0.0"`, auth `bearer`, foreign `Host`, valid token | non-loopback bind | no `Host` check; 200 | AC-01 |

### 3.2 `Origin` check (boundary: HTTP request to the app from `serve()`)

| Row | Type | Field / input | Boundary | Expected behaviour | AC |
|---|---|---|---|---|---|
| TR-10 | request | no `Origin` | non-browser client | 200 | AC-02 |
| TR-11 | request | `Origin: http://127.0.0.1:8765`, `http://localhost:8765`, `http://[::1]:8765` | own origins (Swagger UI "Try it out") | 200 | AC-02 |
| TR-12 | request | `Origin: https://evil.example` on `POST /tools/add` | cross-site | 403 `Origin not allowed`; the Tool body does not run | AC-02 |
| TR-13 | request | foreign `Origin` on `GET /openapi.json`, `GET /introspection/sessions` and `OPTIONS /tools/add` | read routes, preflight | 403 each; with an own origin, `OPTIONS` answers as today (no CORS headers are added) | AC-02 |
| TR-14 | request | `Origin: null` | opaque origin (`file://`, sandboxed frame) | 403 | AC-02 |
| TR-15 | request | `Origin: http://127.0.0.1:9999` | own host, wrong port | 403 | AC-02 |
| TR-16 | settings | `allowed_origins=["http://dev.local:8765"]` and that `Origin`; `Origin: HTTP://DEV.LOCAL:8765` | configured extra origin, case | 200 each (scheme and host compared case-insensitively, port exactly) | AC-02 |
| TR-17 | settings | `allowed_hosts=["dev.local:8765"]`, `allowed_origins=[]`, `Host: dev.local:8765`, `Origin: http://dev.local:8765` | origin equal to the request's own `Host` | 403: own origins never come from the request | AC-02 |
| TR-18 | request | foreign `Origin` on a route under `/channels/` | unguarded route | no `Origin` check | AC-02 |
| TR-19 | settings | `host="0.0.0.0"`, auth `bearer`, foreign `Origin`, valid token | non-loopback bind | no `Origin` check; 200 | AC-02 |

### 3.3 Check order (boundary: HTTP request)

| Row | Type | Field / input | Boundary | Expected behaviour | AC |
|---|---|---|---|---|---|
| TR-20 | request | foreign `Host`, foreign `Origin`, `text/plain`, no token, auth `bearer` | every check fails | 400 (the `Host` check answers first) | AC-03 |
| TR-21 | request | allowed `Host`, foreign `Origin`, no token, auth `bearer` | `Origin` and auth fail | 403 | AC-03 |
| TR-22 | request | allowed `Host`, no `Origin`, no token, auth `bearer`, `text/plain` | auth and media type fail | 401 | AC-03 |
| TR-23 | request | any refusal | response shape | JSON body `{"detail": <string>}`, no stack trace, no echo of the rejected header value | AC-03 |

### 3.4 JSON body required (boundary: HTTP request)

| Row | Type | Field / input | Boundary | Expected behaviour | AC |
|---|---|---|---|---|---|
| TR-24 | request | `POST /tools/add`, `Content-Type: text/plain`, JSON text body | simple cross-site request shape | 415; the Tool body does not run | AC-04 |
| TR-25 | request | `POST /tools/add`, no `Content-Type` | missing | 415 | AC-04 |
| TR-26 | request | `POST /tools/add`, `application/x-www-form-urlencoded` and `multipart/form-data` | form posts | 415 | AC-04 |
| TR-27 | request | `POST /tools/add`, `application/json; charset=utf-8`, `Application/JSON` | parameters, case | 200 | AC-04 |
| TR-28 | request | `POST /skills/add`, `text/plain` | legacy alias route | 415 | AC-04 |
| TR-29 | settings | `host="0.0.0.0"`, auth `bearer`, valid token, `text/plain` | non-loopback bind | 415 (the media-type check applies to any bind) | AC-04 |
| TR-30 | request | channel webhook `POST` under `/channels/` with its platform's content type | unguarded route | unchanged | AC-04 |

### 3.5 Settings fields (boundary: `cantus.config.Settings`)

| Row | Type | Field / input | Boundary | Expected behaviour | AC |
|---|---|---|---|---|---|
| TR-31 | Settings | `allowed_hosts`, `allowed_origins` | not set | `[]` each | AC-05 |
| TR-32 | Settings | `CANTUS_SERVE_ALLOWED_HOSTS='["a:1","b:2"]'`, `CANTUS_SERVE_ALLOWED_ORIGINS='["http://a:1"]'` | environment, JSON list | parsed into the lists | AC-05 |
| TR-33 | Settings | `allow_unauthenticated_remote` | not set; `CANTUS_SERVE_ALLOW_UNAUTHENTICATED_REMOTE=true` | `False`; `True` | AC-05 |

### 3.6 Startup refusal (boundary: `serve()` and `cantus serve`)

| Row | Type | Field / input | Boundary | Expected behaviour | AC |
|---|---|---|---|---|---|
| TR-34 | `serve()` | `host="0.0.0.0"`, auth `none` | non-loopback, unauthenticated | `ValueError` containing `--allow-unauthenticated-remote`, `bearer` and `api-key`; no app is returned | AC-06 |
| TR-35 | `serve()` | `host` in `"192.168.1.5"`, `"::"`, `"myhost"` with auth `none` | other non-loopback values | `ValueError` as TR-34 | AC-06 |
| TR-36 | `serve()` | `host` in `"127.0.0.1"`, `"127.0.0.2"`, `"localhost"`, `"::1"` with auth `none` | loopback values | app built | AC-06 |
| TR-37 | `serve()` | `host="0.0.0.0"`, auth `bearer` or `api-key` with its token | authenticated | app built, no new warning | AC-06 |
| TR-38 | `serve()` | `host="0.0.0.0"`, auth `none`, `allow_unauthenticated_remote=True` | opt-out | app built; a `UserWarning` says the server is reachable from the network without authentication | AC-06 |
| TR-39 | CLI | `cantus serve --host 0.0.0.0 --registry-import ...` | auth `none` by default | stderr `cantus serve: error:` with TR-34's message; exit 1; no port is bound | AC-07 |
| TR-40 | CLI | same plus `--allow-unauthenticated-remote` | opt-out flag | the server starts; the warning of TR-38 is shown | AC-07 |
| TR-41 | CLI | `cantus serve --help` | help text | lists `--allow-unauthenticated-remote` | AC-07 |

### 3.7 Documentation routes under auth (boundary: HTTP request)

| Row | Type | Field / input | Boundary | Expected behaviour | AC |
|---|---|---|---|---|---|
| TR-42 | request | auth `bearer`, `GET /openapi.json`, `/docs`, `/redoc` without token | auth on | 401 each | AC-08 |
| TR-43 | request | auth `bearer` with valid token; auth `api-key` with valid key | auth on, credentials | 200 each | AC-08 |
| TR-44 | request | auth `none` | auth off | 200 each (after the `Host` and `Origin` checks) | AC-08 |
| TR-45 | settings | `docs_url=None`, `openapi_url=None`, `redoc_url=None`, auth on and off | routes switched off | 404 each | AC-08 |

### 3.8 TUI rendering (boundary: `cantus tui` widgets driven by a stubbed client, Textual pilot)

| Row | Type | Field / input | Boundary | Expected behaviour | AC |
|---|---|---|---|---|---|
| TR-46 | server data | a recorded run whose argument keys include `"]x[/]"` | unmatched closing tag | the Sessions and Inspector panes show the text literally; no `MarkupError`; the app keeps running | AC-09 |
| TR-47 | server data | argument key `"][@click=app.quit]x"` | markup action | shown literally; clicking it does not quit the app | AC-09 |
| TR-48 | server data | Tool name and description containing `[bold]`, `[/]`, `[@click=app.quit]` | malicious server (SEC-T0013-1) | the Tools tab shows them literally | AC-09 |
| TR-49 | server data | the same strings in channel names, health version, permissions and dataflow fields | every other pane | shown literally in each pane | AC-09 |

### 3.9 Install hints (boundary: `ImportError` messages raised from `cantus`)

| Row | Type | Field / input | Boundary | Expected behaviour | AC |
|---|---|---|---|---|---|
| TR-50 | source | every `ImportError` install hint under `cantus/` | all sites | names `pip install cantus-agent[...]`; no hint says `pip install cantus[` | AC-10 |

### 3.10 Documentation and release records (boundary: repository files)

| Row | Type | Field / input | Boundary | Expected behaviour | AC |
|---|---|---|---|---|---|
| TR-51 | page | the serve page and its zh-tw mirror | content | describe the guarded routes, the four refusals, the three new settings, the startup refusal and its opt-out, documentation routes under auth with a `curl` example carrying a token; executable blocks pass the page runner (ADR-0003); parity check passes | AC-11 |
| TR-52 | pages | every documented `curl` or HTTP example that posts to a Tool route | content | sends `Content-Type: application/json` | AC-11 |
| TR-53 | records | CHANGELOG `[Unreleased]` and a migration guide in `docs/migrations/` | contract surface | name every new field, the CLI flag, the startup refusal, the four refusal statuses and the documentation-route change | AC-12 |

### 3.11 Real surfaces (stage 8, installed build; ADR-0018)

| Row | Type | Field / input | Boundary | Expected behaviour | AC |
|---|---|---|---|---|---|
| TR-54 | browser | the C2 probe page (`reports/c2-browser-probe/`) against a real `cantus serve` on defaults, in a real Chromium | cross-site browser request | neither request runs the Tool body (the marker file stays empty) | AC-13 |
| TR-55 | process | `cantus serve --host 0.0.0.0` with auth `none`, then with the opt-out flag | real CLI | exit 1 with the message; then the server starts and warns | AC-14 |
| TR-56 | terminal | `cantus tui` against a real server holding a recorded run with TR-46/TR-47's keys and a Tool with TR-48's strings | real terminal | every pane renders the text literally and the TUI keeps running | AC-15 |
| TR-57 | tunnel | a cloudflared quick tunnel to a real server with a LINE channel mounted | webhook through a tunnel | a request to `/channels/line` reaches the channel's signature check; a request to `/tools/add` is refused with 400. If Cloudflare's service is unavailable, the row is recorded as unverified with the error. | AC-16 |

## 4. Coverage check

| AC | Rows |
|---|---|
| AC-01 | TR-01, TR-02, TR-03, TR-04, TR-05, TR-06, TR-07, TR-08, TR-09 |
| AC-02 | TR-10, TR-11, TR-12, TR-13, TR-14, TR-15, TR-16, TR-17, TR-18, TR-19 |
| AC-03 | TR-20, TR-21, TR-22, TR-23 |
| AC-04 | TR-24, TR-25, TR-26, TR-27, TR-28, TR-29, TR-30 |
| AC-05 | TR-31, TR-32, TR-33 |
| AC-06 | TR-34, TR-35, TR-36, TR-37, TR-38 |
| AC-07 | TR-39, TR-40, TR-41 |
| AC-08 | TR-42, TR-43, TR-44, TR-45 |
| AC-09 | TR-46, TR-47, TR-48, TR-49 |
| AC-10 | TR-50 |
| AC-11 | TR-51, TR-52 |
| AC-12 | TR-53 |
| AC-13 | TR-54 |
| AC-14 | TR-55 |
| AC-15 | TR-56 |
| AC-16 | TR-57 |
