---
id: T-0054
title: No crash prints the token, and a failure exits with a failing status
epic: 0005-tui-availability
status: todo
blocked_by: [T-0052, T-0042]
---

## Context

User story 7 and AC-14: Textual prints local variables when the app crashes, and the HTTP library's frames
hold the auth header. Two ways to see it today: a token with a non-ASCII character, and
`ALL_PROXY=socks5://…` without the package it needs. Both end with exit status 0. This corrects C8 of
T-0041's security review. T-0042 is a blocker because it changes the CLI module, which this ticket also
changes. Shared rules: `.proj.specs/0005-tui-availability/ticket-rules.md`.

## Deliverable

Whatever makes `cantus tui` fail, the token is not on the screen and the exit status is 1; a token that
cannot be sent gets one clear line instead of a traceback.

## Acceptance criteria

- TR-56, TR-82, TR-83 and traceability 2.4. AC-14 is complete with TR-55 of T-0049.
- **Building the client** is one more point at which a crash must not show the token: a SOCKS proxy without
  its package, and a proxy scheme that is not supported (C2-1, R2-2).
- Each of the points of TR-56 has a control that does print the token, or the row says why there is none
  (V2-14). The search for a token uses its printable part, so that an escaped newline does not hide it
  (V2-13).
- The token is checked only for the auth mode in use, and not when a client is injected (C2-11). A leading
  space is accepted for `bearer`, where it can be sent; every token that cannot be sent is refused (K2-9).
- `main()` returns 1 for `tui` as its docstring says, instead of letting `SystemExit` out (K2-2). `run_tui`
  behaves as in traceability 2.4.
- A user name and password in `--url` are masked wherever the client shows its URL (R2-6).
- The TUI page and its mirror show the new message and the exit status (C2-14).
- If T-0049 landed first, TR-56 and TR-83 cover crashes from its background work too; if not, T-0049 runs them
  again as guards.

## Review findings carried

C2-1, R2-2 (P1); C2-11, C2-14 (part), V2-13, V2-14, K2-2, K2-9, R2-6 (P2).

## Stage 8

`bad-token` (TR-85), and a new scenario: a real crash through `ALL_PROXY=socks5://…` with a valid token shows no
token and ends with status 1. `control`.

## 給使用者（zh-TW）

現在 `cantus tui` 當掉時可能把你的 token 印在畫面上，結束狀態還是 0（代表成功）。例如 token 誤貼了中文，或設了 SOCKS
proxy 但少裝套件。做完後，無法使用的 token 會顯示一行清楚的說明；不論怎麼當掉都不會印出 token，結束狀態是 1。要等
T-0042 先完成，因為兩張票會改同一個檔案。

## Comments
