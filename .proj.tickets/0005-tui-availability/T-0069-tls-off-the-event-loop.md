---
id: T-0069
title: TLS work runs off the event loop, so that no key exchange holds the keyboard
epic: 0005-tui-availability
status: processing
blocked_by: [T-0052, T-0053]
---

## Context

Chain J13 of the close-out (`review/chain-analysis.md`): an `https` server, or an `https://` proxy, can ask for a costly key exchange. OpenSSL works on it for 0.8 s in
the event loop in which the TUI handles its keys, and since T-0052 each request has a connection of its own, so the keys are late about half of the time.
Shared rules: `.proj.specs/0005-tui-availability/ticket-rules.md`. This ticket has no spec and no stage 3 (decision below). Release 0.7.2 waits for it.

## Deliverable

OpenSSL works for `cantus tui` in a thread. The keys work whatever a TLS server or proxy asks for, and no server is lost by it. Reading an answer costs less, and lets the keys in between two reads.

## Acceptance criteria

- **A1.** Every call into OpenSSL for a connection (handshake, reading, writing) runs in a thread and not on the event loop: to a server, to an `https://` proxy, and to a server behind a proxy.
- **A2.** With a server or an `https://` proxy that asks for the costly key exchange, a key takes at most 1 s in a real terminal, and the data is shown.
- **A3.** `q` and a crash while OpenSSL is at work: status 0 and 1, the terminal as before, nothing from the interpreter, on Linux, macOS and Windows, with the oldest and the newest Python that is tested.
- **A4.** At most one call of a client goes on after it was given up. Until it ends, a later request that needs TLS fails after 1 s with a text of its own; after that requests work again, also after a plain cancellation of the task.
- **A5.** As before: the SSL context that is used and its settings, `SSL_CERT_FILE`, `SSL_CERT_DIR`, the check of the certificate and of the host name, the refusal of HTTP/2, the deadline, cancelling, closing, the error texts, exceptions without secrets, one client in one event loop after the other.
- **A6.** While an answer is read, the event loop has a turn after each read; and the check of the framing looks at each byte a fixed number of times, with the same verdicts as before.
- **A7.** CHANGELOG, guide, both TUI pages and the records of the close-out say what is true after this change.

## Stage 8

See the test plan.

## 給使用者（zh-TW）

現在，惡意的 `https` server 或 `https://` proxy 可以要求一種很花時間的加密交換，讓 `cantus tui` 大約一半的時間對按鍵沒有反應。

做完後，加密的計算會移到另一個執行緒，畫面和按鍵不用等它。`q` 隨時可以離開。沒有 server 會因此連不上。

仍有的限制：使用 `https://` 時，對方還是能讓一個 CPU 核心很忙，資料也可能一直顯示不出來。

## Comments

- 2026-12-27, **decisions of the user,** in the coordinating session. 「J13 照建議開票，在 0.7.2 之前修好」 opened this ticket: no spec and no stage 3, the coordinating session settles the test plan, the user keeps the merge. A first version, which took the
  costly key exchange out of the client's offer, was given up before it was pushed. Question: 「T-0069 要照建議重做，讓 0.7.2 等它嗎？」 Answer: 「照建議重做 T-0069，0.7.2 等它」. What stays possible after this change is put to the user with the result.
