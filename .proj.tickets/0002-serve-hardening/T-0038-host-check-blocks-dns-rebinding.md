---
id: T-0038
title: Local requests must name the server by a loopback host name (DNS rebinding)
epic: 0002-serve-hardening
status: processing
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
