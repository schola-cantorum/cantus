---
id: T-0052
title: Every request has one deadline, and a timeout says so
epic: 0005-tui-availability
status: processing
blocked_by: [T-0051]
---

## Context

User story 2 and AC-01, AC-02: today's timeout applies to each read, so a server that keeps sending one
byte holds a request for ever, and a slow server is reported as unreachable. Shared rules:
`.proj.specs/0005-tui-availability/ticket-rules.md`.

## Deliverable

Each request ends within its deadline, and Health and the Inspector say "timed out" for a server that was
reached but too slow, and "unreachable" for one that never was.

## Acceptance criteria

- AC-01 (TR-01 to TR-05, TR-69, TR-70) and AC-02 (TR-06 to TR-08, TR-68).
- The timed-out part of AC-05 and AC-06 (TR-19, TR-21). `TIMED_OUT` is exported (C2-13).
- TR-54: cancelling a call closes its connection. Closing the client with a request in flight ends within
  1 s, over TLS too (C2-15).
- **Behind a proxy** (R2-3): more than 100 requests that were cancelled or timed out during `CONNECT` or the
  handshake do not stop the next one from succeeding, and the proxy sees their connections close.
  Checked at stage 4: replacing the HTTP client after an unfinished request closes them.
- Late answers with status 401, 404 (trace) and 500 are `TIMED_OUT`, not "no trace" (C2-5).
- A name lookup that hangs ends by T + 1 s as not connected; a name that does not resolve is unreachable
  (C2-6). The deadline runs from the call, connecting included (K2-11).
- `timeout` of `True` or a string raises `ValueError` too; the client's tests also pass once on httpx 0.27,
  the lowest version the extra allows (C2-17).
- TR-84: the `tui` extra declares every third-party module `cantus/tui/` imports: `rich`, which is missing
  today (V2-3, K2-1, C2-12), and anyio if it is imported.
- The TUI page and its mirror: the timed-out line and what to do, 5 s per request (TR-57, TR-58); the
  `unreachable` and `down` rows (TR-59, C2-14); that the Inspector's "no recorded steps" can also mean that
  the connection broke (R2-7).

## Review findings carried

R2-3, V2-3, K2-1 (P1); C2-5, C2-6, C2-12, C2-13 (part), C2-14 (part), C2-15 (part), C2-17 (part), K2-11,
R2-7 (P2).

## Stage 8

`control`, `real-server` (TR-67). A dripping server during an automatic poll shows the timed-out text; the
keys while a key's own request waits are T-0049's.

## 給使用者（zh-TW）

現在的逾時是「每次讀取」各算 5 秒，server 只要一直慢慢送就永遠不會逾時，而且畫面會說成「連不上」。做完後每個請求
總共 5 秒，連上了但太慢會顯示「timed out」，沒連上才顯示「unreachable」。也修好經過 proxy 時取消的請求會占住連線、
最後全部連不上的問題，並補上 `tui` extra 漏掉的 `rich`。

## Comments
