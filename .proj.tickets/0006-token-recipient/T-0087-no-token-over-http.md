---
id: T-0087
title: A token does not go over http:// to another computer unless a flag allows it
epic: 0006-token-recipient
status: processing
blocked_by: [T-0085, T-0086]
---

## Context

A token goes to any `http://` address, in clear, and to wherever the name leads (J3). A wrong `auth_mode` sends no token, and a login in the URL replaces the bearer token, both without a word (T-0077). `requirement.md`, D4, D5, D11, D12; ADR-0020.

Read `.proj.specs/0006-token-recipient/ticket-rules.md` first; the numbers of readings below are its section 2.

## Deliverable

Who types `http://` for `https://` reads one line that says what to do, before anything is sent. A teacher who accepts the risk adds one flag:

```bash
cantus tui --url http://192.168.1.20:8765 --auth-mode bearer --allow-token-over-http
```

An unknown `auth_mode` and a login beside a bearer token are errors that name the mistake.

## Acceptance criteria

- AC-03 (TR-20, TR-25, TR-26), AC-04 (TR-21 to TR-24, TR-27, TR-28, TR-60, TR-69).
- AC-11 (TR-61), AC-12 (TR-62), AC-13 (TR-63, TR-65), AC-17 (TR-66 to TR-68).
- Readings 5 (the text of PLAIN), 17 and 21 (the text of LOGIN, also in the harness).
- The pages: the flag with the command above, the lines PLAIN, LOGIN and SCHEME with their causes.

## Review findings carried

C2-7, V2-18, R2-7, R2-1 (P1).

## Stage 8

`j3-*`, `j6-*` and `t77-*`, and those of the tickets before, in the three environments. The cases about another computer run in the container only.

## 給使用者（zh-TW）

有 token 時，`cantus tui` 不再把它經由 `http://` 送到另一台電腦，而是用一行說明原因和做法，然後結束。

**老師在區網用 `http://` 看課堂 server 時，升級後要加一個旗標：**

`cantus tui --url http://192.168.1.20:8765 --auth-mode bearer --allow-token-over-http`

加了旗標，同一個網路上的人仍可能看到 token。沒有 token、使用 `https://`，或 server 在自己的電腦上，都不受影響。

另外兩種錯誤會有明確訊息：驗證模式打錯，以及網址裡的帳號密碼與 bearer token 並用。

## Comments

- The user on class networks, 2026-12-29: 「A 有可能，但可以不要」. The refusal stays as specified (`ticket-rules.md`, section 1).
- T-0080 changes `cantus/cli.py` too, in other functions.
- Moved here by stage 7 of T-0086: C-02, `ws://localhost` with a token (`review/security-T-0086.md`).
