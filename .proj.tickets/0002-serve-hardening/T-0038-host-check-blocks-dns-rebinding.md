---
id: T-0038
title: Local requests must name the server by a loopback host name (DNS rebinding)
epic: 0002-serve-hardening
status: todo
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
