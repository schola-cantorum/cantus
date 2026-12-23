# T-0042: every contract item and where it is recorded (D47)

Starts from the inventory made on 2026-12-22 on `3aa2aa5`. Source `T37:125` is line 125 of ticket T-0037 at that
commit; "D18" and "not in any ticket list" mark the two breaks no ticket lists (18 and 48). Kind: B breaking for a
0.7.0 user, C behaviour change, A additive, I internal. The CHANGELOG column names the section of `[Unreleased]`
and the start of the line; the guide column gives entry IDs of `docs/migrations/MIGRATION_v0.7.0_to_v0.7.1.md`,
or the reason an item needs none. Item 11 was completed by this ticket (`9dfd024`).


## Startup, settings, CLI

| # | Item | Source | Kind | CHANGELOG | Guide |
|---|---|---|---|---|---|
| 1 | `serve()` raises `ValueError` `host '<h>' is not a loopback address and auth_mode is none, ...` for a non-loopback `host` with auth `none` and no opt-out; `cantus serve` exits 1. Includes `host=""` and any name but `localhost` (`my-laptop.local`; no DNS lookup) | T37:125 | B | Breaking: 非 loopback 的 host 必須開 auth | S1 |
| 2 | `Settings.allow_unauthenticated_remote`, `CANTUS_SERVE_ALLOW_UNAUTHENTICATED_REMOTE`, `cantus serve --allow-unauthenticated-remote` | T37:123 | A | Added: 三個 `Settings` 欄位; `--allow-unauthenticated-remote` | S1 |
| 3 | Opt-out warning: `UserWarning` + `cantus.serve` WARNING record, on loopback too; the CLI prints `cantus serve: WARNING: ...` instead; no effect with auth on | T37:126,143 | A | Added: `--allow-unauthenticated-remote` (loopback named) | S1, L1 |
| 4 | `Settings.allowed_hosts`, `CANTUS_SERVE_ALLOWED_HOSTS` (JSON list); bad entry = `ValidationError`; zone identifier refused; names lower-cased | T38:76,128 | A | Added: 三個 `Settings` 欄位 | H1 |
| 5 | `Settings.allowed_origins`, `CANTUS_SERVE_ALLOWED_ORIGINS`; bad entry = `ValidationError`; stored normalised | T39:82 | A | Added: 三個 `Settings` 欄位 | H2 |
| 6 | `serve()` raises `ValueError` naming the field when either list was assigned after construction and is invalid | T38:129; T39:87 | A | Added: 三個 `Settings` 欄位 | none: additive, nothing to upgrade |
| 7 | Settings are fixed at build: later changes can only tighten the gate, `Host` and `Origin` checks | T37:100; T38:97; T39:108 | A | Changed: 在 `serve()` 建立 app 時就定下來 | none: the settings are new; the serve page says it |
| 8 | `cantus serve` prints `cantus serve: error: invalid settings: ...`, exit 1 (was a traceback), also when `Settings()` runs while the registry or a channel module imports; a non-JSON list adds one sentence with the JSON form | T37:142; T38:98 | C | Fixed: 不合法的設定; the extra sentence with the JSON form is left out | none: nothing to upgrade; S1 to H2 show the JSON form of the lists |
| 9 | `cantus serve --host 0.0.0.0` / `::` prints `cantus serve: on this machine, open http://127.0.0.1:<port> (...)`, not when that address is in `allowed_hosts` | T38:85,131 | A | Added: `--host 0.0.0.0` | H1 names the address to open |
| 10 | `serve()` raises `ValueError` (CLI exit 1), any auth mode, when `docs_url`/`openapi_url`/`redoc_url` starts with `/channels/` or contains `{` (the message's reasons corrected by T-0060, D54) | T40:75-78; T-0060 | B | Breaking: 文件路由的 URL 有限制 | S2 |
| 11 | `serve()` raises `RuntimeError` with auth on when FastAPI registers unexpected documentation routes; this ticket (S-11) makes the CLI print one line, exit 1 | T40:79,126 | C | Changed: 文件路由跟設定不符 | none: no supported FastAPI triggers it |

## Remote gate and guard

| # | Item | Source | Kind | CHANGELOG | Guide |
|---|---|---|---|---|---|
| 12 | Local/remote classification by connection address or seven headers (`Forwarded`, `X-Forwarded-For`, `X-Real-IP`, `CF-Connecting-IP`, `Via`, `X-Forwarded-Host`, `X-Forwarded-Proto`) | T37:128 | B | Breaking: 遠端請求必須有 auth (seven headers) | R1 |
| 13 | Remote request, auth `none`: 403 `Remote access requires authentication` (LAN, marked tunnel or proxy) | T37:132 | B | Breaking: 遠端請求必須有 auth | R1 |
| 14 | Unix socket is remote: auth `none` -> 403 whatever `Host` | T37:105,129 | B | Breaking: 遠端請求必須有 auth (Unix socket) | R2 |
| 15 | Unix socket or other odd address (name, `0.0.0.0`, malformed), disallowed `Host`: 400 only on credential-free routes without a credential (auth on), or on every route under the opt-out | T38:134-141 | B | Breaking: `Host` 檢查 (relay, opt-out, `testserver`); 遠端請求必須有 auth (Unix socket) | S1 (opt-out through a relay), R2, R3, X1 (opt-out) |
| 16 | Relay-marked request on loopback, disallowed `Host`, no valid credential, route not listing `require_auth` (flag-opened, unmatched, WebSocket, auth attached another way): 400 | T38:87-91 | B | Breaking: `Host` 檢查 (經過中繼) | R3, M2 (preflight) |
| 17 | Guard runs before user middleware, which never sees a refused request | T37:136 | B | Breaking: 檢查在你的 middleware 之前執行 | M1 |
| 18 | Consequence of 17: a student's `CORSMiddleware` no longer answers a preflight or call from its allowed origin; 403 `Origin not allowed` unless the origin is also in `allowed_origins` | not in any ticket list; T39's plan D18 implies it | B | Breaking: 檢查在你的 middleware 之前執行 (`CORSMiddleware`) | M2 |
| 19 | Routes added after `serve()` returns are guarded | T37:137 | B | Breaking: 檢查在你的 middleware 之前執行 | M1 |
| 20 | Routes declared under `/channels/` are exempt from every check, WebSockets included, the path read after `root_path` is removed; another route that also answers there, and custom `WebhookChannel`s elsewhere, are guarded | T37:140; narrowed by T-0060 (D51) | B (custom only) | Breaking: 自訂 `WebhookChannel`; 遠端請求必須有 auth; 檢查在你的 middleware 之前執行 | C1, M1; the shapes D51 accepts as checked are on the serve page; `root_path` is left to the code, it changes nothing for a reader of the guide |
| 21 | Refused WebSocket handshake: 403 or 400 with JSON; close 1008 only without the denial extension | T37:108,139 | B | Breaking: WebSocket 握手也受檢查 | W1 |
| 22 | Refused legacy-alias request: no `Deprecation`/`Link` header, no alias log notice | T37:133-135 | C | Changed: 被拒絕的 v0.6 別名請求 | none: a refused call has nothing to migrate to but the entry of its check |
| 23 | Refusal records on `cantus.serve`: `refused remote|host|origin|media-type: <method> "<path>" ...`; escaping, 200-character cut, `<missing>`, `<duplicate:N>`, leading `<` as `\x3c`, U+00A0 as `\u00a0`; fixed advice; not rate-limited | T37:118,138; T38:94,142; T39:105 | A | Added: 拒絕紀錄 | L1 |

## Host, Origin, media type

| # | Item | Source | Kind | CHANGELOG | Guide |
|---|---|---|---|---|---|
| 24 | Local request needs exactly one `Host` naming `localhost`, a loopback literal or an `allowed_hosts` entry; else 400 `Host not allowed` | T38:80 | B | Breaking: `Host` 檢查 | H1 |
| 25 | Refused unless configured: `0.0.0.0`, `foo.localhost`, `localhost.`, `127.1`, unbracketed IPv6. See note a on configuring them | T38:83 | B | Breaking: `Host` 檢查 | H1 |
| 26 | Unregistered path with a foreign `Host`: 400, was 404. Since T-0060 (D52) also under `/channels/`, where a redirect for a trailing slash is refused too, with 403 for a relayed request without auth | T38:89 (relays); T-0060 | C | follows from 24; for `/channels/`, Breaking: 自訂 `WebhookChannel` | follows from 24; for `/channels/`, C1 |
| 27 | `Origin`, when sent, must be `http://` + loopback + the connection's port, or an `allowed_origins` entry; else 403. Credential and opt-out do not exempt; only arrival on a remote IP does | T39:89-96 | B | Breaking: `Origin` 檢查 | H2, S1 (what skips the check) |
| 28 | No CORS headers are added | T39:109 | C | none: not a change, 0.7.0 adds none either | H2 (last paragraph) |
| 29 | `POST` under `/tools/` or the v0.6 alias needs one `Content-Type: application/json`; else 415 `Content-Type must be application/json` (`curl -d`, forms) | T39:97-101 | B | Breaking: Tool 呼叫只收 JSON | J1 |
| 30 | Unknown Tool + non-JSON: 404 -> 415 (JSON still 404) | T39:102-104 | C | Changed: tool 名稱不存在 | none: both answers are refusals |
| 31 | `POST` with no body and no `Content-Type`: 500 -> 415. No body WITH the JSON type is still 500; send `{}` | T39:101,111 | C | Breaking: Tool 呼叫只收 JSON; Changed: 沒有 body | J1 |
| 32 | Student `POST` routes under `/tools/` and `/skills/` take JSON only (`PUT` is not affected) | T39:100 | B | Breaking: Tool 呼叫只收 JSON | J1 |
| 33 | 415 before 401 with no credential and non-JSON body | T39:102 | C | Breaking: Tool 呼叫只收 JSON | J1 |

## Authentication and documentation routes

| # | Item | Source | Kind | CHANGELOG | Guide |
|---|---|---|---|---|---|
| 34 | Auth on: `/docs`, `/openapi.json`, `/redoc`, `/docs/oauth2-redirect` (or moved paths) answer 401 without a credential, `GET` and `HEAD`, whatever the `*_requires_auth` flags | T40:65-71 | B | Breaking: 開了 auth 時，文件路由需要憑證 | D1 |
| 35 | `/introspection/permissions` `gated_routes` lists those routes when auth is on | T40:72 | C | Added: `gated_routes` | none: additive |
| 36 | Relayed request to a documentation route: 401 without, served with a credential, whatever its `Host` | T40:73 | I vs 0.7.0 | none: the 400 it replaces was never released | none: as left |
| 37 | Unset or empty expected secret (only after build) accepts nothing; 0.7.0 accepted `Authorization: Bearer ` | T38:92 | C | Security: 空的憑證 | none: reachable only by emptying the token after build |

## Install hints

| # | Item | Source | Kind | CHANGELOG | Guide |
|---|---|---|---|---|---|
| 38 | Every hint reads `pip install "cantus-agent[<extra>]" (in a uv environment: uv pip install "cantus-agent[<extra>]")`; no message contains `cantus[` | T36:49-55 | B for string matching | Breaking: 安裝提示的文字 | I1 |
| 39 | `cantus serve: error: the serve extra is not installed. Run: ...`, `cantus tui: error: the tui extra is not installed. Run: ...`; `cantus tui --help` names the command | T36:52-55 | B for string matching | Breaking: 安裝提示的文字 (both forms) | I1; that `cantus tui --help` names the command is left out, it is help text |
| 40 | `cantus tui` and every `--help` work without the `serve` extra; `cantus serve` reports missing `fastapi`/`pydantic-settings` like `uvicorn` | T36:56 | C (fix) | Fixed: 不需要安裝 `serve` extra | none: a fix |
| 41 | Installed but broken `textual`, `uvicorn`, `fastapi` or `pydantic-settings` shows its own error, unless the registry/channel module imports `cantus.serve` | T36:63-67 | C | Fixed: 已安裝但損壞 | none: a fix |

## TUI (T-0041)

| # | Item | Source | Kind | CHANGELOG | Guide |
|---|---|---|---|---|---|
| 42 | Server values drawn as plain text; control, newline and format characters as `\xNN`, `\uNNNN`, `\UNNNNNNNN` | T41:65 | C (fix) | Security: OQ-020 | T2 |
| 43 | `format_*`, `short_id` return, and text panes' `.body` holds, escaped text; `short_id` takes any value | T41:66-67 | B (exported) | Breaking: `cantus.tui` 的 Python API | T2 |
| 44 | Wrong shapes show `?`; duplicate session ids are separate rows | T41:68 | C (fix) | Fixed: `cantus tui` | none: a fix |
| 45 | `session_counts`, `max_queue_depth`, `active_tool_names` skip malformed items (they raised) | T41:69 | C | Fixed: `cantus tui` | none: a fix |
| 46 | Health pane names endpoint and reason; `down (server unreachable)` only when neither answers; Inspector shows a refusal | T41:70 | C | Fixed: `cantus tui` | none: a fix |
| 47 | `FetchResult.status` added; `error` is `HTTP <status>: <detail>`, `invalid JSON` or `invalid run id` | T41:73 | B for matching `error` | Breaking: `cantus.tui` 的 Python API | T1 |
| 48 | Consequence of 47: `result == FetchResult(ok=True, data=...)` is now `False`, because `status=200` is compared | not in any ticket list | B | Breaking: `cantus.tui` 的 Python API | T1 |
| 49 | `workflow()` percent-encodes the run id; an unusable id sends nothing. `INVALID_RUN_ID` is new | T41:74,79 | C + A | Changed: `IntrospectionClient.workflow()`; Added: `INVALID_RUN_ID` | T1 (`invalid run id`) |
| 50 | `SessionsPane`, `ToolsPane`, `QueuePane` are `DataTable[Text]`; no server row keys, `get_row(run_id)` fails | T41:75-77 | B | Breaking: `cantus.tui` 的 Python API | T3 |
| 51 | New `mark_malformed()`, `SessionsPane.has_selection()`, optional `snapshot_problem`, `health_problem`, `problem` | T41:77 | A | Added: `cantus.tui` | T4 (the two new arguments) |
| 52 | `update_health(reachable=...)` means "answered at least one endpoint" (was: both succeeded) | T41:79 | B for direct callers | Breaking: `cantus.tui` 的 Python API | T4 |

## Test clients

| # | Item | Source | Kind | CHANGELOG | Guide |
|---|---|---|---|---|---|
| 53 | Default `TestClient` (`testserver`), auth `none`: 403. Auth on: tool route with credential 200, without 401; open route without credential 400 | T37:132; T38:138 | B | Breaking: 測試用 client 的 base URL | X1 |
| 54 | `httpx.ASGITransport` is classified by its base URL, like `TestClient` | derived from 12 | B | Breaking: 測試用 client 的 base URL | X1 |
| 55 | To test an `allowed_hosts` name, keep the loopback base URL and set `Host`; an `Origin` in a test uses the base URL's port | T38:100; T39:112 | step | Breaking: 測試用 client 的 base URL (`Host`, port of `Origin`) | X1 |

Note a. An `allowed_hosts` entry cannot end in a dot, so `localhost.` can never be configured; `0.0.0.0`,
`foo.localhost` and `127.1` can.

Note b. Two details approved after T-0038's stage 6 have no row of their own. The exemption from the `Host` check
holds only for an app built with auth on: that is why the opt-out needs `allowed_hosts` behind a relay (row 15).
A route whose matcher raises during the lookup counts as demanding no credential: in neither record, because only
a custom route class can do that.

## Changes since v0.7.0 that no serve ticket lists

| Item | Source | Where |
|---|---|---|
| `orjson` 3.13.0: four advisories without a fix, acknowledged in the audit | T-0045, #89 | CHANGELOG Security |
| `pillow` 13.0.0: one advisory without a fix, acknowledged in the audit | T-0047, #95 | CHANGELOG Security |
| `cantus tui` can print the token when it crashes at startup (present in 0.7.0); the causes named are the measured ones, wider than D46's text (`stage6.md`, "The known issue") | T-0054, epic 0005 | CHANGELOG Security, known issue; not in the guide: 0.7.1 does not change it |
| A server can still end `cantus tui` (a redirect with certain invalid `Location` values, corrupt data after the TLS handshake), in one case with the API key on the screen, or leave it deaf to keys (a very large compressed answer, a slow one). Present in 0.7.0, so it is a known issue and none of the 55 items; no guide entry, nothing about the upgrade changes it | the user's decision of 2026-12-23 (Q-5); epic 0005 | CHANGELOG Security, known issue |
| `_as_dict` type fix for mypy 2.5.0 | T-0046, #94 | none: no change in behaviour |
| tests, CI and process documents | #80 to #86, #92, #97, #98, T-0050, T-0051, epic 0005's specification | none: nothing a user of the package sees |
