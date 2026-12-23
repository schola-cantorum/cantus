# T-0060 test plan

Ticket: `.proj.tickets/0002-serve-hardening/T-0060-channels-exemption-only-for-channel-routes.md`.
Finding K1 (close-out, P1, new). Spec AC-01 to AC-04, rows TR-14, TR-25, TR-38. Shared rules in
`ticket-rules.md`. Contract decisions D1–D50 are in `reports/T-0036` to `reports/T-0042`; this
ticket continues with D51–D54.

**Approved by the user on 2026-12-23** (「核准，照建議做」): draft 3, this text, with **D51 A'**, **D52
checked**, **D54 keep**, the rows as written for those options, and stage 3 not run again (the ticket
runs stages 4 to 9). The options not chosen stay as the record of what was weighed; where a row says
"under C" or "under drop", that part does not apply. Draft 1 went to
two `harness-challenger` runs on 2026-12-23, one on the ticket (stage 4) and one on this plan (stage 5
and contract surface); both answered 有條件. This draft takes their objections after new measurements
(7 to 9). Both runs: `claude-opus-5-6`, effort `xhigh`, version 2.1.354, read from their transcripts.
Draft 3 adds the coordinating session's corrections of 2026-12-23: the CHANGELOG row, D55's owner, the
existing tests run with A' and the search for trailing slashes.

## Measured (2026-12-23, `main` at `970c999`)

macOS arm64, Python 3.13.11, fastapi 0.168.4, starlette 1.11.2, uvicorn 0.58.0 unless noted. The
designs were tried as patches in throwaway copies; the checkout was not changed.

1. **In-process**, 32 request shapes, each with a foreign `Origin`, a foreign `Host` and a relay
   header, under auth `none` and `bearer`, `root_path` empty and `/api`. On `main` 15 shapes that
   should be checked are let through, in each of the four combinations: `/{agent}/run` (`POST`,
   `GET`), a catch-all, `/{room}/ws`, both shapes on an included router, a root `StaticFiles` mount
   (`..%2F`, `%2e%2e%2f`, a file of its own `channels/` folder), `app.frontend("/")`, a
   sub-application at `/` (two shapes), a student's `/{a}/{b}` on a channel's path with another
   method, a student's route below a channel's path, and `/channels//run` on a catch-all.
2. **Real `cantus serve`** (wheel of `970c999` in a fresh venv, raw sockets, stopped by pid), auth
   `none` and `bearer`. `/bot/run` and `/room/ws` refuse the three foreign requests;
   `/channels/run`, `/channels/ws`, `/%63hannels/run`, `/channels%2Frun`, `/channels/..%2Findex.html`,
   `/channels/%2e%2e%2findex.html` and `/channels/../index.html` answer 200 or 101 to all of them,
   and the handler's own file shows that it ran. `//channels/run`, `/Channels/run` and
   `/channels./run` are checked already.
3. **The designs on the same 32 shapes, on three FastAPI versions** (three shapes are decisions, not
   errors: D52, D53). Measurement 7 adds shapes on which A is wrong too:

   | Design | Wrong | Which |
   |---|---|---|
   | `main` | 15 | above |
   | **A**: exempt when the selected route is declared under `/channels/`; no route → checked | 0 | |
   | A2: as A, no route → exempt | 1 | `app.frontend("/")`: such routes are not in `app.router.routes`, so the guard sees "no route" while a file is served |
   | B: exempt when the path is under a path a channel mounted | 4 | open: a student's route with another method on, or below, a channel's path; wrongly checked: a channel route with a parameter (`/channels/{t}`), a channel route added after `serve()` |
   | C: exempt when the selected route object was added by a channel's `mount()` during `serve()` | 0 or 1 | wrongly checked only if a route a channel adds after `serve()` returns counts as a channel route; the guard cannot tell it from a student's |

   A has 0 wrong on fastapi 0.115.0 / starlette 0.38.6 (the declared lower bound) and 0.128.0 /
   0.50.0 as well (Python 3.12; `app.frontend` does not exist there).
4. **Included routers.** In fastapi 0.168.4 `include_router` leaves one object without a `path` in
   `app.router.routes`; in 0.115.0 and 0.128.0 it copies the routes. A lookup that reads only
   `route.path` would refuse a custom channel that mounts through `include_router`.
   `fastapi.routing.iter_route_contexts` (no underscore; absent in 0.128.0) lists its routes with
   their full paths.
5. **Cost**, only for paths under `/channels/`: about 10 µs with cantus's own routes, 30 to 40 µs with
   50 more, 0.25 to 0.5 ms with 500 (two runs); A' costs the same. Every other path keeps the one
   prefix comparison.
6. **Existing tests with A' applied** (throwaway clones): `tests/serve` 908 passed, 3 failed;
   `tests/docs` 389 passed; `mypy cantus` clean; `tests/cli` and `tests/legacy` 525 passed when run alone.
   The 3 failures are three cases of `test_the_channels_exemption_is_matched_at_path_boundaries`,
   which send `/channels/line` to an application with no channel: D52. With A the results were the same.
   A first run of `tests/cli` and `tests/legacy`, beside the other groups, had one more failure:
   `test_keyboard_interrupt_exits_0` ("did not exit within 10s of SIGINT"). Alone it passed 3 of 3 times
   with A' and 3 of 3 on `main`. Load is the likely cause; that was not proven.
7. **Shapes the challenger named**, fastapi 0.168.4:

   | Shape | `main` | A | A' (D51) | Should be |
   |---|---|---|---|---|
   | A router class of the student's with its own `matches()` declines a request to a channel path; a student's `/{a}/{b}/{c}` runs | open | **open** | checked | checked |
   | CORS preflight for a channel's `POST`, `CORSMiddleware`, no catch-all | open | open | open | open |
   | The same with a root mount | open | checked | checked | open: today the middleware answers it before routing |
   | A channel serves pages with `app.frontend("/channels/demo")` | open | checked | checked | open |
   | `/{agent}/run` with `require_auth`, auth `bearer`, relayed, no credential, on `/channels/run` and on `/bot/run` | 401, 401 | 401, 401 | 401, 401 | equal |

8. **More FastAPI versions** (`pyproject.toml`: `>=0.115,<1`; Python 3.12). 0.162.5 behaves like 0.168.4.
   With A or A' a custom channel that mounts through `include_router` is wrongly *checked* on 0.137.1
   (every such route: `iter_route_contexts` does not exist yet) and on 0.143.0 (WebSocket routes only:
   the listed path is empty). Read, not run: the change came with 0.137.0 and the fix with 0.143.1.
   The channels cantus ships use `add_api_route` and are not affected on any version tried.
9. **Real `cantus serve` of `main` without the root mount**, auth `none` and `bearer`:
   `/channels/nope` 404, `/channels/demo/` 307 and `GET /channels/demo` 405 for every request. With
   the root mount of measurement 2 the mount answers all three (405, 405, 404), so that run says
   nothing about "no route".

Scripts and outputs: the session group's notes folder, `T-0060/`; the ones stage 8 uses are committed
with it. The close-out's own evidence (`reports/close-out/`, commit `10d10b0`, Chromium included)
agrees with measurements 1 and 2.

## Readings this ticket states (the frozen spec is not edited, ticket-rules §1)

- **AC-02 "Paths under `/channels/` are not checked"**, **`spec.en.md:39`**, **story S2 ("every path
  except `/channels/`")**, **traceability "Guarded request"** and **TR-67's "paths under `/channels/`
  are exempt from every check" (AC-12)**: a request is exempt when its path, `root_path` removed,
  starts with `/channels/` and the route that serves it is declared under `/channels/` (D51).
- **This replaces an earlier ruling.** Stage 3 raised "`/channels/` prefix vs matched route"
  (`review/round-1.md`, V-F12) and the spec settled on the path. The user's decision of 2026-12-23
  overrides that ruling; the spec text stays as the record of what was decided then.
- **"before routing" (traceability) and AC-04**: the guard still answers before anything is
  dispatched. For a path under `/channels/` it asks the routes which of them would match, as
  T-0038's D9 already does for relayed requests.

## Contract decisions

### D51 — What makes a request exempt — **chosen by the user: A'**

- **A' (recommended; the second challenger's improvement of A).** The guard asks the application's
  routes in order, each through its own `matches()`, and takes the first full match, else the first
  partial one, as FastAPI does. The request is exempt when that route's declared path starts with
  `/channels/`; a mount at `/channels` counts. If the winner is an included router, its routes are
  listed through `iter_route_contexts` to read the declared path. No declared path, no route or a
  matcher that raises: checked.
- **C — only what a channel's `mount()` registered while `serve()` ran**, with the same lookup. It is
  closest to the words "channel routes only" and also checks a student's own route declared under
  `/channels/`. A channel mounted by hand after `serve()`, or adding routes in `connect()`, is then
  refused, and the exemption of `/channels/ws` that T-0037's tests pin has to change (D53).
- **B — a registry of mounted path prefixes: not offered.** A path does not say which route answers;
  two K1 shapes stay open.

With A' or C, these are checked although a channel put them there. All are refusals, not holes; each
is stated on the serve page or here:

| Shape | What to do |
|---|---|
| A sub-application mounted at `/`, or a `Host` route, whose own route is `/channels/x` | mount it at `/channels/...`; the requirement names "a mount at the root" as checked |
| Preflight for a browser-facing channel when a root mount or a catch-all also accepts `OPTIONS` | add the page's origin to `allowed_origins` |
| `app.frontend("/channels/demo")` | `app.mount("/channels/demo", StaticFiles(...))` |
| `include_router` on fastapi 0.137.0 to 0.143.0 | another FastAPI version, or `add_api_route` |
| A middleware that answers a `/channels/` path itself | register a route |

Weighed and not taken: running these checks after the student's middleware (it would mend the
preflight, but student code would run before a refusal, against AC-04), and looking a preflight up by
the method it asks for (a catch-all that accepts `OPTIONS` would run unchecked).

### D52 — A path under `/channels/` that no route serves — **chosen by the user: checked**

- **Checked (recommended)**: like every other unregistered path. A foreign or relayed request to
  `/channels/nope` gets 403 or 400 and a record instead of 404; a local request with an allowed
  `Host` still gets 404. "No route" is exactly what the guard sees for `app.frontend("/")`, so
  exempting it leaves a hole.
  - What an operator notices: a platform that calls a mistyped webhook URL through a tunnel gets 403
    (auth off) or 400 (auth on) instead of 404, and the log names the path.
  - `/channels/line/` (a trailing slash): today a 307 to `/channels/line`; through a tunnel it
    becomes 403 or 400. No channel cantus ships and no page uses one: the three
    `mount()` paths are `/channels/line`, `/channels/telegram` and `/channels/discord/interactions`, the
    guide's is `/channels/demo`, and the webhook URLs on the pages end in the first three (search over
    `docs/`, the READMEs, the CHANGELOG, the notebooks, the examples, `cantus/` and `tests/`: no match). Whether LINE, Telegram or
    Discord follow a 307 has not been checked. Guide entry C1 will say to
    register the exact path. Keeping the 307 is possible (look up the path with the slash toggled as well) and would cost a second lookup and a second rule to explain.
- **The close-out recommends the opposite**: "keep the exemption when nothing matches, because
  `tests/serve/test_remote_access.py` pins that" (`review/chain-analysis.md`, K1, marked not tested).
  That test asks where the prefix ends; it uses an application without channels for convenience.
- **As today**: 404 and 307 for everyone; `app.frontend("/")` under `/channels/` stays open and has
  to be documented.

A wrong method on a channel's own path stays exempt and gets 405, as long as no other route fully
matches it. With a root mount the mount answers, and the request is checked.

### D53 — A student's own route declared under `/channels/` — follows from D51

With A' it stays exempt, and the pages keep saying "Do not put routes of your own under `/channels/`".
The spec's reason, that a channel verifies its own requests, does not hold for such a route; it is the
student's responsibility, as documented today. With C it is checked.

### D54 — Documentation URLs with a brace (D23) — **chosen by the user: keep**

`serve()` refuses `docs_url="/{p}/docs"` because it could answer unchecked under `/channels/`. After
this ticket that reason is gone.

- **Keep (recommended)**: the refusal stays as the user decided it (D23); only its reason changes to
  "a documentation route must have a fixed path". Loosening a check later breaks nobody.
- **Drop**: 0.7.1 has one breaking change less; T-0040's tests, guide entry S2, a CHANGELOG line and
  `contract-items.md` item 10 change too.

Either way a `docs_url` that starts with `/channels/` stays refused, and its message says "routes
declared under `/channels/` skip ..." instead of "requests to paths under `/channels/` skip ...".

### D55 — Nine sentences on pages of T-0048 — this ticket edits them, after T-0048 lands

Decided by the coordinating session on 2026-12-23. The change makes nine published sentences inexact:
"answers every request through the tunnel with `403` except those under `/channels/*`"
(`docs/site/quickstart-desktop.md:124`, its mirror, `docs/quickstart-desktop.md:118`) and "`/channels/`
stays reachable either way, guarded by the platform's own signature" (`docs/site/channels/line.md:87`,
`telegram.md:79`, `discord.md:90` and their mirrors). Once T-0048 (PR #105) is on `main`, this branch is
updated and only these nine sentences change. The "shared machine" note in `serve.md` is T-0061's.

## Slice order

0. Rows 4–7, 8a and 19: the channel behaviour is pinned first, on the unchanged code. 1. Rows 1, 2, 3,
8b, 11 and 12. 2. Row 9. 3. Row 10. 4. Row 18. 5. Row 13. 6. Rows 14–17.

## Test plan table

**app** = `serve()` driven in-process (`TestClient` on `http://127.0.0.1:8765`), new file
`tests/serve/test_channels_exemption.py`; **docs** = tests that read files.

| # | Kind | Seam | Test intent | Scope | AC | Boundary conditions |
|---|---|---|---|---|---|---|
| 1 | R | app | `POST /channels/run` served by `/{agent}/run`: relayed → 403 remote (auth `none`) or 400 (auth `bearer`, no credential), foreign `Host` → 400, foreign `Origin` → 403; the handler does not run; each answer and record equal those of `/bot/run` with the path changed | K1, D51 | K1-a | red today: 200 and the handler runs; a plain local request still gets 200 |
| 2 | R | app | The same for a catch-all, a sub-application at `/` (its own route `/channels/x` included), a root `StaticFiles` mount with `/channels/..%2Findex.html`, `%2e%2e%2f` and `//` after the prefix, and an included router | K1, D51 | K1-a | every case is written and seen red before slice 1's code (one behaviour, several shapes); mutations: exempt by prefix; a root mount counted as declared under `/channels/` |
| 3 | R | app | `root_path="/api"` and a parent mount at `/api`: `/api/channels/run` is refused like `/api/bot/run` | R2-F2, D51 | K1-a | red today |
| 4 | G | app | LINE, Telegram and Discord with a relay header, a LAN address, a foreign `Host` and a foreign `Origin`: a valid signature is accepted and queued, a bad one gets the channel's 401, also while a student's `/{a}/{b}` exists | TR-14, TR-25, TR-38 | K1-b | mutation: nothing is exempt |
| 5 | G | app | Custom channels: a route, a route with a parameter (`/channels/{t}`), `include_router` with a prefix, a nested included router, a sub-application at `/channels/demo` and at `/channels` | D51 | K1-b | one mutation per shape: `iter_route_contexts` not used; mount path compared without its boundary slash; only paths without parameters exempt; mounts never exempt |
| 6 | G | app | A channel's WebSocket, direct and through an included router; both behind `root_path="/api"` | TR-38, D51 | K1-b | mutations: the lookup returns nothing for `websocket`; the path compared with `root_path` still on it |
| 7 | G | app | A wrong method on a channel's path gets 405 with a foreign `Origin`; a route added after `serve()` under `/channels/` stays exempt | D51, D53 | K1-b | mutations: partial matches ignored; only routes present when `serve()` returned are exempt (under C the second half turns into an R row: checked) |
| 8a | G | app | A channel's `POST /channels/demo` stays exempt with a later student `/{a}/{b}` | D51 | K1-b | mutation: the last match wins |
| 8b | R | app | A student's `GET /{a}/{b}` on that channel path, and a root mount answering `GET` there, are checked | D51 | K1-a | red today; mutation: a partial match beats a later full one |
| 9 | R | app | A handshake on `/channels/ws` served by `/{room}/ws` gets the refusals and records of `/room/ws`; 1008 without the denial extension | AC-03, AC-04 | K1-a | slice 2; red on the unchanged code; if slice 1's code already covers it, kept as G with the mutation "exempt by prefix" |
| 10 | R | app | D52 as chosen. Checked: `/channels/nope` and `/channels/demo/` get the refusals and a record, a local request 404 and 307; `app.frontend("/")` is refused where FastAPI has it | D52 | K1-c | `test_the_channels_exemption_is_matched_at_path_boundaries` gets a mounted channel; its question (boundaries) does not change |
| 11 | R | app | A matcher that raises, and a route object with neither a path nor listed routes: checked, not exempt | D51 | K1-a | slice 1, before the `except` is written; red today; mutation: the `except` returns "exempt" |
| 12 | G | app | (written with slice 1's code, which adds the lookup) The lookup leaves the request's scope unchanged (a matcher that writes into its scope); a path outside `/channels/` never causes this lookup | D51 | K1-b | mutations: no copy of the scope; the prefix test removed |
| 13 | R | app | The refusal of `docs_url="/{p}/docs"` no longer gives the checks as its reason; the one of `docs_url="/channels/docs"` speaks of routes declared under `/channels/` | D54 | K1-d | red today; under "drop" the first half becomes: such a URL is accepted, and answered under `/channels/` only after the checks |
| 14 | R | docs | The serve page, its mirror and the guide no longer contain the sentences K1 makes false (found by their exact text, not by line number, because T-0061 moves lines: serve.md 8, 212, 220, 240 and 283, guide 128, 614–615 and 885 at `970c999`; plus the nine of D55) and state the rule by route | D51, D54 | K1-d | red today; the page runner, the parity check, `test_migration_guide.py` and `test_release_records.py` stay green; no guide entry is added, so its counts stay |
| 15 | P | docs | The new sentences are true and read naturally in both languages: serve page 8, 206, 212, 213, 220, 240, 283; guide M1, C1 (exact path, no trailing slash), S2; the exceptions table of D51 | D51–D54 | K1-d | judged at stage 6 against the code |
| 16 | P | docs | The CHANGELOG `[Unreleased]` gets **no** line for this fix, because K1 was never released. Its existing lines on remote requests, middleware and later routes, documentation URLs and custom channels (16, 20, 23 and 24 at `970c999`) say "routes declared under `/channels/`" | D51, D54 | K1-d | through the release-note skill and its sanitizer; judged at stage 6; `test_release_records.py` stays green; not next to T-0061's known-issue lines (64–67) |
| 17 | P | docs | `reports/T-0042/contract-items.md` items 10, 20 and 26, the ticket's own list of contract items, and the docstrings of `_guard.py`, `app.py` and `config.py` describe the rule by route | D51, D54 | K1-d | judged at stage 6 |
| 18 | G | app | Agreement test: for every shape of measurements 1 and 7, the handler that really runs without the guard is compared with the guard's verdict: exempt only if that handler belongs to a route declared under `/channels/`; the refusals the D51 table accepts are listed by name | D51 | K1-a, K1-b | runs on whatever FastAPI CI installs, so a drift in FastAPI's matching shows up; mutation: the flat lookup of A (fails on the student's router class) |
| 19 | G | app | `/{agent}/run` with `require_auth`, auth `bearer`, relayed without a credential: 401 on `/channels/run` as on `/bot/run` | D9, D51 | K1-a | green today; mutation: the credential lookup skipped for `/channels/` paths |
| S8-1 | S8 | process | Ticket wheel in a fresh venv outside every checkout, real `cantus serve`, auth `none` and `bearer`: measurement 2's requests by raw socket, HTTP and WebSocket, with the root mount and again without it (measurement 9: only then does "no route" occur); the handler's file shows what ran. Same script on the PyPI 0.7.0 wheel and on `main` | ticket "Stage 8" | K1-a, K1-b, K1-c | free port, stop by pid, sha256 of each wheel, `cantus.__file__`; vacuous if a plain local request does not get 200 or if the `main` run refuses `/channels/run` |
| S8-2 | S8 | process | A signed LINE request to the same server, relayed and with a foreign `Host`: 200; a bad signature: 401 | TR-14 | K1-b | signature from the channel's helper; no real platform is contacted (OQ-001) |
| S8-3 | S8 | browser | A page on another port posts to `/channels/run` and opens a WebSocket at `/channels/ws`: both refused on the ticket build and the handler does not run; both succeed on `main` | ticket "Stage 8" | K1-a | the server's file and log are the evidence, not the page's error text |

## Existing tests changed by this ticket (not rows)

`tests/serve/test_remote_access.py` (row 10), and the docstring of
`test_serve_refuses_a_documentation_url_with_a_path_parameter` (D54). Any other is listed in the
coverage report with its reason.

## Not verified by any row

- Whether a chat platform follows a 307 (D52), and any real platform.
- A student's middleware that rewrites the path or the method after the guard, a route class with a
  matcher of its own, and a router class with one nested inside another included router. **These fail
  open**: the guard may exempt a request that another route then serves. Each needs a route declared
  under `/channels/` and unusual code of the student's own.
- With auth on, a request that arrived on a LAN address skips the `Host` and `Origin` checks on every
  path (T-0038, T-0039; K10 in the close-out). This ticket does not change that.
- FastAPI versions other than the six measured (0.115.0, 0.128.0, 0.137.1, 0.143.0, 0.162.5, 0.168.4); Windows and Linux (CI runs
  the test suite on Ubuntu).
