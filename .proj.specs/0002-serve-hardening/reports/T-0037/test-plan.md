# T-0037 test plan

Ticket: `.proj.tickets/0002-serve-hardening/T-0037-remote-requests-need-auth.md`. Spec rows from
`traceability.md`; carried findings from `review/round-2.md`; shared rules in `ticket-rules.md`.
Stage 5 entry: T-0031 is `done` on `main` (checked 2026-12-09; K2-F1 closed). The
`harness-challenger` gate ran on the first draft on 2026-12-09; this revision takes its objections
as the user decided them the same day (H2, H6, H8) and as the main session accepted the rest.
Approved by the user in conversation on 2026-12-09, with the decisions and rows below unchanged.

## Contract decisions

### D1 — Forwarding-header list

The relay probe (`reports/relay-probe/results.md`, 2026-12-09) measured three relays in front of a
uvicorn server on `127.0.0.1:8765`:

| Relay | `scope["server"]` | Forwarding headers delivered |
|---|---|---|
| cloudflared quick tunnel | `127.0.0.1:8765` | `CF-Connecting-IP`, `X-Forwarded-For`, `X-Forwarded-Proto` (plus `Cdn-Loop`, `Cf-*`) |
| nginx, default `proxy_pass` | `127.0.0.1:8765` | none; `Host` rewritten to `127.0.0.1:8765` |
| Colab port proxy | `127.0.0.1:8765` | none of the spec's four; only `Via: 1.1 google` |

A request carries a forwarding header when any of these is present, names compared
case-insensitively, any value: `Forwarded`, `X-Forwarded-For`, `X-Real-IP`, `CF-Connecting-IP` (the
spec's four), plus `Via`, `X-Forwarded-Host`, `X-Forwarded-Proto` (allowed by the 2026-12-05
adjudication; `Via` is the Colab proxy's only marker). Not added: vendor headers (`Cdn-Loop`,
`Cf-*`, `X-Cloud-Trace-Context`). nginx's default `proxy_pass` stays undetectable and is covered by
documentation ("any relay in front of the server requires auth on"). Codespaces was not measured;
no page claims it is remote.

### D2 — Refusal log grammar (shared; each check's detail is fixed by the ticket that adds it)

One record per refusal, level `WARNING`, logger `cantus.serve`, message
`refused <check>: <method> "<path>" <field>="<value>" …`.

- `<check>`: `remote` here; T-0038 and T-0039 add `host`, `origin`, `media-type` with their own
  fields and any advice text (the `host` advice and `Host: 0.0.0.0` are T-0038's, R2-F16).
- `<method>`: the HTTP method if it matches `[A-Z]{1,20}`, else `<invalid>`; `WEBSOCKET` for a
  handshake.
- `<path>`: `scope["path"]` as received (with any `root_path`).
- Every value, the path included, is escaped then cut: backslash → `\\`, double quote → `\"`, every
  C0 control character, space excepted, DEL and every C1 control character → `\xNN`; then, if longer
  than 200 characters, the first 199 characters followed by `…` (200 in total). Header bytes are
  decoded as Latin-1.
- `remote` fields: `address="<host>:<port>"` with IPv6 in brackets, `-` for a missing port, or
  `address="none"` when there is no connection address; `forwarding="<names>"`, the forwarding-header
  names present, lower-case, sorted, comma-separated, or `none`.
- Refusals are not rate-limited: one record per refusal is accepted (R2-F7's flooding half is noted,
  not addressed).

### D3 — Classification details, guard placement and settings

- **Loopback connection address** (H6, ALT9; H12; A1): `scope["server"]` host is loopback when it is
  `localhost` (any case) or an IP literal (brackets allowed) that is loopback, IPv4-mapped loopback
  handled explicitly. `scope["server"]` missing or `None` is "no connection address" → local
  (AC-01). Any other host, including a Unix-socket path (uvicorn reports `(path, None)`) and names such
  as `testserver`, is not loopback → remote (fail-closed). Docs say a Unix-socket server needs auth.
- **Remote by header, Host check kept** (H2, user decision 2026-12-09): a request that is remote only
  because of a forwarding header (its connection address is loopback or absent) still meets the
  `Host` check whenever the route it reaches would not demand a credential (auth `none` with the
  opt-out, or a per-route flag such as `dashboard_requires_auth=False`). Reason: a DNS-rebinding page
  is same-origin to the browser and can add `X-Forwarded-For` without a preflight. The `Host` check
  itself arrives with T-0038, which implements this; T-0037 records the reading, the classification
  it needs (`remote_by_address` vs `remote_by_header`), and the docs. Consequence to document: an open
  route reached through a tunnel needs its tunnel host in `allowed_hosts` or a credential.
- **Placement** (K2-F8): `CantusFastAPI.build_middleware_stack` returns
  `AliasNotice(RequestGuard(super().build_middleware_stack()))`. The guard sits outside Starlette's
  error and user middleware, so student middleware runs after it (C2-17), `serve()` still returns a
  `FastAPI`, routes added after return are guarded (TR-15), and a refused request never reaches
  routing, so `AliasNotice` adds no deprecation header (TR-32, K2-F5).
- Paths are matched after removing `scope["root_path"]` from the front of `scope["path"]` (R2-F2,
  C2-16, V2-F20). `lifespan` passes through (C2-17).
- **Auth state** (H7, ALT1): `serve()` stores whether it attached the auth dependency
  (`auth_attached`) and the opt-out value at build time. A remote request passes the gate only when
  auth was attached at build **and** `app.state.settings.auth_mode` is still not `none`, or when the
  build-time opt-out is set. Changing settings after build can only make the gate stricter.
- **WebSocket refusal** (H8, user decision 2026-12-09): when the server offers the
  `websocket.http.response` extension (uvicorn does), the guard answers the handshake with
  `websocket.http.response.start` / `.body`: the same status and `{"detail": …}` as the HTTP refusal.
  Otherwise it closes with 1008. Either way it writes the D2 record. This is the reading of AC-03 and
  §2.3's "closes with 1008", stated because uvicorn turns a pre-accept close into an empty HTTP 403.

### D4 — Startup refusal and opt-out

- `serve()` raises `ValueError` when `Settings.host` is not a loopback address (D3's definition; an
  empty string is not), auth is `none` and `allow_unauthenticated_remote` is false. The message first
  says to turn auth on (`--auth-mode bearer` or `api-key` with its token), then names the opt-out as
  the field `allow_unauthenticated_remote`, the variable `CANTUS_SERVE_ALLOW_UNAUTHENTICATED_REMOTE`
  and the flag `--allow-unauthenticated-remote` (R2-F18, G14).
- With the opt-out and auth `none`: one `UserWarning` containing `allow_unauthenticated_remote is set`
  that says other machines and web pages (through DNS rebinding) can run every Tool without
  authentication (V2-F15), and the same text logged at `WARNING` on `cantus.serve` even when warnings
  are filtered out (R2-F8). `cantus serve` prints it once on stderr (G12).
- `cantus serve --allow-unauthenticated-remote` sets the field and cannot unset an inherited variable;
  the docs give `unset CANTUS_SERVE_ALLOW_UNAUTHENTICATED_REMOTE` (R2-F9).
- The CLI builds `Settings()` inside its error handling; the registry and channel imports also catch a
  `pydantic.ValidationError` raised while importing (K2-F16, C2-14).
- The comment in `serve()` that justifies the auth-`none` warnings by "the legitimate local-teaching
  use of an open server" is reworded: an open server is local-only unless the operator opts out (A3,
  spec Implementation Decisions).

## Slice order (for red-first rows)

1. Settings field `allow_unauthenticated_remote`. 2. Loopback predicate and classification (pure
helpers, exercised through the app). 3. Guard with the remote gate, placement and root_path. 4. Log
record. 5. WebSocket refusal. 6. Auth-state rule (ALT1). 7. Startup refusal and opt-out warning. 8. CLI.
9. Docs. A row marked R is written when its slice starts, before that slice's code; rows whose
behaviour an earlier slice already gives are G with a named mutation.

## Test plan table

Boundaries: **app** = the app from `serve()` called in-process (connection address from the client's
base URL; T-0035's loopback URL unless the row says otherwise; rows needing an exact scope call the
ASGI app directly); **serve** = calling `serve()`; **settings** = constructing `Settings`; **cli** =
`cantus.cli.main` in-process with `uvicorn.run` replaced, or `cantus` spawned where noted; **docs** =
repository pages. Kind **S8** = a stage-8 check on the ticket build (ADR-0018), outside R/G/P.

| Kind | Seam | Test intent | Scope | AC | Boundary conditions |
|---|---|---|---|---|---|
| R | settings | `allow_unauthenticated_remote` defaults to `False`; the variable parses `true`, `1`, `yes`, `on`, `TRUE` as true and `false`, `0`, `no`, `off` as false; `maybe` raises a `ValidationError` naming the field | TR-39, TR-40 (this field), C2-14, V2-F14 | AC-06 | slice 1 |
| R | app | Connection address `192.168.1.5:8765`, auth `none`: 403 `Remote access requires authentication`; the Tool does not run | TR-01 | AC-01 | slice 3 |
| G | app | Each of the seven D1 headers alone on a loopback connection makes the request remote (403); raw ASGI headers in mixed case and with an empty value | TR-02, D1, G8 | AC-01 | mutation: drop `via` from the list → that case answers 200 |
| R | app | Loopback addresses `127.0.0.1`, `127.0.0.2`, `::1`, `::ffff:127.0.0.1`, `0:0:0:0:0:0:0:1`, `localhost`, `LOCALHOST` are local (200); `testserver`, `myhost`, `("/tmp/x.sock", None)` are remote (403) | TR-03, A1, C2-15, H6, H12 | AC-01 | slice 2; mutation for the G part: accept only IP literals → `localhost` fails |
| R | app | `scope` without `server` and with `server: None` is local (200) | TR-04, H6 | AC-01 | raw ASGI scope |
| G | app | Remote with auth `bearer` + valid token, and auth `api-key` + valid key: 200 | TR-05, C2-11 | AC-01 | mutation: gate ignores auth → 403. Its "no `Host`/`Origin` check" half is rerun by T-0038/T-0039 (G2) |
| G | app | Remote with auth on and no credential: 401 `Authentication required` from the route | TR-06 | AC-01 | bearer and api-key; mutation: gate answers 403 for every remote request → fails |
| R | app | Remote, auth `none`, `allow_unauthenticated_remote=True`: 200 | TR-07 | AC-01 | slice 3 |
| G | app | Remote, auth `bearer`, `dashboard_requires_auth=False`, `GET /tools` without token: 200; `introspection_requires_auth=False`, `GET /introspection/tools`: 200 | TR-08, C2-11, K2-F14 | AC-01 | mutation: gate demands a credential for every remote request → fails. Host check on these is T-0038's (D3, H2) |
| G | app | The remote refusal covers `GET /openapi.json`, `/docs`, `/tools`, `/skills`, `/health`, `/introspection/skills`, `POST /skills/add`, unregistered `GET /nope`, a route added after `serve()` returns, a `WebhookChannel` mounted at `/hooks/x`; refused `/skills` and `/introspection/skills` carry no `Deprecation`/`Link` | TR-15 (remote part), K2-F9, K2-F5 | AC-01, AC-04 | mutation: guard only on `/tools/` → the others answer 200 |
| G | app | `/channels/` under remote classification (forwarding header; LAN address): valid-signature `POST /channels/line`, `/channels/telegram`, `/channels/discord/interactions` accepted and queued; a bad signature gets the channel's 401 | C2-4, TR-14/25/38 (remote) | AC-01 | signatures from the channels' own helpers; mutation: no `/channels/` exemption → 403 |
| R | app | Under `root_path="/api"` (client option) and under a parent mount at `/api`, remote `/api/channels/line` is not guarded and remote `/api/tools/add` is | R2-F2, C2-16, V2-F20 | AC-01 | slice 3 |
| R | app | Remote refusal body is exactly `{"detail": "Remote access requires authentication"}`, no session is recorded, and one D2 `remote` record is written with address and sorted forwarding names | TR-31 (remote), C2-9-a, V2-F1 | AC-04 | slice 4; caplog on `cantus.serve` |
| R | app | D2 escaping and cutting: path with `%0D%0A`, a `"` and a `\` in it; a 500-character path (cut to 200 with `…`); method `PROPFIND` written as is; a raw-scope method `get ` written `<invalid>`; IPv6 address in brackets; Unix-socket address with `-` port; no address → `none` | R2-F7, C2-9-a, V2-F1, G6, G7 | AC-04 | slice 4 |
| G | app | TR-30: remote, auth `none`, `text/plain`: 403 `Remote access requires authentication` | TR-30 | AC-04 | rerun by T-0039 once the 415 check exists (G1); mutation: gate skipped for `text/plain` → 200 |
| R | app | WebSocket to a guarded path, remote, auth `none`: the handshake gets the denial response (403, D3 body) and a D2 record with method `WEBSOCKET`; with a server lacking the extension, close 1008 | V2-F2, K2-F7, C2-10-a, H8 | AC-01, AC-04 | slice 5; extension removed from the scope for the fallback |
| G | app | WebSocket remote with auth `bearer` is not refused by the guard; WebSocket on `/channels/…` remote is not refused by the guard | A2, R2-F14 | AC-01 | mutation: guard refuses every remote WebSocket → fails |
| G | app | `lifespan` passes through: a `RealtimeChannel` connects at startup; the shared HTTP client exists inside a request | C2-17 | AC-01 | mutation: guard treats `lifespan` as a request → startup fails |
| G | app | Student middleware added after `serve()` returns does not see a refused request | C2-17, K2-F8 | AC-01 | mutation: guard installed with `add_middleware` → the student middleware sees it |
| R | app | Auth state (ALT1): built with auth `none`, then `app.state.settings.auth_mode = bearer`: remote still 403; built with `bearer`, then switched to `none`: remote 403; opt-out set after build: remote 403 | H7, K2-F15, R2-F17 | AC-01 | slice 6 |
| R | serve | Non-loopback `host` (`0.0.0.0`, `::`, `192.168.1.5`, `myhost`, `""`) with auth `none` raises `ValueError`; the message mentions turning auth on before the opt-out and names the field, the variable and the flag | TR-44, C2-15, R2-F18, G14 | AC-07 | slice 7 |
| G | serve | Loopback hosts (`127.0.0.1`, `127.0.0.2`, `localhost`, `LOCALHOST`, `::1`, `[::1]`, `::ffff:127.0.0.1`, `0:0:0:0:0:0:0:1`) build with no opt-out warning | TR-45, C2-15 | AC-07 | mutation: refusal for every host → fails |
| G | serve | `host="0.0.0.0"` with auth `bearer` or `api-key` and its token builds with no opt-out warning | TR-46 | AC-07 | mutation: refusal ignores auth → fails |
| R | serve | Opt-out with auth `none` on `0.0.0.0` and `127.0.0.1`: exactly one `UserWarning` containing `allow_unauthenticated_remote is set` naming other machines and DNS rebinding; the same text on `cantus.serve` at `WARNING`, also under `warnings.simplefilter("ignore")` | TR-47, V2-F15, R2-F8, G9 | AC-07 | slice 7 |
| G | serve | Opt-out with auth `bearer`: no warning with that substring | TR-48 | AC-07 | mutation: warn on opt-out regardless of auth → fails |
| R | cli | `--host 0.0.0.0` and `CANTUS_SERVE_HOST=0.0.0.0`: stderr `cantus serve: error:` with the refusal, exit 1, `uvicorn.run` not called, no uvicorn start line | TR-49, G4 | AC-08 | slice 8; in-process with `uvicorn.run` replaced |
| R | cli | `--allow-unauthenticated-remote` with `--host 127.0.0.1`, the variable without the flag, and `--host 0.0.0.0 --allow-unauthenticated-remote`: `uvicorn.run` called with the host; the opt-out text on stderr exactly once, distinct from the existing dashboard and introspection warnings | TR-50, C2-15, V2-F16, G10, G12 | AC-08 | in-process, nothing binds |
| R | cli | `cantus serve --help` lists `--allow-unauthenticated-remote` | TR-51 | AC-08 | spawned `cantus` |
| R | cli | `CANTUS_SERVE_ALLOW_UNAUTHENTICATED_REMOTE=maybe`, and a registry module that calls `Settings()` at import with that value: `cantus serve: error: …`, exit 1, no traceback | TR-43 (this field), C2-14, K2-F16 | AC-06 | |
| R | docs | Neither language keeps the exact sentences this ticket makes false: `serve.md`'s "`cantus serve` does not check this for you" (line 110), "A future tunnel helper…" (line 175), and the TUI-through-tunnel examples without `--auth-mode` in `tui.md` and the channel pages; checked by an exact-quote scan of the English pages and their zh-tw mirrors | C2-20, V2-F17, G3 | AC-12 (this ticket's part) | slice 9 |
| P | docs | The changed pages and mirrors say: any relay in front of the server needs auth on (tunnel, reverse proxy, container, Colab measured via `Via`; Codespaces not claimed); remote requests skip `Origin` and, on credential-free routes, keep the `Host` check (D3); a Unix-socket server needs auth; the opt-out, what it exposes and how to unset an inherited variable; `/channels/` is exempt, WebSockets included; a custom `WebhookChannel` outside `/channels/` is guarded. Full reference content stays with T-0042 (A6) | C2-1-b, R2-F9, R2-F14, K2-F4, R2-F4, K2-F9, K2-F12, H2 | AC-12 (this ticket's part) | reviewer compares both languages at stage 6 |
| S8 | process | AC-15: real `cantus serve --host 0.0.0.0` (auth `none`) exits 1 and stderr has no uvicorn start line; `--host 127.0.0.1 --allow-unauthenticated-remote` starts and warns; a script with `uvicorn.run(app, host="0.0.0.0")` answers a JSON request to this machine's LAN address with 403 (detail and server-side `refused remote` record) and one to `127.0.0.1` with 200; a request from a second LAN machine if the user supplies one, else that part recorded unverified | TR-72, TR-73, H4, ALT5 | AC-15 | ticket build; harness procedure |
| S8 | process | AC-17: through a real cloudflared quick tunnel to a ticket-build `cantus serve` with LINE mounted: `POST /tools/add` → 403 with the JSON detail and a server-side `refused remote` record whose forwarding names include `cf-connecting-ip`; bad-signature `POST /channels/line` → the channel's 401; with auth `bearer`, `cantus tui --url <tunnel> --auth-mode bearer` shows the server healthy | TR-75, G11 | AC-17 | retries and DoH resolution as in the relay probe; unverified with the service error if it stays down |
| S8 | process | A real WebSocket client against the ticket build: a remote handshake (forwarding header) with auth `none` receives HTTP 403 with the D3 JSON body | H8 | AC-03/AC-04 reading | ticket build |
| S8 | process | Colab: the relay-probe notebook extended to run the ticket build behind `proxyPort`: `POST /tools/add` with auth `none` → 403 | C2-2, V2-F8 | AC-17 reading | run by the user; if not run, the docs drop the Colab claim |

Contract surface added by this ticket (Comments list for T-0042): `Settings.allow_unauthenticated_remote`
and `CANTUS_SERVE_ALLOW_UNAUTHENTICATED_REMOTE`; `cantus serve --allow-unauthenticated-remote`; the
startup refusal in `serve()` and its message; local/remote classification (D3, including no address,
Unix sockets and non-IP names) and the forwarding-header list (D1); the remote refusal; the refusal log
grammar (D2); the WebSocket refusal shape (D3); the `/channels/` exemption, WebSockets included;
custom `WebhookChannel`s outside `/channels/` now guarded (K2-F9); auth changes after build can only
tighten the gate; CLI settings errors reported as `cantus serve: error:`. Noted for T-0038: the
remote-by-header `Host` rule (H2).

## Notes added after approval (the rows above are unchanged)

Stage 6 and 7, 2026-12-10; the user approved these the same day.

- **D2 additions** (findings P-2, P-9, C-6). A header value in a record is `<missing>` when the header
  is absent and `<duplicate:N>` followed by the first value when it appears N times. Escaping also
  covers Unicode line and paragraph separators and format characters (categories Zl, Zp, Cf: U+2028,
  U+2029, bidi controls, U+FEFF, zero-width characters), written `\uXXXX` (`\UXXXXXXXX` above the
  BMP). The 200-character cut never splits an escape: whole escaped units are kept while they fit in
  199 characters, then `…`.
- **D3, auth state** (P-1, P-7). Stricter than the approved sentence: with the auth dependencies
  attached at build, a remote request passes only while `auth_mode` is still on, and the opt-out is
  not consulted; without them, it passes only when the opt-out was set at build and is still set.
- **D3, connection address** (P-25). A `scope["server"]` that is present but not a `(host, port)` pair
  is remote and is written `address="invalid"`.
- **D3, `remote_by_header`** exists beside `remote_by_address` for T-0038 (P-4). Which routes demand
  no credential is not recorded by this ticket; T-0038 decides where that comes from.
- **D4, CLI** (P-14, C-8). `cantus serve` prints the opt-out text itself, once, as
  `cantus serve: WARNING: …`, and silences `serve()`'s warning and log record while it builds the app,
  so the text reaches stderr whatever a registry module did to logging.
- **Mutations.** TR-06 and TR-08 name "gate answers 403 / demands a credential for every remote
  request"; M3 in `mutations.log` is that mutation (the auth branch of the gate removed), run once for
  TR-05, TR-06, TR-08 and the authenticated WebSocket row. Mutations M16–M18 cover behaviour added by
  the stage-6 fixes. `mutations.log` in this folder holds every mutation's diff, the selected tests,
  the control and the failing test ids, run on the final tree.
- **Rows moved.** The refused-alias cases (`/skills`, `/introspection/skills`, `POST /skills/add`) are
  in `tests/legacy/test_remote_guard_aliases.py`: epic 0001's rename sweep allows those literals only
  under `tests/legacy/`. Cases added beyond the rows: a non-string, an empty and a one-element
  `scope["server"]`; `header_log_value` is tested directly, because no check of this ticket logs a
  header value.
- **Docs P row.** The page does not state the remote-by-header `Host` rule (H2), nor that remote
  requests skip `Origin`: neither check exists until T-0038 and T-0039, which document them. K2-F4/R2-F4's reading "a browser cannot use a forwarding
  header to bypass" is not adopted: a DNS-rebinding page can add one (H2).

> **Note (2026-12-23, epic 0002 close-out):** `mutations.log` was not committed with this ticket (`.gitignore` excludes `*.log`). The same file
> is `mutations.txt` in this folder since #106.
