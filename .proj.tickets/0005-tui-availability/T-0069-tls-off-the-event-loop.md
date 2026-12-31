---
id: T-0069
title: TLS work runs off the event loop, so that no key exchange holds the keyboard
epic: 0005-tui-availability
status: done
blocked_by: [T-0052, T-0053]
---

## Context

Chain J13 of the close-out (`review/chain-analysis.md`): an `https` server, or an `https://` proxy, can ask for a costly key exchange. OpenSSL works on it for 0.8 s in
the event loop in which the TUI handles its keys, and since T-0052 each request has a connection of its own, so the keys are late about half of the time.
Shared rules: `.proj.specs/0005-tui-availability/ticket-rules.md`. This ticket has no spec and no stage 3 (decision below). Release 0.7.2 waits for it.

## Deliverable

OpenSSL works for `cantus tui` in a thread. The keys work whatever a TLS server or proxy asks for, and no server that `main` reaches with usual answers is lost by it. Reading an answer costs less, and lets the keys in between two reads.

## Acceptance criteria

- **A1.** Every call into OpenSSL for a connection (handshake, reading, writing) runs in a thread and not on the event loop: to a server, to an `https://` proxy, and to a server behind a proxy.
- **A2.** With a server or an `https://` proxy that asks for the costly key exchange, a key takes at most 1 s in a real terminal, and the data is shown.
- **A3.** `q` and a crash while OpenSSL is at work: status 0 and 1, the terminal as before, nothing from the interpreter, on Linux, macOS and Windows, with Python 3.10, the oldest that is supported, and 3.13. (On Windows what the interpreter prints is not seen, see Comments.)
- **A4.** At most one call of a client goes on after it was given up. Until it ends, a request that needs TLS waits for it, until 1 s after it was given up, and then fails with a text of its own; after that requests work again, also after a plain cancellation of the task.
- **A5.** As before: the SSL context that is used and its settings, `SSL_CERT_FILE`, `SSL_CERT_DIR`, the check of the certificate and of the host name, the refusal of HTTP/2, the deadline, cancelling, closing, the error texts, exceptions without secrets, one client in one event loop after the other.
- **A6.** While an answer is read, the event loop has a turn after each read; and the check of the framing looks at each byte a fixed number of times, with the same verdicts as before.
- **A7.** CHANGELOG, guide, both TUI pages and the records of the close-out say what is true after this change.

## Conditions, size, and what stays

The records of the close-out point here for J13 and decision G.

- **Who:** whoever is at the other end of a TLS connection of the TUI: with an `https://` URL, or with an `https://` proxy that the environment or the system names, also for an `http://` URL.
- **Size before,** event loop held, `main` at `19ae3c0`, Python 3.13 and 3.10 (`probes/lag.txt`): the costly key exchange 47 to 57 %, up to 1.7 s at a time; the costly chain of certificates (decision G), which needs a certificate authority that the computer trusts, 53 and 52 %.
- **After:** 0 % for each of them, at most 0.013 s at a time (stage 6; with the final wheel at most 0.034 s, `stage8/lag.txt`).
- **What stays:** the other end can keep one processor core busy and leave the dashboard without data. When the work that a given-up request left goes on for more than a second, requests fail until it is done, and Health can say `down`. The keys and `q` work.

## Stage 8

See the test plan.

## 給使用者（zh-TW）

現在，惡意的 `https` server 或 `https://` proxy 可以要求一種很花時間的加密交換，讓 `cantus tui` 大約一半的時間對按鍵沒有反應。

做完後，加密的計算會移到另一個執行緒，畫面和按鍵不用等它。`q` 隨時可以離開。沒有 server 會因此連不上。

仍有的限制：使用 `https://` 時，對方還是能讓一個 CPU 核心很忙，資料也可能一直顯示不出來。

## Comments

- 2026-12-27, **decisions of the user,** in the coordinating session. 「J13 照建議開票，在 0.7.2 之前修好」 opened this ticket: no spec and no stage 3, the coordinating session settles the test plan, the user keeps the merge. A first version, which took the
  costly key exchange out of the client's offer, was given up before it was pushed. Question: 「T-0069 要照建議重做，讓 0.7.2 等它嗎？」 Answer: 「照建議重做 T-0069，0.7.2 等它」. What stays possible after this change is put to the user with the result.
- 2026-12-27, **the test plan is settled by the coordinating session** at `e29ef2d`; the user has not read it.
- 2026-12-27, **trial of the exit** (pull request 126, `2127ab6`): Linux, macOS and Windows, Python 3.10 and 3.13 each, 36 runs, OpenSSL at work in the thread at the end of every one (OpenSSL 3.5, and 1.1.1 with 3.10 on macOS and Windows): `q` status 0, a crash status 1, terminal as before,
  no message of the interpreter. On Windows what is printed is not seen, only the status, the console's modes and what `faulthandler` catches. The run before it failed on Windows in the test's own set-up, before the program had started.
- **Contract items** (ticket-rules, section 2), against 0.7.1; in the guide and the CHANGELOG, but for the text of a system without threads:
  - The TLS of `cantus tui` and of `IntrospectionClient` is worked on in daemon threads, one call at a time for a client. One that was given up can go on after `aclose()`; it does not keep Python from ending.
  - `FetchResult.error` can be `ConnectError: the last TLS connection is still being worked on`, when a call that was given up more than a second ago still goes on. Not a constant. If the system has no thread left: `ConnectError: can't start new thread`. Other errors have the texts they had.
- **Stage 5 coverage report**

  | Seam | Tests | Measured coverage | Acceptance criterion | Uncovered, and why |
  |---|---|---|---|---|
  | `IntrospectionClient` over TLS, rows 1 to 8 | `tests/tui/test_client_tls.py` (32), `test_no_secret.py` (18 new) | 98 % of `_tls.py`, lines and branches; 17 mutations caught | A1, A4, A5 | `timeout` of `start_tls`, which this client never sets |
  | `cantus tui` in a console, rows 9 and 10 | `tests/tui/test_leaving.py`, in CI on three systems | one mutation caught | A3 | what is printed on Windows |
  | `Framing`, `look_at_what_it_reads`, rows 11 to 13 | `tests/tui/test_framing.py` (26); there before: `test_client_answers.py` | 100 % of `_framing.py`; 4 mutations caught | A6 | - |
  | both pages, row 14 | `tests/docs/test_tui_page.py` | red before the pages | A7 | the prose, row 15, is judged in the reviews |
  | keys in a real terminal | the harness, stage 8 | the TLS scenarios fail on `2e2979f` | A2 | - |

  22 mutations and four controls: `reports/T-0069/mutations.txt`. Red on `main`: `red-green.txt`. Full suite, Python 3.13, macOS, in parts, at `87e3ad2`: 5028 passed, 4 skipped.
- Stage 6: `reports/T-0069/stage6.md`. Stage 7: `review/security-T-0069.md`, nothing of medium severity or above. No finding is open.
- **Stage 8** (`reports/T-0069/stage8/README.md`), the wheel of `a65ba75` in tmux on one Mac: with the costly key exchange, from a server and from an `https://` proxy, the data is shown and a key takes at most 0.06 s; before, up to 0.79 s. All default scenarios pass on 3.13; on 3.10 with httpx 0.27.0 one fails as before this ticket.
  `keys.py` with `r`: one press of 120 on the new build just over 1 s, in the first run; in turn with the old build no difference.
- **Costs that are accepted,** to be named when the merge is asked for:
  - 0.6 to 1.0 ms more for each `https` request with a small answer (2 or 3 for each refresh, every 2 s). It grows with the number of calls into OpenSSL, because each has a thread. The coordinating session measured about 3.5 to 5 ms of processor time more
    for a refresh over `https`, 0.2 to 0.3 % of a core. Nothing for `http`.
  - While a hostile `https` server or proxy is asked, one processor core is busy and data can be missing; the keys work.
  - A private method of anyio is overridden. If a later 4.x stops calling it, TLS is back on the event loop without a word to users; our tests fail.
  - OpenSSL may still be at work when the program ends: seen 215 times on three systems, always clean; it cannot be ruled out that one ends badly. (2026-12-29: two did, on Linux; T-0080.)
- 2026-12-27, the user on the first version's limit and its ban on renegotiation: 「都照建議，繼續做」. Both went with that version.
- 2026-12-27, after the coordinating session's own check of `21d72a3` (the product held; its record is not in the repository): five tests more, for the lock, two clients, a call that ends after its event loop, and a reset in the handshake; four mutations more; two paths more in the workflow; texts. No change of `cantus/`.
  - **A3 at stage 8** (`stage8/leaving.txt`): the installed wheel of `a65ba75`, outside the checkout, on macOS with Python 3.13 and 3.10, 20 runs with `q` and with a crash, OpenSSL at work at the end of each: clean. On Linux and Windows A3 is shown by a stage-5 test in CI that runs the checkout, not by stage 8 (ADR-0018).
- 2026-12-27, **what stays over `https://` was put to the user with the result,** in the coordinating session, which relayed it (added here with T-0070). They were told that with an `https` URL or proxy the other side can still keep one processor core busy and leave the screen without data, that the keys and `q` work,
  and that approving pull request 126 accepts this in place of what they had accepted as G. Question: 「要核准以 squash 合入 PR 127（`f86f3ed`）和 PR 126（`c3f2730`）嗎？」 Answer: 「核准合入兩個 PR」.
