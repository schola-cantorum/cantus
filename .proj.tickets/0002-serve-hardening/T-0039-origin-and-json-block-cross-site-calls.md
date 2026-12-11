---
id: T-0039
title: Cross-site browser calls are refused (Origin check, JSON-only Tool calls)
epic: 0002-serve-hardening
status: done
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

stage 5 的決定（2026-12-11 你核准），以及 stage 6、7 後的調整：

- 不只本機請求要檢查 `Origin`：只因轉送標頭才算遠端的請求，以及連線位址是名稱、Unix socket 路徑、`0.0.0.0` 這類的遠端請求，也要檢查，帶了有效憑證也不豁免（D14 選項 B）。這和 AC-01、TR-05 的字面不同。只有從這台機器其他 IP 位址進來的請求不檢查。對「經過會標記請求的 tunnel、從瀏覽器頁面呼叫」是 breaking：要把那個頁面的 origin 放進 `allowed_origins`。
- 自己的 origin 只有 `http://` 加 `localhost` 或 loopback IP 加連線的 port。別的 port、port forwarding、uvicorn 開 TLS、用 `allowed_hosts` 名稱開的頁面，都要另外把 origin 放進 `allowed_origins`；`file://` 頁面與瀏覽器擴充功能沒有辦法放行。
- `allowed_origins` 不會加 CORS 標頭；共用網域（例如 `*.github.io`）放進去時程式不警告，只在文件提醒。
- Tool 呼叫沒帶 `Content-Type: application/json` 一律 415，包含只寫 `curl -d`、沒有 body 的呼叫（原本是 500）。沒帶憑證又不是 JSON 時先回 415 而不是 401；不存在的 Tool 名稱加非 JSON body 回 415 而不是 404。
- 拒絕紀錄各附一句建議：`origin` 依值的種類有三句，`media-type` 一句，句子不含 shell 引號。port 是 0 或超過 65535 的 `Origin` 拿到的是「這不是瀏覽器會送的 Origin」那一句。
- `allowed_origins` 的 scheme 若含特殊字元 ſ，現在是一般的驗證錯誤（原本會丟 `KeyError`）。
- 已知且接受的殘留風險（交給 epic 收尾的 chain analysis）：從其他 IP 位址進來的請求不檢查 `Origin`，設了 opt-out 時只剩「只收 JSON」與沒有 CORS 標頭在擋；能在自己的 origin 上執行 script 的東西（`/docs`、`/redoc`、同 port 的其他程式）等同完全信任；任何網頁都能讓伺服器無限寫拒絕紀錄；跨站的 `GET` 不帶 `Origin`，你自己會改動狀態的 `GET` 路由不受保護。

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
    wildcard, `null`, userinfo, zone identifier, non-ASCII name, unbracketed IPv6 literal or
    bracketed host that is not IPv6); anything else is a
    `ValidationError` naming the field. Entries are stored normalised: lower case, default port
    removed, an IPv6 host in its compressed spelling. `serve()` raises `ValueError` naming `allowed_origins` for a value assigned after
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
    advice sentences (an `Origin` whose port is 0 or above 65535 gets the one for a value no
    browser sends), and `refused media-type: POST "<path>" content-type="…" advice="…"` with one.
  - `allowed_origins` is read when `serve()` builds the app; later changes can only tighten the
    check. The server adds no CORS headers.
  - Upgrade steps for T-0042's guide: add `-H "Content-Type: application/json"` to `curl` calls;
    call a Tool without arguments with the body `{}`; a page served under an `allowed_hosts` name
    needs its origin in `allowed_origins` as well; an in-process test that sends an `Origin` uses
    `http://127.0.0.1:<port of the base URL>`.

- Stage 5 coverage report (2026-12-11), measured on commit `bf84303` (the last commit that changes
  `cantus/`, `tests/` or the pages), after the stage-6, stage-7 and delta-review fixes. Full suite:
  2615 passed, 3 skipped (269 of them in this ticket's five test files: 153, 40, 4, 69 and 3);
  `ruff`, `mypy cantus`, the dev-path check, `verify-project.py` and the docs build pass on that
  commit; `scripts/gen_docs_api.mjs` produces no difference.
  `reports/T-0039/mutations.txt` holds each of the 57 mutations (N1 to N57) with its diff,
  selection, passing control and every failing id, all run on that commit with nothing uncommitted
  under `cantus/` or `tests/`; the failure counts below are copied from it. Line coverage is from a
  run of `tests/serve`, `tests/legacy`, `tests/cli` and `tests/docs`.

  | Seam | Tests | Measured coverage | Acceptance criterion | Uncovered, and why |
  |---|---|---|---|---|
  | `Settings.allowed_origins`, `serve()`'s second check | `tests/serve/test_origin_check.py` (153 in all), the settings cases at the top | red first: missing field; the value assigned after construction (no error); at stage 6, a scheme written with U+017F (`KeyError`). The other invalid-entry cases passed before the field existed, for the wrong reason, and were not seen red on their own: N55 (no validator) → 30 failed, and N4 → 2, N12 → 12 (6 of them entries), N44 → 2, N45 → 3, N46 → 4, N47 → 2 each remove one rule. Valid entries: N1 → 1; N2 → 1; N3 → 2. Second check: N5 → 3; N6 → 3. `cantus/config.py` 100% lines | AC-06 (this field) | pydantic-settings at its declared floor (2.4) was not run; how other Python versions spell a compressed IPv4-mapped address was not checked (entries are matched by address) |
  | `cantus serve`: the `allowed_origins` variable | `tests/cli/test_serve_allowed_origins.py` (3) | guard rows (the handling is T-0038's): N4 → 2 (one of them here) | AC-06 (TR-43 for this field) | the sentence's example still names `CANTUS_SERVE_ALLOWED_HOSTS` (decided) |
  | app: `Origin` parsing, own origins, the check | `tests/serve/test_origin_check.py` | red first: TR-18 (200 before the check); the `allowed_origins` matches and the cases that need an entry (403 before the list was read); the option-B cases (200 before the check was widened). Guard rows by mutation: N7 → 1; N8 → 1; N9 → 1; N10 → 4; N11 → 1; N13 → 11; N14 → 1; N15 → 1; N16 → 1; N17 → 2; N18 → 1; N19 → 1; N20 → 1; N21 → 1; N22 → 1; N23 → 1; N24 → 1; N25 → 3; N26 → 6; N54 → 3. The 34 refused values: N12 → 6 of them; N44 → 1; N46 → 1; N48 → 1; N49 → 2; N50 → 4; N51 → 25; N56 → 8; N57 → 2; each value fails under at least one. `cantus/serve/_guard.py` 100% lines, one partial branch that predates this ticket | AC-03, AC-01 (reading: D14) | ASGI servers other than uvicorn (a port reported as text gives no own origin); Starlette versions other than 1.10.0 for the path the Tool prefix is matched on |
  | app: `origin` record and advice | same file | red first: no record; the advice for a malformed `http` value (it got the "no origin" sentence); at stage 6, the advice for port 0 and port 70000. N52 → 10; N53 → 1 | AC-04 | a scheme without `//` (`about:blank`) gets the third sentence, not the second (stage-6 P-3, dropped) |
  | app: WebSocket | same file | the refusal cases passed when first run (the check already covers WebSocket scopes): N28 → 3; N29 → 1 proves the pass-through row | AC-03, AC-04 | a WebSocket opened by a browser page: not run at stage 8 (`curl` sent the handshakes) |
  | app: JSON-only Tool calls and the `media-type` record | `tests/serve/test_json_only.py` (40) | red first: TR-33, the 14 non-JSON shapes, the bodyless call (500), the record cases (22 red in all). Guard rows: N30 → 5; N31 → 1; N32 → 2; N33 → 1; N34 → 1; N35 → 1; N36 → 3; N27 → 1 (student middleware) | AC-05, AC-04 | none known |
  | app: order | `tests/serve/test_json_only.py`; T-0038's TR-27 test and T-0037's TR-30 test, rerun | guard rows: N37 → 2; N38 → 3; N39 → 2; N40 → 1; N41 → 3 | AC-04 (TR-27 to TR-30) | none known |
  | app (legacy): alias routes | `tests/legacy/test_cross_site_aliases.py` (4) | guard rows: N42 → 4; N43 → 1 | AC-04 (TR-32), AC-05 (TR-36) | none known |
  | docs | `tests/docs/test_serve_cross_site_statements.py` (69) | red first: 7 stale quotes present and `curl` without the header on two pages (a third failure was a wrong README file name in the test). Green after the rewrite; the parity check and the page runner pass | AC-12 (this ticket's part) | the wording is a P row, judged at stage 6; guides under `docs/migrations/` for earlier versions still show `curl -d` without the header (decided: listed, not edited; `MIGRATION_v0.4.0_to_v0.4.1.md`); the scan does not see combined short options such as `-sd` |

- Stage 6 and 7 (2026-12-11): findings and dispositions in
  `.proj.specs/0002-serve-hardening/reports/T-0039/stage6.md` (both axes and the delta review); the
  security report is `.proj.specs/0002-serve-hardening/review/security-T-0039.md` (no finding at
  the report threshold; six inputs for the epic's chain analysis). Nothing above medium on any
  axis. Changes to behaviour made by the fixes, all within the approved decisions: a scheme written
  with U+017F is an invalid entry (it raised `KeyError`); an `Origin` whose port is 0 or above
  65535 is not read as an origin, so its record carries the third advice sentence (the answer was
  and is 403). The rest are docstrings, names, tests, mutations, page wording and records.
  Not decided here and left to the user: the wording of the two `origin` advice sentences (C-5
  "check the name", C-10 "http or https"); a limit on refusal records (C-6); narrowing own origins
  to the connection's own address (C-2); `redoc_url` off by default (C-1).
  The delta review's findings on commit `6b9b541` are fixed in `bf84303`, which changes docstrings
  and one comment under `cantus/`, page wording and one test parameter; `bf84303` itself had no
  further delta review.

- Stage 8 (2026-12-11), on the ticket build of commit `6b9b541` (wheel sha256 `71e5345d…21a20a`,
  fresh environment, Python 3.13.11, uvicorn 0.56.0, fastapi 0.167.0, macOS 27.2.1). Scripts and
  outputs: `.proj.specs/0002-serve-hardening/reports/T-0039/stage8/` (its README names each file).
  `bf84303`, the later commit, changes only docstrings and a comment under `cantus/`, so no row was
  run again for it.

  | Row | Surface verified | Result |
  |---|---|---|
  | TR-70 (AC-14, first half), baseline | a real Chromium (the Claude desktop app's built-in pane, Chrome 156) opening the C2 probe on `localhost:8899`, against a real `cantus serve` v0.7.0 (PyPI) on its defaults, in a new directory outside the checkout | `marker.txt` created; `POST /tools/add` 200; the JSON request stopped at its preflight (`OPTIONS` 405), which shows the pane enforces CORS |
  | TR-70, ticket build | the same browser and probe, a second new directory, the ticket build | no `marker.txt`; `POST /tools/add` 403 and `OPTIONS /tools/add` 403, each with a `refused origin` record naming `http://localhost:8899` |
  | TR-17 on the real surface | the same server; Swagger's "Try it out" on `POST /tools/add` from `http://127.0.0.1:8765/docs` | 200 `{"result": 0}`; the Tool ran |
  | D14's preflight argument | the same browser; a page on `localhost:8899` sending `fetch` in CORS mode with `X-Forwarded-For` and a `text/plain` body; the ticket build started with `--allow-unauthenticated-remote` | the server saw one `OPTIONS /tools/add`, refused 403 by the `Origin` check, and no `POST`; no `marker.txt` |
  | TR-33, TR-18 on a real process | a real `cantus serve` (defaults except `--port 8791`), `curl` | `-d` alone: 415 with a `refused media-type` record (`content-type="application/x-www-form-urlencoded"`); `text/plain`: 415; JSON with `Origin: http://localhost:8899`: 403; JSON with the own origin: 200; JSON without `Origin`: 200. The Tool ran only for the last two |
  | TR-26, C2-10-c, H8 | a script-built app with a WebSocket route under uvicorn, `curl` sending the upgrade headers | foreign `Origin`: HTTP 403 with the JSON body and a `refused origin: WEBSOCKET` record; own `Origin`: 101; no `Origin`: 101 |

  Not verified: browsers other than Chromium; an attacker page on a public origin (Chromium's
  local-network-access rules may act before the server sees anything); a real relay with a browser
  behind it; a WebSocket opened by a browser page; ASGI servers other than uvicorn.

- Stage 9 (2026-12-11). The commit that adds this record changes files under `.proj.*` only. Before
  the push, on that commit: `ruff check .`, `mypy cantus`, the dev-path check, `verify-project.py`
  and the tests this branch changed. `status: done` is set here so that the ticket reaches `main`
  as done when the PR lands; merging waits for the user's go-ahead for this change.
