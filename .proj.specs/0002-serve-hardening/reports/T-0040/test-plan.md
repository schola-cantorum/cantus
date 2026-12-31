# T-0040 test plan

Ticket: `.proj.tickets/0002-serve-hardening/T-0040-documentation-routes-under-auth.md`. Spec rows
TR-52–57 from `traceability.md` (§2.4, §3); carried findings C2-18, K2-F3, C2-20 (part), V2-F17
(part) from `review/round-2.md`; shared rules in `ticket-rules.md`; contract decisions D1–D4 in
`reports/T-0037/test-plan.md`, D5–D11 in `reports/T-0038/test-plan.md`, D12–D18 in
`reports/T-0039/test-plan.md`. Decisions here continue that numbering (D19–D25).

Stage 5 entry: T-0031 is `done` on `main`; this branch starts at `f3b828a` (T-0039 landed, checked
2026-12-11).

The `harness-challenger` gate ran on the first draft on 2026-12-11. This revision takes its
objections O1–O3, A1, A2, A7–A10, G1–G10 and the half-stated trade-off of D20; two alternatives it
raised are rejected in D20 with reasons (overriding `setup()`; moving the redirect route). The user
decided D23 the same day: option B (marked "user, 2026-12-11"). Approved by the user in
conversation on 2026-12-11, with the decisions and rows below unchanged.

Measured on this branch's base before drafting (2026-12-11; fastapi 0.167.0, starlette 1.10.0,
Python 3.13.11; in-process client on `http://127.0.0.1:8765`, connection address `127.0.0.1`):

- Auth `bearer`, no credential: `GET` and `HEAD` on `/docs`, `/openapi.json`, `/redoc` and
  `/docs/oauth2-redirect` each answer 200; `gated_routes` lists none of them.
- The four routes are Starlette `Route`s with methods `GET` and `HEAD`, registered before every
  other route; `POST` answers 405.
- `docs_url="/api-docs"`, `openapi_url="/spec.json"`, `redoc_url="/api-redoc"`: those three answer
  200, and the redirect route is still `/docs/oauth2-redirect` (`/api-docs/oauth2-redirect` is 404).
- `docs_url` `None` or `""`: `/docs` and `/docs/oauth2-redirect` answer 404. `openapi_url=""`: all
  four answer 404. `redoc_url=""`: only `/redoc` answers 404. The app builds each time.
- `docs_url="/channels/docs"`, auth `none`: 200 (paths under `/channels/` are not guarded).
- `docs_url="docs"` (no leading `/`): `serve()` raises Starlette's `AssertionError`.
- A relayed request (loopback connection, `X-Forwarded-For`, foreign `Host`, auth `bearer`, no
  credential) to a documentation route answers `400 Host not allowed` (T-0038, D9: "until T-0040").

Feasibility probe of D20 (a patched copy, not this branch's code): with the routes re-registered
behind `require_auth`, the four routes answer 401 without or with a wrong credential and 200 with
the token, for `GET` and `HEAD`; `gated_routes` lists them; `/openapi.json`'s `paths` does not; the
relayed request above answers 401. The same probe gives the same answers on fastapi 0.115.0 with
starlette 0.38.6, the lower bound `pyproject.toml` declares (`fastapi>=0.115,<1`).

## Readings this ticket states (the frozen spec is not edited, ticket-rules §1)

- **AC-09 and §2.4 "`<docs_url>/oauth2-redirect`"** are read as the ticket states (C2-18, K2-F3):
  the route FastAPI names by `swagger_ui_oauth2_redirect_url`. `serve()` does not set that
  parameter, so the route is `/docs/oauth2-redirect` whatever `docs_url` is, and it exists only when
  both `openapi_url` and `docs_url` are set. TR-52–57's "four documentation routes" are judged with
  that path.
- **§2.4 "present only when `docs_url` is set"** is read with FastAPI's rule: `/docs`, the redirect
  route and `/redoc` exist only when `openapi_url` is set as well (TR-56 already says so).
- **Spec design note "the app does not let FastAPI register the documentation routes; it registers
  equivalents"** is read as D20: the routes FastAPI registered are taken out and FastAPI's own
  handlers are registered again behind the dependency. The note is not an AC; AC-09 is judged on
  the answers, the schema and `gated_routes`.
- **AC-01 and the spec's Further Notes** (the remote gate; the `Host` check closes the rebinding
  read path whatever the auth mode) do not hold for a documentation route placed under
  `/channels/` with auth `none`, because the guard does not look at those paths. D23 closes that by
  refusing the setting.
- **T-0038's D9** applies unchanged, and its outcome for these routes changes as D9 announced: with
  auth on, a relayed request without a credential now gets the route's 401, not
  `400 Host not allowed` (D23).

## Contract decisions

### D19 — Which routes are gated

With the auth dependencies attached at build (`auth_mode` `bearer` or `api-key` when `serve()`
runs), every route FastAPI registers for its documentation is gated: the routes at `openapi_url`,
`docs_url`, `redoc_url`, and the Swagger OAuth2 redirect route. Nothing else about them changes:
same paths, same route names, absent from the schema. A setting that is `None` or `""` switches its
route off as today (404 with or without a credential), and with `openapi_url` off none of the four
exists. `dashboard_requires_auth` and `introspection_requires_auth` have no say.

With `auth_mode` `none` at build, nothing changes: FastAPI's routes stay as they are and
`gated_routes` does not list them.

### D20 — How: FastAPI's own handlers behind `require_auth`, checked at build

Right after the application object is built, and before any other route is added, `serve()` takes
the routes FastAPI registered and adds each one again with `add_api_route(path, the same handler,
the same methods, the same name, include_in_schema=False, dependencies=[Depends(require_auth)])`.

Then it checks the result: the set of paths it gated must equal the set the settings call for under
FastAPI's rule (`openapi_url`; `docs_url` and the redirect route when `openapi_url` and `docs_url`
are set; `redoc_url` when `openapi_url` and `redoc_url` are set). If the sets differ, or a route
found there has no handler to register again, `serve()` raises a `RuntimeError` that names the two
sets and says the installed FastAPI registers its documentation routes in a way this cantus version
does not know. So a FastAPI version that moves, adds or delays its documentation routes cannot
leave one open: the server does not start with auth on (A1, G8).

- Because the dependency is in the route's own `dependencies`, `gated_routes` lists the routes,
  T-0038's D9 treats them as routes that demand a credential, and `dependency_overrides` and a
  change of `Settings.auth_mode` after build act on them exactly as on `/tools` (K2-F15).
- Because the handlers are FastAPI's, the answers with a valid credential are the ones an app
  without auth gives (same Swagger and ReDoc HTML, same schema, `root_path` handled the same way).
- `app.docs_url`, `app.openapi_url`, `app.redoc_url` keep the configured values.

The trade-off: D20 relies on how FastAPI registers these routes (in `__init__`, as routes of
`app.router.routes`, with handlers that can be registered again); measured on 0.115.0 and 0.167.0
only. The build check turns a change there into a startup error, not an open route. The alternative
below uses only public helpers and costs a copy of FastAPI's `root_path` and `servers` logic and a
change of `app.docs_url`.

Rejected: passing `None` to FastAPI and writing our own handlers from `fastapi.openapi.docs` (see
the trade-off); overriding `setup()` in `CantusFastAPI` (the auth decision would have to be passed
into that private class, and the build check gives the same guarantee); checking the credential
inside a wrapper handler (the route would be missing from `gated_routes` and D9 would not see it);
a middleware (the same, and it would not follow `dependency_overrides`); setting
`swagger_ui_oauth2_redirect_url` to `<docs_url>/oauth2-redirect` so that AC-09 holds to the letter
(the ticket fixed the reading at stage 4, and it would move a route for apps with auth off).

### D21 — Methods and the 401 (C2-18)

`HEAD` is gated like `GET`: 401 without or with a wrong credential, 200 with a valid one. Other
methods answer 405 as today, with or without a credential (the router decides the method before
the dependency runs; `GET /tools/add` behaves the same way).

The 401 is `require_auth`'s, the same answer `POST /tools/add` gives without a credential on the
same app (status, body, headers), for a missing and for a wrong credential. The rows compare with
that answer; they do not pin its headers. A browser that opens `/docs` with auth on sees that JSON;
the serve page says so and shows `curl` with the token.

### D22 — Custom URLs (C2-18)

Gating follows the configured values: with `docs_url="/api-docs"`, `openapi_url="/spec.json"`,
`redoc_url="/api-redoc"`, those three routes and `/docs/oauth2-redirect` are gated. Apart from D23,
no validation is added (see "Not verified by any row").

### D23 — A documentation URL under `/channels/` is refused (C2-18; user, 2026-12-11: option B)

Decided (option B): `serve()` raises a `ValueError` when `docs_url`, `openapi_url` or `redoc_url`
starts with `/channels/`, in every auth mode, before any route is registered. The message names the
field, its `CANTUS_SERVE_…` variable and the reason (paths under `/channels/` skip the request
guard). `cantus serve` prints it through its existing `cantus serve: error:` path and exits 1.

Why: the request guard does not look at `/channels/` paths. Measured on the base: with auth `none`,
`/channels/openapi.json` answers 200, so a request through a tunnel or from the LAN (no opt-out
needed) and a DNS-rebinding page can read the Tool list. That contradicts AC-01 and the spec's
Further Notes. With auth on the route's own dependency would answer 401, so only the auth-`none`
case is exposed; the refusal covers both so that the rule is one sentence.

The options the user chose from:

- **A — accept the setting.** Auth on: 401 from the route's dependency, local and remote. Auth
  `none`: stays outside the guard as today; the serve page warns against it. No new refusal; the
  exposure stays, pinned by a test.
- **B — refuse at build (chosen).** Closes the exposure. Cost: a new startup refusal (a contract
  item for T-0042); an app that has such a URL today stops starting.
- **C — accept and warn.** As A, plus a `UserWarning` and a log record when auth is `none`, like
  the introspection warning. The exposure stays; the warning text becomes contract surface.

### D24 — Relayed and remote requests

- With auth on, a remote request (by address, or relayed) to a documentation route: valid
  credential → 200, whatever its `Host`; no credential → 401. Before this ticket the relayed case
  without a credential answered `400 Host not allowed` (T-0038 D9: "until T-0040"). SEC-1 is not
  affected: a relayed request could already tell a right token from a wrong one (200 against 400).
- A local request with a foreign `Host` or a foreign `Origin` is still refused by the guard (400,
  403) before the route's 401, as for `/tools`.

### D25 — Contract items for T-0042 (ticket-rules §2)

Appended to the ticket's Comments: with auth on, `/docs`, `/openapi.json`, `/redoc` and
`/docs/oauth2-redirect` (or their configured paths) answer 401 without a valid credential, `HEAD`
included; `gated_routes` lists them; a relayed request without a credential to them answers 401
instead of 400; a browser can no longer open `/docs` on a server with auth on; a documentation URL
under `/channels/` is refused at startup (D23); `serve()` can raise
`RuntimeError` when the installed FastAPI registers its documentation routes differently (D20).

## Slice order (red-first rows)

1. The gate: 401 on the default and on custom paths, and `gated_routes` (TR-52, TR-57, D22).
2. The build check (D20). 3. The `/channels/` refusal (D23). 4. Docs.

A row marked **R\*** is expected red, but an earlier slice may already give its behaviour: it is run
once when its slice starts; if it passes, it becomes a G row with the mutation it names. A G row
that is red when written goes back to the loop as an R row, and the change is recorded in the
coverage report. Mutations are run after the last test is written and after the last change under
`cantus/`, and again after review fixes; the evidence goes in `reports/T-0040/mutations.txt`.

## Test plan table

**app** = the app from `serve()` with one Tool `add(a, b)`, called in-process on
`http://127.0.0.1:8765` with connection address `127.0.0.1`; "the four routes" =
`/openapi.json`, `/docs`, `/redoc`, `/docs/oauth2-redirect`; "token" = the configured bearer token;
"the Tool route's 401" = the answer `POST /tools/add` gives without a credential on the same app
(status, body and headers compared); **cli** = `cantus.cli.main` in-process with `uvicorn.run`
replaced; **docs**; **S8** = stage 8 on the ticket build. New tests:
`tests/serve/test_documentation_routes.py`, `tests/docs/test_serve_documentation_statements.py`.

| Kind | Seam | Test intent | Scope | AC | Boundary conditions |
|---|---|---|---|---|---|
| R | app | Auth `bearer`, no credential: `GET` each of the four routes → the Tool route's 401 (`{"detail":"Authentication required"}`); `/introspection/permissions`' `gated_routes` (read with the token) lists the four. With `docs_url="/api-docs"`, `openapi_url="/spec.json"`, `redoc_url="/api-redoc"`: no credential → 401 on those three and on `/docs/oauth2-redirect`, and `gated_routes` lists those four paths | TR-52, TR-57 (permissions), C2-18, K2-F3, D19, D22 | AC-09 | slice 1. Together these fail for a wrapper handler, a middleware and a gate on the default paths, so the minimal implementation is D20's |
| G | app | Auth `bearer` with a wrong token, with `X-API-Key` instead of `Authorization`, with `Authorization: Basic …`; auth `api-key` with no key, a wrong key, and a bearer token instead: the Tool route's 401 on each of the four routes | TR-52 | AC-09 | mutation: the routes' dependency accepts any request that carries an `Authorization` or `X-API-Key` header → the wrong-credential cases answer 200 |
| G | app | Valid credential (`bearer`; `api-key`): 200 on each of the four routes, and each body and `Content-Type` equals what the same route gives on an app built with auth `none`; `/openapi.json`'s `paths` holds `/tools/add` | TR-53, D20, A2 | AC-09 | mutation: the gate registers a handler that returns `{}` → the bodies differ |
| G | app | `root_path="/api"` on the request, valid token: `/docs` and `/redoc` HTML name `/api/openapi.json`; `/openapi.json` has `servers` `[{"url": "/api"}]`; each equals the auth-`none` answer | D20 | AC-09 | mutation: the gate registers handlers built from `fastapi.openapi.docs` with `openapi_url=app.openapi_url` → the HTML names `/openapi.json` |
| G | app | Auth `bearer`, `dashboard_requires_auth=False` and `introspection_requires_auth=False`, no credential: 401 on each of the four routes, while `GET /tools` and `GET /introspection/tools` answer 200 | TR-54 | AC-09 | mutation: the gate is applied only when `dashboard_requires_auth` is true → 200 |
| G | app | Auth `none`: 200 on each of the four routes for `GET` and `HEAD`; `gated_routes` is `[]` | TR-55, D19 | AC-09 | mutation: the gate is applied whatever `auth_mode` is → `gated_routes` lists the four |
| G | app | Switched off, auth `bearer` and auth `none`: `docs_url` `None` and `""` → `/docs` and `/docs/oauth2-redirect` 404, the other two 200; `redoc_url` `None` and `""` → `/redoc` 404, the other three 200; `openapi_url` `None` and `""` → all four 404; `serve()` returns each time. With auth `bearer` the 404s are the same with and without the token, the 200s need the token, and `gated_routes` lists exactly the documentation routes that exist | TR-56, K2-F3, G7 | AC-09 | 6 settings × 2 auth modes; mutations: with auth on the gate registers all four default routes whatever the settings → `/docs` answers 401 or 200 with `docs_url=None`; the redirect route is registered whenever `docs_url` is set → it answers with `openapi_url=None` |
| G | app | Auth `bearer`, token: `/openapi.json`'s `paths` lists none of the four routes (default and custom URLs); `app.docs_url`, `app.openapi_url`, `app.redoc_url` hold the configured values; `/tools/add` and `/tools` still answer after the documentation routes are gated | TR-57 (schema), D20 | AC-09 | mutations: `include_in_schema=False` dropped → the schema lists them; `None` passed to FastAPI for the three URLs (rejected alternative 1) → `app.docs_url` is `None` |
| G | app | `HEAD`, auth `bearer`: no credential → 401 on each of the four; token → 200. `POST`, `PUT`, `DELETE` → 405 with and without the token | C2-18, D21 | AC-09 | mutations: the gate registers `GET` only → `HEAD` answers 405; the gate also registers `POST` → `POST` answers 401 |
| G | app | Custom URLs, auth `bearer`, token: 200 on `/api-docs`, `/spec.json`, `/api-redoc`, `/docs/oauth2-redirect`; `/docs`, `/openapi.json`, `/redoc` and `/api-docs/oauth2-redirect` → 404; the Swagger HTML names `/spec.json` | C2-18, K2-F3, D22 | AC-09 | mutation: the redirect path derived as `<docs_url>/oauth2-redirect` → `/docs/oauth2-redirect` answers 404 (and the build check of D20 fires) |
| R | app | Build check: with `CantusFastAPI` replaced by a subclass that (a) registers one documentation route at a different path, (b) registers none although the settings call for four, (c) leaves an object without a handler in `router.routes`: `serve()` with auth `bearer` raises `RuntimeError` naming the expected and the found paths; with auth `none` the same subclasses build | D20, A1, G8 | AC-09 | slice 2 |
| R\* | app | `docs_url="/channels/docs"`, `openapi_url="/channels/openapi.json"`, `redoc_url="/channels/redoc"` in turn, auth `none` and auth `bearer`: `serve()` raises `ValueError` naming the field and its `CANTUS_SERVE_…` variable, before any warning is emitted; `"/channels"` and `"/channelsx/docs"` are accepted | C2-18, D23 (option B) | AC-09 | slice 3. Under option A or C the row is replaced: auth `bearer` → 401 local and by header, token → 200; auth `none` → 200, pinned; C adds the warning |
| G | cli | `CANTUS_SERVE_DOCS_URL=/channels/docs`: stderr `cantus serve: error:` naming `docs_url`, exit 1, no traceback, `uvicorn.run` not called | D23 | AC-09 | mutation: the refusal removed from `serve()` → the server starts |
| G | app | Auth `bearer`, by header with a foreign `Host`, and remote by address (`192.168.1.5`): no credential → 401 on each of the four routes; token → 200 | TR-05, T-0038 D9, D24 | AC-09 | mutation: the credential checked inside a wrapper handler → the by-header request answers `400 Host not allowed` |
| G | app | Auth `bearer`, local, token: foreign `Host` → 400 `Host not allowed`; foreign `Origin` → 403 `Origin not allowed`, on `/openapi.json` | D24 | AC-09 | mutation: the guard exempts routes that list `require_auth` for local requests → 200 |
| G | app | After build: an app built with `bearer` whose `settings.auth_mode` is set to `none` answers 200 without a credential on the four routes; with `dependency_overrides[require_auth]` set to a no-op, likewise; an app built with `none` and then switched to `bearer` keeps answering 200 (as `/tools/add` does on the same app) | K2-F15, D20 | AC-09 | mutations: the gate's dependency is a closure over the settings read at build → 401 after the switch; the gate uses a private copy of `require_auth` → the override has no effect, 401 |
| R | docs | Exact-quote scan, English pages and zh-tw mirrors: the statements this ticket makes false are gone. `protocols/serve.md`: "Documentation routes stay public"; "are not behind the auth dependency"; "the documentation routes, every route under the opt-out". Mirror: "文件路由仍然公開"; "沒有套用 auth dependency"; "文件路由、設了 opt-out". `quickstart-desktop.md` (`docs/site/`, `docs/`): "they stay public and list every tool's name"; "are not behind bearer auth: a local request reads them without a token"; in `docs/` also ""Documentation routes stay public" section". Mirror: "這三個路由仍然公開"; "仍然不受 bearer auth 管：本機請求不帶 token 就讀得到". `channels/line.md`, `telegram.md`, `discord.md`: "are not behind bearer auth and list every tool"; mirrors: "也不受 bearer auth 管，而且會列出每一個 tool". And the serve page and its mirror each hold a `curl` command that requests `/openapi.json` with an `Authorization: Bearer` header | C2-20, V2-F17, O1 | AC-09 (ticket) | slice 4; quotes copied from the pages at `f3b828a`; the anchor `#documentation-routes` is kept (other pages link to it) |
| P | docs | The serve page's documentation-routes section and its mirror say: with `bearer` or `api-key`, the three routes and `/docs/oauth2-redirect` need the same credential as `/tools`, `HEAD` included, whatever the two `*_requires_auth` flags are; a browser cannot open `/docs` then, with the `curl` example; with auth `none` they answer as before; how to switch them off (kept); the redirect route stays at `/docs/oauth2-redirect` when `docs_url` changes; a documentation URL under `/channels/` is refused (D23). Elsewhere on the page: the relay bullet (:200) no longer lists the documentation routes among routes that need no credential, and the relay table's gated row (:209) names them; the lines that tell a student to open the Swagger UI (:41, :228) say it needs auth off; the own-origins bullet (:218) is read again and stays true; the design note "tests verify this" (:262) still matches the test. The quickstart (both security notes, `docs/site/` and `docs/`) and the three channel pages say the routes need the token. Mirrors say the same in Taiwan Traditional Chinese; the mirrors of the serve and channel pages are not under the parity check, so this row is their only check | C2-20, V2-F17, D21–D24, G9, A7 | AC-09 (ticket) | judged at stage 6 |
| G | docs | `docs/api/` matches a fresh `npm run docs:api` run after `docs/site/` changed | ticket-rules §2 | — | existing check: CI's `git diff --exit-code docs/api/`; mutation: one sentence of the serve page's new section changed without regenerating → the diff is not empty |
| S8 | process | Real `cantus serve --auth-mode bearer` on the ticket build, a free port: `curl` `GET` and `HEAD` to each of the four routes without a token and with a wrong token → 401; with the token → 200, and `/openapi.json` lists `/tools/…`. `CANTUS_SERVE_DOCS_URL=/channels/docs cantus serve` → the error line and exit 1 (D23, option B) | ticket "Stage 8", TR-52, TR-53 | AC-09 | harness procedure (port checked free, process stopped by id); surface: the real process over loopback TCP |
| S8 | browser | Real `cantus serve` with auth off on the ticket build: `/docs` opens in a browser, the Swagger UI renders and lists the Tool; `/redoc` renders. With `--auth-mode bearer`: the browser gets the 401 JSON at `/docs` | ticket "Stage 8", TR-55, D21 | AC-09 | native browser tools; surface: a Chromium pane against the real process |

## Existing tests changed by this ticket (not rows)

- `tests/serve/test_host_check.py`, `test_relayed_requests_without_a_credential_to_ungated_paths_meet_the_host_check`:
  the `/openapi.json`, `/docs`, `/redoc` parameters are taken out (D24). The new expectation (401)
  is the by-header G row above. T-0038's committed mutation evidence (`reports/T-0038/mutations.txt`,
  M18) was recorded with those three parameters and stays as the record of that ticket.
- `tests/legacy/test_alias_routes.py`, `test_gated_routes_lists_the_alias_paths_beside_the_primaries`
  and `test_gated_routes_with_introspection_off_lists_the_invoke_and_dashboard_paths`: they compare
  `gated_routes` with `==` under `bearer` and `api-key`; the expected lists gain the four
  documentation paths.
- `tests/serve/test_security.py`, `test_secretstr_does_not_leak_in_repr_json_openapi_or_log`: it
  reads `/openapi.json` under `bearer` without a token, so after this ticket it would scan the 401
  body and still pass. It sends the token and asserts the answer is 200 before scanning.

Any other existing test that turns red after slice 1 is listed in the coverage report with the
reason for its change.

## Not verified by any row

- fastapi versions other than the locked one (0.167.0): the probe ran once on 0.115.0, by hand; no
  row runs there. The build check (D20) is what protects a version nobody measured.
- Two documentation settings with the same value, a value equal to another route's path, and a
  value without a leading `/` (today: Starlette's `AssertionError` from inside FastAPI, before any
  code of this ticket runs): unchanged by this ticket and not tested.
- The Swagger and ReDoc pages' scripts (loaded from a CDN) are not exercised in-process; the S8
  browser row covers them with auth off.

## Notes added after approval (the rows above are unchanged)

- **D23 extended (user, 2026-12-11, at stage 6).** The Spec review found, and a run confirmed, that
  a documentation URL with a path parameter (`docs_url="/{p}/docs"`,
  `openapi_url="/{p:path}/openapi.json"`) does not start with `/channels/` but answers
  `/channels/docs`: with auth `none`, 200 for a LAN address and for a relayed request with a
  foreign `Host`, where `/x/docs` answers 403. The user chose to refuse every documentation URL
  that contains `{`: `serve()` raises a `ValueError` naming the field, its variable and "path
  parameter", in every auth mode. Added row, kind R (red first: no `ValueError`, six cases):
  `docs_url="/{p}/docs"`, `openapi_url="/{p:path}/openapi.json"`, `redoc_url="/redoc/{anything}"`,
  auth `none` and `bearer`. D25's list gains the item.
- **The `docs/api/` G row cannot be proven.** The corpus's pinned file set
  (`scripts/gen_docs_api.mjs`) holds none of the pages this ticket changes, so `npm run docs:api`
  produces no difference and the row's mutation cannot fail. The run was made; the row is recorded
  as not applicable.
- **Mutation M12** (the redirect path derived from `docs_url`) does not make the build check fire,
  as the custom-URL row guessed: the expected paths come from the app's own redirect attribute.
  The routes move, and the row's 401 and 404 assertions fail.
- **Header corrected.** The first paragraph said D19–D24; the plan holds D19–D25.
- **New test files.** Besides the two the table's preamble names:
  `tests/cli/test_serve_documentation_urls.py` (the cli row).
- **Tests beyond the rows.** `tests/docs/test_serve_documentation_statements.py` also checks that
  both serve pages keep the section's anchor, that the ten pages which link to it still do, and
  that `docs/quickstart-desktop.md` quotes the section's current title (guard tests, M18 and
  M31–M33). `tests/serve/test_security.py` also asserts that the schema it scans lists
  `/tools/echo` (M19).
- **Mutations added at stage 6** for assertions the first run did not single out (Spec finding
  F4): M20–M28, and M29–M30 for the stage-6 changes. From stage 6 on the evidence shows the
  failing line of each failing test.
- **No challenger gate for the `{` refusal.** It is contract surface (ticket-rules §2) decided at
  stage 6 by the user, on a finding the main session had measured; it was not sent to the
  challenger.
- **Process.** The ticket's status went from `todo` to `review` without `processing` being set
  before the first edit (issue-tracker.md); it cannot be corrected afterwards. The build check of
  D20 entered the plan as the challenger's own proposal (G8) and was approved by the user with the
  plan; the revised draft was not sent through the challenger a second time.
