---
id: T-0086
title: A server on this computer is asked directly, and localhost means 127.0.0.1 first
epic: 0006-token-recipient
status: done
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

你在 2026-12-29 確認了三點：自己的區網 IP 當成別台電腦；連上過 `127.0.0.1` 之後不再試 `[::1]`；等到逾時也算在內。

## Comments

- Q3, Q4 and reading 1 are confirmed by the user (`ticket-rules.md`, section 1).
- A trap: a socket that was reset does not know its peer any more (`ticket-rules.md`, section 3).
- TR-06 on Windows: a refusal takes 2.0 s, measured on 2026-12-29 (`reports/T-0086/probes/runners.txt`). Over 4 s it goes back to the user.
- **AC-16, added on 2026-12-30 by T-0089:** the slowest of the ten requests of TR-06 on Windows took 2.047 s on Python 3.10 and 2.031 s on 3.13 in the pull request's CI (run 52494537828, head `9b94175`), and 2.018 s and 2.016 s on this ticket's product before the pull request was opened (`3776a5c`, `probes/runners.txt`). The limit is 4 s. 0.7.2 needs 0.02 s there, because it asks `[::1]` first.
- **Contract list** (for T-0089):
  1. A server on this computer, `localhost` or a loopback address, is asked directly. No proxy setting is asked for, the system's neither, so a broken one stops nothing. (Item 6 of section 4.)
  2. A proxy that somebody uses on purpose for this computer is passed over; no option brings it back. `ssh -L` in place of `ssh -D`.
  3. `localhost` is `127.0.0.1`, and `[::1]` only while every attempt of this client there was refused. A connection, any other failure and a deadline there end the way to `[::1]` for this client. No name is looked up. (Item 7.)
  4. A server on `[::1]` beside another program on `127.0.0.1` needs `http://[::1]:…`; one that moves to `[::1]` needs a new client.
  5. On Windows, with `localhost` only: a refusal takes 2 s. A server on `[::1]` only: about 2 s for each request (0.7.2: 0.02 s). No server: about 4 s (0.7.2: 2.3 s), about 8 s for a refresh. A `timeout` under 2 s never reaches `[::1]`. And **Windows refuses also when a server listens but its queue is full** (measured, `reports/T-0086/probes/runners.txt`; Linux gives no answer and macOS a reset): with `localhost`, a client that has never been connected then goes to `[::1]`. To name to the user with the risk of item 3.
  6. A request that is on its way to `[::1]` when another of the same client is not refused at `127.0.0.1` (it is connected, fails in another way or meets its deadline) ends in `ConnectError: 127.0.0.1 did not refuse another request, so [::1] gets nothing more`.
  7. A token and an `http` or `https` URL without a host: `ConnectError: the URL has no host`; no proxy gets a `CONNECT`.
  8. `localhost.`, `127.1`, `0x7f.0.0.1`, `[::1%lo0]`, the own address in the network and `0.0.0.0` count as another computer: as in 0.7.2, proxies included.
- **Stage 5 coverage report** (final):

  | Seam | Tests | Measured coverage | Acceptance criterion | Uncovered, and why |
  |---|---|---|---|---|
  | `IntrospectionClient` against listeners on `127.0.0.1` and `[::1]`, rows 1 to 3, 5 to 18, 21 | `tests/tui/test_which_server.py` (94) | `client.py` 91 % with the four other files on connections; the lines left are texts of exceptions and the closing, which the rest of `tests/tui` runs; 29 mutations | AC-01, AC-02 | - |
  | the rule for this computer, rows 18, 19 | `tests/tui/test_this_machine.py` (22) | 3 mutations | AC-01 (TR-77) | - |
  | another computer, row 4 | the moved tests of 0.7.2 | 2 mutations | AC-01 (TR-04) | - |
  | the pages, row 22 | `tests/docs/test_tui_page.py` (47) | 3 mutations, one of them for each kind of sentence | AC-10 | the prose was judged in the reviews |
  | the test of T-0085, row 24 | `test_token_kept.py` | 1 mutation | - | - |
  | Windows, row 20 | the job `leaving` | red on `2580608`: 60 of 83; with this ticket every test passes there | AC-16 | - |

  All tests, macOS, Python 3.13, in three parts, on `9c2e31c`, with `main` up to T-0093 in it: 5835 passed, 12 skipped. 38 mutations, 35 controls: `reports/T-0086/mutations.txt`.
- **To name when the merge is asked for:**
  1. Windows, `localhost` only: a refresh takes about 8 s when no server runs (0.7.2: about 4.5 s; with `http://127.0.0.1:8765` about 4 s). With a server on `[::1]` only, each request takes 2 s longer, about 4 s for a refresh.
  2. **New since the plan:** Windows refuses also when a server listens but is too busy. A TUI with `localhost` that has never been connected can then send the token to a program on `[::1]`. 0.7.2 asks `[::1]` first at any time.
  3. A proxy that somebody uses on purpose for this computer is passed over.
  4. A server that moves to `[::1]` needs a new start of the TUI.
  5. 16 tests of 0.7.2 name another computer now. The fixes had three reviews.
