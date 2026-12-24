---
id: T-0053
title: Answers have a size limit, and oversized or compressed ones say so
epic: 0005-tui-availability
status: todo
blocked_by: [T-0052]
---

## Context

User story 3 and AC-03, AC-04: 292 kB of gzip is accepted as a 300 MB body today, and nothing limits a plain
one. Shared rules: `.proj.specs/0005-tui-availability/ticket-rules.md`.

## Deliverable

No answer makes the client hold more than 1 MiB of body; Health and the Inspector say "too large" or
"compressed", and no answer the server can send ends the app.

## Acceptance criteria

- AC-03 (TR-09 to TR-14, TR-71) and AC-04 (TR-15 to TR-18).
- AC-05 and AC-06 complete: all 49 pairs of TR-19, TR-20 without its notices, TR-21, TR-72. `TOO_LARGE` and
  `COMPRESSED` are exported (C2-13).
- **Redirects** (R2-1): a 3xx whose `Location` is `about:blank`, or a relative path near 65,536 characters,
  is a failed answer with its status, for all three requests. It neither ends the app nor reads as an
  invalid run id.
- An answer that breaks the HTTP protocol after the connection was made (no HTTP at all, headers over the
  library's limit, a close before the headers, a proxy's 407 or 502 to `CONNECT`) is unreachable; an
  endless run of `100 Continue` is `TIMED_OUT` (C2-7).
- Refusing cookies also skips parsing them: 80 kB of `Set-Cookie2` costs less than 20 ms (R2-5). TR-71 needs
  twelve normal answers, and a control with a default client that does send `Cookie` (V2-15).
- The limit counts body bytes; chunk framing and `1xx` answers are bounded by the deadline only (R2-10).
- The contract list says that a 400, 401 or 403 that is compressed or too large no longer shows its status
  and `detail`, which narrows AC-10 of epic 0002 (K2-5).
- The TUI page and its mirror: the two lines and what to do, 1 MiB per answer, and that a larger server
  cannot be shown (TR-57, TR-58, TR-60).

## Review findings carried

R2-1, V2-1 (part) (P1); C2-7, C2-13 (part), V2-15, K2-5, R2-5, R2-10 (P2).

## Stage 8

TR-64 (`gzip`, `toolarge`) and TR-63's `chunks` and `informational`, with the texts of ticket-rules section 3, and `control`.

## 給使用者（zh-TW）

每個回應最多收 1 MiB，也不接受壓縮（很小的壓縮檔可以膨脹成好幾百 MB）。超過或被壓縮時，Health 和 Inspector 會直接
說明原因。也修好一個現有的問題：server 只要回一個位址異常的轉址，就能讓整個 TUI 當掉。代價是超過 1 MiB 的正常
server 也無法顯示，頁面會寫清楚。

## Comments

- 2026-12-23, from the independent verification of T-0052 and its fourth delta review; each was run, and 0.7.1 does the same:
  - `Location: http://xn--a/` raises `idna.core.InvalidCodepoint`, which is no `httpx.InvalidURL`, out of all three calls;
    `Location: mailto:x` makes `workflow()` report a valid id as `invalid run id`.
  - A damaged TLS record after the handshake raises a bare `ssl.SSLError`, which is no `httpx.HTTPError`, and ends the TUI.
  - Decompressing and parsing run after the last byte, outside the deadline: 175 kB of gzip sent at 4.8 s gave a call of 6 s and a loop that
    stood still for 1.2 s, during which a cancellation was lost. The tests need a row for the time that parsing takes.
- 2026-12-23, from T-0042's runs in a pty (`b95ddbb` and 0.7.0; raw output local, in `.scratch/t0042/tui-availability/` of the worktree `recursing-ellis-ddeba6`).
  - These redirects end the TUI: `about:blank`, `mailto:x`, a relative path of 65,531 characters, `http://xn--a/`, and `//xn--a/`. The last two raise
    `idna.IDNAError` (or its subclass), a `UnicodeError` and no `httpx.InvalidURL`: catch that kind too. `//xn--a/` also shows the API key, see T-0054.
  - A damaged TLS record after the handshake ends the TUI.
  - 357 kB of gzip that unpack to 105 MB of JSON: `q` takes 1.5 to 1.9 s.
  - For T-0049: with a slow answer `q` took 30 s, without an upper limit, and pressing Ctrl+C twice does not end the TUI either.
