# Epic 0002 tickets: rules shared by every ticket

Tickets T-0036 to T-0042 under `.proj.tickets/0002-serve-hardening/`, and the prefactor T-0035 under
`.proj.tickets/0000-maintenance/`, implement this spec folder (`spec.en.md`, `traceability.md`,
`review/round-2.md`). Read this file before starting any of them. It was written at stage 4, after
the review; it is not part of the reviewed spec and changes nothing in it. It lives here because the
ticket directory accepts only `T-NNNN-<slug>.md` files.

Stage-4 gate: on 2026-12-05 the user approved the breakdown after a `harness-challenger` check of the
draft; every objection was taken up (the draft and the report stayed in the conversation). The user
also decided D1 (every epic ticket is `blocked_by: [T-0031]`, and T-0031 lands on `main` before this
spec branch's PR) and D2 (the reading of AC-16 in T-0041).

Size rule: soft cap of about 8 tickets checked at stage 4, plus a high round-2 P1 count as a split
signal (the user's decision at this epic's stage 1 on 2026-12-05, question Q2, recorded in
`.proj.specs/0003-async-core/requirement.md` on branch `specs/0003-async-core`; T-0031 has since
written it into `docs/agents/workflow.md`, stage 3's size signal and stage 4's gate). This epic has seven tickets plus one maintenance prefactor.

## 1. The frozen spec stays frozen

`spec.en.md`, `traceability.md`, `requirement.md` and the review records are not edited. A carried
finding that says a case has no row, or that the spec's wording is wrong, is resolved inside the
ticket: the decided behaviour goes in the ticket's acceptance criteria tagged with the finding id
(a suffix `-a`, `-b`, `-c` marks the part a ticket takes when a finding spans tickets) and becomes a
row of the stage-5 test plan table, which the user approves (hard rule 2). Where a resolution
changes how an AC is read, the ticket states the reading and the AC is judged against it at stages
6 and 8. Each ticket's stage-7 report is a new file `review/security-T-NNNN.md`. The prefactor
T-0035 is a lightweight ticket: its stage-5 and stage-6 records go in
`.proj.specs/0000-maintenance/reports/T-0035/`, and a stage-7 report, if stage 7 runs, in
`.proj.specs/0000-maintenance/review/security-T-0035.md`, all on its own ticket branch.

## 2. Process rules in force

- T-0031 lands first. If it changes `docs/agents/*` (test plan tables committed, delta review after
  stage 6/7 fixes, Auto-fix limits, R/G/P marking, trust boundaries, feasibility probes), the changed
  rules apply to these tickets from that point. K2-F1 is closed when T-0031 is `done`; T-0037, the
  first ticket on the critical path, confirms it at its stage 5 entry.
- Stage 8 follows ADR-0018 as generalised by T-0031: each ticket runs its own surfaces on its own
  ticket build. Each ticket names its surfaces in its "Stage 8" section.
- In-process serve tests use the base URL `http://127.0.0.1:8765` (T-0035); the test client's default
  host is never added to production defaults.
- Documentation travels with behaviour: a ticket that makes a published statement false removes or
  rewrites it, on the English page and its zh-tw mirror, regenerates `docs/api/` if `docs/site/`
  changed, and keeps the parity check green. T-0042 adds the serve page's new reference content,
  brings it under the page runner, and writes the CHANGELOG entry and the migration guide.
- A decision on contract surface that a ticket makes (the forwarding-header list, the refusal log
  format, the guard's placement) runs the `harness-challenger` gate before it is fixed.
- Each ticket that changes contract surface appends its items to a running list in its Comments;
  T-0042 builds the CHANGELOG and migration guide from those lists.

## 3. Where every round-2 finding goes

P1 (22):

| Finding | Ticket | Note |
|---|---|---|
| C2-1, C2-2, R2-F1, V2-F8 | T-0037 | relay probe first; header list; log advice; docs "any relay → auth on"; Colab/Codespaces claim verified or removed |
| C2-4 | T-0037 | `/channels/` rows under remote classification, valid signature, Telegram |
| R2-F2 | T-0037 | paths matched with `root_path` removed |
| K2-F1 | T-0037 | confirm T-0031 `done` at stage 5 entry |
| V2-F1, V2-F2 | T-0037 | fixes the refusal log format and the WebSocket refusal shape for all checks |
| C2-9 | T-0037 (-a remote), T-0038 (-b Host), T-0039 (-c Origin, 415) | log inputs per check |
| R2-F3, V2-F9 | T-0036 | double quotes; explicit site list and exemptions |
| V2-F4 | T-0039 | probe marker reset and fresh directory per run |
| C2-5, C2-6, V2-F3, V2-F5, V2-F6 | T-0041 | 4xx display, malformed shapes, `?` per pane, AC-16 reading, OSC 52 baseline |
| C2-3, K2-F2, C2-22, V2-F7 | T-0042 | loopback-only base URL step; full list of breaking changes; page-runner expected output and ratchet |

P2 (58):

| Finding | Ticket | Note |
|---|---|---|
| C2-10, K2-F7 | T-0037 (-a), T-0038 (-b), T-0039 (-c) | WebSocket rows per check |
| C2-11 | T-0037 (remote × `api-key`, remote × introspection flag), T-0038 (opt-out keeps `Host`, refused GET aliases), T-0039 (opt-out keeps `Origin`, remote × opt-out × `text/plain`) | |
| C2-14 | T-0037 (env, booleans, `Settings()` during import), T-0038 (host entries), T-0039 (origin entries) | |
| C2-15, C2-16, C2-17, V2-F14, V2-F15, V2-F16, V2-F20 | T-0037 | |
| K2-F4, R2-F4 | T-0037 | the docs state that remote requests skip `Host`/`Origin` and rely on auth; the spec's "only stricter" sentence is read as "a browser cannot use it to bypass" |
| K2-F5 | T-0037 (exception covers GET alias lists), T-0038 (first-request alias log) | |
| K2-F8, K2-F12, K2-F14, K2-F15, R2-F17, K2-F16 | T-0037 | guard inside the FastAPI middleware stack; refusal in `serve()` stated; "needs authentication where the route requires it"; settings read per request like `require_auth`; CLI catches settings errors |
| R2-F7, R2-F8, R2-F9, R2-F14, R2-F18 | T-0037 | method and path escaped in logs; opt-out warning also logged; how to unset the env opt-out; WebSocket note for `/channels/`; refusal message names the field and env variable |
| K2-F9 | T-0037 (behaviour, docs) and T-0042 (migration item) | |
| C2-12, R2-F16, V2-F13 (host part) | T-0038 | `Host: 0.0.0.0` decided there |
| C2-13, V2-F13 (origin part), V2-F21, R2-F10 | T-0039 | |
| K2-F6 | T-0039 (behaviour) and T-0042 (migration item: 415 before 401) | |
| C2-18, K2-F3 | T-0040 | FastAPI's `swagger_ui_oauth2_redirect_url`, HEAD, custom URLs |
| C2-7, C2-8, C2-23, R2-F12, V2-F10, V2-F11, V2-F12, R2-F11 | T-0041 | |
| K2-F13 | T-0041 (behaviour) and T-0042 (migration item) | |
| C2-19, R2-F15 | T-0036 | uv environments: the hint text is decided there |
| C2-20, V2-F17 | the behaviour ticket that makes each statement false (§2) | exact quotes, not paraphrases |
| C2-21, K2-F10, K2-F11, R2-F13, R2-F5 | T-0042 | shared-machine trust note; helpers used outside `serve()` |
| V2-F18 | T-0042 | not verifiable from the file; the ticket records the skill run in Comments |
| V2-F19 | this file, §2 | |
| V2-F22 | none | disclosed in `review/round-2.md`; nothing to change |
| K2-F17 | none | the cited file is on `specs/0003-async-core`; it resolves when that branch lands |
| R2-F6 | none | no-`Origin` no-cors GETs neither read data nor run Tools; Fetch Metadata is out of scope for this epic |
