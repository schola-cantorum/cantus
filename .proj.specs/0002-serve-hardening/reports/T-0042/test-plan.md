# T-0042 test plan

Ticket: `.proj.tickets/0002-serve-hardening/T-0042-serve-reference-changelog-migration.md`. Spec rows
TR-66 (final sweep), TR-67, TR-68 (AC-12) and TR-69 (AC-13); carried findings C2-3, K2-F2, C2-22,
V2-F7 (P1), C2-20, C2-21, V2-F17, V2-F18, K2-F6, K2-F9, K2-F10, K2-F11, K2-F13, R2-F5, R2-F13 (P2);
T-0040's S-11. Shared rules in `ticket-rules.md`. Contract decisions D1–D41 are in
`reports/T-0036` to `reports/T-0041`; this ticket continues with D42–D47.

Stage 5 entry (2026-12-22): every ticket in `blocked_by` is `done` on `main` (`e4d6957`). The branch
existed since #92; `main` was merged into it, nothing was reset (the user's choice).

DRAFT, before the `harness-challenger` gate.

The user decided the open items of the earlier tickets on 2026-12-22, each as recommended: the
release waits for this ticket; `redoc_url` stays on by default; the two `origin` advice sentences,
the own-origin rule and the unlimited refusal records stay as they are; `orjson` is not capped, and
the CHANGELOG's Security section names the `orjson` and `pillow` advisories. OQ-023, OQ-025 and the
three small items of T-0031 go to the epic's close-out; OQ-015 stays with epic 0003.

Measured before drafting, on `e4d6957` (Python 3.13, FastAPI 0.167.0):

- `docs/site/protocols/serve.md` has 11 Python blocks and no skip marker. In the page runner's
  environment, with a Tool and a registry defined first, 5 run as they are, 2 start a server and
  never end, 4 fail: one needs `uvicorn` and a server, one the environment variables of the shell
  block above it, one an undefined `bad_tool`, one ends by raising on purpose.
- `fastapi.testclient.TestClient` works in the page runner although it disables sockets, so a page
  can show real answers of `serve()`.
- The page already describes local and remote requests, the guarded paths, the four refusals and
  their records, the startup refusal and opt-out, documentation routes under auth, and relays (the
  behaviour tickets wrote that). Missing from TR-67: the three new settings in the Configuration
  table. Missing from the ticket: the shared-machine note (R2-F5), the route helpers used outside
  `serve()` (R2-F13), in-process tests (C2-3, K2-F2).
- A search of the pages of TR-66 for its false statements finds none left.
- `Settings()` and `serve()` accept what the contract lists of T-0036 to T-0041 say; those lists are
  the input of the CHANGELOG and the guide.

## Readings this ticket states (the frozen spec is not edited, ticket-rules §1)

- **TR-69 "two upgrade steps"** is read as the ticket widens it (C2-22, K2-F10): every breaking
  change gets an entry with what to do.
- **TR-69 "in-process test clients must use an allowed host as base URL"** is read as the ticket
  corrects it (C2-3, K2-F2): `localhost` or a loopback IP literal. An `allowed_hosts` name as the
  base URL makes the request remote; to test such a name, keep the loopback base URL and set `Host`.
- **AC-13 "CHANGELOG `[Unreleased]` entry"**: the heading stays `[Unreleased]`; the release fills in
  the version and date (D45).

## Contract decisions

### D42 — The build check's error in the CLI (S-11)

`cantus/serve/app.py` gets a private class `_DocumentationRoutesError(RuntimeError)`, raised by
`_gate_documentation_routes` in place of `RuntimeError`, with the same text. `_cmd_serve` catches it
beside `ValueError`: `cantus serve: error: <text>` on stderr, exit 1, no traceback, `uvicorn.run`
not called. Any other `RuntimeError` keeps its traceback. `serve()`'s documented contract stays
"raises `RuntimeError`". (Decided by the ticket; listed because it is CLI output.)

### D43 — How the serve page runs (V2-F7, C2-21, K2-F11)

The page joins `IN_SCOPE_PAGES` and gets one expected-output block. Per block:

| Block today | After |
|---|---|
| Quick start: undefined `my_tool`, then `uvicorn.run` | split: a block that defines the Tool, the registry and the app (runs), and one that starts uvicorn (skip: "starts a server") |
| `Settings()` defaults | runs |
| `Settings()` after shell exports | skip: "reads the variables exported in the shell block above" |
| `serve(registry, settings=...)`, `uvicorn.run` | uses an undefined `settings`; corrected, skip: "starts a server" |
| Bearer quick start | skip: "starts a server" |
| Event persistence; dashboard off | run |
| Reserved name | defines the Tool and prints the error it catches (runs) |
| `Channel` Protocol sketch | runs |
| `LocalMockReceiver` | the last call moves into a `try` (runs) |
| `app.state.channels` | runs |
| new: "Try the checks" | a `TestClient` on a loopback base URL sends an allowed call, a foreign `Host`, a foreign `Origin`, a non-JSON body and a relayed request, and prints each status and reason: the page's expected output |

Four skips: the ratchet's baseline goes from 13 to 17, with the reasons in its `reason` text
(ADR-0003). The zh-tw mirror takes the same blocks and comes under the parity check.

### D44 — New reference content (TR-67, C2-21, R2-F5, R2-F13, T-0037's P-24)

- Configuration table: `allow_unauthenticated_remote`, `allowed_hosts`, `allowed_origins`, with type,
  default, accepted values and what a bad value does, each linking to its section. The page's
  introduction, which still says "four public surfaces" and lists them without the checks, is
  rewritten.
- "Local and remote requests": every user and program on the machine counts as local, so on a
  shared machine (a lab server, a hosted notebook) auth has to be on.
- "Routes you add yourself": `register_dashboard_routes` and `register_introspection_routes` used on
  an application of your own bring none of these checks, and mounting the application `serve()`
  returns inside another one leaves the outer application's own routes unchecked.
- New section "Testing your server": the "Try the checks" block and the base-URL rule.
- CLI flag lists of the serve and quickstart pages name `--allow-unauthenticated-remote`, with a
  link to what it opens.

### D45 — Version and file name of the migration guide — needs the user

The release after 0.7.0 is this epic's (0002 ships on its own). It has breaking changes, so under
the project's practice (0.6 → 0.7) it is a minor version. But epic 0003's stage-1 requirement, on
the unmerged branch `specs/0003-async-core`, says "v0.8.0 is not published until the default loop
runs on Colab".

- **A — this release is 0.8.0, epic 0003 takes 0.9.0 (recommended).** The guide is
  `MIGRATION_v0.7.0_to_v0.8.0.md`. The number says that things break. The Colab condition moves with
  epic 0003 to 0.9.0; it was tied to that epic's content, not to the number. Cost: a line in 0003's
  requirement changes, and other notes that say 0.8.0 for the async work.
- **B — this release is 0.7.1.** 0003 keeps 0.8.0. Cost: a patch number on a release where
  `cantus serve --host 0.0.0.0` and tunnelled servers without auth stop working; anyone who pins
  `~=0.7.0` gets it.

### D46 — The CHANGELOG entry and the guide (AC-13, V2-F18)

The CHANGELOG entry comes from the project's `/tw-emoji-release-note` with its sanitizer; the
ticket's Comments record the run. Language and shape follow the 0.7.0 entry (Taiwan Traditional
Chinese, breaking changes first). The Security section names what the epic closes, and the known
advisories without a fix (`orjson` 3.13.0, `pillow` 13.0.0), who installs them and what cantus does
with them.

The guide is in English like the earlier ones, one entry per breaking change with a before and
after, and an ID per entry. It covers: startup refusal and opt-out; remote requests (LAN, tunnel,
proxy, container, notebook proxy); `Host` and `allowed_hosts`; `Origin` and `allowed_origins`;
JSON-only calls, and 415 before 401; WebSocket refusals (403/400, or close code 1008); documentation
routes under auth, under `/channels/` and with a path parameter; custom `WebhookChannel`s outside
`/channels/`; refusal records; test clients; invalid settings in the CLI; install-hint and
missing-extra texts; the `RuntimeError` of the build check; every item of T-0041's list (`FetchResult`,
`.body`, `DataTable[Text]`, row keys).

### D47 — Every contract item is accounted for

A table in `reports/T-0042/contract-items.md` lists each item of the Comments of T-0036 to T-0041
with the CHANGELOG line and the guide ID that carry it, or the reason it needs none. The reviewer
of stage 6 checks it against the tickets.

## Slice order

1. S-11 (D42). 2. The page under the runner (D43). 3. Reference content (D44). 4. Guide and CHANGELOG
(D46, D47). 5. Final sweep.

## Test plan table

**cli** = `cantus.cli.main` in-process with `uvicorn.run` replaced; **app** = `serve()`; **runner** = the
page runner (`tests/docs/test_in_scope_pages.py`), English page executed, zh-tw compared; **docs** =
tests that read files: new `tests/docs/test_serve_reference.py`, `tests/docs/test_migration_guide.py`.

| Kind | Seam | Test intent | Scope | AC | Boundary conditions |
|---|---|---|---|---|---|
| R | cli | `CantusFastAPI` replaced by a subclass that registers a documentation route elsewhere, auth `bearer`: stderr is one line `cantus serve: error: ` + the build check's text, exit 1, no `Traceback`, `uvicorn.run` not called | S-11, D42 | ticket | slice 1; red today: the `RuntimeError` leaves `main` |
| G | cli | A channel whose `mount()` raises `RuntimeError("mine")`: the exception leaves `main` unchanged | S-11, D42 | ticket | slice 1; mutation: the CLI catches `RuntimeError` |
| G | app | `serve()` still raises a `RuntimeError` for the same subclass (existing test in `tests/serve/test_documentation_routes.py`) | D42 | ticket | mutation: the private class derives from `Exception` |
| R | runner | `protocols/serve.md` is in `IN_SCOPE_PAGES`: it runs, prints its expected output, and its mirror passes the parity check | TR-68, V2-F7, D43 | AC-12 | slice 2; red today: 11 blocks, no expected output, a server that never ends |
| G | runner | The skip ratchet allows 17 and no more, and its `pages` entry for the serve page is 4 | TR-68, D43 | AC-12 | existing test; mutation: a fifth skip marker |
| G | runner | The "Try the checks" block shows what the server does | D43 | AC-12 | mutations: the `Host` check, the `Origin` check, the media-type check and the remote gate removed from the guard, one at a time → the expected output is missing a line |
| R | docs | The Configuration table has one row per `Settings` field except `channel_*`, with the field's real default, both locales | TR-67, D44 | AC-12 | slice 3; read from `Settings.model_fields`; red today: three rows missing |
| R | docs | Both quickstart pages (`docs/site/`, `docs/`) and the mirror name every option `cantus serve --help` has | T-0037 P-24, D44 | AC-12 | slice 3; read from the parser; red today: `--allow-unauthenticated-remote` missing |
| P | docs | The shared-machine note, the helpers note, the introduction and "Testing your server" are true, and read naturally in both languages | TR-67, R2-F5, R2-F13, K2-F11 | AC-12 | judged at stage 6 against the code |
| R | docs | The guide: every after-block that is Python runs on this build; every before-block that is Python fails or is refused on this build in the way its entry says; quoted messages and statuses are the ones the code gives | TR-69, C2-22 | AC-13 | slice 4; run in-process with `TestClient`; shell blocks are P |
| R | docs | `CHANGELOG.md`'s `[Unreleased]` links to the guide, and every guide ID is linked from it or listed in the guide's index | TR-69, D46 | AC-13 | slice 4 |
| P | docs | `contract-items.md` accounts for every item in the tickets' lists, and the CHANGELOG and guide say what it says | D47, C2-22, K2-F6, K2-F9, K2-F13 | AC-13 | judged at stage 6, item by item |
| G | docs | None of TR-66's statements is on its pages, both locales: "stays public"/"stay public" about the documentation routes, "does not check" `Host`, `pip install cantus[`, `curl` with `-d` or `--data` to a Tool route without the JSON header, `cantus tui` against a tunnel URL without `--auth-mode` | TR-66, C2-20, V2-F17 | AC-12 | slice 5; green when written, the behaviour tickets fixed them; one mutation per statement |
| G | docs | `docs/api/` matches a fresh `npm run docs:api` | ticket-rules §2 | — | existing CI check; not provable by a mutation, the serve page is outside its file set (as in T-0040) |
| S8 | browser | The built documentation site: the serve page and its mirror in a real browser; every in-page link lands on its heading; the new table rows and the new section render | ticket "Stage 8" | AC-12 | built from the ticket commit |
| S8 | process | The page runner on the installed ticket wheel; the guide's `curl` steps against a real `cantus serve` | ticket "Stage 8", TR-69 | AC-12, AC-13 | S-11's surface is the in-process CLI: no supported FastAPI makes a real `cantus serve` fail the build check |

## Existing tests changed by this ticket (not rows)

`tests/docs/vv_skip_baseline.json` (13 → 17, with reasons), `tests/docs/pages.py` (one page). Any
other test that changes is listed in the coverage report with its reason.

## Not verified by any row

- The guide's steps for nginx, containers and hosted notebooks: written from the behaviour tickets'
  records, not run again here.
- The before-blocks on 0.7.0 itself: they show code that worked there; the tests show that it stops
  working here.
- Whether a reader finds the page too long; it grows by one section and three table rows.
