---
id: T-0039
title: Cross-site browser calls are refused (Origin check, JSON-only Tool calls)
epic: 0002-serve-hardening
status: todo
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
