# Spec: serve hardening

- Epic: `0002-serve-hardening`
- Status: revised after review round 1, for round 2
- Source of truth for rows and criteria: `traceability.md` (this spec is derived from it)
- Requirement: `requirement.md` (stage 1, confirmed 2026-12-05; superseded where this spec's
  "Further Notes" say so)
- Release: the first release after v0.7.0. The version number is chosen when that release is
  prepared; the release passes ADR-0013's gates.
- Depends on: T-0031 (generalises ADR-0018 into the project's stage-8 rule) landing before any
  ticket of this epic reaches stage 5.

## Problem Statement

A student runs `cantus serve` on their laptop with the defaults (loopback, no authentication) and
browses the web in the same browser. Any page they visit can make their browser send a request to
the server, and the server runs the Tool: reproduced on 2026-12-05 in a real Chromium browser, where
a cross-origin `text/plain` POST ran a Tool body while the browser hid the response
(`reports/c2-browser-probe/`). A page using DNS rebinding can also read the server's responses,
including the list of Tools and their schemas, because the server never checks the `Host` header.

Three related gaps sit beside it. Nothing stops a student from binding to `0.0.0.0` with no
authentication, whether through `--host` or by passing a host to `uvicorn.run` themselves, which
exposes every Tool to the local network; a tunnel or reverse proxy in front of a loopback server
does the same for the internet. With authentication on, the documentation routes still describe
every Tool to anyone who asks. And the terminal dashboard, `cantus tui`, renders strings from the
server as Textual markup and passes terminal control characters through, so a crafted value can
crash it, plant a clickable action or write to the terminal. Separately, install hints across the
package still name `cantus[...]`, a different project on PyPI.

## Solution

The server sorts every request on its own paths into **local** (it arrived on a loopback address
and carries no forwarding header) and **remote** (anything else, which covers other machines,
tunnels, reverse proxies and container networks). A remote request needs authentication unless the
operator explicitly opts out. A local request must name the server by a loopback host name (or one
the operator added) and, if a browser sent it, come from the server's own origin (or one the
operator added); so a web page, whether cross-site or rebound, cannot use the server. Tool calls
must be JSON. Channel webhook paths keep working because the checks skip `/channels/`.

The server also refuses to start on a non-loopback address without authentication unless the
operator opts out, and warns plainly when they do. With authentication on, the documentation routes
require it. The TUI shows every server value as plain, escaped text and survives malformed data.
Install hints name `'cantus-agent[...]'`.

## User Stories

1. As a student running `cantus serve` on my laptop, I want web pages I visit to be unable to run
   my Tools or read my server, so that browsing does not let strangers act through my agent.
2. As a student who needs a custom local hostname, I want to add allowed host names and origins in
   settings, and get a clear error if I write one wrongly, so that the protection does not lock me
   out or silently weaken.
3. As a student wiring a chat platform through a tunnel, I want webhook paths to keep working, so
   that hardening the server does not break my channel.
4. As a student who binds to `0.0.0.0` or puts a tunnel in front of my server, I want requests from
   other machines refused unless authentication is on, and the server to refuse to start on a
   non-loopback address without it, so that I do not expose my Tools by accident.
5. As an operator who knowingly runs an open server on a trusted network, I want an explicit
   opt-out that tells me exactly what it exposes, so that I can still do it on purpose.
6. As an operator with authentication on, I want the documentation routes to require it, so that my
   Tool list and schemas are not public.
7. As a teacher using `cantus tui` against a student's server, I want every value shown as text and
   malformed data tolerated, so that a crafted value cannot crash or drive my terminal.
8. As a student whose request was refused, I want the server log and the TUI to say which check
   refused it, so that I can fix my setup rather than turn the protection off.
9. As a student who hits a missing optional dependency, I want the hint to name the package I can
   actually install, in a form my shell accepts.

## Acceptance Criteria

### Request classification and checks

- **AC-01** A guarded request is remote when its connection address is present and not a loopback
  address or when it carries a forwarding header, and local otherwise (including when the
  connection address is absent). A remote request is refused with 403 `Remote access requires
  authentication` when auth is `none` and the opt-out is false; otherwise it skips the `Host` and
  `Origin` checks and existing authentication applies as today. (TR-01–08)
- **AC-02** A local guarded request whose `Host` header is missing, duplicated, or names a host other
  than `localhost`, a loopback IP literal or an `allowed_hosts` entry (port ignored, any case) is
  refused with 400 `Host not allowed`. Paths under `/channels/` are not checked; every other path is,
  including unregistered paths and routes added after `serve()` returns. (TR-09–15)
- **AC-03** A local guarded request carrying an `Origin` that is not an own origin (built from the
  connection's port) or an `allowed_origins` entry — including `null`, an empty value, a duplicate
  header, another local port, and an origin equal to the request's own `Host` but not configured —
  is refused with 403 `Origin not allowed`; a WebSocket handshake is closed with code 1008 instead.
  Requests without `Origin`, from own origins, or from configured origins are accepted; a preflight
  from an own origin answers 405 as today. (TR-16–26)
- **AC-04** The guard runs before routing and authentication, in the order of traceability §2.3;
  every refusal is exactly `{"detail": "<text>"}`, echoes no header value, records no session,
  carries no alias deprecation headers, and writes one `WARNING` record on logger `cantus.serve`
  naming the check, method, path and the escaped, truncated refused value. (TR-27–32)
- **AC-05** A guarded `POST` under `/tools/` or `/skills/` whose media type is not `application/json`
  (missing, empty, form encodings, `text/json`, `+json` types) is refused with 415 before routing,
  for local and remote requests and for unknown Tool names; `application/json` with parameters or
  in any case is accepted. (TR-33–38)

### Settings and startup

- **AC-06** `Settings` has `allowed_hosts`, `allowed_origins` (empty lists) and
  `allow_unauthenticated_remote` (false), each readable from its `CANTUS_SERVE_*` variable; invalid
  entries (traceability §2.1) raise a validation error naming the field; a malformed environment
  value reaches `cantus serve` users as `cantus serve: error: ...` with exit 1. (TR-39–43)
- **AC-07** `serve()` raises `ValueError` naming `--allow-unauthenticated-remote`, `bearer` and
  `api-key` for a non-loopback bind with auth `none` and no opt-out; builds the app for loopback
  binds (including `127.0.0.2`, `LOCALHOST`, `[::1]`) and authenticated binds; and, when the opt-out
  is set with auth `none`, builds it and emits exactly one `UserWarning` containing
  `allow_unauthenticated_remote is set`, which it does not emit when auth is on. (TR-44–48)
- **AC-08** `cantus serve` prints the refusal as `cantus serve: error: ...` and exits 1 without
  binding, for `--host` and for `CANTUS_SERVE_HOST`; `--allow-unauthenticated-remote` and the
  environment variable each start the server with the warning on stderr; `--help` lists the flag.
  (TR-49–51)

### Documentation routes

- **AC-09** With auth `bearer` or `api-key`, the four documentation routes (including
  `<docs_url>/oauth2-redirect`) answer 401 without or with wrong credentials and 200 with valid
  ones, regardless of `dashboard_requires_auth` and `introspection_requires_auth`; with auth `none`
  they answer 200; a URL setting of `None` or `""` switches its route off (404) and the app still
  builds; the re-registered routes are absent from `/openapi.json` and present in
  `gated_routes`. (TR-52–57)

### TUI

- **AC-10** Every value the TUI receives from the server (traceability §3.9's fields in the Sessions,
  Inspector, Tools, Queue, Health, Permissions and Dataflow panes) renders as literal text, with C0
  and C1 control characters other than newline shown as `\xNN`; malformed structure shows `?` in the
  affected cell and the app keeps updating on the next poll; a 400 or 403 from the server shows its
  status and `detail` in the Health pane. The exported `format_*` helpers keep returning `str`.
  (TR-58–64)

### Install hints

- **AC-11** Every install hint under `cantus/` — raised in any exception type, printed by the CLI, or
  stated in a docstring, including hints split across string literals — reads
  `pip install 'cantus-agent[<extra>]'`; a test checks each listed site positively and a scan finds
  no `cantus[` outside `cantus-agent[` in `cantus/`. (TR-65)

### Documentation and records

- **AC-12** None of traceability TR-66's false statements remains in the listed pages and their
  mirrors; the serve page and its mirror describe the new behaviour listed in TR-67;
  `protocols/serve.md` is in the page runner's scope with `vv:skip` markers on blocks CI cannot run,
  and the page runner and the zh-tw parity check pass. (TR-66–68)
- **AC-13** `CHANGELOG.md`'s `[Unreleased]` entry, produced with `/tw-emoji-release-note`, and a
  migration guide in `docs/migrations/` name every item and both upgrade steps listed in TR-69.
  (TR-69)

### Real surfaces (stage 8, each ticket's ticket build; ADR-0018 as generalised by T-0031)

- **AC-14** In a real Chromium, the C2 probe served from `localhost:8899` out of an empty directory
  outside the checkout creates `marker.txt` against v0.7.0 and does not create it against the
  ticket build, whose log shows `POST /tools/add` and `OPTIONS /tools/add` answered 403; a real
  `cantus serve` answers a `curl` with `Host: attacker.example:8765` with 400. (TR-70, TR-71)
- **AC-15** A real `cantus serve --host 0.0.0.0` with auth `none` exits 1 without binding; with
  `--host 127.0.0.1 --allow-unauthenticated-remote` it starts and warns; an app built with default
  `Settings` and run with `uvicorn.run(host="0.0.0.0")` refuses a JSON request from another LAN
  machine with 403 and serves one from `127.0.0.1`. (TR-72, TR-73)
- **AC-16** A real `cantus tui` in a real terminal, against a real server holding the crafted
  values, renders them literally, leaves the clipboard unchanged and keeps running over at least
  three polls. (TR-74)
- **AC-17** Through a real cloudflared quick tunnel, `POST /tools/add` on a server with auth `none`
  is refused with 403 `Remote access requires authentication`, a badly signed `POST /channels/line`
  gets the channel's 401, and with auth `bearer` the TUI connects through the tunnel; if the service
  is unavailable the criterion is recorded unverified with the error and stays open, and closing the
  epic with it open needs the user's explicit approval. (TR-75)

## Implementation Decisions

- **One guard, before routing.** An ASGI-level guard wraps the app `serve()` returns and handles
  `http` and `websocket` scopes; `lifespan` passes through untouched, so realtime channels and the
  shared HTTP client start and stop as today. It classifies the request, applies the checks of
  traceability §2.3, logs refusals, and otherwise calls the app. It reads `Settings` once at build
  time and the connection address per request. It is not a public symbol.
- **Why classify per connection, not per bind.** `serve()` cannot see the address `uvicorn.run`
  binds, so a check based on `Settings.host` would miss `uvicorn.run(app, host="0.0.0.0")` and would
  reject every request when the port differs. The connection address is what the ASGI server
  actually accepted the request on (uvicorn reports the accepted socket's local address; verified on
  2026-12-05: a `0.0.0.0` bind reports `127.0.0.1` for a loopback connection and the LAN address for
  a LAN connection). Forwarding headers mark requests relayed by a tunnel or proxy that itself
  connects over loopback. Adding a forwarding header can only make a request stricter, and a browser
  cannot attach one without a preflight, which carries no such header and so meets the `Origin`
  check.
- **Port handling.** The `Host` check ignores the port because a rebinding page always uses a domain
  name, never a loopback IP literal or `localhost`. The `Origin` check keeps the port, from the
  connection address, because another local server (for example a page on `localhost:8899`) is a
  different origin.
- **Startup refusal** stays in `serve()` as an early, readable error based on `Settings.host`; the
  per-request remote gate is the protection that does not depend on `Settings`. The CLI prints both
  the refusal and settings validation errors through its existing error path.
- **Documentation routes under auth.** With auth on, the app does not let FastAPI register the
  documentation routes; it registers equivalents behind the authentication dependency, excluded from
  the schema. A browser cannot open `/docs` then; the serve page documents reading `/openapi.json`
  with `curl` and a token (decision S3).
- **Existing warnings.** The introspection and dashboard warnings for auth `none` stay. The code
  comment that justifies them by "the legitimate local-teaching use of an open server" is reworded to
  say an open server is local-only unless the operator opts out.
- **TUI.** Panes build rich `Text` objects (no markup parsing) from server values after replacing C0
  and C1 control characters other than newline with `\xNN`; the exported `format_*` helpers keep their
  `str` return types. Row keys no longer come from server ids alone, so duplicates cannot collide.
  The client reports 4xx answers with their status and `detail`.
- **Install hints** are rewritten to `pip install 'cantus-agent[<extra>]'` (quoted for zsh). The tests
  that assert the old substring change with them.
- **Contract surface** (Charter item 2): the three settings and their validation, the CLI flag, the
  startup refusal and the opt-out warning, the request classification, the four refusals, the
  documentation-route behaviour, and the install-hint text. Each is in the CHANGELOG and the
  migration guide.

## Testing Decisions

- Tests drive public boundaries only: ASGI/HTTP requests to the app `serve()` returns (with the
  connection address and headers set per row), `Settings` construction, the `cantus serve` process,
  and the TUI app through Textual's pilot with a stubbed HTTP client. They assert statuses, bodies,
  log records, the Tool's recorded calls and the session list, never the guard's internals.
- In-process HTTP tests set the client's base URL to `http://127.0.0.1:8765`, so the connection
  address and `Host` are local; rows about remote requests set a non-loopback connection address or
  a forwarding header. Existing serve tests are updated the same way; the test client's default host
  is never added to production defaults.
- Cases a real HTTP server cannot produce (a missing or duplicated `Host`, an absent connection
  address) are tested by calling the ASGI app with a constructed scope.
- Prior art: `tests/serve/test_app.py` and `tests/serve/test_security.py` (HTTP behaviour and auth),
  `tests/serve/test_config.py` (settings from the environment), `tests/serve/test_app_webhook_integration.py`
  (channels mounted on a real app), `tests/tui/test_app.py` (pilot-driven TUI), the CLI subprocess
  tests (which need `cantus` on `PATH`), and the documentation page runner (ADR-0003).
- Stage 8 follows ADR-0018 as generalised by T-0031: each ticket runs its own surfaces on its ticket
  build. AC-14 runs the probe out of an empty directory outside the checkout with a v0.7.0 baseline.
  AC-15's LAN check binds `0.0.0.0` only for its duration with a side-effect-free Tool, an explicit
  extension of ADR-0018's loopback-port harness for this one check; the opt-out run stays on
  loopback. AC-17 adds a tunnel to the harness; its feasibility could not be probed at stage 1
  (Cloudflare's service failed), which is why it may end unverified.

## Out of Scope

- HTTP dispatch running validation and hooks (OQ-019, epic `0004-async-surfaces`).
- How a student's worker runs beside the server (OQ-011).
- CORS support for third-party web front-ends beyond `allowed_origins` (no CORS headers are added).
- A non-JSON body sent as `application/json` (answers 500 today; chain C4 of epic 0001).
- Clickjacking of `/docs` by framing, and Swagger UI's third-party CDN scripts (pre-existing; review
  round 1 R-F6, R-F7).
- Token strength guidance beyond the startup message (review round 1 R-F14).
- Rate limiting, TLS and multi-tenant serving (Charter: deferred).
- Attacker pages on public origins and Chromium's local-network-access prompts: the fix does not
  depend on the browser's behaviour.

## Further Notes

- Interface confirmation at `/to-spec` on 2026-12-05: S1 (the settings, flag, refusal and statuses),
  S2 (checks on every path except `/channels/`), S3 (documentation routes behind auth when auth is
  on, accepting that a browser cannot open `/docs` then; this corrects the stage-1 rationale that
  Swagger UI's Authorize button would keep `/docs` usable).
- Revision after review round 1 (user adjudication of 2026-12-05, `review/round-1.md`): S2's
  "loopback binds only" and requirement.md's per-bind `Host` and `Origin` checks are replaced by the
  per-request local/remote classification; `allowed_hosts` entries are host names without ports;
  allowed values are validated; refusals are logged; the TUI also handles control characters and
  malformed data; install hints are quoted and cover every exception type.
- The DNS-rebinding read path (OQ-018's inference) is closed for local requests by the `Host` check,
  independent of authentication.
- Trust boundaries (retrospective observation 16): a browser page of any origin reaching a local
  server; other machines reaching a non-loopback bind; tunnels, reverse proxies and container or
  notebook port proxies relaying the internet over loopback; a server or its clients whose values
  reach the TUI.
