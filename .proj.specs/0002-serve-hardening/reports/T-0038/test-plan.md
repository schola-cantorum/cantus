# T-0038 test plan

Ticket: `.proj.tickets/0002-serve-hardening/T-0038-host-check-blocks-dns-rebinding.md`. Spec rows from
`traceability.md`; carried findings from `review/round-2.md`; shared rules in `ticket-rules.md`;
T-0037's contract decisions D1–D4 in `reports/T-0037/test-plan.md`. Decisions here continue that
numbering (D5–D11).

Stage 5 entry: T-0037 is `done` on `main` (`1145413`, checked 2026-12-10). The `harness-challenger`
gate ran on the first draft on 2026-12-10; this revision takes its objections, and the user decided
four points the same day (marked "user, 2026-12-10"): D7, D8's advice and placeholder escaping, D9.
Approved by the user in conversation on 2026-12-10, with the decisions and rows below unchanged.

## Readings this ticket states (the frozen spec is not edited, ticket-rules §1)

- **AC-01 "skips the `Host` and `Origin` checks"** is read with H2 (user decision 2026-12-09,
  T-0037 ticket Comments): a request that is remote only because of a forwarding header keeps the
  `Host` check when the route it reaches demands no credential. D9 fixes what that means. A request
  remote by connection address skips the `Host` check, as the spec says.
- **Traceability §1 "Forwarding header"** lists four names; the list in force is D1's seven.
- **Traceability §2.3 order** gains one line for H2: remote gate first (403), then the `Host` check
  for a by-header request that D9 does not exempt (400).
- **TR-30** (remote gate before the 415 check) cannot be exercised here: no media-type check exists
  until T-0039, which reruns it (`reports/T-0037/test-plan.md`, row TR-30). T-0038's order rows are
  TR-27 for the `Host` check and the H2 order above.
- **TR-43** is added to this ticket's acceptance criteria (its literal input is the
  `allowed_hosts` variable; T-0037 ran it with a boolean field).
- **Spec "reads `Settings` once at build time"**: see D10.

## Contract decisions

### D5 — Reading the `Host` header

The header value is decoded as Latin-1 and must be exactly one of:

- `name` or `name:port`, where `name` contains no `:`, `[`, `]` or `@`;
- `[v6]` or `[v6]:port`, where `v6` parses as an IPv6 address.

`port`, when a colon is present, is 1 to 5 ASCII digits; its value is ignored. Anything else is
refused: an empty value, `localhost:`, `localhost:abc`, `localhost:8765:1`, an unbracketed `::1`,
`[::1`, `[127.0.0.1]`, surrounding whitespace.

The host name is allowed when, compared case-insensitively, it is `localhost`, a loopback IP literal
(dotted-quad IPv4 as `ipaddress` parses it, or a bracketed IPv6 that is loopback, IPv4-mapped
loopback included), or an `allowed_hosts` entry (D6). So these are refused unless configured:
`foo.localhost`, `localhost.` (trailing dot), `127.1`, `2130706433`, `192.168.1.5`, `0.0.0.0` (D7).
Nothing is resolved through DNS.

### D6 — `Settings.allowed_hosts`, and a malformed list variable

`allowed_hosts: list[str] = []`, variable `CANTUS_SERVE_ALLOWED_HOSTS` (a JSON list). Each entry is
one of:

- a host name: ASCII letters, digits, `.`, `-`, `_`; first and last character a letter or digit
  (so no trailing dot, no port, no `*`, no whitespace, no `/`); an internationalised name is written
  in its `xn--` form, which is what browsers send;
- an IPv4 literal;
- an IPv6 literal, with or without brackets.

Anything else raises a `ValidationError` naming `allowed_hosts`. Names are stored lower-cased; an
IPv6 entry matches a bracketed `Host` literal by address, not by spelling. `0.0.0.0` is a valid
entry. No `cantus serve` flag is added (the spec names none).

A variable that is not a JSON list (TR-43: `CANTUS_SERVE_ALLOWED_HOSTS=dev.local`) raises
`pydantic_settings.SettingsError`, which `cantus/cli.py` does not catch today (measured on
pydantic-settings 2.16.4; the declared floor `>=2.4` was not measured). The three sites that catch
`pydantic.ValidationError` also catch `SettingsError`, and nothing wider (it subclasses
`ValueError`, which a student's own module may raise for other reasons). The line printed is
`cantus serve: error: invalid settings: <the library's message>` followed by one sentence:
`A list variable takes a JSON list, for example CANTUS_SERVE_ALLOWED_HOSTS='["dev.local"]'.` On the
registry and channel import paths the existing prefix (`cannot import registry from '…': `,
`cannot import channel from '…': `) stays in front.

### D7 — `Host: 0.0.0.0` (R2-F16; user, 2026-12-10)

`Host: 0.0.0.0` is refused with 400 like any other non-loopback literal. Measured on this machine
(macOS, uvicorn 0.56.0, 2026-12-10): a client that dials `0.0.0.0:<port>` reaches a server bound to
`127.0.0.1` or to `0.0.0.0`; `scope["server"]` is `127.0.0.1` and `Host` is `0.0.0.0:<port>`, so the
request is local and meets the check.

To keep students off that URL, `cantus serve` prints one more line on stderr, after the app is built
and before uvicorn starts, when `host` is the unspecified address:

- `0.0.0.0`: `cantus serve: on this machine, open http://127.0.0.1:<port> (http://0.0.0.0:<port> is refused: Host not allowed)`
- `::`: the same with `http://[::1]:<port>` and `http://[::]:<port>`.

Nothing is printed for other hosts (a LAN address does not listen on loopback). `serve()` itself
prints nothing. An operator who wants `0.0.0.0` accepted adds `"0.0.0.0"` to `allowed_hosts`.

### D8 — The `host` record, its advice, and forged placeholders

```
refused host: <method> "<path>" host="<value>" forwarding="<names>" advice="<text>"
```

- `host`: `header_log_value(scope, b"host")`, so `<missing>` and `<duplicate:N>` + first value.
- `forwarding`: as in the `remote` record (`none` for a local request).
- `advice` (user, 2026-12-10: one sentence per situation), a field so the D2 grammar is unchanged:
  - local request: `open http://localhost:<port> or http://127.0.0.1:<port>; a name of your own for this machine can go in allowed_hosts`
    (`<port>` is the connection address's port; without a connection address the two URLs are
    written without a port);
  - request remote by header: `this request came through a relay: send a credential, turning authentication on first if it is off; add the relay's host name to allowed_hosts only with authentication on`

  Both are under 200 characters. **This departs from the 2026-12-05 adjudication**
  (`review/round-2.md:189-190`), which asked for advice to turn auth on *rather than* add a relay's
  name to `allowed_hosts`. The reason, raised by the metacognition check at T-0037's close and
  repeated here because no committed file holds it: a relay that keeps the external `Host` and adds
  no forwarding header (for example `ssh -R` or `socat`; not measured) produces local requests, which
  meet the `Host` check with auth on as well, so only an `allowed_hosts` entry lets them through.
  Advice that never mentions `allowed_hosts` leaves that operator stuck; advice that mentions it
  weakens the answer to round-1 R-F2 (a student who adds a tunnel's name with auth `none` opens the
  server). The local sentence therefore speaks only of a name for this machine, and the relay
  sentence ties the entry to authentication.
- **Forged placeholders** (stage-6 DP-1, DC-3; user, 2026-12-10): a real header value that begins
  with `<` is written with that character as `\x3c`; only the placeholders start with a bare `<`.
  This applies to header values in records (`host` now; `origin` and the media type in T-0039). No
  record that exists today contains a header value, so none changes.
- The response is `400 {"detail":"Host not allowed"}` (AC-02, AC-04); a WebSocket handshake gets the
  same through the denial-response extension, else close 1008 (D3, H8).

### D9 — H2: which by-header requests keep the `Host` check (user, 2026-12-10: route or credential)

A request is "remote only by header" when `remote_by_header` is true and `remote_by_address` is
false. After it passes the remote gate, the `Host` check is skipped when either holds:

1. **The route demands a credential.** Auth dependencies were attached at build, `require_auth` is
   not in `app.dependency_overrides`, and the first route of `app.router.routes` that fully matches
   the request (Starlette's `route.matches`) lists `require_auth` in its `dependencies`.
2. **The request presents a credential** that `require_auth` would accept under the current
   settings. The guard and `require_auth` share one check; an empty or unset expected secret accepts
   nothing.

Otherwise the `Host` check applies. So without a credential these are `Host`-checked: every route
when auth is `none` with the opt-out; routes opened by `dashboard_requires_auth=False` or
`introspection_requires_auth=False`; `/docs`, `/openapi.json`, `/redoc` (until T-0040); a path no
route matches; a method mismatch; a mount; a WebSocket route (`require_auth` cannot be attached to
one); and a route whose `require_auth` the lookup cannot see. Measured on fastapi 0.166.0,
2026-12-10: `include_router(..., dependencies=[Depends(require_auth)])` and
`def f(_=Depends(require_auth))` are not seen by rule 1. Rule 2 is what lets an authenticated
request through on those. Outcome for a by-header request with a foreign `Host`:

| Route | No credential | Valid credential |
|---|---|---|
| `require_auth` in the route's own `dependencies` (every cantus Tool, dashboard and introspection route with its flag on) | 401 from the route | 200 |
| `require_auth` attached another way; open routes; unmatched paths; WebSocket routes | 400 `Host not allowed` | passes to the app |

The lookup reads a copy of the scope and writes nothing into the request's scope (`AliasNotice`
reads `scope["route"]`). A rebinding page holds no credential, so neither rule opens anything to it.

Consequences to document: through a relay that marks its requests, an open route answers `400`
unless the relay's host name is in `allowed_hosts` or the request carries a credential; attach
`require_auth` as `dependencies=[Depends(require_auth)]` on the route if a missing credential should
answer 401. On Colab the proxy's `Host` is a per-runtime internal name
(`reports/relay-probe/results.md:46`), so the docs point Colab users to a credential.

Alternatives not taken: the route lookup alone (first draft; breaks authenticated tunnel traffic on
the forms above); the credential alone (a tunnel request that forgot its token would read
`400 Host not allowed` instead of 401); a path table built at build time; moving the check after
routing; reading FastAPI's dependant tree or its private included-router matcher.

Not covered by H2, by decision (AC-01; R2-F4's second half): a request remote by connection address
skips the `Host` check on credential-free routes too. A rebinding page that resolves to the LAN
address of a `0.0.0.0` server with a flag off or the opt-out reaches those routes. The pages say so.

### D10 — `allowed_hosts` after build

The guard allows an entry only if it was in `Settings.allowed_hosts` when `serve()` built the app
and is still in `app.state.settings.allowed_hosts`. Adding an entry after build does not widen the
check; removing one tightens it. Same rule as T-0037's gate (K2-F15).

### D11 — Text and warnings left as they are

- `OPT_OUT_WARNING` keeps "web pages through DNS rebinding": still true for a non-loopback bind
  (D9, last paragraph), and §2.2 requires the statement.
- No build-time warning for a non-empty `allowed_hosts` with auth `none` (round-1 R-F2, round-2
  C2-2): it would also fire for a student who only names their own machine. The relay advice
  sentence and the docs carry the point. **Default; the user may decide otherwise.**

## Slice order (red-first rows)

1. `Settings.allowed_hosts` and its validation. 2. CLI: `SettingsError`. 3. `Host` parsing and the
local check. 4. The `host` record, advice and placeholder escaping. 5. WebSocket. 6. H2 with the
opt-out. 7. H2 with auth attached (route lookup, shared credential check). 8. `allowed_hosts` after
build. 9. CLI line for the unspecified address. 10. Docs.

A row marked **R\*** is expected red, but an earlier slice may already give its behaviour: it is run
once when its slice starts; if it passes, it becomes a G row with the mutation it names.

## Test plan table

Boundaries as in T-0037's plan: **app** = the app from `serve()` called in-process on the loopback
base URL unless the row says otherwise (raw ASGI scope where a client cannot produce the input);
**settings**; **cli** = `cantus.cli.main` in-process with `uvicorn.run` replaced; **docs**; **S8** =
stage 8 on the ticket build. "Foreign `Host`" = `attacker.example:8765`; "by header" = loopback
connection address plus `X-Forwarded-For`. Alias-path cases live under `tests/legacy/`.

| Kind | Seam | Test intent | Scope | AC | Boundary conditions |
|---|---|---|---|---|---|
| R | settings | `allowed_hosts` defaults to `[]`; `CANTUS_SERVE_ALLOWED_HOSTS='["a","B.example"]'` parses to `["a","b.example"]` | TR-39, TR-40 (this field) | AC-06 | slice 1 |
| R | settings | Invalid entries raise a `ValidationError` naming `allowed_hosts`: `""`, `"dev.local:8765"`, `"*"`, `"a b"`, `"a/b"`, `"localhost."`, `".a"`, `"-a"`, `"a\tb"`, `"[::1]:8765"`, `"[127.0.0.1]"`, `"::g"`, `"bücher.example"`, `"a@b"`; a non-string entry | TR-41, C2-14, V2-F13 (host part), D6 | AC-06 | slice 1 |
| G | settings | Valid entries are kept: `"dev.local"`, `"my_host"`, `"xn--bcher-kva.example"`, `"192.168.1.5"`, `"0.0.0.0"`, `"::1"`, `"[fd00::1]"` | V2-F13, D6 | AC-06 | mutation: validator rejects every `:` → the IPv6 entries fail |
| R | cli | `CANTUS_SERVE_ALLOWED_HOSTS=dev.local`: stderr `cantus serve: error: invalid settings:` naming `allowed_hosts` and ending with the JSON-list sentence; exit 1; no traceback; `uvicorn.run` not called. A registry module and a channel module that call `Settings()` at import: the same text after their `cannot import … from '…': ` prefix. A module that raises a plain `ValueError` at import is not reported as invalid settings | TR-43, C2-14, D6 | AC-06 | slice 2 |
| G | cli | `CANTUS_SERVE_ALLOWED_HOSTS='["a b"]'` (valid JSON, invalid entry): `cantus serve: error: invalid settings:` naming the field, exit 1 | C2-14 | AC-06 | mutation: remove the entry validator → the server starts |
| R | app | Local, foreign `Host`: 400, body exactly `{"detail":"Host not allowed"}`, the Tool does not run | TR-10 | AC-02 | slice 3 |
| G | app | Local, `Host` `localhost:8765`, `LOCALHOST:8765`, `127.0.0.1:9000`, `127.0.0.2:8765`, `[::1]:8765`, `127.0.0.1`, `[::ffff:127.0.0.1]:8765`, `[0:0:0:0:0:0:0:1]`: 200 each | TR-09, D5 | AC-02 | mutations: compare the port → `127.0.0.1:9000` fails; case-sensitive name → `LOCALHOST` fails; IPv4 literals only → the bracketed cases fail |
| R | app | No `Host`; two `Host` headers (also two identical loopback values): 400 each | TR-12, C2-9-b | AC-02 | raw ASGI scope; a helper that does not inject `Host` |
| R | app | `Host` edge values, 400 each: `0.0.0.0:8765`, `192.168.1.5:8765`, `foo.localhost`, `localhost.`, empty, `::1`, `[::1`, `[127.0.0.1]`, `localhost:`, `localhost:abc`, `localhost:8765:1`, `localhost:123456`, `127.1`, `2130706433`, `user@localhost`, ` localhost` | C2-12, R2-F16, V2-F13, D5, D7 | AC-02 | slice 3; raw ASGI for values a client would normalise |
| R | app | `allowed_hosts=["dev.local"]`: `Host: DEV.local:1234` → 200; `["fd00::1"]`: `Host: [FD00:0::1]:8765` → 200; `["0.0.0.0"]`: `Host: 0.0.0.0:8765` → 200; an entry does not allow another name | TR-13, V2-F13, D6 | AC-02 | slice 3; loopback base URL with an explicit `Host` header (an allowed name as base URL would make the request remote) |
| G | app | Local foreign `Host` → 400 on `GET /openapi.json`, `/docs`, `/redoc`, `/tools`, `/health`, `/events`, `/introspection`, `/introspection/sessions`, `/introspection/workflows/x`, `/introspection/tools`, `/introspection/permissions`, `/introspection/queues`, `/introspection/dataflow`, unregistered `GET /nope`; aliases `GET /skills`, `/introspection/skills`, `POST /skills/add` under `tests/legacy/` | TR-11 | AC-02 | mutation: `Host` check only under `/tools/` → the others answer 200 |
| G | app | Foreign `Host` on `POST /channels/line` and `/channels/discord/interactions` (bad signature): the channel's 401, not 400; valid signature accepted | TR-14 | AC-02 | mutation: no `/channels/` exemption for this check → 400 |
| G | app | A route added after `serve()` returns and a `WebhookChannel` at `/hooks/x`: local foreign `Host` → 400 | TR-15 | AC-02 | mutation: the `Host` check attached at build as a dependency of the routes that exist then → the later route answers 200 |
| G | app | Under `root_path="/api"` and under a parent mount: `/api/tools/add` with a foreign `Host` → 400; `/api/channels/line` is not checked | R2-F2 (this check) | AC-02 | mutation: exemption matched on the raw path → `/api/channels/line` answers 400 |
| G | app | Local, auth `none` with the opt-out, foreign `Host`: 400 | C2-11 | AC-02 | mutation: the opt-out skips the `Host` check → 200 |
| G | app | Local, auth `bearer`: foreign `Host` without a token → 400 (not 401); with a valid token → 400; foreign `Host` + foreign `Origin` + `text/plain` + no token → 400 | TR-27 (this check) | AC-04 | mutation: a local request with a credential skips the `Host` check → 200; `Host` check skipped when auth is attached → 401 |
| R | app | The `host` refusal writes exactly one record `refused host: POST "/tools/add" host="attacker.example:8765" forwarding="none" advice="open http://localhost:8765 or http://127.0.0.1:8765; a name of your own for this machine can go in allowed_hosts"` at `WARNING` on `cantus.serve`; records no session; the body echoes no header value. No connection address → the advice URLs have no port. Missing → `host="<missing>"`; two headers → `host="<duplicate:2>a.example"`; a `Host` with `"`, CR LF, U+202E is escaped; a 500-character `Host` is cut to 200 | TR-31 (`Host` part), C2-9-b, D8 | AC-04 | slice 4; caplog |
| R | app | Placeholder escaping: `Host: <missing>` → `host="\x3cmissing>"`; `Host: <duplicate:2>x` → `host="\x3cduplicate:2>x"`; two headers whose first is `<missing>` → `host="<duplicate:2>\x3cmissing>"`; `header_log_value`'s direct tests updated | DP-1, DC-3, D8 | AC-04 | slice 4 |
| G | app (legacy) | Refused local `GET /skills`, `GET /introspection/skills`, `POST /skills/add` (foreign `Host`): 400, no `Deprecation` or `Link` header, no first-use alias log record | TR-32, K2-F5 (log part), C2-11 | AC-04 | mutation: the `Host` check run as a route dependency (after routing) → the headers and the alias record appear |
| R\* | app | WebSocket handshake, local, foreign `Host`, to a guarded path: denial response 400 with the JSON body and a record with method `WEBSOCKET`; without the extension, close 1008 and the record | C2-10-b, K2-F7, D8 | AC-02, AC-04 | slice 5; mutation if green: `Host` check only for `http` scopes → accepted |
| G | app | WebSocket with a loopback `Host` reaches the route; WebSocket under `/channels/` with a foreign `Host` is not refused | C2-10-b | AC-02 | mutation: refuse every WebSocket whose path is guarded → fails |
| R | app | H2, opt-out: by header (and, separately, `Via` only), auth `none`, opt-out, foreign `Host` → 400 and a record with `forwarding="x-forwarded-for"` and the relay advice sentence; loopback `Host` → 200; the name in `allowed_hosts` → 200; no connection address + header behaves the same | H2, D8, D9, TR-07 (by header) | AC-01 (reading), AC-02 | slice 6 |
| G | app | Order: by header, auth `none`, no opt-out, foreign `Host` → 403 `Remote access requires authentication`, one `remote` record and no `host` record | D9, §2.3 reading | AC-04 | mutation: `Host` check before the gate for by-header requests → 400 |
| R | app | H2, flags: by header, auth `bearer`, `dashboard_requires_auth=False`, no token, foreign `Host`: `GET /tools`, `/health`, `/events` → 400; `introspection_requires_auth=False`: `GET /introspection/tools` → 400; with the name in `allowed_hosts` → 200 each; with a valid token and the foreign `Host` → 200 each (rule 2) | H2, D9, TR-08 (by header) | AC-01 (reading) | slice 7 |
| R\* | app | H2, paths rule 1 does not exempt: auth `bearer`, default flags, by header, foreign `Host`, no token → 400 on `GET /openapi.json`, `/docs`, `/redoc`, unregistered `GET /nope`, `GET /tools/add` (method mismatch), a route added after `serve()` without a dependency, a `WebhookChannel` at `/hooks/x`, a WebSocket route | H2, D9 | AC-01 (reading) | slice 7; mutation if green: an unmatched request counts as demanding a credential → `/nope` answers 404 |
| G | app | TR-05 rerun, by header: auth `bearer` + valid token, foreign `Host` (and a foreign `Origin`, inert until T-0039): `POST /tools/add` → 200; `api-key` likewise; no token → 401 `Authentication required`; a route added after `serve()` with `dependencies=[Depends(require_auth)]`: 401 without, 200 with a token; the same under `root_path="/api"` | TR-05 (`Host` half), TR-06, D9 | AC-01 | mutations: `Host` check for every by-header request → 400; route looked up on the raw path → the `root_path` case answers 400 without a token |
| R | app | Rule 2 where rule 1 is blind: auth `bearer`, by header, foreign `Host`, on a route from `include_router(..., dependencies=[Depends(require_auth)])` and on a route declared `def f(_=Depends(require_auth))`: valid token → 200; no token → 400; a WebSocket route with a valid `Authorization` header in the handshake → accepted, without it → refused | D9, challenger A1, H-a, H-b | AC-01 (reading) | slice 7 |
| R | app | `app.dependency_overrides[require_auth]` set, auth `bearer`, by header, foreign `Host`, no token, `POST /tools/add` → 400 (rule 1 is off) | D9, challenger A3 | AC-01 (reading) | slice 7 |
| R | app | Shared credential check: after build, `auth_mode` set to `api-key` with `api_key` unset; by header, foreign `Host`, an empty `X-API-Key` header → 400 from the guard; the same request with a loopback `Host` → 401 from the route (an empty expected secret accepts nothing) | D9, challenger A4 | AC-01 (reading) | slice 7; changes `require_auth` for a configuration `validate_auth_config` refuses at build |
| G | app | First full match decides, whatever its type: a mount at `/tools` registered before the Tool routes → by header, foreign `Host`, no token, `POST /tools/add` → 400 | D9, challenger (f) | AC-01 (reading) | mutation: skip routes without `dependencies` and keep looking → 401 |
| G | app (legacy) | By header, auth `bearer`, `dashboard_requires_auth=False`, foreign `Host`, `GET /skills`: 400, no `Deprecation` or `Link` header, no first-use alias record | D9, K2-F5, challenger H-c | AC-04 | mutation: the lookup stores the matched route in `scope["route"]` → the headers appear |
| G | app | TR-05 rerun, by address (LAN base URL): `bearer` + valid token, foreign `Host` → 200; `dashboard_requires_auth=False`, `GET /tools`, foreign `Host`, no token → 200 (not covered by H2, by decision); LAN address with a forwarding header as well → no `Host` check | TR-05, TR-08, R2-F4 (stated), D9 | AC-01 | mutation: `Host` check for every request → 400 |
| R | app | After build: appending `"attacker.example"` to `app.state.settings.allowed_hosts` → still 400; removing a build-time entry → 400 for that name | D10, K2-F15 | AC-02 | slice 8 |
| G | app | A student middleware added after `serve()` returns does not see a `Host`-refused request | C2-17, K2-F8 (this check) | AC-04 | mutation: guard as innermost user middleware → the middleware sees it |
| R | cli | `--host 0.0.0.0` with auth `bearer`: stderr has the D7 line with `http://127.0.0.1:<port>` exactly once; `--host ::` → `http://[::1]:<port>`; `--host 127.0.0.1` and `--host 192.168.1.5` → no such line; a refused start (auth `none`) prints only the error | R2-F16, D7 | AC-02 | slice 9; in-process, nothing binds |
| R | docs | Exact-quote scan, English pages and zh-tw mirrors: sentences this ticket makes false are gone. `quickstart-desktop.md` (both copies): "Even then, `/docs`, `/openapi.json` and `/redoc` answer over the tunnel without a token". `channels/line.md`, `discord.md`, `telegram.md`: "Even with it, `/docs`, `/openapi.json` and `/redoc` stay public and list every tool". `protocols/serve.md`: "answer remote requests without a credential"; "a remote request is stopped only by each route's own auth dependency" | C2-20, V2-F17, TR-66 (`Host` part) | AC-12 (this ticket's part) | slice 10; quotes re-read from the tree at slice time. Sentences that stay true are amended under the P row, not scanned for: the `none` row's and the config-cliff note's "a web page … can send requests / can reach" (sending stops with T-0039), "look local", "looks like a local request" |
| P | docs | The serve page and its mirror say: local requests must name the server by `localhost`, a loopback IP or an `allowed_hosts` entry, port ignored, else `400 Host not allowed`; `allowed_hosts` (what an entry may be; set before `serve()`, D10; not a browser origin; not a way to open a tunnel without auth); the H2 rule, both ways out (credential, `allowed_hosts`), the 401-versus-400 table of D9, `dependencies=[Depends(require_auth)]`, WebSocket routes through a relay, Colab; what the check does not cover (by-address requests on open routes; relays that rewrite `Host` to loopback; relays that keep the public `Host` and add no header get 400); `Host: 0.0.0.0` and the CLI line (D7); the `host` log line and its two advice sentences; the opt-out and documentation-route paragraphs amended for marked relays. `_guard.py`'s module docstring describes the check. Reference tables stay with T-0042 | C2-20, V2-F17, R2-F16, H2, D7–D10 | AC-12 (this ticket's part) | reviewer compares both languages at stage 6; `docs/api/` regenerated; parity check green |
| S8 | process | TR-71: real `cantus serve` on defaults, ticket build: `curl -H 'Host: attacker.example:8765'` with a JSON body → 400 `Host not allowed`, the Tool's side effect absent, a `refused host` record on stderr; the same request with the default `Host` → 200; v0.7.0 as the baseline answers 200 to the forged `Host` | TR-71 | AC-14 (second half) | harness procedure; `PYTHONPATH` set when run outside the checkout |
| S8 | browser | `cantus serve` bound to `127.0.0.1`: a real browser opens `http://0.0.0.0:<port>/docs` and gets `400 Host not allowed`; the server's record shows `host="0.0.0.0:<port>"` and the connection address is logged by the harness; `http://127.0.0.1:<port>/docs` loads. A separate in-harness start with `--host 0.0.0.0 --auth-mode bearer` is not run (ADR-0018's harness is a loopback port); the D7 line is covered by the cli row | R2-F16, D7 | AC-02 | native browser tools; states the browser and OS |
| S8 | process | Real uvicorn (its HTTP implementation named): a request without `Host`, and one with two `Host` headers, each receives 400 (from the HTTP layer or from the guard, recorded which) and the Tool does not run | TR-12 on the real surface | AC-02 | raw socket client |
| S8 | process | A real WebSocket client against the ticket build with a foreign `Host`: HTTP 400 with the JSON body | C2-10-b, H8 | AC-02 | |
| S8 | process | H2 through a real cloudflared quick tunnel: opt-out server, `POST /tools/add` → 400 with a `refused host` record naming the forwarding headers and the relay advice; after adding the tunnel name to `allowed_hosts` → 200; auth `bearer` without an `allowed_hosts` entry: valid token → 200, no token → 401 | H2, D9 | AC-01 (reading) | unverified with the service error if the tunnel service stays down |

Not verified by any row: pydantic-settings at its declared floor (2.4); fastapi versions other than
0.166.0 (older ones flatten included routers, so rule 1 sees more there; rule 2 makes the outcome
for authenticated requests the same); what `ssh -R`, `socat` or Codespaces deliver as `Host`.

Contract surface this ticket adds (Comments list for T-0042): `Settings.allowed_hosts`,
`CANTUS_SERVE_ALLOWED_HOSTS` and the entry rules (D6); the local `Host` check and its 400 (breaking
for clients that send a non-loopback `Host` on a loopback connection); how a `Host` value is read
(D5); `Host: 0.0.0.0` refused and the CLI's extra line (D7); the `host` record, its two advice
sentences and the placeholder escaping (D8); the H2 rule with its two exemptions (D9), breaking for
marked relays that reach open routes without a credential; an empty expected secret accepts no
credential (D9); `allowed_hosts` read at build and only tightened afterwards (D10); `cantus serve`
reporting a non-JSON list variable as `cantus serve: error:` (D6).

Mutation evidence goes in `reports/T-0038/mutations.txt` (tracked; `*.log` is gitignored, which is
why T-0037's `mutations.log` is not on `main`).

## Notes added after approval (the rows above are unchanged)

Stage 5, 2026-12-11.

- **R\* rows.** The WebSocket refusal row passed when first run at slice 5 (slice 3's check already
  covers WebSocket scopes): it is a guard row proved by M13; M14 proves the pass-through row below it. The "paths rule 1 does not
  exempt" row was red at slice 7 (200 or 404 before the lookup existed) and stayed an R row; M18
  covers it as well.
- **Cases added beyond the rows.** `Host` values `localhost ` (trailing space), `[::1]x` and `[::1]:`;
  an `allowed_hosts` list mixing a name and an IPv6 literal; `[fd00::1]` as an entry matching the same
  bracketed `Host`; a wrong bearer token on a route the lookup cannot see (400). M23 to M27 cover
  behaviour the plan names without a mutation.
- **`_records` helper.** The opt-out warning is logged on `cantus.serve` at `WARNING` too, so the record
  assertions select messages that start with `refused `.
- **`header_log_value`.** It now returns the value already escaped and cut; its four direct tests in
  `tests/serve/test_remote_access.py` pass unchanged, and the escaping is tested through the `host`
  record.
- **`docs/api/`.** `scripts/gen_docs_api.mjs` was run after the page changes and produced no difference.
- **Observed once, not caused by this ticket (not investigated further):**
  `tests/cli/test_signal_handling.py::test_keyboard_interrupt_exits_0` failed once in a run of
  `tests/serve tests/legacy tests/cli` (the child received the interrupt while still importing the
  registry module) and passed in three reruns and in both full-suite runs.

Stage 6, 2026-12-11 (`reports/T-0038/stage6.md`).

- **Mutations that differ from the ones the rows name.** TR-15's row names "the `Host` check attached
  at build as a dependency of the routes that exist then"; M8 runs the check only for paths registered
  when `serve()` built the app, which fails the row the same way (the later route answers 200). The
  legacy alias row names "the `Host` check run as a route dependency (after routing)"; M12 lets routing
  run before the refusal is sent, so the alias headers and the first-use record appear.
- **D5 and D6 addition.** A zone identifier (`%…`) is refused in a `Host` literal and in an
  `allowed_hosts` entry (P-1, P-8).
- **D6 addition.** `serve()` checks `allowed_hosts` again when it builds the app, because pydantic does
  not validate a value assigned after construction; an invalid value raises `ValueError` naming
  `allowed_hosts` (P-9).
- **D7 additions.** The line is printed for any spelling of the unspecified address, and is not printed
  when that address is an `allowed_hosts` entry (P-2, P-17).
- **D9.** Rule 1 applies to HTTP requests only (P-18). Rule 2 applies only to an app built with
  authentication on: built with auth `none` and the opt-out, a by-header request is always
  `Host`-checked, even if `auth_mode` is switched on afterwards (P-7).
- **Rows completed.** Relayed `POST /hooks/x`; the opt-out 200 cases for `Via` and for no connection
  address; `root_path` with a valid token and with a route added after `serve()` (S-7).
- **Mutations M28–M35** cover the stage-6 fixes.

Stage 6 delta review and stage 7, 2026-12-11; the user approved these the same day.

- **AC-01, further reading (stage 7, SEC-3).** "Remote by connection address skips the `Host` check"
  is read as: the connection address is an IP literal that is neither loopback nor unspecified. A
  remote request with any other connection address (a name, a Unix-socket path, `0.0.0.0`, a
  malformed value) is treated like one remote only by header (D9). For the remote gate an odd address
  is safely "not loopback"; for the `Host` check that reading would switch the check off. Its record
  carries the relay advice when a forwarding header is present and the local advice otherwise.
- **D2 addition (SEC-7).** White space other than the ASCII space is escaped (`\u00a0` for a no-break
  space), so a value cannot put an invisible character in front of a forged placeholder.
- **D8, unchanged output (SEC-8).** A value is cut to 201 characters before it is escaped; the record
  is the same.
- **D9 (SEC-9).** A route whose matcher raises during the lookup counts as demanding no credential.
- **D7 (D-6, D-7).** No line for an IPv4-mapped literal (`::ffff:0.0.0.0`) or for `--host 0`.
- **D6 (D-15).** `serve()` checks `allowed_hosts` before it emits the opt-out warning.
- **SEC-1, accepted by the user.** With auth on, a page can mark its requests as relayed and try
  tokens against a route that lists `require_auth`. No change to D9; the pages ask for a long random
  token; input to the epic's chain analysis.
- **M2's mechanism changed.** The approved row names "remove the entry validator → the server
  starts". Since `serve()` checks the list again, the mutated CLI still refuses to start, with
  `cantus serve: error: allowed_hosts entry …` in place of `invalid settings: …`; the row's test fails
  on that prefix.
- **Mutations M36–M40** cover the stage-7 and delta-review fixes.

Second delta review (of commit `77e6a51`), 2026-12-11 (`reports/T-0038/stage6.md`, findings E).

- **SEC-3, IPv4-mapped addresses (E-2).** `arrived_on_remote_ip` judges an IPv4-mapped connection
  address by its IPv4 address. On the Pythons measured (3.13.11 and 3.11.14) `ipaddress` already
  reports `::ffff:0.0.0.0` as unspecified, so removing that line fails no test there: the cases are
  in the suite (`mapped-unspecified`, and `::ffff:192.168.1.5` still skipping the check), but no
  mutation can prove the line on these versions.
- **Advice (E-7).** M41 proves that a remote request without a forwarding header does not get the
  relay advice (one odd address, `testserver`, is exercised).
- **Loopback addresses with a forwarding header (F-1 of the third delta review).** `::1`, `[::1]`,
  `::ffff:127.0.0.1` and `127.0.0.2` keep the `Host` check; M42 proves it.
- **All 43 mutations** (M1–M42, with M11a and M11b) were run on the tree of the commit that adds the
  stage-8 records, after the last test was written and after the last change under `cantus/`.

