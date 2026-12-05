# Spec: serve hardening

- Epic: `0002-serve-hardening`
- Status: draft for stage 3 (adversarial review)
- Source of truth for rows and criteria: `traceability.md` (this spec is derived from it)
- Requirement: `requirement.md` (stage 1, confirmed 2026-12-05)
- Release: the first release after v0.7.0; its number is set at the release gate (ADR-0013)

## Problem Statement

A student runs `cantus serve` on their laptop with the defaults (loopback, no authentication) and
browses the web in the same browser. Any page they visit can make their browser send a request to
the server, and the server runs the Tool: reproduced on 2026-12-05 in a real Chromium browser, where
a cross-origin `text/plain` POST ran a Tool body while the browser hid the response
(`reports/c2-browser-probe/`). A page using DNS rebinding can also read the server's responses,
including the list of Tools and their schemas, because the server never checks the `Host` header.

Three related gaps sit beside it. Nothing stops a student from typing `--host 0.0.0.0` with no
authentication, which exposes every Tool to the local network. With authentication on, the
documentation routes still describe every Tool to anyone who asks. And the terminal dashboard,
`cantus tui`, renders strings from the server as Textual markup, so a crafted argument key can crash
it or plant a clickable action. Separately, every `ImportError` install hint still names
`pip install cantus[...]`, a different project's name on PyPI.

## Solution

On a loopback bind, the server refuses any request on its own routes whose `Host` is not one of
its own loopback names, or whose `Origin` is present and is not its own origin; both allow-lists
come from settings, never from the request, and can be extended. Tool calls must be JSON, so a
browser has to ask permission (a preflight) before sending one, and that preflight is refused.
Channel webhook routes keep working through tunnels because these checks skip them.

The server refuses to start on a non-loopback address without authentication unless the operator
explicitly opts out. With authentication on, the documentation routes require it too. The TUI shows
server strings as plain text. Install hints name `cantus-agent`.

## User Stories

1. As a student running `cantus serve` on my laptop, I want web pages I visit to be unable to run
   my Tools or read my server, so that browsing does not let strangers act through my agent.
2. As a student who needs a custom local hostname or a reverse proxy on loopback, I want to add
   allowed hosts and origins in settings, so that the protection does not lock me out.
3. As a student wiring a chat platform through a tunnel, I want webhook routes to keep working, so
   that hardening the server does not break my channel.
4. As a student who types `--host 0.0.0.0`, I want the server to refuse to start without
   authentication and tell me how to fix it, so that I do not expose my Tools to my school network by
   accident.
5. As an operator who knowingly runs an open server on a trusted network, I want an explicit
   opt-out, so that I can still do it on purpose.
6. As an operator with authentication on, I want the documentation routes to require it, so that my
   Tool list and schemas are not public.
7. As a teacher using `cantus tui` against a student's server, I want every string shown as text,
   so that a crafted Tool name or argument cannot crash or drive my terminal.
8. As a student who hits a missing optional dependency, I want the hint to name the package I can
   actually install, so that `pip install` gives me cantus.

## Acceptance Criteria

### HTTP checks (loopback bind)

- **AC-01** On a loopback bind, a request to a guarded route whose `Host` is not an allowed host
  (wrong name, wrong or omitted port, or missing) is refused with 400 `Host not allowed` before the
  handler runs; the three loopback names with the bound port, in any case, and entries of
  `allowed_hosts` are accepted. Routes under `/channels/` are not checked, and a non-loopback bind
  is not checked. (TR-01–09)
- **AC-02** On a loopback bind, a request to a guarded route carrying an `Origin` that is neither an
  own origin nor in `allowed_origins` (including `null`, a wrong port, and an origin equal to the
  request's own `Host` but not configured) is refused with 403 `Origin not allowed` before the
  handler runs; requests without `Origin` and requests from own or configured origins are accepted;
  preflight requests from own origins answer as today. Routes under `/channels/` and non-loopback
  binds are not checked. (TR-10–19)
- **AC-03** The checks run in the order `Host`, `Origin`, authentication, media type; the first
  failure answers; every refusal is a JSON body `{"detail": <string>}` that echoes no header value
  and carries no stack trace. (TR-20–23)
- **AC-04** A `POST` to `/tools/*` or `/skills/*` whose media type is not `application/json`
  (missing, `text/plain`, form encodings) is refused with 415 before the Tool body runs, on any bind;
  `application/json` with parameters or in any case is accepted; channel webhook routes are
  unchanged. (TR-24–30)

### Settings and startup

- **AC-05** `Settings` has `allowed_hosts` and `allowed_origins` (default empty lists) and
  `allow_unauthenticated_remote` (default false), each readable from its `CANTUS_SERVE_*`
  environment variable, lists as JSON. (TR-31–33)
- **AC-06** `serve()` raises `ValueError` naming `--allow-unauthenticated-remote`, `bearer` and
  `api-key` when the bind is non-loopback, auth is `none` and the opt-out is false; it builds the app
  for loopback binds and for authenticated non-loopback binds; with the opt-out it builds the app and
  emits a `UserWarning` that the server is reachable from the network without authentication.
  (TR-34–38)
- **AC-07** `cantus serve` prints that refusal as `cantus serve: error: ...` and exits 1 without
  binding; `--allow-unauthenticated-remote` starts the server with the warning; `--help` lists the
  flag. (TR-39–41)

### Documentation routes

- **AC-08** With auth `bearer` or `api-key`, the three documentation routes answer 401 without
  credentials and 200 with them; with auth `none` they answer 200 once the `Host` and `Origin`
  checks pass; set to `None` they answer 404. (TR-42–45)

### TUI

- **AC-09** Every pane of `cantus tui` renders strings received from the server (argument keys,
  Tool names and descriptions, channel names, health, permissions, dataflow) as literal text: no
  `MarkupError`, no clickable action, and the app keeps running. (TR-46–49)

### Install hints

- **AC-10** Every `ImportError` install hint raised from `cantus/` names
  `pip install cantus-agent[...]`, and none says `pip install cantus[`. (TR-50)

### Documentation and records

- **AC-11** The serve page and its zh-tw mirror describe the guarded routes, the four refusals, the
  three settings, the startup refusal and its opt-out, and documentation routes under auth with a
  `curl` example carrying a token; every documented example that posts to a Tool route sends
  `Content-Type: application/json`; the page runner and the parity check pass. (TR-51, TR-52)
- **AC-12** The CHANGELOG's `[Unreleased]` section and a migration guide in `docs/migrations/`
  name every new setting, the CLI flag, the startup refusal, the refusal statuses and the
  documentation-route change. (TR-53)

### Real surfaces (stage 8, installed build, ADR-0018)

- **AC-13** In a real Chromium browser, the C2 probe page against a real `cantus serve` on its
  defaults runs no Tool body. (TR-54)
- **AC-14** A real `cantus serve --host 0.0.0.0` with auth `none` exits 1 with the message, and
  with the opt-out flag starts and warns. (TR-55)
- **AC-15** A real `cantus tui` in a terminal, against a real server holding the crafted strings,
  renders them literally and keeps running. (TR-56)
- **AC-16** Through a real cloudflared quick tunnel, a request to a mounted `/channels/line` route
  reaches the channel's signature check and a request to `/tools/add` is refused with 400; if
  Cloudflare's quick-tunnel service is unavailable, this criterion is recorded as unverified with
  the service's error and stays open (ADR-0018); closing the epic with it open needs the user's explicit approval. (TR-57)

## Implementation Decisions

- **Where the checks live.** One request guard inside the app `serve()` builds, applied to every
  route except those under `/channels/`. It holds the allowed hosts and own origins computed once
  from `Settings` when the app is built. It runs before route dependencies, so it also covers the
  documentation routes FastAPI generates. It is not a public symbol.
- **Loopback test.** `localhost` or an IP literal whose `is_loopback` is true. No DNS lookup is done
  at startup or per request.
- **Non-loopback binds** are not `Host`/`Origin` checked: the startup refusal makes authentication
  mandatory there unless the operator opts out, and a browser cannot attach the bearer or API-key
  header to a cross-site request. An operator who opts out accepts the exposure; the warning says so.
- **Media type** is checked on the Tool routes' `POST` (and their `/skills/*` aliases) by parsing
  the `Content-Type` media type, ignoring parameters and case.
- **Startup refusal** lives in `serve()`, so code that calls `serve()` and `uvicorn.run` itself is
  covered; the CLI already turns `ValueError` from `serve()` into an error line and exit 1. The new
  flag maps onto the setting like the existing overrides.
- **Documentation routes under auth.** When auth is on, the app does not let FastAPI register the
  three routes unauthenticated; it registers equivalent routes behind the same authentication
  dependency as the Tool routes. With auth off, they stay as today. A browser cannot open `/docs`
  under bearer or API-key auth; the serve page documents reading `/openapi.json` with `curl` and a
  token (decision S3).
- **Existing warnings.** The introspection and dashboard warnings for auth `none` stay unchanged.
  The code comment that justifies them by "the legitimate local-teaching use of an open server"
  is reworded to say an open server is loopback-only unless the operator opts out.
- **TUI.** Every sink in `cantus/tui/` receives a rich `Text` or Textual `Content` object (or a
  `DataTable` cell built from one) instead of a markup-parsed string. No escaping helper is relied on
  as the only defence.
- **Install hints.** Every hint string under `cantus/` changes from `cantus[...]` to
  `cantus-agent[...]`; the tests that assert the old substring change with them.
- **Contract surface** (Charter item 2): the three settings, the CLI flag, the startup refusal, the
  four refusal responses and the documentation-route behaviour. Each is in the CHANGELOG and the
  migration guide.

## Testing Decisions

- Tests drive the public boundaries only: HTTP requests to the app `serve()` returns, `Settings`
  construction from the environment, the `cantus serve` process, and the TUI app driven through
  Textual's pilot with a stubbed HTTP client. They assert status codes, bodies, and whether a Tool
  body ran (a Tool that records its calls), never the guard's internals.
- In-process HTTP tests set the client's base URL to an allowed host (for example
  `http://127.0.0.1:8765`), because the test client's default `Host` would be refused; existing serve
  tests are updated the same way, not by adding the test client's host to production defaults.
- Prior art: `tests/serve/test_app.py` and `tests/serve/test_security.py` (HTTP behaviour and auth),
  `tests/serve/test_config.py` (settings from the environment), `tests/serve/test_app_webhook_integration.py`
  (channel routes mounted on a real app), `tests/tui/test_app.py` (pilot-driven TUI), the CLI
  subprocess tests (which need `cantus` on `PATH`), and the documentation page runner (ADR-0003).
- The install-hint test scans the source for hint strings and fails on any `pip install cantus[`.
- Stage 8 follows ADR-0018 on the installed build: AC-13 in a real browser (the probe page is
  committed in `reports/c2-browser-probe/`); AC-14 and AC-15 as real processes; AC-16 through a real
  tunnel. Each surface's feasibility was probed at stage 1 except AC-16's tunnel (Cloudflare's
  service failed) and AC-15's terminal, which is a known surface from epic 0001.

## Out of Scope

- HTTP dispatch running validation and hooks (OQ-019, epic `0004-async-surfaces`).
- How a student's worker runs beside the server (OQ-011).
- CORS support for third-party web front-ends beyond `allowed_origins` (no CORS headers are added).
- Rate limiting, TLS, and multi-tenant serving (Charter: deferred).
- Attacker pages on public origins and Chromium's local-network-access prompts: the fix does not
  depend on the browser's behaviour, and the stage-1 probe did not test that case.

## Further Notes

- Seam confirmation at `/to-spec` on 2026-12-05: S1 (the public surface listed under Contract
  surface, with statuses 400/403/415 and an empty-list default for both allow-lists), S2 (checks on
  every route except `/channels/`, loopback binds only; the media-type check on any bind), S3
  (documentation routes behind auth when auth is on, accepting that a browser cannot open `/docs`
  then). S3 corrects the stage-1 rationale that Swagger UI's Authorize button would keep `/docs`
  usable under auth: a browser navigating to `/docs` sends no credentials.
- The DNS-rebinding read path (OQ-018's inference) is closed by the `Host` check for every guarded
  route, independent of authentication.
- Trust boundaries (retrospective observation 16): a browser page of any origin reaching the
  loopback server; the network reaching a non-loopback bind; a server or its clients whose strings
  reach the TUI; a tunnel in front of webhook routes.
