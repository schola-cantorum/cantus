---
id: T-0052
title: Every request has one deadline, and a timeout says so
epic: 0005-tui-availability
status: done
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

- 2026-12-22: test plan with the challenger's objections, and the measurements behind the design:
  `.proj.specs/0005-tui-availability/reports/T-0052/`. The main session adopted it under the user's delegation of that day.
- **AC-01 is read as "also for a second request".** Its "on a reused connection too" (TR-69) has no case any more, because
  no connection is reused.
- Contract items for T-0057 (ticket-rules, section 2):
  - `TIMED_OUT` (`"timed out"`) is exported from `cantus.tui.client`: the `error` of a request that had been sent and had no
    whole answer at its deadline. It was `ReadTimeout: …`. An `http://` URL behind an HTTP proxy counts as sent once the proxy took it. `status` is None even when a status had arrived, so a late 404 for
    a trace is an error, not "no trace".
  - `IntrospectionClient(timeout=)` is the time for a whole request, connecting included, instead of for each read. Anything
    but a finite int or float above 0 raises `ValueError`; `None` and `httpx.Timeout` worked before.
  - A request that was not connected by the deadline has an `error` that starts with `ConnectTimeout: `, also when a proxy does not
    answer `CONNECT` (that was `ReadTimeout: …`). A refused connection or an unknown name stays `ConnectError: …`.
  - Every request has a connection of its own; none is kept alive, and cookies are not kept. So each request looks the name up again: when
    name lookup fails or hangs while the TUI runs, a healthy server shows as `unreachable`, where 0.7.1 went on over its open connection
    (C-6 of the security review, accepted). The token and the proxy
    settings (variables, and on Windows and macOS the system's) are read at every request, no longer once. A proxy setting that
    becomes unusable gives `ConnectError: the proxy settings cannot be used`.
  - After `aclose()` a request gives `FetchResult(ok=False, error="client closed")` instead of raising `RuntimeError`; one that is
    under way ends the same way.
  - `snapshot()`, `health()` and `workflow()` raise `UnicodeEncodeError` when the token in the environment has become one that is not
    ASCII since the client was made. `cantus tui` cannot get there, because its environment does not change.
  - Health: `{path} timed out`; `— down (server unreachable)` only when both requests were unreachable: not connected,
    or the connection broke. `update_health(reachable=False)` means that now. The Inspector shows `timed out`.
  - The `tui` extra declares `rich>=14.2`, `anyio>=4.16,<5` and `httpcore>=1.0.9,<2`. All three were installed before; the bounds
    of anyio and httpcore are new, and an environment that holds anyio below 4.16 has to upgrade it. `dev` declares `cryptography`.
- 2026-12-22, stage 5 coverage report, on the final files.

  | Seam | Tests | Measured coverage | Acceptance criterion | Uncovered, and why |
  |---|---|---|---|---|
  | `IntrospectionClient` against loopback servers, rows 1 to 15 | 58 tests in `tests/tui/test_client_deadline.py`, about 40 s, and one in `test_app.py`; R rows red first on the code before their step | `client.py` 99 % of lines and branches in the full suite of `8e19ffc`. 29 mutations, named with their result in `reports/T-0052/mutations.txt`, each caught by its row; "no task of its own" is caught on Python 3.10 only, as expected | AC-01, AC-02, AC-13 (TR-54), R2-3, C2-5, C2-6, C2-15, K2-11 | a real proxy product; Windows |
  | the same on Python 3.10 with httpx 0.27.0 | by hand, with `test_client.py`: 109 passed (last lines of `mutations.txt`) | - | C2-17 | - |
  | panes through the pilot, rows 16 and 17 | 10 cases in `tests/tui/test_failed_answers.py`, red first | `app.py` 93 %, `widgets.py` 100 % | AC-05, AC-06 (timed out) | the uncovered lines of `app.py` are Protocol stubs and pause paths, not touched here |
  | `tui` extra and exports, row 18 | two tests in `tests/tui/test_tui_extra.py` (red: `rich`), one test in `test_client.py` | - | TR-84, C2-13 | the extra's test needs Python 3.11 (`tomllib`) |
  | pages, rows 19 and 20 | 2 cases in `tests/docs/test_tui_page.py`, red first; the prose was judged at stage 6 | - | TR-57 to TR-60 | - |
  | full suite | 3046 passed, 3 skipped (Python 3.13), on `fab80ee` | - | - | - |

- Stage 6: `reports/T-0052/stage6.md`, with the delta reviews of the fixes. Stage 7: `review/security-T-0052.md`; one finding, C-1,
  introduced here and fixed here.
- **Stage 8**, on a wheel built from `fab80ee`, with the harness of T-0051 (`reports/T-0052/stage8/`): `control`, `real-server`
  (TR-67), `quit-poll` and the new `poll-slow` pass. On the baseline `e4d6957` `poll-slow` fails, because `/introspection timed out` is
  not there. Not verified on other terminals or systems.
- **For T-0054:** building the HTTP client now happens at every request, not only at start, so a crash there has frames with the
  headers at any time. A token that ends in a newline is copied into `FetchResult.error` (`LocalProtocolError: …`), as in 0.7.1.
- **Merged on 2026-12-24** as `86157c8`, by squash, https://github.com/schola-cantorum/cantus/pull/100, head `bd94bf1`. The two trees differ, because `main` had taken in #116 (records of the 0.7.1 release) in between; `cantus/` and `tests/` are the same. The user: 「核准合入 #100，…」, as T-0049's Comments quote it. Added at the epic's close-out, 2026-12-27, from GitHub.
- 2026-12-27, **the user accepts** the reading of AC-01 and TR-69: "a reused connection" is "a second request". The user's words at the close-out: 「其餘未決的也都照建議接受」 (decision F).
