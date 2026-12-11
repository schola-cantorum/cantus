# T-0039 test plan

Ticket: `.proj.tickets/0002-serve-hardening/T-0039-origin-and-json-block-cross-site-calls.md`. Spec
rows from `traceability.md`; carried findings from `review/round-2.md`; shared rules in
`ticket-rules.md`; contract decisions D1–D4 in `reports/T-0037/test-plan.md` and D5–D11 in
`reports/T-0038/test-plan.md` (with their notes added after approval). Decisions here continue that
numbering (D12–D18).

Stage 5 entry: T-0038 is `done` on `main` (`7bafc69`, checked 2026-12-11). 

Measured on this branch's base before drafting (2026-12-11; fastapi 0.167.0, starlette 1.10.0,
uvicorn 0.56.0, httpx 0.29.0, pydantic-settings 2.16.4, Python 3.13.11; in-process client on
`http://127.0.0.1:8765`): `POST /tools/add` with `text/plain`, with no `Content-Type`, with
`application/x-www-form-urlencoded` and with `application/vnd.api+json` each answers 200 and runs
the Tool; `OPTIONS /tools/add` answers 405 with or without an `Origin`; `POST /tools/unknown` with
`text/plain` answers 404; `POST /tools` answers 405.

## Readings this ticket states (the frozen spec is not edited, ticket-rules §1)

- **AC-03 "a WebSocket handshake is closed with code 1008"** is read with T-0037's D3 (H8, user
  decision 2026-12-09): the handshake gets `403 {"detail":"Origin not allowed"}` through the
  denial-response extension when the server offers it, else close 1008. TR-26 is judged that way.
- **AC-01 / TR-05 "no `Host` or `Origin` check" for a remote request**: the `Host` half is read with
  H2 and SEC-3 (T-0038, D9). The `Origin` half is read as written: no remote request meets the
  `Origin` check (D14).
- **Traceability §2.3 order** with T-0038's H2 line and this ticket's two checks: remote gate (403),
  `Host` check where it applies (400), `Origin` check for local requests (403), media type (415).
- **§1 "Own origins: `http://<h>:<p>`"**: compared after the same normalising as allowed origins, so
  on a connection whose port is 80 the own origins are `http://<h>` and `http://<h>:80` (D12).
- **TR-31 "the refused value … the media type"**: the record carries the `Content-Type` header as
  sent (escaped and cut), not the parsed media type (D16).
- **AC-05 "missing"** includes a `POST` with no body: a Tool without parameters called with no
  `Content-Type` answers 415 (D15). Measured on the base, 2026-12-11: that call answers 500 today,
  with or without `Content-Type: application/json` (the handler parses an empty body as JSON), so
  no working call is broken.

The `harness-challenger` gate ran on the first draft on 2026-12-11. This revision takes its
objections O1, O3–O5, O7, O9, O10, O13–O15, O17–O19, and the user decided the open points the same
day (marked "user, 2026-12-11"): D14 option B, D16's sentences as written, D12's `http`-only own
origins, and the defaults of D13 (no warning for a shared domain), D16 (the CLI sentence is kept)
and the docs row (earlier versions' migration guides are listed, not edited). Approved by the user
in conversation on 2026-12-11, with the decisions and rows below unchanged.

## Contract decisions

### D12 — Reading the `Origin` header; own origins (C2-13, V2-F13 origin part)

A local guarded request (HTTP or WebSocket, any method) passes the `Origin` check when it carries
no `Origin` header, or exactly one whose value is an allowed origin. The value is decoded as
Latin-1 and must be exactly `scheme://host` or `scheme://host:port`:

- `scheme` is `http` or `https`, any case;
- `host` is a name or dotted-quad IPv4 literal (the characters D6 allows in an `allowed_hosts`
  name), or a bracketed IPv6 literal without a zone identifier;
- `port` is 1 to 5 digits, read as a number.

Anything else is refused: `null` (any case), an empty value, a value with surrounding white space,
a path (a trailing `/` included), a query, a fragment, userinfo, a comma-joined list, another
scheme (`ftp:`, `file:`, `chrome-extension:`), a missing scheme. Two `Origin` headers are refused
even when both name an own origin.

Two origins are equal when scheme, host and port are equal: scheme and host compared in lower
case, IPv6 hosts by address, a missing port read as 80 for `http` and 443 for `https`.

**Own origins** are `http://<h>:<p>` where `<p>` is the port of the connection address and `<h>` is
`localhost` or a loopback IP literal exactly as D5 reads one in a `Host` header (dotted-quad IPv4;
bracketed IPv6, IPv4-mapped loopback included). So `http://foo.localhost:8765`,
`http://localhost.:8765` and `http://127.1:8765` are not own origins. There are none when the
connection address is absent or has no port.

Edge cases, decided (C2-13):

| Case | Outcome | Way out |
|---|---|---|
| Another loopback origin on the server's port (`http://127.0.0.2:8765`, `http://[::1]:8765`) | own origin, accepted | |
| Another local port (`http://localhost:8899`, the C2 probe; a notebook page on `:8888`) | 403 | `allowed_origins` |
| Local port forwarding to another port (`ssh -L 9000:localhost:8765`; the page is `http://localhost:9000`) | page loads (`Host` passes, port ignored); its `POST` gets 403 | `allowed_origins=["http://localhost:9000"]` |
| A front-end dev server that proxies to cantus without adding a forwarding header (Vite, webpack-dev-server; the page is `http://localhost:5173`; not measured) | the proxied request is local and carries the page's `Origin`: 403 | `allowed_origins=["http://localhost:5173"]`; no CORS setup is needed, the browser sees one origin |
| uvicorn serving TLS (`https://localhost:8765`) | 403: own origins are `http` only | `allowed_origins=["https://localhost:8765"]` |
| A page opened under an `allowed_hosts` name (`http://dev.local:8765`; TR-23) or `http://0.0.0.0:8765` with `0.0.0.0` in `allowed_hosts` (D7) | page loads; its `POST` gets 403 | the origin goes in `allowed_origins` as well |
| `Origin: null` (a `file://` page, a sandboxed frame) | 403 | none: serve the page over HTTP and list its origin |
| A browser-extension or app-webview origin (`chrome-extension://…`, `vscode-webview://…`) | 403 | none: such an origin cannot be an `allowed_origins` entry |

Another server on the same port bound to a different loopback address (one on `127.0.0.1:8765`,
another on `[::1]:8765`) serves pages that count as own origins: §1 defines them by port. The pages
say so.

Alternatives not taken: own origins that follow `scope["scheme"]`, so a TLS server accepts its own
`https` origin. The only reason against it is that §1 says `http://` and C2-13 lists TLS as
"refused"; it would cost nothing in safety (a request whose scheme was set from
`X-Forwarded-Proto` is remote and never meets this check). **Default: `http` only, as the spec
says; the user may choose the other.** Own origins derived from `allowed_hosts`: TR-23 forbids it
(own origins come from the connection address, never from the request).

### D13 — `Settings.allowed_origins` (C2-14 origin entries, V2-F13)

`allowed_origins: list[str] = []`, variable `CANTUS_SERVE_ALLOWED_ORIGINS` (a JSON list). An entry
has D12's form, with these limits: the port, when written, is 1 to 65535; the host is not empty.
Rejected with a `ValidationError` naming `allowed_origins`: `null`, `*` anywhere, a path (a
trailing `/` included), a query, a fragment, userinfo, white space, a scheme other than `http` or
`https`, a missing scheme, an unbracketed IPv6 literal, a zone identifier, a non-ASCII name (an
internationalised name is written in its `xn--` form, which is what browsers send), a non-string.

Entries are stored normalised: scheme and host lower-cased, a default port removed
(`HTTP://Dev.Local:80` is stored as `http://dev.local`).

No `cantus serve` flag is added (the spec names none). A variable that is not a JSON list is
reported by the CLI as D6 decided (`cantus serve: error: invalid settings: …`).

`serve()` checks the list again when it builds the app, before any warning, and raises
`ValueError` naming `allowed_origins` for a value assigned after construction that is not a list of
valid entries (as D6's addition does for `allowed_hosts`).

No warning is emitted for an entry on a shared domain (`https://someone.github.io`, a Colab or
Codespaces proxy origin; R2-F10): the server cannot tell a shared domain from a private one. The
pages carry the warning. **Default; the user may decide otherwise.**

### D14 — Which requests meet the `Origin` check

A local request always meets it; the opt-out and a valid credential do not exempt one. A request
that arrived on a remote IP address (`arrived_on_remote_ip`) never meets it (AC-01). **Decided
(user, 2026-12-11): option B** for the remote requests in between, those remote only by a forwarding header or with an odd
connection address (a name, a Unix-socket path, `0.0.0.0`; SEC-3).

- **Option A, the spec as written:** they skip the `Origin` check.
- **Option B, the rule SEC-3 uses for `Host`:** they meet the `Origin` check, with no exemption for
  a credential or a route that demands one.

What each does, by attacker:

- *A cross-site page that marks its request as relayed.* Stopped under both. A request with
  `X-Forwarded-For`, `Forwarded`, `X-Real-IP`, `CF-Connecting-IP`, `X-Forwarded-Host` or
  `X-Forwarded-Proto` is not a "simple" request, so the browser first sends a preflight `OPTIONS`
  that carries the page's `Origin` and none of those headers; the preflight is local and the
  `Origin` check refuses it (TR-20). `Via` is a forbidden header name. Read from the Fetch standard
  by the challenger; **not measured in a browser until the stage-8 row runs.**
- *A DNS-rebinding page that marks its request as relayed, auth on.* It is same-origin to the
  browser, so it adds `X-Forwarded-For` with no preflight, and D9 exempts it from the `Host` check
  on a route that lists `require_auth`. Under A only the token stands between it and a Tool
  (SEC-1, accepted at T-0038). Under B its `POST` carries `Origin: http://attacker.example:<port>`
  and is refused whatever the token: guessing the token no longer lets the page run a Tool. Its
  `GET`s carry no `Origin`, so the 401-or-200 answer that lets it test tokens, and reading
  `GET` routes with a guessed token, remain under both.
- *A cross-site page reaching a student's WebSocket route through a relay.* A browser sends a
  cross-site WebSocket handshake with `Origin` and no preflight. Passes under A; refused under B
  unless the page's origin is in `allowed_origins`.
- *A Tool call with a non-JSON body.* Refused by D15 under both.

What B costs: a browser page that reaches the server through a marked relay and sends an `Origin`
(Swagger's "Try it out" through a tunnel under the opt-out; a front-end served through the tunnel)
gets 403 until its origin is in `allowed_origins`. Under the opt-out the tunnel's name must already
be in `allowed_hosts` (D9), so this is the "both lists" rule of D12 again. Clients that send no
`Origin` (`curl`, Python, a channel platform) are untouched. B is a second reading of AC-01 and
TR-05 against their letter, as H2 was.

Left open under both, by decision (inputs to the epic's chain analysis):

- A WebSocket route reached on a remote IP address (a server bound to `0.0.0.0`, reached by a page
  in a browser on the LAN) gets no `Origin` check. cantus ships no WebSocket route outside
  `/channels/`; a student's own WebSocket route on such a server must check `Origin` or a
  credential itself.
- A cross-site page can still send no-`Origin` requests that are not Tool calls (R2-F6, already
  dropped: such `GET`s neither read data nor run Tools).
- A student who adds CORS middleware that allows every origin removes what the missing CORS headers
  were giving; the pages say so.
- Any page can now make a default loopback server write `refused origin` records without limit
  (before this ticket a refusal record needed rebinding or a non-loopback bind). D2 accepted
  unlimited records; this lowers what it takes to cause them.

**The main session's recommendation: B.** It is one rule for both checks ("a request that did not
arrive on a remote IP address is checked"), it takes the Tool-running half out of SEC-1, and its
cost falls on a setup that already needs `allowed_hosts`. The table below is written for B; the
rows that change under A are marked.

### D15 — JSON-only Tool calls (V2-F21, K2-F6)

Applies to a guarded HTTP request, local or remote, whose method is `POST` and whose path, with
`root_path` removed, starts with `/tools/` or `/skills/`. It passes when it carries exactly one
`Content-Type` header and the text before the first `;`, with surrounding spaces and tabs removed
and lower-cased, is `application/json`. Otherwise `415
{"detail":"Content-Type must be application/json"}`.

So these are refused: no header (also when the body is empty), an empty value, `text/plain`, both
form encodings, `text/json`, `application/vnd.api+json`, `application/json-seq`, a comma-joined
value (`application/json, text/plain`), `text/plain; application/json`, and two `Content-Type`
headers whatever their values. These pass: `application/json; charset=utf-8`, `Application/JSON`,
`application/json ;charset=utf-8`, a value padded with spaces or tabs.

Not checked: other methods (`GET /tools`, `OPTIONS /tools/add`), `POST /tools` itself, a `POST` to a
route outside the two prefixes (a student's own route, `/hooks/x`), paths under `/channels/`, and
WebSocket handshakes.

Consequences to state as breaking: a `POST` to a Tool without `Content-Type: application/json`
(`curl -d` alone sends a form type) answers 415; a bodyless `POST` answers 415 where it answered
500; with auth on, a
missing credential plus a non-JSON body answers 415, not 401 (K2-F6); an unknown Tool name with a
non-JSON body answers 415, not 404; any `POST` route a student registers under `/tools/` or
`/skills/` takes JSON only.

### D16 — The `origin` and `media-type` records (C2-9-c; D2's grammar)

```
refused origin: <method> "<path>" origin="<value>" advice="<text>"
refused media-type: POST "<path>" content-type="<value>" advice="<text>"
```

- `origin` and `content-type`: `header_log_value(...)` as the `host` record uses it, so `<missing>`
  (media type only: a missing `Origin` is never refused), `<duplicate:N>` + first value, D2's
  escaping with T-0038's additions (a leading `<` as `\x3c`, white space other than the ASCII
  space escaped), cut to 200 characters.
- `origin` advice, one sentence per situation (as D8 does for `host`). **The wording is the user's
  to approve:**
  - the value is an origin an `allowed_origins` entry could name:
    `a web page at this origin sent the request; if the page is yours, add its origin to allowed_origins (a page on another origin also needs CORS middleware of your own); otherwise nothing needs changing`
  - `null`, or a scheme other than `http` and `https`:
    `the page has no origin that allowed_origins can name; if it is yours, serve it over http and add that origin; otherwise nothing needs changing`
  - anything else (empty, malformed, more than one header):
    `this is not an Origin a browser sends; a client of your own should send none`
- `media-type` advice, one fixed sentence, written without shell quotes (R2-F3: single quotes
  fail in `cmd.exe`, and a double quote would appear escaped in the record):
  `send the header Content-Type: application/json; with curl, add it with -H`
- The responses are `403 {"detail":"Origin not allowed"}` and
  `415 {"detail":"Content-Type must be application/json"}`; neither echoes a header value, records
  a session, or carries alias deprecation headers (AC-04).

The `origin` advice names `allowed_origins` although the value in the record may be an attacker's
page (the concern SEC-5 raised for the `host` advice); the sentences therefore condition on "if the
page is yours" and say what to do otherwise.

The CLI's sentence for a list variable that is not JSON keeps its `CANTUS_SERVE_ALLOWED_HOSTS`
example when the failing variable is `CANTUS_SERVE_ALLOWED_ORIGINS` (it says "for example", and
the library's message names the field). **Default; the user may decide otherwise.**

Internal, not contract: `_Escaped` and `log_value`'s two keyword arguments (stage-6 S-26, S-27 of
T-0038) are kept. With three header fields the producer is still one function
(`header_log_value`) and the consumer one (`log_refusal`).

### D17 — Order with all four checks (TR-27–30, K2-F6)

1. Not guarded → passed on untouched.
2. Remote → the remote gate (403).
3. `Host` check (400) for a local request, and for a remote request that did not arrive on a remote
   IP address and is not exempt (D9, SEC-3).
4. `Origin` check (403) for a local request, and under D14's option B for a remote request that
   did not arrive on a remote IP address.
5. Media type (415) for a `POST` under `/tools/` or `/skills/`, local or remote.
6. Routing, then the route's own authentication (401), validation and the Tool.

Exactly one record is written, for the first check that refuses.

### D18 — `allowed_origins` after build; no CORS handling

- The guard allows an entry only if it was in `Settings.allowed_origins` when `serve()` built the
  app and is still in `app.state.settings.allowed_origins` (the D10 rule). "Still in" compares
  origins as D12 does, not spellings, so an entry assigned after construction as
  `HTTP://Dev.Local:80` and present at build keeps working. A current value that is not a list, or
  a current entry that is not a valid origin, counts as absent and raises nothing: the guard runs
  outside Starlette's error handling.
- The server adds no CORS headers and answers no preflight (spec, out of scope): an own-origin
  `OPTIONS /tools/add` answers 405 as today (TR-21). So an `allowed_origins` entry lets a request
  through the guard, but a cross-origin page still cannot send JSON or read an answer unless the
  student adds their own CORS middleware (which runs inside the guard, so the entry is still
  needed). The pages say so.

## Slice order (red-first rows)

1. `Settings.allowed_origins` and its validation; `serve()`'s second check. 2. `Origin` parsing, own
origins and the local check. 3. `allowed_origins` matching and the after-build rule. 4. The `origin`
record. 5. WebSocket. 6. The media-type check and its record. 7. Order rows and the reruns of TR-05,
TR-27 and TR-30. 8. Legacy alias rows. 9. Docs.

A row marked **R\*** is expected red, but an earlier slice may already give its behaviour: it is run
once when its slice starts; if it passes, it becomes a G row with the mutation it names.

Mutations are run after the last test is written and after the last change under `cantus/`, and
again after review fixes; the evidence goes in `reports/T-0039/mutations.txt`.

## Test plan table

Boundaries as in T-0038's plan: **app** = the app from `serve()` called in-process on the loopback
base URL `http://127.0.0.1:8765` unless the row says otherwise (raw ASGI scope where a client cannot
produce the input); **settings**; **cli** = `cantus.cli.main` in-process with `uvicorn.run`
replaced; **docs**; **S8** = stage 8 on the ticket build. "Foreign `Origin`" =
`http://localhost:8899`; "by header" = loopback connection address plus `X-Forwarded-For`; requests
are `POST /tools/add` with a JSON body and `Content-Type: application/json` unless the row says
otherwise. New tests: `tests/serve/test_origin_check.py`, `tests/serve/test_json_only.py`,
`tests/legacy/test_cross_site_aliases.py`, `tests/docs/test_serve_cross_site_statements.py`,
`tests/cli/test_serve_allowed_origins.py`.

| Kind | Seam | Test intent | Scope | AC | Boundary conditions |
|---|---|---|---|---|---|
| R | settings | `allowed_origins` defaults to `[]`; `CANTUS_SERVE_ALLOWED_ORIGINS='["HTTP://Dev.Local:8765","http://a:80","https://b:443"]'` parses to `["http://dev.local:8765","http://a","https://b"]` | TR-39, TR-40 (this field), D13 | AC-06 | slice 1 |
| R | settings | Invalid entries raise a `ValidationError` naming `allowed_origins`: `"null"`, `"*"`, `"http://a:1/"`, `"http://a:1/x"`, `"ftp://a"`, `"a:1"` (TR-42); `""`, `"http://"`, `"http://:80"`, `"http://u@a:1"`, `"http://a:1#f"`, `"http://a:1?q"`, `"http://a:0"`, `"http://a:65536"`, `"http://a:abc"`, `"http://a:"`, `"http://a b"`, `" http://a"`, `"http://*.example"`, `"http://[::1"`, `"http://::1"`, `"http://[::1%eth0]"`, `"http://bücher.example"`, `"chrome-extension://abc"`, `"//a:1"`, `"NULL"`; a non-string entry | TR-42, C2-14, V2-F13 (origin part), D13 | AC-06 | slice 1 |
| G | settings | Valid entries are kept: `"http://dev.local:8765"`, `"https://app.example"`, `"http://192.168.1.5:3000"`, `"http://[fd00::1]:8765"`, `"https://xn--bcher-kva.example"`, `"http://my_host:1"`, `"http://a:65535"`, `"http://a:443"`, `"https://b:80"` (a port that is the other scheme's default stays) | V2-F13, D13 | AC-06 | mutations: the validator rejects every `[` → the IPv6 entry fails; the port limit is 65534 → `:65535` fails; `:80` and `:443` removed whatever the scheme → the last two fail |
| G | cli | `CANTUS_SERVE_ALLOWED_ORIGINS=http://a:1` (not JSON): stderr `cantus serve: error: invalid settings:` naming `allowed_origins`, exit 1, no traceback, `uvicorn.run` not called. `'["http://a:1/"]'` (valid JSON, invalid entry): `cantus serve: error:` naming the field, exit 1 | TR-43 (this field), C2-14, D13 | AC-06 | mutation: the entry validator and `serve()`'s second check accept a path → the server starts |
| R | app | `serve()` with `allowed_origins` assigned after construction to an invalid value (`["http://a/"]`, `"http://a"`): `ValueError` naming `allowed_origins`, raised before the opt-out warning is emitted | D13 | AC-06 | slice 1 |
| R | app | Local, foreign `Origin`: 403, body exactly `{"detail":"Origin not allowed"}`, the Tool does not run | TR-18 | AC-03 | slice 2 |
| G | app | No `Origin`: 200 | TR-16 | AC-03 | mutation: a missing `Origin` is refused → 403 |
| G | app | Own origins, 200 each: `http://127.0.0.1:8765`, `http://localhost:8765`, `http://[::1]:8765`, `HTTP://LOCALHOST:8765`, `http://127.0.0.2:8765`, `http://[::ffff:127.0.0.1]:8765`, `http://[::ffff:7f00:1]:8765`, `http://[0:0:0:0:0:0:0:1]:8765`. Connection port 9000: `http://localhost:9000` → 200, `http://localhost:8765` → 403. Connection port 80: `http://localhost` and `http://localhost:80` → 200 | TR-17, C2-13, D12 | AC-03 | mutations: own origins use `Settings.port` → the port-9000 case fails; case-sensitive compare → `HTTP://LOCALHOST` fails; IPv4 hosts only → the bracketed cases fail; no default-port rule → the port-80 case fails |
| R\* | app | Refused `Origin` values, 403 each: `https://evil.example`, `null`, `NULL`, empty, `https://127.0.0.1:8765`, `http://localhost` (connection port 8765), two `Origin` headers (two different; two identical own origins); `http://localhost:8765/`, `http://localhost:8765/x`, `http://user@localhost:8765`, `http://localhost:8765#f`, `http://localhost:8765?q`, ` http://localhost:8765`, `http://localhost:8765 `, `http://localhost:abc`, `http://localhost:`, `http://localhost:123456`, `http://foo.localhost:8765`, `http://localhost.:8765`, `http://127.1:8765`, `http://[::1%eth0]:8765`, `http://::1:8765`, `http://[::1`, `localhost:8765`, `//localhost:8765`, `ftp://localhost:8765`, `chrome-extension://abcdef`, `file://`, `http://0.0.0.0:8765`, `http://192.168.1.5:8765`, `http://localhost:8765, http://localhost:8765` | TR-19, C2-13, V2-F13, D12 | AC-03 | slice 2, after TR-18's row; raw ASGI for values a client would normalise; mutation for the cases already green: the value is matched by prefix against the own origins → the path, userinfo and comma cases answer 200 |
| G | app | Foreign `Origin` → 403 on `GET /openapi.json`, `/docs`, `/redoc`, `/tools`, `/health`, `/events`, `/introspection`, `/introspection/sessions`, `/introspection/tools`, `OPTIONS /tools/add`, unregistered `GET /nope`, a route added after `serve()` returns, a `WebhookChannel` at `/hooks/x`, and `/api/tools/add` under `root_path="/api"` | TR-20, TR-15 (this check), R2-F2 | AC-03 | mutations: `Origin` check only for `POST` → the `GET`s answer 200; only for paths registered at build → the later route answers 200 |
| G | app | Own `Origin` on `OPTIONS /tools/add`: 405 | TR-21, D18 | AC-03 | mutation: any `OPTIONS` with an `Origin` is refused → 403 |
| G | app | Foreign `Origin` on `POST /channels/line` (bad signature): the channel's 401, not 403; `/api/channels/line` under `root_path="/api"` likewise | TR-25 | AC-03 | mutation: no `/channels/` exemption for this check → 403 |
| R | app | `allowed_origins=["http://dev.local:8765"]`: `Origin` `http://dev.local:8765` and `HTTP://DEV.LOCAL:8765` → 200; `["http://dev.local:80"]` with `http://dev.local` → 200; `["https://app.example"]` with `https://app.example:443` → 200; `["http://[fd00::1]:8765"]` with `http://[FD00:0::1]:8765` → 200; an entry allows no other port, scheme or name (`http://dev.local:9000`, `https://dev.local:8765`, `http://xdev.local:8765` → 403) | TR-22, V2-F13, D12, D13 | AC-03 | slice 3 |
| G | app | `allowed_hosts=["dev.local"]`, `allowed_origins=[]`, `Host: dev.local:8765`, `Origin: http://dev.local:8765` → 403; the same with `allowed_hosts=["0.0.0.0"]`, `Host: 0.0.0.0:8765`, `Origin: http://0.0.0.0:8765` → 403; each → 200 once the origin is in `allowed_origins` | TR-23, D7, D12 | AC-03 | mutation: own origins also built from the request's `Host` → 200 without the entry |
| G | app | No connection address: `Origin: http://localhost:8765` → 403; no `Origin` → 200; an `allowed_origins` entry → 200. Connection address without a port (`("127.0.0.1", None)`): `Origin: http://localhost:8765` → 403 | TR-24, D12 | AC-03 | raw ASGI; mutation: without a connection address own origins fall back to `Settings.port` → 200 |
| G | app | A connection whose scheme is `https` (base URL `https://127.0.0.1:8765`): `Origin: https://localhost:8765` → 403; → 200 once `"https://localhost:8765"` is in `allowed_origins` | C2-13 (TLS), D12 | AC-03 | mutation: own origins take the scheme of `scope["scheme"]` → 200 without the entry. Under the alternative the user may choose (D12), the row is inverted |
| R\* | app | After build: appending `"http://localhost:8899"` to `app.state.settings.allowed_origins` → still 403; removing a build-time entry → 403 for that origin; replacing the list with a non-list → 403 for the entry and still 200 for an own origin | D18, K2-F15 | AC-03 | slice 3; mutation if green: the guard reads the current list only → the appended origin answers 200 |
| R\* | app | `allowed_origins` assigned after construction as `["HTTP://Dev.Local:80"]`, then `serve()`: `Origin: http://dev.local` → 200 | D18 (origins compared, not spellings) | AC-03 | slice 3; mutation if green: "still in" compares the stored text → 403 |
| R\* | app | After build, appending `"*"`, `"http://a/"` and `123` to `app.state.settings.allowed_origins`: a foreign `Origin` → 403, a build-time entry → 200, an own origin → 200; no exception leaves the app | D18 | AC-03 | slice 3; mutation if green: current entries parsed without catching errors → the request raises |
| G | app | Local, auth `none` with the opt-out, foreign `Origin`: 403 | C2-11 (opt-out keeps `Origin`) | AC-03 | mutation: the opt-out skips the `Origin` check → 200 |
| G | app | Local, auth `bearer`, valid token, foreign `Origin`: 403 | D14 | AC-03 | mutation: a request with a valid credential skips the `Origin` check → 200 |
| G | app | A request that arrived on a remote IP address skips the `Origin` check: LAN base URL, foreign `Origin`, `bearer` + valid token → 200; `api-key` + valid key → 200; LAN address with a forwarding header as well → 200 | TR-05 (`Origin` half), D14 | AC-01 | mutation: `Origin` check for every guarded request → 403 |
| R\* | app | **(D14 option B)** Remote requests that did not arrive on a remote IP address meet the `Origin` check, 403 each with a foreign `Origin`: by header, `bearer` + valid token, loopback `Host`; by header, opt-out, loopback `Host`; base URL `http://testserver`, opt-out, `allowed_hosts=["testserver"]`; the rebinding shape: by header, `bearer` + valid token, `Host: attacker.example:8765`, `Origin: http://attacker.example:8765` → 403 and the Tool does not run. Each → 200 with the origin in `allowed_origins`, with an own origin, or with no `Origin`. T-0038's TR-05 by-header test, which sends a foreign `Origin` and expects 200, drops that header | D14, SEC-1, SEC-3 | AC-01 (reading) | slice 2; mutation if green: `Origin` check for local requests only → 200. **Under option A** this row is a G row asserting 200 for each, with the mutation "`Origin` check for every request that did not arrive on a remote IP → 403" |
| G | app | A student middleware added after `serve()` returns does not see an `Origin`-refused or a media-type-refused request | C2-17, K2-F8 (these checks) | AC-04 | mutation: the two checks run as the innermost middleware → the middleware sees the request |
| R | app | The `origin` refusal writes exactly one record `refused origin: POST "/tools/add" origin="http://localhost:8899" advice="<D16's first sentence>"` at `WARNING` on `cantus.serve`; `/introspection/sessions` stays empty; the body echoes no header value. `null` and `chrome-extension://abc` → D16's second sentence; empty, `http://localhost:8765/x` and two headers (`origin="<duplicate:2>http://a.example"`) → D16's third sentence; `Origin: <missing>` → `origin="\x3cmissing>"`; a value with `"`, CR LF, U+202E and U+00A0 is escaped; a 500-character value is cut to 200 | TR-31 (`Origin` part), C2-9-c, D16 | AC-04 | slice 4; caplog |
| R\* | app | WebSocket handshake, local, foreign `Origin`, to a guarded path: denial response 403 with the JSON body and a record with method `WEBSOCKET`; without the extension, close 1008 and the record | TR-26, C2-10-c, K2-F7, D3 | AC-03, AC-04 | slice 5; mutation if green: `Origin` check only for `http` scopes → accepted |
| G | app | WebSocket with an own `Origin` and without `Origin` reaches the route; a WebSocket under `/channels/` with a foreign `Origin` is not refused; a remote WebSocket (LAN base URL, auth `bearer`) with a foreign `Origin` is not refused by this check; a by-header WebSocket (opt-out, loopback `Host`) with a foreign `Origin` is refused (D14 option B; accepted under A) | C2-10-c, D14 | AC-03 | mutation: refuse every WebSocket that carries an `Origin` → fails |
| R | app | `Content-Type: text/plain` with a JSON body: 415, body exactly `{"detail":"Content-Type must be application/json"}`, the Tool does not run | TR-33 | AC-05 | slice 6 |
| R | app | 415 each: no `Content-Type`; empty value; `application/x-www-form-urlencoded`; `multipart/form-data; boundary=x`; `text/json`; `application/vnd.api+json`; `application/json-seq`; `json`; `application/json, text/plain`; `text/plain; application/json`; `text/plain;charset=application/json`; two `Content-Type` headers (`text/plain` then `application/json`, the reverse, and two identical `application/json`); a Tool without parameters called with no body and no `Content-Type` | TR-34, V2-F21, D15 | AC-05 | slice 6; raw ASGI for duplicates |
| G | app | 200 each: `application/json; charset=utf-8`, `Application/JSON`, `application/json;charset=utf-8`, `application/json ;charset=utf-8`, and (raw ASGI) a value padded with a space and a tab | TR-35, V2-F21, D15 | AC-05 | mutations: exact string compare → the parameter cases fail; case-sensitive compare → `Application/JSON` fails; no trimming → the padded case fails |
| R\* | app | `POST /tools/unknown` with `text/plain`: 415 (404 today) | TR-36 | AC-05 | slice 6, after TR-33's row; mutation if green: the media-type check run after routing → 404 |
| G | app | Where the check does not apply: `GET /tools` sent with `Content-Type: text/plain` → 200; `POST /tools` → 405; `PUT /tools/add` with `text/plain` → 405; a student `POST /extra` and a `WebhookChannel` `POST /hooks/x` with `text/plain` reach their handlers; `POST /toolsx/a` → 404; `POST /channels/line` with its platform content type is not checked; under `root_path="/api"`, `/api/tools/add` with `text/plain` → 415 and `/api/channels/line` is not checked; a WebSocket handshake to `/tools/ws` is not refused by this check | TR-38, R2-F2, D15 | AC-05 | mutations: the check applies to every guarded `POST` → `/extra` answers 415; the prefix is matched on the raw path → the `root_path` case answers 200 |
| G | app | Remote: by address and by header, auth `bearer`, valid token, `text/plain` → 415; by address, auth `none`, opt-out, `text/plain` → 415 | TR-37, C2-11 (remote × opt-out × `text/plain`) | AC-05 | mutation: the media-type check only for local requests → 200 |
| R | app | The media-type refusal writes exactly one record `refused media-type: POST "/tools/add" content-type="text/plain" advice="send the header Content-Type: application/json; with curl, add it with -H"`; no header → `content-type="<missing>"`; two headers → `content-type="<duplicate:2>text/plain"`; `Content-Type: <missing>` → `\x3cmissing>`; a 500-character value is cut; no session recorded | TR-31 (415 part), C2-9-c, D16 | AC-04 | slice 6; caplog |
| G | app | TR-27 with all four checks: local, auth `bearer`, no token, foreign `Host`, foreign `Origin`, `text/plain` → 400 and only a `host` record (T-0038's test, rerun) | TR-27 | AC-04 | mutations: `Origin` check before the `Host` check → 403; media-type check before the `Host` check → 415 |
| G | app | Local, auth `bearer`, no token, allowed `Host`, foreign `Origin`, `text/plain` → 403 `Origin not allowed` and only an `origin` record | TR-28 | AC-04 | slice 7; mutation: media-type check before the `Origin` check → 415 |
| G | app | Local, auth `bearer`, no token, allowed `Host`, no `Origin`, `text/plain` → 415 (not 401); the same request with `application/json` → 401 | TR-29, K2-F6 | AC-04 | slice 7; mutation: the media-type check run as a route dependency after `require_auth` → 401 |
| G | app | TR-30 rerun: remote by address and by header, auth `none`, `text/plain` → 403 `Remote access requires authentication` and only a `remote` record (T-0037's test, now effective) | TR-30 | AC-04 | mutation: media-type check before the remote gate → 415 |
| G | app | Order for by-header requests: opt-out, foreign `Host`, foreign `Origin`, `text/plain` → 400; opt-out, loopback `Host`, foreign `Origin`, `text/plain` → 403 (option B; 415 under A); auth `bearer`, no token, loopback `Host`, no `Origin`, `text/plain` → 415 | D17, D9, D14 | AC-04 | mutations: media-type check before the `Host` check for by-header requests → 415 on the first; media-type check before the `Origin` check → 415 on the second |
| G | app (legacy) | `POST /skills/add` with `text/plain` → 415; refused by the `Origin` check: `POST /skills/add`, `GET /skills`, `GET /introspection/skills` → 403. Each: no `Deprecation` or `Link` header, no first-use alias log record | TR-32, TR-36, K2-F5 | AC-04, AC-05 | slice 8; mutations: the two checks run after routing → the headers and the alias record appear; the media-type prefix list lacks `/skills/` → 200 |
| R | docs | Exact-quote scan, English pages and zh-tw mirrors: statements this ticket makes false are gone. `quickstart-desktop.md` (`docs/site/`, `docs/`, mirrors): "keeps other machines out, but not web pages: a page open in your own browser can send requests to a server on loopback". `protocols/serve.md`: "it does not stop a page from sending"; "a page can still send a cross-site request to a loopback server". And every `curl` in `docs/site/`, `docs/quickstart-desktop.md` and the two READMEs that sends a body to a path under `/tools/` or `/skills/` carries `Content-Type: application/json` (three in `protocols/serve.md` today, each language) | C2-20, V2-F17, TR-66 (`curl` part) | AC-12 (this ticket's part) | slice 9; quotes re-read from the tree at slice time. Guides under `docs/migrations/` for earlier versions are listed, not edited (default; the user may decide otherwise) |
| P | docs | The serve page and its mirror say: a local request with an `Origin` must come from an own origin or an `allowed_origins` entry, else `403 Origin not allowed`; what an own origin is; `allowed_origins` (entry form; set before `serve()`; not a way to add CORS headers, D18; never a shared domain such as `*.github.io` or a notebook proxy, R2-F10); D12's table of cases with the way out for each (another port, port forwarding, TLS, an `allowed_hosts` name or `0.0.0.0` needs both lists, `null`, extensions); remote requests skip the check and what that leaves (D14: WebSocket routes on a non-loopback bind or behind a relay); Tool calls take `application/json` only, bodyless calls included, and 415 comes before 401; the two log lines and their advice; the sentences that give "a web page can send requests / can reach it" as the reason for auth on loopback are amended, since a page can no longer run a Tool by sending but can still send no-`Origin` `GET`s it cannot read (the `none` row, the production warning at `serve.md:175`, the opt-out paragraph, the config-cliff note, `tui.md:75`); a dev-server proxy needs only an `allowed_origins` entry; CORS middleware that allows every origin undoes the protection for remote requests. The quickstart's security note is rewritten. `_guard.py`'s module docstring describes both checks. Reference tables stay with T-0042 | C2-20, V2-F17, R2-F10, K2-F4/R2-F4 (`Origin` part), D12–D18 | AC-12 (this ticket's part) | reviewer compares both languages at stage 6; `docs/api/` regenerated; parity check green |
| S8 | browser | TR-70: the C2 probe (`attacker.html`, `probe_tools.py`, not `marker.txt`) copied into a new empty directory outside the checkout for each run, served from `localhost:8899`, in a real Chromium, against a real `cantus serve` on its defaults. v0.7.0 (PyPI) first: `marker.txt` appears in that run's directory. Then the ticket build in a second directory: no `marker.txt`, and stderr shows `refused origin` records for `POST` and `OPTIONS /tools/add`, both answered 403 | TR-70, V2-F4 | AC-14 (first half) | harness procedure; port 8765 checked free before each start; states the browser and OS |
| S8 | browser | Own origin on the real surface: `http://127.0.0.1:8765/docs` on the ticket build, Swagger's "Try it out" on `POST /tools/add` → 200 and the Tool runs | TR-17 | AC-03 | native browser tools |
| S8 | browser | D14's preflight argument: a page on `localhost:8899` calls `fetch(..., {mode: "cors"})` with `X-Forwarded-For: 1.2.3.4` and a `text/plain` body against a ticket-build server started with `--allow-unauthenticated-remote`: the server's stderr holds a `refused origin: OPTIONS` record and no record or access-log line for a `POST` | D14 | AC-03 | the criterion is the log, not the marker (D15 would stop the Tool either way). If a `POST` arrives, the argument is wrong and D14 goes back to the user. First the harness checks that the pane enforces CORS at all: the baseline run of TR-70 must show the JSON request preflighted |
| S8 | process | Real `cantus serve` on defaults, `curl`: `-d '{"a":1,"b":2}'` alone → 415 with a `refused media-type` record on stderr and no Tool call; with `-H 'Content-Type: application/json'` → 200; with `-H 'Origin: http://localhost:8899'` → 403 | TR-33, TR-18 on a real process | AC-03, AC-05 | |
| S8 | process | A script-built app with a WebSocket route under uvicorn, `curl` sending the upgrade headers: foreign `Origin` → HTTP 403 with the JSON body and a `refused origin: WEBSOCKET` record; own `Origin` → 101 | TR-26, C2-10-c, H8 | AC-03 | `curl`, because a `websockets` client given a header may send it twice (T-0038's vacuous record) |

Existing tests changed by this ticket (not rows; recorded in the coverage report with the list of
files): tests that `POST` to a Tool route without `Content-Type: application/json` and expect
another outcome gain the header and nothing else (known: the two malformed-JSON cases in
`tests/legacy/test_alias_routes.py`; the rest are found by running the full suite after slice 6);
under D14 option B, T-0038's TR-05 by-header test drops its foreign `Origin`.

Not verified by any row: browsers other than Chromium; ASGI servers other than uvicorn; fastapi
versions other than the one installed (0.167.0 here; T-0038 measured 0.166.0); pydantic-settings at
its declared floor (2.4); what origin a page reports when served through Colab's or Codespaces'
port proxy; the `Sec-Fetch-*` headers (Fetch Metadata is out of scope, R2-F6).

Contract surface this ticket adds (Comments list for T-0042): `Settings.allowed_origins`,
`CANTUS_SERVE_ALLOWED_ORIGINS`, the entry rules and normalising (D13); the local `Origin` check and
its 403, breaking for pages on another local port, behind port forwarding, over TLS, under an
`allowed_hosts` name, and for `file://` pages and extensions (D12); own origins from the connection
port (D12); remote requests skip the check (D14); JSON-only `POST` under `/tools/` and `/skills/`
and its 415, breaking for `curl -d` without the header, bodyless calls, form posts, and any student
`POST` route under those prefixes (D15); 415 before 401 and before 404 (D15, K2-F6); the `origin`
and `media-type` records and their advice sentences (D16); the full order (D17); `allowed_origins`
read at build and only tightened afterwards; no CORS headers (D18); `serve()` raising `ValueError`
for an invalid `allowed_origins` assigned after construction (D13).

## Notes added after approval (the rows above are unchanged)

Stage 5, 2026-12-11.

- **R\* rows.** Green when first run, so guard rows proved by the mutation named: the refused
  `Origin` values (N12; 32 cases, later 34), the three after-build rows (N20, N21, N22), the
  WebSocket refusal row (N28) and `POST /tools/unknown` (N33). The option-B row was red (200 before
  the check was widened) and stayed an R row; N26 covers it as well.
- **Settings rows.** The invalid-entry cases passed before the field existed, for the wrong reason
  (pydantic rejects an unknown field); they were not observed red once the field existed, because
  the field and its validator were added together. N1 to N4 prove the validator.
- **Escaping row.** Header bytes are decoded as Latin-1, so U+202E cannot appear in a header value:
  the test sends its three UTF-8 bytes, which are written `\u00e2`-as-is, `\x80` and `\u00ae`-as-is
  (a C1 control escaped, two printable Latin-1 letters kept), and one U+00A0, written `\u00a0`.
- **`/hooks/x` in the "does not apply" row.** A `text/plain` body reaches the hook's route, which
  answers 422 itself (its handler takes a JSON object); the row asserts that answer, not a handler
  call.
- **Cases added beyond the rows.** A bracketed host that is not IPv6 (`http://[::g]`,
  `http://[127.0.0.1]:8765`) as an entry and as an `Origin`; `file://` and `localhost:8765` in the
  advice row; a valid `allowed_origins` variable starts the server.
- **Existing tests changed.** `tests/serve/test_host_check.py`: T-0038's by-header TR-05 test drops
  its foreign `Origin` (option B). `tests/legacy/test_alias_routes.py`: the two malformed-JSON
  cases send `Content-Type: application/json`. No other existing test changed.
- **Helper.** `_guard.py` reads header values through one function (`_header_values`), used by the
  `Host`, `Origin` and media-type checks and by `header_log_value`; T-0038's tests pass unchanged.
- **Legacy sweep.** The alias prefix in `JSON_ONLY_PREFIXES` carries the `legacy-alias` line marker
  that `tests/test_rename_sweep.py` honours under `cantus/`; the pages name the alias only as "its
  v0.6 alias".
- **Docs row.** The `curl` scan also covers `README.zhTW.md` (the plan's "two READMEs"). Sentences
  amended rather than scanned for: the production warning, the config-cliff note and `tui.md`
  (their advice stands; the reason now names other programs on the machine).
- **`docs/api/`.** `scripts/gen_docs_api.mjs` was run after the page changes and produced no
  difference.
- **Measured versions.** fastapi 0.167.0, starlette 1.10.0, uvicorn 0.56.0, httpx 0.29.0,
  pydantic-settings 2.16.4, Python 3.13.11.

Stage 6 and 7, 2026-12-11 (`reports/T-0039/stage6.md`, `review/security-T-0039.md`).

- **D12, narrowed.** An `Origin` whose port is 0 or above 65535 is not read as an origin at all
  (D12 said "1 to 5 digits, read as a number"). The answer is 403 either way; what changes is the
  advice in the record, which is now the third sentence, since no `allowed_origins` entry can name
  such a port (stage 6, P-2).
- **D12, a port reported as text.** An ASGI server that reports the connection's port as text gives
  no own origin (the ASGI specification says a number; uvicorn reports one) (P-13).
- **D13 addition.** The pattern that reads an origin is ASCII-only: a scheme written with U+017F
  (`httpſ`) is an invalid entry like any other, where it raised `KeyError` (P-1). An IPv6 host is
  stored in its compressed spelling (`http://[FD00:0::1]:8765` as `http://[fd00::1]:8765`) (P-12).
- **D18.** The guard reads `allowed_origins` with `getattr`, so a settings object without the field
  counts as an empty list (stage 7, C-8).
- **Mutations that differ from the ones the rows name.** "Own origins use `Settings.port`" (TR-17,
  TR-24) is run as the constant 8765 (N8, N18), which is that setting's default and fails the same
  cases. "Current entries parsed without catching errors" is run as a call that a non-string entry
  cannot take (N22). "The media-type check run as a route dependency after `require_auth`" is run
  as a check that waits for a valid credential (N40). "The two checks run after routing" is run by
  letting the app handle the request before the refusal is sent (N42), as T-0038's M12 did.
- **What proves the refused `Origin` values** (34 cases, a guard row since they passed when first
  run): N12 fails 6 (a path, a fragment, a query, a trailing space, the comma-joined value); N44 the
  zone identifier; N46 userinfo; N48 and N57 the repeated header (N48 two own origins, N57 a foreign
  one followed by an own one); N49 the `https` spelling of an own origin; N50 the four foreign
  hosts on the server's port; N51 the 25 values that cannot be read; N56 a foreign origin and an
  own origin without its port. Every case fails under at least one of them.
- **What proves the invalid entries** (31 cases): N55 (no validator) fails the 30 strings; the
  thirty-first is a non-string, rejected by the field's type. N12, N44 to N47 and N4 each remove one
  rule and fail the cases that rule alone rejects (15 cases between them); the other 15 strings are
  rejected by the shape of the pattern itself, for which N55 is the only proof.
- **Mutations N44–N57** cover the stage-6 and stage-7 fixes and the gaps above; 57 in all.
- **The opt-out paragraph** (P row): amended to name the allowed origin; the warning text it quotes
  ("web pages through DNS rebinding") is `OPT_OUT_WARNING`, kept by T-0038's D11.
- **Cases added.** `http\u017f://a` and `http\u017f://a:1` as entries and appended after build;
  `Origin: http://localhost:0` and `http://a.example:70000` in the advice row; U+00AD in the
  escaping row; the own origin of a request on `http://testserver` (`http://localhost`).
