---
id: T-0053
title: Answers have a size limit, and oversized or compressed ones say so
epic: 0005-tui-availability
status: done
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
- All of these are rows of the test plan now.
- 2026-12-23: test plan with the challenger's objections and the measurements behind the design: `.proj.specs/0005-tui-availability/reports/T-0053/test-plan.md`. The
  session adopted it under the user's delegation; the user has not read it.
- **Readings.** The spec says that errors are "not caught more widely than in 0.7.1". This ticket catches `ssl.SSLError` too, because its deliverable is that no answer ends
  the app. (A server that picks HTTP/2 is refused by this client itself.) TR-20 is done here without its notices, which are T-0056's.
- Contract items for T-0057 (ticket-rules, section 2):
  - `TOO_LARGE` (`"response too large"`) and `COMPRESSED` (`"compressed response"`) are exported from `cantus.tui.client`: the `error` of an answer with more than
    1,048,576 bytes of body, and of one with a `Content-Encoding` other than `identity`; `status` is the answer's. They come before the status: a 404 for a trace
    is then an error, not "no trace", and **a 400, 401 or 403 no longer shows its status and `detail`** (narrows AC-10 of epic 0002).
  - The limit counts bytes of the body. Chunk framing and `1xx` answers are bounded by the deadline only.
  - A server whose roll-up has more than 1 MiB can no longer be shown.
  - Every request asks for `Accept-Encoding: identity`. A server or tunnel that compresses all the same is refused, where 0.7.1 unpacked the answer.
  - Every redirect gives `HTTP 3xx` with its status. Before, an odd `Location` raised `httpx.InvalidURL` or `idna.IDNAError` out of the client, gave
    `invalid run id` for a trace, or `RemoteProtocolError: …` without a status.
  - A TLS error after the handshake gives `SSLError: …` without a status, and Health says `unreachable`; before, it raised `ssl.SSLError`.
  - An answer with 100 or more whitespace characters in a row in its headers, in the line in front of a chunk or in a trailer, or with a line in front of a chunk of more than 4096 bytes, gives `RemoteProtocolError: …` without a status. In a body they are normal. The same for a status line of more than 4096 bytes, for a header with more than 4096 spaces and tabs, and for more than 4096 lines of headers: on macOS such answers make the process keep hundreds of MB. With an httpcore whose connections the check cannot follow, every request gives `LocalProtocolError: the answer could not be checked`.
  - A TLS server that picks another protocol than HTTP/1.1 gives `RemoteProtocolError: …`; before, it raised `ModuleNotFoundError`, or spoke HTTP/2 when `h2` was installed.
  - The message of a library in `error` has 500 characters at most.
  - Health: `{path} sent a response that is too large`, `{path} sent a compressed response`; the Inspector: `response too large`, `compressed response`.
- **The h11 freeze.** h11 0.16.0, the newest release, reads such lines in quadratic time. The repair is public but not merged: https://github.com/python-hyper/h11/pull/233 (opened
  2026-12-20; read on 2026-12-23). Its change of `header_field` covers headers and trailers, its change of `chunk_header` the lines of chunks: both shapes found here. The client's check runs before
  h11 reads. When a release has the repair and the `tui` extra can ask for it, the limits on spaces in a row can go; **not the whole of `cantus/tui/_framing.py`:** the memory that long lines take is another matter, which that
  repair does not touch (read, not run). `cantus serve` reads requests with h11 as well; the coordinating session
  measured it, and it is not in this epic.
- **For T-0054:** a SOCKS proxy that closes early, or answers with something else, still ends the TUI with `socksio.ProtocolError`. It needs the package `socksio`, which no extra of
  cantus installs.
- 2026-12-23, stage 5 coverage report, on the final files.

  | Seam | Tests | Measured coverage | Acceptance criterion | Uncovered, and why |
  |---|---|---|---|---|
  | `IntrospectionClient` against loopback servers, rows 1 to 13 and 21 to 26 | 167 cases in `tests/tui/test_client_answers.py`; R rows red first | `client.py` 99 %, `_framing.py` 100 % of lines and branches in `tests/tui`. 82 mutations, `reports/T-0053/mutations.txt`, each caught | AC-03, AC-04, TR-09 to TR-18, TR-71, R2-1, R2-5, C2-7 | a real proxy product; Windows; the case behind a SOCKS proxy needs `socksio`, which CI does not install: run by hand, passed. **Row 24's memory: the evidence is from one Mac (Python 3.10 and 3.13); CI, on Linux, skips it** |
  | the same on Python 3.10 with httpx 0.27.0 | by hand, with `test_failed_answers.py`: 207 passed, 1 skipped | - | C2-17 | - |
  | panes through the pilot, rows 14 to 17 | 49 pairs, every status, the last good data: `tests/tui/test_failed_answers.py` | `app.py` 95 %, `widgets.py` 98 % | AC-05, AC-06, TR-19 to TR-21, TR-72 | TR-20's notices are T-0056's |
  | exports, row 18; pages, rows 19 and 20 | `test_client_answers.py`, `tests/docs/test_tui_page.py`, red first; the prose was judged at stage 6 | - | C2-13, AC-15 | - |
  | full suite | 3231 passed, 4 skipped (Python 3.13, macOS), on `e5b73a0`; after it one test changed. The first CI run failed in row 13 on 3.10 and 3.11: a garbage collection of the suite's own objects, repaired in the test | - | - | - |

- Stage 6: `reports/T-0053/stage6.md`, with the outside check of the pull request and the reviews of each repair. Stage 7: `review/security-T-0053.md`; its finding S7-1, the freeze through h11, is fixed here.
- **Stage 8**, on a wheel built from `e5b73a0` (`reports/T-0053/stage8/`): `control`, `gzip`, `toolarge`, `chunks`, `informational`, `real-server`, `poll-slow`, `quit-poll`,
  `redirect`, `spaces` and `chunk-spaces` pass; the slowest key took 0.51 s, in `chunks`. On the baseline `e4d6957` seven of them fail: `redirect` ends the TUI and shows the
  key, and `spaces` leaves it deaf to `q`. Not verified on other terminals or systems.
- 2026-12-24, **`main` with T-0052 and T-0056 merged in** (`52111d1`, by hand against T-0052's tip, because `main` has it squashed). 3783 passed, 4 skipped; 82 of 82 mutations of this ticket and 48 of 48 of T-0056; Python 3.10 and `socksio` runs pass.
  - Stage 8 on its wheel (`stage8/merged-build.txt`): 21 of 22 scenarios pass. **`wide-permissions` failed: one press took 1.41 s,** while other programs of this session ran. Compared in turns, on a machine without them, five runs each: 0.41 to 0.46 s with this
    ticket, 0.41 to 0.63 s without. With a busy machine both go over 1 s, up to 1.72 s with this ticket and 1.78 s without (`stage8/wide-permissions-compared.txt`). So it is T-0056's known dependence on load, not this ticket; T-0049 has to show the 1 s on a quiet machine.
  - The three limits together, against the installed TUI: an answer of exactly 1 MiB, sent at once or over 4.3 s, is drawn with `2089 hidden`; over 6 s Health says `timed out`.
  - One fresh `harness-reviewer` (`claude-opus-5-6`) on the merge: no P0, no P1, six P2: sentences of the pages about 0.7.1, a missing case, a blank line, this record; fixed, but one repeated case that does no harm.
- **Merged on 2026-12-24** as `3d33b75`, by squash, https://github.com/schola-cantorum/cantus/pull/110; same tree as its head `5340198`. The user, in two sessions, as their local notes have it: 「都核准」, to 「要照這個順序進行，並核准合入 #110 和 #117 嗎？」, and 「核准合併 #110」. Added at the epic's close-out, 2026-12-27, from GitHub and those notes.
- 2026-12-27, **the user accepts** that this ticket catches `ssl.SSLError`, which the spec does not ("Readings" above). Asked with four others at the close-out of the epic: Question: 「Epic 0005 的八項收尾決定都照建議嗎？」, below a table of the eight with a recommendation, a reason and what happens without a decision. Answer: 「都照建議」 (2026-12-27, in the close-out's session). The row said only 「五件由 session 決定、沒單獨問過使用者的事（列在報告）」; this item was named in the evidence report alone.
- 2026-12-27, **the user accepts** until v0.8.0 that on Python 3.10.0 to 3.10.6 one number of 1 MiB holds the TUI for about 10 s (S7-6). The user's words at the close-out: 「其餘未決的也都照建議接受」 (decision E).
