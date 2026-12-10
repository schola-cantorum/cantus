---
id: T-0038
title: Local requests must name the server by a loopback host name (DNS rebinding)
epic: 0002-serve-hardening
status: review
blocked_by: [T-0031, T-0037]
---

## Context

User story 1: a page using DNS rebinding reaches the loopback server under its own domain name and
can read its responses. Spec AC-02 and the curl half of AC-14 (TR-71); AC-04 and AC-06 for the
`Host` parts. Builds on T-0037's guard. Shared rules: `.proj.specs/0002-serve-hardening/ticket-rules.md`.

## Deliverable

Local guarded requests whose `Host` is not `localhost`, a loopback IP literal or an `allowed_hosts`
entry are refused with 400 and logged; `allowed_hosts` exists and is validated.

## Acceptance criteria

- AC-02 (TR-09–15); AC-14 second half (TR-71); AC-04 for the `Host` refusal (TR-27 for this check,
  TR-31 `Host` part, C2-9-b, C2-10-b WebSocket); AC-06 for `allowed_hosts` (TR-39–41 for that field,
  C2-14 host entries, V2-F13 host part).
- AC-06's malformed list variable (TR-43, whose literal input is `CANTUS_SERVE_ALLOWED_HOSTS`;
  added at stage 5, 2026-12-10, with the user's approval).
- H2 (user decision 2026-12-09, handed over by T-0037): a request remote only because of a forwarding
  header keeps the `Host` check unless its route demands a credential or it presents one (test plan D9).
- `Host` edge values decided and tested (C2-12): `0.0.0.0` (what uvicorn prints, R2-F16), a
  non-loopback IP literal, `foo.localhost`, `localhost.`, empty, unbracketed IPv6, a non-numeric
  port, `127.1`.
- The opt-out keeps the `Host` check for local requests; refused GET alias lists and the first-request
  alias log behave as stated (C2-11 part, K2-F5 log part).
- Docs (C2-20, V2-F17): statements that the server does not check `Host`, and the rationale at
  serve.md:109 and :299, are rewritten on the English pages and zh-tw mirrors.

## Review findings carried

C2-9-b (P1); C2-10-b, C2-11 (part), C2-12, C2-14 (part), V2-F13 (part), R2-F16, K2-F5 (part), C2-20
(part), V2-F17 (part) (P2).

## Stage 8

Real `cantus serve` on defaults: `curl` with `Host: attacker.example:8765` and a JSON body → 400 and
no Tool call (TR-71); the browser opening `http://0.0.0.0:8765` as uvicorn prints it, with the
decided outcome.

## 給使用者（zh-TW）

防 DNS rebinding：本機請求的 Host 必須是 `localhost`、loopback IP 或 `allowed_hosts` 裡的名稱（不比 port），否則回 400 並寫 log。新增並驗證 `allowed_hosts`。各種 Host 邊界值（包括 uvicorn 印出的 `0.0.0.0`）在這裡逐一決定。stage 8 用 curl 偽造 Host 打真的 `cantus serve`。

stage 5 補充（2026-12-10 你核准）：

- `Host: 0.0.0.0` 一律拒絕；`cantus serve` 綁 `0.0.0.0` 或 `::` 時會多印一行，告訴你本機該開哪個網址。
- 經過中繼（tunnel、proxy）進來的請求，如果只是因為轉送標頭才算遠端，照樣要檢查 Host；除非它帶了正確的憑證，或它要去的路由自己掛了 `require_auth`（H2）。這對「經過會標記請求的 tunnel、打不需要憑證的路由」是 breaking：會拿到 400。
- `CANTUS_SERVE_ALLOWED_HOSTS` 寫成不是 JSON 的值時，`cantus serve` 會印 `cantus serve: error:` 並附上正確寫法，不再丟 traceback（TR-43）。
- 拒絕紀錄附一句建議；真實標頭值開頭的 `<` 會寫成 `\x3c`，不會被誤認成 `<missing>`。

## Comments

- Stage 5 entry (2026-12-10): T-0037 is `done` on `main` (`1145413`). Test plan and contract
  decisions D5–D11: `.proj.specs/0002-serve-hardening/reports/T-0038/test-plan.md`, approved
  2026-12-10 after the challenger gate. The user decided that day: `Host: 0.0.0.0` is refused and
  `cantus serve` prints the loopback URL for an unspecified bind (D7); the `host` record carries one
  of two advice sentences (D8), which departs from the 2026-12-05 adjudication for the reason D8
  records; a real header value beginning with `<` is logged as `\x3c` (D8); H2 exempts a request
  whose route demands a credential or that presents one (D9).

- Readings stated (they change how the frozen spec is read; judged at stages 6 and 8): the test
  plan's "Readings this ticket states" section (AC-01 with H2; the seven forwarding headers; §2.3's
  order with the H2 line; TR-30 left to T-0039; TR-43 taken here; `allowed_hosts` after build, D10).

- Contract surface added (for T-0042's CHANGELOG and migration guide):
  - `Settings.allowed_hosts` and `CANTUS_SERVE_ALLOWED_HOSTS` (a JSON list). An entry is a host name
    (ASCII letters, digits, `.`, `-`, `_`, starting and ending with a letter or digit), an IPv4
    literal or an IPv6 literal with or without brackets; anything else is a `ValidationError` naming
    the field. Names are stored lower-cased.
  - Local requests must carry exactly one `Host` header naming `localhost`, a loopback IP literal or
    an `allowed_hosts` entry (port ignored, any case), else `400 {"detail":"Host not allowed"}`:
    breaking for clients that send another `Host` on a loopback connection. How a value is read:
    `name[:port]` or `[v6][:port]`, port 1 to 5 digits; `foo.localhost`, `localhost.`, `127.1`,
    an unbracketed IPv6 literal and `0.0.0.0` are refused unless configured.
  - `cantus serve` prints `cantus serve: on this machine, open http://127.0.0.1:<port> (…)` on stderr
    for `--host 0.0.0.0`, and the `[::1]` form for `::`.
  - A request remote only by a forwarding header keeps the `Host` check unless it presents a
    credential `require_auth` accepts or its route lists `require_auth` in its own `dependencies`
    (and `require_auth` is not overridden): breaking for marked relays that reach open routes,
    unmatched paths, WebSocket routes or routes whose `require_auth` is attached another way,
    without a credential.
  - `require_auth` and the guard share one credential check; an unset or empty expected secret
    accepts no credential (only reachable by changing settings after build).
  - The `host` refusal record: `refused host: <method> "<path>" host="…" forwarding="…" advice="…"`,
    with one of two fixed advice sentences. In any record, a header value beginning with `<` is
    written with `\x3c`.
  - `allowed_hosts` is read when `serve()` builds the app; later changes can only tighten the check.
  - `cantus serve` reports a list variable that is not JSON as `cantus serve: error: invalid
    settings: …` with a sentence showing the JSON form, exit 1.
  - Upgrade step for T-0042's guide: an in-process test client keeps a loopback base URL and sets
    `Host` explicitly to test an `allowed_hosts` name; using that name as the base URL makes the
    request remote.

- Stage 5 coverage report (2026-12-11), from the tree of the commit that adds the implementation
  (after the stage-6 fixes). Full suite: 2318 passed, 3 skipped; `ruff`, `mypy cantus`, the dev-path
  check, `verify-project.py` and the docs build pass; `scripts/gen_docs_api.mjs` produces no
  difference. `reports/T-0038/mutations.txt` holds each mutation's diff, selection, control and every
  failing id (34 mutations, all detected), run on that tree.

  | Seam | Tests | Measured coverage | Acceptance criterion | Uncovered, and why |
  |---|---|---|---|---|
  | `Settings.allowed_hosts` | `tests/serve/test_host_check.py`, 27 settings cases | red first: missing field (the invalid-entry cases passed at first for the wrong reason, `extra="forbid"`, and were red once the field existed without its validator); zone identifiers and the Kelvin sign red at stage 6. M1 validator rejects `:` → 2 failed; M33 non-ASCII letters accepted → 1. `cantus/config.py` 100% lines | AC-06 (this field) | `allowed_origins`: T-0039 |
  | `cantus serve`: settings errors, loopback URL line | `tests/cli/test_serve_allowed_hosts.py` (17) | red first: `SettingsError` traceback on all three paths; no line for `0.0.0.0` / `::`; at stage 6, other spellings of the unspecified address and the line printed for an allowed bind address. M2 no entry validator → 1 failed; M31 → 3; M32 → 2. `cantus/cli.py` 97% lines in the full run (the uncovered lines predate this ticket) | AC-06 (TR-43), AC-02 (D7) | pydantic-settings at its declared floor (2.4) was not run; measured on 2.16.4 |
  | app: `Host` parsing and the local check | `tests/serve/test_host_check.py` (143 in all) | red first: TR-10, missing and repeated `Host`, 19 edge values (200 before the check); two zone-identifier values red at stage 6. Guard rows by mutation: M3 port compared → 1; M4 case-sensitive → 1; M5 no bracketed literals → 3; M6 only under `/tools/` → 17; M7 no `/channels/` exemption → 1; M8 only paths known at build → 1; M9 exemption on the raw path → 1; M10 opt-out skips the check → 1; M11a credential skips the local check → 1; M11b skipped when auth is attached → 3; M22 guard innermost → 1; M28 zone identifier accepted → 2. `cantus/serve/_guard.py` 100% lines, one partial branch that predates this ticket | AC-02, AC-04 (TR-27 for this check) | The full suite stayed green when the check went in: no existing test sent a foreign `Host` on a loopback connection outside `/channels/` |
  | app: `host` record, advice, placeholder escaping | same file, 11 record cases | red first: no record. M26 leading `<` not escaped → 3 failed | AC-04 | `origin` and media-type records: T-0039 |
  | app: WebSocket | same file, 5 cases | the two refusal cases passed when first run (slice 3's check already covers WebSocket scopes), so they are guard rows: M13 check only for `http` → 2 failed. M14 every guarded WebSocket refused → 2 failed proves the pass-through row | AC-02, AC-04 | a real server's handshake: stage 8 |
  | app: H2 (requests remote only by header) | same file (the H2 section and the stage-6 additions); `tests/legacy/test_host_guard_aliases.py` (4) | red first: opt-out cases (200), flag-opened routes and ungated paths (200 / 404), the two forms the route lookup cannot see, the WebSocket case, the overridden dependency, the unset secret, `allowed_hosts` after build; at stage 6, a WebSocket route listing `require_auth` and `allowed_hosts` assigned after construction. Mutations: M15 check before the gate → 1; M16 every by-header request checked → 1; M17 lookup on the raw path → 1; M18 unmatched counts as gated → 2; M19 lookup skips routes without dependencies → 1; M20 lookup writes `scope["route"]` → 1; M21 by-address requests checked → 1; M23 override ignored → 1; M24 empty secret accepted → 1; M25 `allowed_hosts` from current settings → 1; M27 credential not consulted → 7; M29 lookup exempts WebSocket routes → 1; M30 `serve()` does not recheck the list → 4. M12 refusal after routing → 3 (legacy alias rows). `cantus/serve/security.py` 100% lines | AC-01 (reading, D9), AC-04 | fastapi versions other than 0.166.0; what `ssh -R`, `socat` or Codespaces send as `Host` |
  | docs | `tests/docs/test_serve_host_statements.py` (13) | red first: 13 stale quotes present; green after the rewrite. The parity check and the page runner pass | AC-12 (this ticket's part) | the wording itself is a P row, judged at stage 6 (`reports/T-0038/stage6.md`) |

- Stage 6 (2026-12-11): findings and dispositions in
  `.proj.specs/0002-serve-hardening/reports/T-0038/stage6.md`. Contract surface changed by the fixes:
  an `allowed_hosts` entry or a `Host` literal with a zone identifier (`%`) is refused; `serve()`
  checks `allowed_hosts` again and raises `ValueError` for a value assigned after construction that is
  not a list of valid entries; `cantus serve` prints the loopback URL line for every spelling of the
  unspecified address and not when that address is an `allowed_hosts` entry; rule 1 of D9 applies to
  HTTP requests only. The acceptance criterion's `serve.md:109` and `:299` are stage 4's line
  numbers: the sentences are now at `:109` and `:320` of `docs/site/protocols/serve.md`.
