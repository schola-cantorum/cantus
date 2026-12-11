---
id: T-0039
title: Cross-site browser calls are refused (Origin check, JSON-only Tool calls)
epic: 0002-serve-hardening
status: review
blocked_by: [T-0031, T-0038]
---

## Context

User story 1 and finding C2 of epic 0001: a page in the student's browser runs a Tool on the
loopback server with a simple `text/plain` request (reproduced in `reports/c2-browser-probe/`). Spec
AC-03, AC-05 and the browser half of AC-14 (TR-70); AC-04 and AC-06 for the remaining parts. Shared
rules: `.proj.specs/0002-serve-hardening/ticket-rules.md`.

## Deliverable

Local guarded requests carrying a foreign `Origin` are refused with 403; Tool calls that are not
`application/json` are refused with 415 for any request; `allowed_origins` exists and is validated;
the full check order is verified.

## Acceptance criteria

- AC-03 (TR-16–26); AC-05 (TR-33–38); AC-14 first half (TR-70); AC-04 for the `Origin` and media-type
  refusals and the full order (TR-27 re-verified with all four checks present, TR-28, TR-29, TR-31
  `Origin` and 415 parts, C2-9-c, C2-10-c WebSocket); AC-06 for `allowed_origins` (TR-39–42 for that
  field, C2-14 origin entries, V2-F13 origin part).
- Origin edge cases decided and tested (C2-13): other loopback origins, local port forwarding to a
  different port, uvicorn serving TLS; duplicate or padded `Content-Type` (V2-F21).
- The opt-out keeps the `Origin` check for local requests; remote × opt-out × `text/plain` → 415
  (C2-11 part).
- A missing credential with a non-JSON body answers 415 before 401; listed for the migration guide
  (K2-F6).
- The docs warn against multi-tenant origins in `allowed_origins` (R2-F10), and every documented
  `curl` to a Tool route sends `Content-Type: application/json` (TR-66 curl part, C2-20, V2-F17).
- **Probe procedure** (V2-F4): each run copies `attacker.html` and `probe_tools.py` (not
  `marker.txt`) into a new empty directory outside the checkout; a run passes on the absence or
  presence of `marker.txt` in that directory; the v0.7.0 baseline and the ticket build use separate
  directories.

## Review findings carried

V2-F4, C2-9-c (P1); C2-10-c, C2-11 (part), C2-13, C2-14 (part), V2-F13 (part), V2-F21, R2-F10, K2-F6,
C2-20 (part), V2-F17 (part) (P2).

## Stage 8

Real Chromium with the C2 probe from `localhost:8899` against a real `cantus serve`: v0.7.0 creates
the marker, the ticket build does not, and its log shows `POST` and `OPTIONS /tools/add` answered 403
(TR-70).

## 給使用者（zh-TW）

擋下跨站的瀏覽器呼叫：本機請求帶了不是自己的 Origin 就回 403；Tool 呼叫不是 `application/json` 一律回 415。新增並驗證 `allowed_origins`。四項檢查都到齊後，在這裡重新驗證整個檢查順序。stage 8 用真的瀏覽器跑 C2 探測，先跑 v0.7.0 對照組，每次都在新的空目錄裡跑。

## Comments

- Stage 5 entry (2026-12-11): T-0038 is `done` on `main` (`7bafc69`). Test plan and contract
  decisions D12–D18: `.proj.specs/0002-serve-hardening/reports/T-0039/test-plan.md`, approved
  2026-12-11 after the challenger gate. The user decided that day: a remote request that did not
  arrive on a remote IP address meets the `Origin` check (D14 option B, a reading of AC-01 and TR-05
  against their letter, as H2 was); the `origin` record carries one of three advice sentences and
  the `media-type` record one (D16); own origins are `http` only (D12); no warning for a shared
  domain in `allowed_origins` (D13).

- Readings stated (they change how the frozen spec is read; judged at stages 6 and 8): the test
  plan's "Readings this ticket states" section (AC-03's WebSocket refusal with T-0037's D3; AC-01 and
  TR-05 with D14; §2.3's order with D17; own origins on port 80; TR-31's media-type value; AC-05's
  "missing" for a bodyless `POST`).

- Contract surface added (for T-0042's CHANGELOG and migration guide):
  - `Settings.allowed_origins` and `CANTUS_SERVE_ALLOWED_ORIGINS` (a JSON list). An entry is
    `http://host[:port]` or `https://host[:port]` (port 1 to 65535; no path, trailing slash,
    wildcard, `null`, userinfo, zone identifier or non-ASCII name); anything else is a
    `ValidationError` naming the field. Entries are stored normalised: lower case, default port
    removed. `serve()` raises `ValueError` naming `allowed_origins` for a value assigned after
    construction that is not a list of valid entries.
  - The `Origin` check: a request that carries an `Origin` header must name an own origin
    (`http://` + `localhost` or a loopback IP literal + the connection's port) or an
    `allowed_origins` entry, with exactly one header, else `403 {"detail":"Origin not allowed"}`.
    It applies to every guarded path and method, WebSocket handshakes included, for local requests
    and for remote requests that did not arrive on a remote IP address (D14 option B); a credential
    and the opt-out do not exempt a request. Breaking for browser pages on another local port,
    behind port forwarding to another port, over TLS, under an `allowed_hosts` name, through a
    marked relay, and for `file://` pages and extensions.
  - JSON-only Tool calls: a `POST` under `/tools/` (and the v0.6 alias) needs exactly one
    `Content-Type` whose media type is `application/json`, else
    `415 {"detail":"Content-Type must be application/json"}`, for local and remote requests.
    Breaking: `curl -d` without the header; form posts; a `POST` route a student registers under
    those prefixes. A bodyless `POST` answers 415 where it answered 500.
  - Order: remote gate, `Host`, `Origin`, media type, then the route's authentication. So a missing
    credential with a non-JSON body answers 415, not 401 (K2-F6), and an unknown Tool name with a
    non-JSON body answers 415, not 404.
  - Records: `refused origin: <method> "<path>" origin="…" advice="…"` with one of three fixed
    advice sentences, and `refused media-type: POST "<path>" content-type="…" advice="…"` with one.
  - `allowed_origins` is read when `serve()` builds the app; later changes can only tighten the
    check. The server adds no CORS headers.
  - Upgrade steps for T-0042's guide: add `-H "Content-Type: application/json"` to `curl` calls;
    call a Tool without arguments with the body `{}`; a page served under an `allowed_hosts` name
    needs its origin in `allowed_origins` as well; an in-process test that sends an `Origin` uses
    `http://127.0.0.1:<port of the base URL>`.

- Stage 5 coverage report (2026-12-11), measured on the tree of the commit that adds this record.
  Full suite: 2610 passed, 3 skipped (264 of them in this ticket's five test files: 148, 40, 4, 69
  and 3); `ruff`, `mypy cantus`, the dev-path check, `verify-project.py` and the docs build pass.
  `reports/T-0039/mutations.txt` holds each of the 43 mutations (N1 to N43) with its diff,
  selection, passing control and every failing id; the failure counts below are copied from it.

  | Seam | Tests | Measured coverage | Acceptance criterion | Uncovered, and why |
  |---|---|---|---|---|
  | `Settings.allowed_origins`, `serve()`'s second check | `tests/serve/test_origin_check.py` (148 in all), the settings cases at the top | red first: missing field; the value assigned after construction (no error). The invalid-entry cases passed at first for the wrong reason (unknown field) and were not seen red on their own. N1 → 1 failed; N2 → 1; N3 → 2; N5 → 2; N6 → 2. `cantus/config.py` 98% lines in the serve, legacy, cli and docs run (the two lines then missing are covered by the cases added afterwards) | AC-06 (this field) | pydantic-settings at its declared floor (2.4) was not run |
  | `cantus serve`: the `allowed_origins` variable | `tests/cli/test_serve_allowed_origins.py` (3) | guard rows (the handling is T-0038's): N4 → 1 | AC-06 (TR-43 for this field) | the sentence's example still names `CANTUS_SERVE_ALLOWED_HOSTS` (decided) |
  | app: `Origin` parsing, own origins, the check | `tests/serve/test_origin_check.py` | red first: TR-18 (200 before the check); the `allowed_origins` matches and the cases that need an entry (403 before the list was read); the option-B cases (200 before the check was widened). Guard rows by mutation: N7 → 1; N8 → 1; N9 → 1; N10 → 4; N11 → 1; N12 → 6; N13 → 11; N14 → 1; N15 → 1; N16 → 1; N17 → 2; N18 → 1; N19 → 1; N20 → 1; N21 → 1; N22 → 1; N23 → 1; N24 → 1; N25 → 3; N26 → 6. `cantus/serve/_guard.py` 100% lines, one partial branch that predates this ticket | AC-03, AC-01 (reading: D14) | ASGI servers other than uvicorn (a port reported as text gives no own origin); browsers: stage 8 |
  | app: `origin` record and advice | same file | red first: no record; the advice for a malformed `http` value was red once (it got the "no origin" sentence) | AC-04 | none known |
  | app: WebSocket | same file | the refusal cases passed when first run (the check already covers WebSocket scopes): N28 → 3; N29 → 1 proves the pass-through row | AC-03, AC-04 | a real server's handshake: stage 8 |
  | app: JSON-only Tool calls and the `media-type` record | `tests/serve/test_json_only.py` (40) | red first: TR-33, the 14 non-JSON shapes, the bodyless call (500), the record cases (22 red in all). Guard rows: N30 → 5; N31 → 1; N32 → 2; N33 → 1; N34 → 1; N35 → 1; N36 → 3; N27 → 1 (student middleware) | AC-05, AC-04 | none known |
  | app: order | `tests/serve/test_json_only.py`; T-0038's TR-27 test and T-0037's TR-30 test, rerun | guard rows: N37 → 2; N38 → 3; N39 → 2; N40 → 1; N41 → 3 | AC-04 (TR-27 to TR-30) | none known |
  | app (legacy): alias routes | `tests/legacy/test_cross_site_aliases.py` (4) | guard rows: N42 → 4; N43 → 1 | AC-04 (TR-32), AC-05 (TR-36) | none known |
  | docs | `tests/docs/test_serve_cross_site_statements.py` (69) | red first: 7 stale quotes present and `curl` without the header on two pages (a third failure was a wrong README file name in the test). Green after the rewrite; the parity check and the page runner pass | AC-12 (this ticket's part) | the wording is a P row, judged at stage 6; guides under `docs/migrations/` for earlier versions were not edited (decided) |
