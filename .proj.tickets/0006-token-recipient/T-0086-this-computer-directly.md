---
id: T-0086
title: A server on this computer is asked directly, and localhost means 127.0.0.1 first
epic: 0006-token-recipient
status: todo
blocked_by: [T-0085]
---

## Context

A proxy gets the token of a server on the same computer (K2, J1), and with `localhost` a program on `[::1]` gets it (K3, J2). `requirement.md`, D1 to D3 and Q4.

Read `.proj.specs/0006-token-recipient/ticket-rules.md` first; the numbers of readings below are its section 2.

## Deliverable

`cantus tui --url http://127.0.0.1:8765` and `http://localhost:8765` reach the student's own server, past every proxy, also when a proxy setting is broken. With `localhost` a program that waits on `[::1]` gets nothing, also while the server restarts.

## Acceptance criteria

- AC-01 (TR-01 to TR-04, TR-77). The client goes on working without the `serve` extra.
- AC-02 (TR-05 to TR-19).
- AC-16 (TR-75): the test on Windows, in the job `leaving` of the install workflow. The workflow changes, so stage 7 looks at it.
- Readings 1 to 4 and 18.
- The pages: no `NO_PROXY` for `cantus tui` and a server on this computer, from 0.7.3 on, in every file that `ticket-rules.md` lists. What the pages say about `curl` stays (TR-71).

## Review findings carried

C2-1, V2-1, K2-1 (one P1), R2-9, C2-2, C2-3, C2-12, C2-13 (TLS name, query), K2-3, K2-8, R2-11, V2-9, V2-10, V2-16, R2-1 (P1).

## Stage 8

`k2-*` and `k3-*`, and those of T-0085, in the three environments. Windows is stage 5 only, and the record says so.

## 給使用者（zh-TW）

server 在你自己的電腦上時，`cantus tui` 直接連線，不再經過 proxy，所以不必再設定 `NO_PROXY`。網址寫 `localhost` 時，先連 `127.0.0.1`；只有那裡一直拒絕連線，才會試 `[::1]`。

代價：server 如果中途改成只聽 `[::1]`，要重新開啟 TUI，或把網址寫成 `http://[::1]:8765`。

你在 2026-12-29 確認了兩點：自己的區網 IP 當成別台電腦，以及連上過 `127.0.0.1` 之後不再試 `[::1]`。還有一點要等你回答：從未連上、只是等到逾時，也算在內嗎？

## Comments

- Q3 and Q4 are confirmed by the user (`ticket-rules.md`, section 1). Waits for the answer to reading 1, if the specs pull request is merged without them.
- A trap: a socket that was reset does not know its peer any more (`ticket-rules.md`, section 3).
- TR-06 on Windows: the time of a refused connection was never measured. Over 4 s it goes back to the user.
