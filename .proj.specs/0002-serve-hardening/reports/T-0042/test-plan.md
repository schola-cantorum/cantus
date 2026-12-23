# T-0042 test plan

Ticket: `.proj.tickets/0002-serve-hardening/T-0042-serve-reference-changelog-migration.md`. Spec rows
TR-66 (final sweep), TR-67, TR-68 (AC-12) and TR-69 (AC-13); carried findings C2-3, K2-F2, C2-22,
V2-F7 (P1), C2-20, C2-21, V2-F17, V2-F18, K2-F6, K2-F9, K2-F10, K2-F11, K2-F13, R2-F5, R2-F13 (P2);
T-0040's S-11. Shared rules in `ticket-rules.md`. Contract decisions D1–D41 are in
`reports/T-0036` to `reports/T-0041`; this ticket continues with D42–D50.

Stage 5 entry (2026-12-22): every ticket in `blocked_by` is `done` on `main` (`e4d6957`). The branch
existed since #92; `main` was merged into it, nothing was reset (the user's choice).

**Approved by the user on 2026-12-23** (「核准並啟動」), with **D43 option C** (the constructor
refuses unless it is given a `fileno`) and **D49 option A** (S-11 at stage 8 on a real process),
the rows as written below for those options. History: draft 1 went to the `harness-challenger`
(verdict: conditional); draft 2 answered it after new measurements and went to a second
challenger run (conditional again) and to a check that ran the plan's claims; draft 3, this
text, answers both. The options not chosen stay in D43 and D49 as the record of what was weighed;
where a row says "under A" or "under B", that part does not apply.

Decided by the user on 2026-12-22: the release waits for this ticket; `redoc_url` stays on by
default; the two `origin` advice sentences, the own-origin rule and the unlimited refusal records
stay as they are; `orjson` is not capped, and the CHANGELOG's Security section names the `orjson`
and `pillow` advisories; OQ-023, OQ-025 and the three small items of T-0031 go to the epic's
close-out; OQ-015 stays with epic 0003 (each of these as draft 1 recommended). **The release is
0.7.1** (D45; draft 1 had recommended 0.8.0).

## Measured (2026-12-22, on `3aa2aa5` = `e4d6957` plus the ticket and draft 1)

All on macOS arm64; Python 3.10.19, 3.11.14, 3.12.12 and 3.13.11 gave the same results unless a
line says otherwise. Linux and Windows were not run. Raw outputs are local and gitignored (they
hold developer paths): `.scratch/t0042-verify/` in the coordinating session's worktree
(`nifty-jones-d24def`); the implementer reads them there. Draft 1's measurements of the page were
taken without the runner's preamble and are withdrawn.

1. **The runner as it is cannot run a page that imports `cantus.serve` or `cantus.config`.**
   `tests/docs/runner.py` replaces `socket.socket` with a function; `ssl` then fails to subclass
   it (`TypeError: function() argument 'code' must be code, not str`). Every probe went through
   `build_page_script` + `run_page_script`.
2. Preamble variants (the choice is D43):

   | Variant | New sockets | `serve()` | `TestClient` | `tests/docs` in a clone |
   |---|---|---|---|---|
   | as it is | refused | import fails | import fails | all pass (334/335) |
   | V2: `import ssl` before the patch | refused | works | fails: the event loop cannot make its socket pair | all pass |
   | V3all: subclass refusing `connect`, `connect_ex`, `bind`, `listen`, `sendto`, `sendmsg` on every family | allowed | works | 200, 400, 403, 415, 403 | 1 failure (line 569: the constructor no longer raises) |
   | **V4: subclass whose constructor refuses unless it is given a `fileno`** | refused | works | 200, 400, 403, 415, 403, twenty times in a row and as a context manager | **all pass, no test changed** (3.10, 3.12, 3.13) |

   Under V4 `socket.socketpair()`, `asyncio.run` and asyncio subprocesses work (CPython builds the
   pair from descriptors); `socket.socket()` for TCP, UDP and AF_UNIX, `create_connection`,
   `asyncio.open_connection`, `httpx`, `urllib` and `uvicorn.run` all end in the harness's
   `RuntimeError`. A four-method subclass on IP sockets only (the first prototype) leaks UDP
   `sendmsg` and a `listen()` without `bind`.
   In every variant, today's included, `subprocess`, `socket.SocketType()` and DNS get out: the
   patch "stops accidental network use (it is not an egress control)" (ADR-0003:48-52). **New with
   any variant that lets `ssl` import (V2, V3all, V4): `grpc`'s C core can connect**; today its
   import fails in a page script. `google-cloud-pubsub` is a dependency, and no in-scope page
   imports it.
3. Both existing socket tests only look for "socket" in the reported problem. The
   `create_connection` test connects to `example.com`; with the `create_connection` patch removed
   the same message still appears, because the call then reaches the patched constructor. Only a
   name that needs DNS (`example.invalid`) tells the two apart (`gaierror` without the patch).
4. **Windows, inferred and not run**: without a native `socketpair`, CPython's fallback builds new
   AF_INET sockets, so a page that uses `TestClient` cannot run in this harness there under V3all
   or V4. CI runs pytest on `ubuntu-latest` only.
5. The page (`docs/site/protocols/serve.md`): 11 Python blocks, no skip marker, no expected-output
   block. With a Tool defined: 5 run; 3 end at `uvicorn.run`; one needs the shell exports above
   it; one uses an undefined `bad_tool`; one raises on purpose. The block
   `serve(registry, settings=Settings())` builds the app from new settings and binds with older
   ones, so a reader who copies it can skip the startup refusal. The bearer quick start is the
   quick start again, byte for byte apart from a comment. With the edits of D43 the page passes
   its page test, the parity test and the ratchet with 4, 3, 2 or 1 skips (run with V3all); it
   takes about 1 s (timeout 120 s).
6. The ratchet does not look at a page's entry in the baseline's `pages` map: skips booked on
   another page's entry pass. Today the map equals the real counts for all seven pages with skips.
7. S-11 on a real process: a registry module that replaces `cantus.serve.app.CantusFastAPI` at
   import makes a real `cantus serve --auth-mode bearer` fail the build check: today exit 1, a
   17-line traceback ending in `RuntimeError`, no port bound (outside poll and a `socket.bind`
   audit hook). 15 FastAPI versions (0.115.0 to 0.168.4) and 12,167 combinations of the three
   documentation URLs do not trigger it without a patch. The checkout's `.venv` is an editable
   install, so it is not a stage-8 build (ADR-0018).
8. Side finding, outside S-11: `CANTUS_SERVE_DOCS_URL=docs` (no leading slash) ends a real
   `cantus serve` with an `AssertionError` traceback from FastAPI. Not fixed here (see "Left for
   the user").
9. Contract inventory: 55 items from the Comments of T-0036 to T-0041, the changed requests run on
   the released 0.7.0 and on this build (`contract-report.md`). **Two breaking changes no ticket
   lists**: a student's `CORSMiddleware` no longer answers for its allowed origin (200 → 403
   `Origin not allowed`; 200 again once the origin is also in `allowed_origins`), because the
   guard runs first; and `FetchResult(ok=True, data={}) == result` is now `False`, because the new
   `status` field is compared.
10. Guides and CHANGELOG: no test reads `docs/migrations/` or `CHANGELOG.md`. A CHANGELOG link to
    a guide that does not exist passes the site build (links under `docs/` are rewritten to
    GitHub `blob/main`). A planted `MIGRATION_v0.7.0_to_v0.7.1.md` and `[Unreleased]` entry break
    no test (2972 passed), no guard and not the site build. The 0.6 → 0.7 guide was checked by a
    scratch harness that was never committed (T-0019, D4). An HTTP refusal does not make a block
    exit non-zero. A prototype checker (`gate/guide_check.py`) ran a two-entry fixture guide with
    `pages.py` unchanged, stable over 2 runs on 3 Pythons; it caught a changed status, a removed
    exemption, swapped bodies and swapped fence roles. The released 0.7.0 exists locally only for
    Python 3.13.
11. A search of TR-66's pages for its false statements finds none left; no record quotes the pages
    yet. The existing `curl` test misses combined short options (`-sd`, `-sSd`).

## Readings this ticket states (the frozen spec is not edited, ticket-rules §1)

- **TR-69 "two upgrade steps"** is read as the ticket widens it (C2-22, K2-F10): every breaking
  change gets an entry with what to do.
- **TR-69 "in-process test clients must use an allowed host as base URL"** is read as the ticket
  corrects it (C2-3, K2-F2): `localhost` or a loopback IP literal. An `allowed_hosts` name as the
  base URL makes the request remote; to test such a name, keep the loopback base URL and set `Host`.
  The same holds for `httpx.ASGITransport`: the base URL's host decides.
- **TR-67 "a Colab/Codespaces port proxy (each counts as remote, so auth must be on)"** is read
  as T-0037 left the page (user's decision of 2026-12-10): auth must be on there; whether the
  server refuses such requests has not been verified against a cantus server. The guide uses the
  same words, and AC-13's "notebook-proxy clients" is met by that advice, not by a claimed 403.
- **AC-13 "CHANGELOG `[Unreleased]` entry"**: the heading stays `[Unreleased]`; the release
  commit renames it to 0.7.1 with the date.
- **AC-13 "the new `cantus.serve` WARNING records"**: nothing stops working because of them, so
  they get one guide entry for people who watch logs, and a CHANGELOG line.

## Contract decisions

### D42 — The build check's error in the CLI (S-11)

`cantus/serve/app.py` gets a private class `_DocumentationRoutesError(RuntimeError)`, raised by
`_gate_documentation_routes` in place of `RuntimeError`, with the same text. `_cmd_serve` catches it
beside `ValueError`: `cantus serve: error: <text>` on stderr, exit 1, no traceback, `uvicorn.run`
not called. Any other `RuntimeError` keeps its traceback. `serve()`'s documented contract stays
"raises `RuntimeError`". The serve page's sentence on that `RuntimeError` (line 261) gains what the
CLI prints. (Decided by the ticket; listed because it is CLI output.)

### D43 — The runner's preamble, and how the serve page runs — **the user chooses C, A or B**

The page cannot join `IN_SCOPE_PAGES` without a change to the preamble (measurement 1).

- **C — V4 (recommended; the second challenger's alternative, measured afterwards).**
  `socket.socket` becomes a subclass whose constructor raises the harness's `RuntimeError` unless
  it is given a `fileno`. "Sockets raise" stays true: no page can make a new socket. Event loops
  and `TestClient` work, so the page shows the four refusals live. No existing test changes; the
  whole of `tests/docs` passes unchanged. Cost: one mechanism in the ADR-0003 harness changes for
  all 15 pages (rows 4–6), in scope for stage 7; `grpc` and Windows as in measurements 2 and 4.
- **A — V3all.** New sockets are allowed and six methods refuse on every family. The same pages
  work. Cost: as C, and the test at line 569 has to be rewritten, the list of methods has to be
  kept complete, and the comment "Sockets raise" stops being true.
- **B — V2.** One line, `import ssl`, before the patch. No event loop can start, so the page's
  expected output shows startup and validation errors only (`serve()` with host `0.0.0.0` and
  auth none, `allowed_hosts=["*"]`, the reserved name), never a request being refused; the guide's
  blocks then run without the preamble. `grpc` as in measurement 2.

ADR-0003's sentence stays true under each option and is not edited. Measured on macOS only: after
slice 2 the branch is pushed and a draft PR opened, and the Ubuntu CI result is read before slice
3 starts. If the preamble fails there, D43 comes back to the user.

Per block, all options:

| Block today (lines) | After |
|---|---|
| Quick start (19-27): undefined `my_tool`, then `uvicorn.run` | split: a block that defines `my_tool(value: str) -> str` returning its argument (the page's `curl` examples rely on that), the registry, `settings = Settings()` and `app = serve(registry, settings=settings)` (runs), and one that starts uvicorn with `host=settings.host, port=settings.port` (**skip**: "starts a server that keeps running") |
| `Settings()` defaults (68-75) | runs |
| `Settings()` after shell exports (84-90) | **skip**: "reads the variables exported in the shell block above" |
| `serve(registry, settings=Settings())`, `uvicorn.run` (94-97) | rewritten: one `settings` object goes to `serve()`, and a sentence says that `serve()` binds nothing, so uvicorn gets the same settings as in the quick start (runs) |
| Bearer quick start (120-128) | removed as a copy of the quick start: "start it as in the quick start, in the same shell"; the exports and the `curl` lines stay |
| Event persistence; dashboard off (326-346) | run |
| Reserved name (352-358) | defines a Tool named `health`, calls `serve(Registry(tools=[health]))` in a `try` and prints the error; it does not rebind `registry`, which a later block uses |
| `Channel` Protocol sketch (400-407) | runs |
| `LocalMockReceiver` (415-427) | the last call moves into a `try` (runs) |
| `app.state.channels` (435-442) | runs |
| new: "Try the checks" | C or A: a `TestClient` on `http://127.0.0.1:8765` sends an allowed call, a foreign `Host`, a foreign `Origin`, a JSON body sent as `text/plain`, and a relayed request, and prints each status and reason. B: the three startup and validation errors. Either way this is the page's one expected-output block, and the page says that the refusals also appear as `cantus.serve` WARNING lines on stderr |

**Two skips**: the ratchet's baseline goes from 13 to 15, with the two reasons in its `reason`
text (ADR-0003). Draft 1 had four. A new assertion checks that no page has more skips than its
entry in the baseline's `pages` map (measurement 6). It does not require equality: a page below
its entry still passes, as ADR-0003 and the existing "at or below" test say, so the ratchet's rule
is unchanged. The zh-tw mirror takes the same blocks, with the skip reasons repeated in English,
and comes under the parity check.

### D44 — New reference content (TR-67, C2-21, R2-F5, R2-F13, T-0037's P-24)

- Configuration table: `allow_unauthenticated_remote`, `allowed_hosts`, `allowed_origins`, with type,
  default, accepted values and what a bad value does, each linking to its section. The page's
  introduction, which still says "four public surfaces" and lists them without the checks, is
  rewritten.
- "Local and remote requests": every user and program on the machine counts as local, so on a
  shared machine (a lab server, a hosted notebook) auth has to be on.
- "Routes you add yourself": `register_dashboard_routes` and `register_introspection_routes` used on
  an application of your own bring none of these checks, and mounting the application `serve()`
  returns inside another one leaves the outer application's own routes unchecked. Middleware you
  add never sees a refused request, so a `CORSMiddleware` origin also has to be in
  `allowed_origins` (measurement 9).
- New section "Testing your server": the "Try the checks" block and the base-URL rule.
- The CLI option lists of the quickstart pages (`docs/site/`, its mirror, `docs/`) name
  `--allow-unauthenticated-remote`, with a link to what it opens. The serve page has no such list
  and already names the option in its text; none is added.

### D45 — Version and file name of the guide — decided by the user (2026-12-22)

The release is **0.7.1**; epic 0003 keeps 0.8.0, so ADR-0017:36-38, `requirement.md:13-14` and
OPEN-QUESTIONS:740 stay true. The guide is `docs/migrations/MIGRATION_v0.7.0_to_v0.7.1.md`. This
departs, by the user's decision, from the practice recorded for 0.7.0 ("0.x: breaking changes bump
the minor", T-0030:56-57) and from the release-note skill's mapping of breaking changes to a major
version: the version is stated to the skill, and the ticket's Comments record the override. Both
the CHANGELOG entry and the guide open with a notice: this patch release breaks things, what stops
working, how to stay on `cantus-agent==0.7.0`, and that 0.7.0 keeps the weaknesses this release
closes (C2, OQ-017, OQ-018, OQ-020). Pins such as `~=0.7.0`, `>=0.7` and
`cantus-agent[serve]>=0.7.0` (the channel pages) receive it. Version numbers in `pyproject.toml`,
the READMEs' install pins and `llms.txt` belong to the release commit, not to this ticket.

### D46 — The CHANGELOG entry and the guide (AC-13, V2-F18)

The CHANGELOG entry comes from the project's `/tw-emoji-release-note` with its sanitizer; the
ticket's Comments record the run. Language and shape follow the 0.7.0 entry (Taiwan Traditional
Chinese, breaking changes first). The Security section names what the epic closes, including the
four known-behaviour lines of the 0.7.0 entry that stop being true, and the known advisories
without a fix (`orjson` 3.13.0, `pillow` 13.0.0), who installs them and what cantus does with them.
It also lists one known issue this release does not fix (found on 2026-12-22 during epic 0005's
review, present in 0.7.0, reproduced on this build; the user decided that its fix, T-0054, ships
after 0.7.1): `cantus tui` can crash at startup and print the credential on the terminal, with
exit status 0, when the token holds a non-ASCII character or when `ALL_PROXY` names a SOCKS proxy
and `socksio` is not installed; until the fix, use an ASCII token and install `socksio` or unset
the variable. This corrects C8 of `review/security-T-0041.md`, which goes to the epic's close-out.

The guide is in English like the earlier ones, one entry per breaking change, each with an ID in
its heading and an index. **`contract-items.md` (D47) is the complete list; the summary here is
not.** Guide entries: the startup refusal (also for `host=""` and names other than `localhost`)
and its opt-out; local and remote classification with the seven header names; remote requests
with auth none (LAN, tunnel, proxy, container; hosted-notebook proxies as the TR-67 reading
says); Unix sockets; relay-marked requests with a foreign `Host` on routes without
`require_auth`; `Host` and `allowed_hosts`, with `0.0.0.0`, `foo.localhost`, `localhost.`, `127.1`
and unbracketed IPv6; `Origin` and `allowed_origins`, with who breaks, and that the server adds no
CORS headers; the guard before your middleware, routes added after `serve()` returns, and
`CORSMiddleware`; JSON-only `POST` under `/tools/` and the v0.6 alias, for your own routes there
too, an empty body (send `{}`), and 415 before 401; WebSocket refusals (403 or 400, close code
1008 without the denial extension); documentation routes under auth, and their URLs under
`/channels/` or with a path parameter; custom `WebhookChannel`s outside `/channels/`; the
install-hint and missing-extra texts; the refusal records (one entry, for log watchers); the
TUI's exported helpers (`format_*`, `short_id`, pane `.body`), `FetchResult.error` and `status`
and equality, `DataTable[Text]` and row keys, `update_health(reachable=...)`; and test clients
(`TestClient` and `httpx.ASGITransport`; the default `testserver` gets 403, not 400). The guide
does not present `FetchResult.error`'s values as a closed list: epic 0005 adds to them.

CHANGELOG only, among others: the opt-out warning, invalid settings in the CLI and on later
assignment, settings fixed at build, the `127.0.0.1` hint line, 404 → 415 for an unknown Tool
with a non-JSON body, `gated_routes`, alias headers on refusals, an empty expected secret,
`cantus tui` without the serve extra, broken-install messages, the build check's error (D42),
run-id encoding and `INVALID_RUN_ID`, the TUI's new methods, and T-0041's display fixes.

**Entry format, checked by row 13** (the roles the 0.6 → 0.7 guide already uses, plus one). An
entry with code has, in order: ```` ```python before ````; ```` ```text output ```` (what 0.7.0
prints for it; checked once, S8-3); ```` ```text refused ```` (what this build prints for it);
```` ```python after ````; ```` ```text output ```` (what this build prints). Rules:

- Each Python block runs alone, in its own subprocess, so it repeats its imports and its Tool.
- "Prints" means the non-blank lines of stdout, followed by the last line of stderr when the block
  exits non-zero. Warnings and `refused …` records on stderr are otherwise ignored. A block whose
  error is long or ends in a line that names a library version (pydantic's) catches it and prints
  the part it means.
- A Python block that starts a server, and every shell block, carries
  `<!-- guide:exempt: <reason> -->` on the line above it. An entry with no code at all carries
  `<!-- guide:prose: <reason> -->` under its heading. The test states how many of each there are.
- The checker reads `parse_page(guide).fences` and wraps one fence at a time for
  `build_page_script`; `tests/docs/pages.py` is not changed. Under D43-B the blocks run through
  `run_page_script` without the preamble.

**How long row 13's test lives.** The format part (IDs, index, markers, counts) always runs. The
part that runs the blocks is skipped, with that reason, once `cantus.__version__` is neither
0.7.0 nor 0.7.1: a guide describes one upgrade, and later releases may change what its blocks
print (epic 0005 will).

### D47 — Every contract item is accounted for

`reports/T-0042/contract-items.md` lists each item of the Comments of T-0036 to T-0041 and the two
unlisted breaks, with the CHANGELOG line and the guide ID that carry it, or the reason it needs
none. It starts from the 55-row inventory of measurement 9, with developer paths removed. The
reviewer of stage 6 checks it against the tickets.

### D48 — The final sweep leaves a record (C2-20, V2-F17)

`reports/T-0042/sweep.md` quotes, for each page of TR-66 and each locale, the page's actual words
on each of TR-66's five subjects with their line numbers, or states that the page does not treat
the subject, and lists each behaviour ticket's fixes with the line that carries them now. Row 17's
patterns guard the old wordings; the record is what answers a rephrased statement a pattern would
miss. The zh-tw patterns are the old sentences, not a verb such as 「不檢查」, which four true
sentences of the mirror contain.

### D49 — S-11 at stage 8 on a real process — **the user chooses A or B**

The ticket's "Stage 8" says the in-process CLI test is the evidence, because no supported FastAPI
makes a real `cantus serve` fail the build check. The premise holds (measurement 7); the
conclusion does not: ADR-0018 says a surface "is never replaced by an in-process test".

- **A — run it on a real process (recommended).** The ticket's second "Stage 8" paragraph becomes:

  > For S-11 the surface is the CLI process. No supported FastAPI version makes a real
  > `cantus serve` fail the build check, so the run uses a registry module that replaces
  > `cantus.serve.app.CantusFastAPI` at import with a subclass that registers a documentation
  > route elsewhere. The record says that the trigger is a patch: it shows what the CLI does when
  > the check fires, not that a released FastAPI makes it fire. It runs the ticket wheel in a
  > fresh environment outside every checkout, with a normal registry as the control and a wheel
  > of `e4d6957` as the baseline.
- **B — as the ticket says.** Rows 1–3 are the only evidence; the stage-8 record repeats the
  ticket's sentence.

### D50 — Where the guide is linked

No test requires it today. This ticket adds the guide to the lists of both READMEs and to "Most
recent" in `docs/README.md`, and a test that keeps the lists complete (row 14).

## Slice order

1. S-11 (D42). 2. The preamble (D43), then the draft PR and its Ubuntu result. 3. The page under
the runner (D43). 4. Reference content (D44). 5. The guide's check, the guide, the CHANGELOG entry
and the README lists (D46, D47, D50). 6. The sweep (D48).

## Test plan table

**cli** = `cantus.cli.main` in-process with `uvicorn.run` replaced; **app** = `serve()`;
**harness** = `tests/docs/test_page_runner.py`, a page script in the runner's subprocess;
**runner** = `tests/docs/test_in_scope_pages.py` and `test_skip_ratchet.py`, English page executed,
zh-tw compared; **docs** = tests that read files: new `tests/docs/test_serve_reference.py`,
`tests/docs/test_migration_guide.py`, `tests/docs/test_release_records.py`, and the existing
`tests/docs/test_serve_cross_site_statements.py`.

| # | Kind | Seam | Test intent | Scope | AC | Boundary conditions |
|---|---|---|---|---|---|---|
| 1 | R | cli | `CantusFastAPI` replaced by a subclass that registers a documentation route elsewhere, auth `bearer`: stderr is one line `cantus serve: error: ` + the build check's text, exit 1, no `Traceback`, `uvicorn.run` not called | S-11, D42 | ticket | slice 1; red today: the `RuntimeError` leaves `main` |
| 2 | G | cli | A channel whose `mount()` raises `RuntimeError("mine")`: the exception leaves `main` unchanged | S-11, D42 | ticket | mutation: the CLI catches `RuntimeError` |
| 3 | G | app | `serve()` still raises a `RuntimeError` for the same subclass (existing test in `tests/serve/test_documentation_routes.py`) | D42 | ticket | mutation: the private class derives from `Exception` (fails 3 cases, run) |
| 4 | R | harness | In a page script `import ssl` works, `socket.socketpair()` carries a byte, `asyncio.run` returns, and a `TestClient` request to a small Starlette app answers 200 | D43 | AC-12 | slice 2; red today: `import ssl` fails. Under A the row also has one case per refused method on an IP and an AF_UNIX socket, each printing a marker after the constructor succeeds; under B it is `import ssl` only |
| 5 | G | harness | The two existing socket tests assert the harness's full message, not "contains socket"; the constructor test covers TCP, UDP and AF_UNIX; the `create_connection` test uses `example.invalid` | D43 | AC-12 | mutations: the subclass's check removed → the constructor test fails; the `create_connection` patch removed → `gaierror` instead of the message. Under A the constructor test is replaced by row 4's cases |
| 6 | G | runner | The 14 pages already in scope still pass under the new preamble | D43 | AC-12 | existing tests; mutation: the preamble's last `del` names a helper that does not exist → every in-scope page fails by name (run: 15 failed with the serve page added) |
| 7 | R | runner | `protocols/serve.md` is in `IN_SCOPE_PAGES`: it runs, prints its expected output, and its mirror passes the parity check | TR-68, V2-F7, D43 | AC-12 | slice 3; red today: the page has no expected-output block, so the runner refuses it before running anything; behind that, `my_tool` is undefined |
| 8 | R | runner | New assertion: no page has more skips than its entry in the baseline's `pages` map; the total allows 15 and the serve page's entry is 2 | TR-68, D43 | AC-12 | green when written; red once the page carries its two skip markers and the baseline is untouched; mutations: a skip booked on another page's entry (only the new assertion fails); a third marker on the page |
| 9 | G | runner | The "Try the checks" block shows what the server does | D43 | AC-12 | C or A: `if X:` → `if False and X:` in `RequestGuard.__call__` for the `Host` check, the `Origin` check, the media-type check and the remote gate, one at a time → the page test names the missing expected line (three run; the fourth needs the JSON body of D43). B: the startup refusal, the `allowed_hosts` validation and the reserved-name check, one at a time |
| 10 | R | docs | The Configuration table has one row per `Settings` field except `channel_*`, with the field's real default, both locales | TR-67, D44 | AC-12 | slice 4; read from `Settings.model_fields`; red today: exactly three rows missing (run) |
| 11 | R | docs | Both quickstart pages (`docs/site/`, `docs/`) and the mirror name every option of `cantus serve --help` except `--help` | T-0037 P-24, D44 | AC-12 | slice 4; read from the parser; red today: `--allow-unauthenticated-remote` missing |
| 12 | P | docs | The shared-machine note, the helpers and middleware note, the introduction, the rewritten quick start and `settings` blocks, the CLI sentence for the build check and "Testing your server" are true, and read naturally in both languages | TR-67, R2-F5, R2-F13, K2-F11, D42 | AC-12 | judged at stage 6 against the code |
| 13 | R | docs | The guide follows D46's format, and on this build every `python before` block prints exactly its `text refused` block and every `python after` block exits 0 and prints its second `text output` block; every other Python or shell fence has an exemption, every entry without code a prose marker, both with a reason and in the stated numbers; heading IDs equal the index | TR-69, C2-22, D46 | AC-13 | slice 5; red first on fixtures written for the test: a correct two-entry guide passes (the control), and copies with a missing `text refused`, a wrong status, a fence without exemption and an entry without code or marker each fail with their own message; then red on the real file not existing. Mutations on the real guide: a before swapped with its after; a status changed in a `text refused` block; an exemption removed. The block-running part is skipped outside 0.7.0 and 0.7.1 (D46) |
| 14 | R | docs | Every file in `docs/migrations/` is linked from `README.md` and `README.zhTW.md`; the link after "Most recent:" in `docs/README.md` is the guide with the highest target version | D50 | AC-13 | slice 5; green for the 18 guides today (run); red when the new guide exists and is not linked; versions compared as numbers |
| 15 | R | docs | The CHANGELOG section that links the guide (`[Unreleased]` now, `[0.7.1]` after the release; it ends at the next `## `): every link into `docs/migrations/` names an existing file and an existing heading (GitHub's anchor rule, checked at S8-1); and that section and the guide each contain every token of TR-69's items in a code span: the three settings, `--allow-unauthenticated-remote`, `is not a loopback address and auth_mode is none`, the seven header names as the pages spell them, the four refusal texts, `/docs`, `/openapi.json`, `/redoc`, `uv pip install "cantus-agent[`, `testserver`, `Content-Type: application/json`, `1008`, `refused remote:`, `WebhookChannel`, `FetchResult.error`, `.body` | TR-69, D46 | AC-13 | slice 5; red today: no section links the guide; mutations: a link to a missing file; one token deleted from the guide, one from the CHANGELOG (`Forwarded`, which `X-Forwarded-For` contains: the code-span rule makes it count). Tokens show an item is named, not that it is described correctly (row 16) |
| 16 | P | docs | `contract-items.md` accounts for every item in the tickets' lists and the two unlisted breaks; the CHANGELOG and guide say what it says; both open with the 0.7.1 notice; the hosted-notebook wording follows the TR-67 reading; items with no stable token (remote client kinds, "415 before 401" as an order, "never an `allowed_hosts` name") are described correctly | D45, D47, C2-22, K2-F6, K2-F9, K2-F13 | AC-13 | judged at stage 6, item by item |
| 17 | G | docs | None of four of TR-66's statements is on its pages, both locales: "stays public"/"stay public" about the documentation routes, "does not check" `Host`, `pip install cantus[` in prose or a shell fence, `cantus tui` against a tunnel URL without `--auth-mode`; zh-tw by the old sentences | TR-66, C2-20, V2-F17 | AC-12 | slice 6; green when written (run for the English patterns); one mutation per statement and locale; no existing test catches any of the four (run) |
| 18 | R | docs | The existing `curl` test also sees a body sent with a combined short option (`-sd`, `-sSd`) | TR-66, V2-F17 | AC-12 | slice 6; `_SENDS_BODY` in `test_serve_cross_site_statements.py`; red first in its unit case (planted `-sd` is not caught today, run) |
| 19 | P | docs | `sweep.md` quotes every TR-66 page in both locales on each subject and names each behaviour ticket's fix; no quoted sentence is false | TR-66, D48 | AC-12 | judged at stage 6 against the pages and the code |
| S8-1 | S8 | browser | The built documentation site: the serve page and its mirror in a real browser; every in-page link lands on its heading; the new table rows and the new section render; the CHANGELOG page's link to the guide has the `blob/main` address of the guide's path, and the same path on the pushed branch opens on GitHub at the linked heading | ticket "Stage 8" | AC-12 | built from the ticket commit; the `blob/main` address itself answers 404 until the merge |
| S8-2 | S8 | process | The page runner on the ticket wheel: `<wheel venv>/bin/python -B` runs a script that calls `verify_page` on the page from a copy holding only `tests/docs` and `docs/site`, working directory outside every checkout, no `PYTHONPATH`; it prints `cantus.__file__` (inside the venv's `site-packages`); the wheel's sha256 is recorded | ticket "Stage 8", TR-68 | AC-12 | pytest from the development venv would run the editable install; the ticket wheel is also named 0.7.0, so the hash tells the builds apart |
| S8-3 | S8 | process | The guide: its `curl` steps against a real `cantus serve` of the ticket wheel; every `python before` block on the released 0.7.0 (the PyPI wheel, sha256 recorded) prints its first `text output` block, on Python 3.10 and 3.13 | TR-69 | AC-13 | free port, stop by pid (workflow.md, harness procedure); the guide words its claim about 0.7.0 as checked once when the guide was written |
| S8-4 | S8 | process | **D49-A.** Ticket wheel in a fresh venv, working directory and `PYTHONPATH` outside every checkout: (1) normal registry, bearer: starts, 401 without and 200 with the token; (2) drifted subclass, bearer: one line `cantus serve: error: …`, exit 1, no bind, the subclass's stamp file present; (3) the same on a wheel of `e4d6957`: traceback; (4) a channel whose `mount()` raises: traceback kept. Recorded with commit, wheel sha256, `cantus.__file__`, Python and OS, and the sentence that the trigger is a patch | S-11, ADR-0018 | ticket | **D49-B: row dropped** |

## Checks run and recorded (not rows; no mutation can prove them)

- `docs/api/` matches a fresh `npm run docs:api` (existing CI check; the serve page is outside its
  file set, as in T-0040).
- The draft PR's `test` workflow on Ubuntu, Python 3.10–3.12, after slice 2 and again on the final
  commit, with the run ids: the Linux confirmation of D43. It is a CI check, not stage-8 evidence
  in ADR-0018's sense.

## Existing tests and files changed by this ticket (not rows)

`tests/docs/vv_skip_baseline.json` (13 → 15, with reasons), `tests/docs/pages.py` (one page),
`tests/docs/runner.py` (the preamble and its comment), `tests/docs/test_page_runner.py` (row 5),
`tests/docs/test_skip_ratchet.py` (row 8), `tests/docs/test_serve_cross_site_statements.py`
(row 18). The ticket's "Stage 8" paragraph (D49-A) and Comments (D45). Any other test that changes
is listed in the coverage report with its reason.

## Not verified by any row

- Windows and the docs harness (measurement 4): no CI job runs the docs tests there.
- That no page reaches the network through `grpc` (measurement 2): no in-scope page imports it.
- The guide's steps for nginx, containers and hosted notebooks: written from the behaviour tickets'
  records, not run again here.
- The before-blocks on 0.7.0 for Python 3.11 and 3.12.
- Guide entries for a Unix socket, a WebSocket close code and TUI panes may not be expressible as
  a block that runs under the harness; those become prose entries, counted by row 13.
- Whether a reader finds the page too long; it grows by one section and three table rows.

## Left for the user (not done by this ticket)

- `docs_url`, `openapi_url` or `redoc_url` without a leading slash gives a traceback in
  `cantus serve` (measurement 8). A fix is a new startup refusal, which is contract surface:
  a ticket of its own, or the close-out's list.
- Epic 0005 changes `FetchResult.error` and `IntrospectionClient(timeout=)` again in the release
  after this one; its version is open.
- The first challenger's reusable two-build guide runner is set aside: row 13 checks this build
  in CI while the version is 0.7.x, S8-3 checks 0.7.0 once.

## Notes for the implementer (evidence, not rows)

Files under `.scratch/t0042-verify/` of the worktree `nifty-jones-d24def` (absolute path in the
brief): `gate/v4_fileno.py` (the V4 preamble text and its probes), `preamble_defs.py` (V3all),
`page-report.md` (the edited blocks and the "Try the checks" block with its output; send
`content='{"value": "hi"}'` as `text/plain`, labelled "wrong type"), `gate/guide_check.py` and
`gate/fixture_ok.md` (the checker prototype), `s11/run_s11.py` and `s11/reg/` (the stage-8
registry modules), `contract-report.md` (the inventory), `gate/verify-report.md` (which claims of
this plan were run, and how).
