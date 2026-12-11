---
id: T-0038
title: Local requests must name the server by a loopback host name (DNS rebinding)
epic: 0002-serve-hardening
status: done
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

stage 5 補充（2026-12-10 你核准），以及 stage 6、7 後的調整（2026-12-11 你核准）：

- `Host: 0.0.0.0` 會被拒絕（除非你自己把它放進 `allowed_hosts`）；`cantus serve` 綁 `0.0.0.0` 或 `::` 時會多印一行，告訴你本機該開哪個網址（該位址已在 `allowed_hosts` 時不印）。
- 遠端請求只有從「真正的遠端 IP」進來時才不檢查 Host。其餘的遠端請求（只因轉送標頭才算遠端，或連線位址是名稱、Unix socket 路徑、`0.0.0.0` 這類）照樣檢查，除非 app 建立時有開 auth，而且請求帶了正確的憑證，或它要去的 HTTP 路由自己掛了 `require_auth`（H2，stage 7 SEC-3）。這對「經過會標記請求的 tunnel、不帶憑證打不需要憑證的路由」是 breaking：會拿到 400。
- `allowed_hosts` 的項目不能帶 zone identifier（`%eth0`）；建立 `Settings` 之後才指定的值，`serve()` 會再驗證一次，不合法就丟 `ValueError`。
- `CANTUS_SERVE_ALLOWED_HOSTS` 寫成不是 JSON 的值時，`cantus serve` 會印 `cantus serve: error:` 並附上正確寫法，不再丟 traceback（TR-43）。
- 拒絕紀錄附一句建議；真實標頭值開頭的 `<` 會寫成 `\x3c`，不換行空白也會被跳脫，不會被誤認成 `<missing>`。
- 已知且接受的殘留風險：token 很弱時，網頁可以把請求標成經過中繼來線上猜 token（stage 7 SEC-1，交給 epic 收尾的 chain analysis）；從這台機器其他 IP 位址進來的請求不檢查 Host（AC-01）。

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

- Stage 5 coverage report (2026-12-11), measured on the tree of the commit that adds the stage-8
  records (the commit after `4e86a9a`; it changes tests, page wording and docstrings, no behaviour).
  Full suite: 2346 passed, 3 skipped (205 of them in this ticket's four test files: 169, 19, 4 and
  13); `ruff`, `mypy cantus`, the dev-path check, `verify-project.py` and the
  docs build pass; `scripts/gen_docs_api.mjs` produces no difference.
  `reports/T-0038/mutations.txt` holds each of the 43 mutations (M1 to M42, with M11a and M11b) with
  its diff, selection, passing control and every failing id, all run on that tree; the failure counts
  below are copied from it.

  | Seam | Tests | Measured coverage | Acceptance criterion | Uncovered, and why |
  |---|---|---|---|---|
  | `Settings.allowed_hosts` | `tests/serve/test_host_check.py` (169 in all), the settings cases at the top and under "stage-6 additions" | red first: missing field (the invalid-entry cases passed at first for the wrong reason, `extra="forbid"`, and were red once the field existed without its validator); zone identifiers, the Kelvin sign and values assigned after construction were red at stage 6. M1 → 2 failed; M33 → 1; M34 → 2; M30 → 5; M35 → 1; M40 → 1. `cantus/config.py` 100% lines | AC-06 (this field) | `allowed_origins`: T-0039 |
  | `cantus serve`: settings errors, loopback URL line | `tests/cli/test_serve_allowed_hosts.py` (19) | red first: `SettingsError` traceback on all three paths; no line for `0.0.0.0` / `::`; later, other spellings of the unspecified address, an allowed bind address, an IPv4-mapped literal. M2 → 1; M31 → 3; M32 → 2; M39 → 1. `cantus/cli.py` 98% lines (the uncovered lines predate this ticket) | AC-06 (TR-43), AC-02 (D7) | pydantic-settings at its declared floor (2.4) was not run; measured on 2.16.4 |
  | app: `Host` parsing and the local check | `tests/serve/test_host_check.py` | red first: TR-10, missing and repeated `Host`, the edge values (200 before the check); zone identifiers red at stage 6. Guard rows by mutation: M3 → 1; M4 → 1; M5 → 3; M6 → 17; M7 → 1; M8 → 1; M9 → 1; M10 → 1; M11a → 1; M11b → 3; M22 → 1; M28 → 2. `cantus/serve/_guard.py` 100% lines, one partial branch that predates this ticket | AC-02, AC-04 (TR-27 for this check) | The full suite stayed green when the check went in, and again when stage 7 widened it to odd connection addresses: no existing test depended on either |
  | app: `host` record, advice, placeholder escaping | same file | red first: no record; a no-break space before a forged placeholder red at stage 7. M26 → 3; M38 → 1 | AC-04 | `origin` and media-type records: T-0039. Cutting the value to 201 characters before escaping it (stage 7, SEC-8) changes no output, so no test or mutation can tell it apart |
  | app: WebSocket | same file | the two refusal cases passed when first run (slice 3's check already covers WebSocket scopes), so they are guard rows: M13 → 2. M14 → 2 proves the pass-through row; M29 → 1 the WebSocket route that lists `require_auth` | AC-02, AC-04 | a real server's handshake: stage 8 |
  | app: remote requests that keep the `Host` check (H2, D9, SEC-3) | same file; `tests/legacy/test_host_guard_aliases.py` (4) | red first: opt-out cases (200), flag-opened routes and ungated paths (200 / 404), the two forms the route lookup cannot see, the WebSocket case, the overridden dependency, the unset secret, `allowed_hosts` after build; at stage 7, six odd connection addresses and a route whose matcher raises (a seventh address, `::ffff:0.0.0.0`, and the loopback-with-header cases were added after the delta reviews and passed when written). M15 → 1; M16 → 1; M17 → 1; M18 → 2; M19 → 1; M20 → 1; M21 → 1; M23 → 1; M24 → 1; M25 → 1; M27 → 7; M36 → 14; M37 → 1; M41 → 1 (which advice sentence a record carries); M42 → 2 (IPv6 and IPv4-mapped loopback addresses with a forwarding header); M12 → 3 (legacy alias rows). `cantus/serve/security.py` 100% lines | AC-01 (readings: D9, SEC-3), AC-04 | fastapi versions other than 0.166.0; what `ssh -R`, `socat` or Codespaces send as `Host`; ASGI servers other than uvicorn. The line that judges an IPv4-mapped connection address by its IPv4 address has no mutation: on the Pythons measured `ipaddress` gives the same answer without it |
  | docs | `tests/docs/test_serve_host_statements.py` (13) | red first: 13 stale quotes present; green after the rewrite. The parity check and the page runner pass | AC-12 (this ticket's part) | the wording itself is a P row, judged at stage 6 (`reports/T-0038/stage6.md`) |

- Stage 6 and 7 (2026-12-11): findings and dispositions in
  `.proj.specs/0002-serve-hardening/reports/T-0038/stage6.md` (both axes and the delta review); the
  security report is `.proj.specs/0002-serve-hardening/review/security-T-0038.md` (no finding at the
  report threshold). The user approved the dispositions and these changes to the contract on
  2026-12-11:
  - an `allowed_hosts` entry or a `Host` literal with a zone identifier (`%`) is refused;
  - `serve()` checks `allowed_hosts` again, before any warning, and raises `ValueError` naming
    `allowed_hosts` for a value assigned after construction that is not a list of valid entries;
  - `cantus serve` prints the loopback URL line for every spelling of the unspecified address, not
    for an IPv4-mapped literal, and not when that address is an `allowed_hosts` entry;
  - D9's rule 1 applies to HTTP requests only; both rules apply only to an app built with auth on;
  - **SEC-3 (reading of AC-01):** only a request whose connection address is an IP literal that is
    neither loopback nor unspecified skips the `Host` check. A remote request with any other
    connection address (a name such as `testserver`, a Unix-socket path, `0.0.0.0`, a malformed value)
    is treated like one remote only by header. Breaking, when the `Host` is not allowed, on
    credential-free routes of an app built with auth on and on every route under the opt-out: for
    in-process test clients on a non-IP base URL (the default `testserver`), and for a server on a
    Unix socket behind a reverse proxy that passes the public `Host` along. An IPv4-mapped address
    is judged by its IPv4 address;
  - refusal records also escape white space other than the ASCII space (U+00A0 is written
    `\u00a0`): an addition to D2;
  - a route whose matcher raises during the guard's lookup counts as demanding no credential.
  - Accepted, with the user's decision (SEC-1): with auth on, a page that marks its requests as
    relayed can try tokens against a route that lists `require_auth` (401 or 200). Not worse than
    v0.7.0; the pages ask for a long random token; it is an input to the epic's chain analysis.
  The acceptance criterion's `serve.md:109` and `:299` are stage 4's line numbers: the sentences are
  now at `:109` and `:330` of `docs/site/protocols/serve.md`.

- Stage 8 (2026-12-11), on the ticket build of commit `4e86a9a` (wheel sha256 `c801a6d6…e77a38`,
  fresh environment, Python 3.13.11, uvicorn 0.56.0 on h11, macOS). Scripts and outputs:
  `.proj.specs/0002-serve-hardening/reports/T-0038/stage8/` (its README names each file). The rows
  were first run on the build of `77e6a51` with the same results and run again after `4e86a9a`
  changed `cantus/serve/_guard.py`. The commit that adds this record changes only docstrings in
  `cantus/serve/_guard.py` (line wrapping and one summary line), so no check was run again for it;
  its other changes (tests, page wording) had no further delta review.

  | Row | Surface verified | Result |
  |---|---|---|
  | TR-71 (AC-14, second half) | a real `cantus serve` process on defaults, `curl` | `Host: attacker.example:<port>` with a JSON body: 400 `{"detail":"Host not allowed"}`, the Tool's `calls.txt` absent, a `refused host` record on stderr; the default `Host`: 200. Baseline v0.7.0 (PyPI): the forged `Host` gets 200 and the Tool runs |
  | D7, real process | the same process | `Host: 0.0.0.0:<port>`: 400; `Host: localhost:1`: 200 |
  | TR-12 on the real surface | the same process, a raw-socket client | no `Host`, two different, two identical: each `400 Invalid HTTP request received.` from uvicorn's HTTP layer (h11), before the app; no Tool call. The guard's own answer for these is covered in-process only |
  | C2-10-b, H8 | a script-built app under uvicorn, `curl` sending the upgrade headers | foreign `Host`: HTTP 400 with the JSON body and a `refused host: WEBSOCKET` record; default `Host`: 101; a `websockets` client with the default `Host` connects and reads `hello` |
  | R2-F16, D7 (browser) | a real browser (the Claude desktop app's built-in pane, Chromium 156) against `cantus serve` bound to `127.0.0.1` | `http://0.0.0.0:<port>/docs`: served with status 400, body `{"detail":"Host not allowed"}`, records for `/docs` and `/favicon.ico` with `host="0.0.0.0:<port>"`; `http://127.0.0.1:<port>/docs`: Swagger UI loads |
  | H2, D9 | a real cloudflared quick tunnel (2026.6.0) in front of `cantus serve`; the service refused three requests before a tunnel came up | opt-out server: `POST /tools/add` 400 with a record naming `cf-connecting-ip,x-forwarded-for,x-forwarded-proto` and the relay advice; with the tunnel host in `CANTUS_SERVE_ALLOWED_HOSTS`: 200. `--auth-mode bearer`, no `allowed_hosts`: `POST /tools/add` 401 without a token and 200 with it; `GET /openapi.json` 400 without a token and 200 with it |

  Corrected record: the first WebSocket run was vacuous (the `websockets` client sent a second `Host`
  header; uvicorn answered the duplicate before the app). It is kept as `local.vacuous-1.txt`; the row
  above is the rerun with `curl`.

  Not verified: browsers other than Chromium; the `cantus serve` line for an unspecified bind on a
  real process (the harness binds loopback only; the line is covered in-process); a second LAN
  machine, Colab, Codespaces; ASGI servers other than uvicorn; uvicorn with httptools.

- Stage 9 (2026-12-11). PR #88. Its first CI run failed only in `pip-audit (main)` and
  `pip-audit (openhands)`, on four advisories published that week against orjson 3.13.0, a transitive
  dependency this ticket does not touch; that became T-0045 (PR #89, merged as `2ac3c73`). `main` was
  then merged into this branch (`d77e94b`, no conflict, nothing under `cantus/`, `tests/` or `docs/`
  changed by the merge), and all ten checks passed at that head: pytest on 3.10, 3.11 and 3.12,
  ruff + mypy, the three pip-audit groups, the dev-path check, the collaboration-structure check and
  the docs build. Locally at the same head: 2346 passed, 3 skipped. The user approved merging this
  PR once its checks were green. The commit that adds this record changes the ticket only.

