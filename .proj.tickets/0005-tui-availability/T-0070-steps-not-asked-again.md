---
id: T-0070
title: Steps of a finished run that were too large or late are not asked for again at every refresh
epic: 0005-tui-availability
status: review
blocked_by: [T-0053, T-0055, T-0069]
---

## Context

Chain J16 of the close-out (`review/chain-analysis.md`): every refresh asks again for the steps of the run under the cursor, and `cantus serve` builds the whole answer each time. One call with a very large argument name so slows the
server for everybody, for as long as dashboards watch that run. The TUI refuses the answer, or gives it up after 5 seconds, and asks for it again.
Shared rules: `.proj.specs/0005-tui-availability/ticket-rules.md`. This ticket has no spec and no stage 3 (decision below). It is the last one of the epic; release 0.7.2 waits for it.

## Deliverable

When the steps of a run that has ended were too large or came too late, `cantus tui` leaves them alone until the user asks for them, and says so.

## Acceptance criteria

- **A1.** After `response too large` or `timed out` for the steps of a run that had ended when the TUI asked, no refresh asks for them again, neither the automatic one nor `r`. While the server gives no list either, so that the row may be old, that holds for a run of any status.
- **A2.** `Enter`, or selecting the run anew, asks once more. `Enter` works where the text stands, in the Inspector, and on the run in the Sessions list.
- **A3.** The Inspector says that the steps are not asked for again; after `timed out` also which key asks. While it asks again it says `(loading…)`. Steps that stay on the screen (A4) stay without a remark.
- **A4.** Steps of an ended run that are on the screen stay there when a later request for them is late.
- **A5.** As before: a run that is still going, also one whose request was late just before it ended; every other error; usual runs.
- **A6.** With three dashboards on such a run, another client of `cantus serve` waits no longer than with a small run once the first requests are over, for a name of 50 MB and for one of 200 MB, whose request times out.
- **A7.** CHANGELOG, guide, both TUI pages, the records of T-0074 and the closing of the epic say what is true after this change (the list is in the test plan).

## What stays

Not for this ticket, and named to the user:

- The first request of each dashboard, also after a restart of the TUI or of the server, one more when the run was still going at the first, and each `Enter`. The size is in the test plan.
- A caller who makes many different large runs.
- An answer that is refused for another reason, such as one that a proxy compressed, or that breaks off: it is asked for again at every refresh, as today.
- Dashboards of 0.7.1, or of any client that asks by itself.

Only a limit in `cantus serve` for what it keeps of a call bounds these. That is an input for epic 0003 (async core).

## Stage 8

See the test plan.

## 給使用者（zh-TW）

現在，如果有人呼叫 Tool 時用了非常大的參數名稱，每個正在看那個 run 的 `cantus tui` 每 2 秒就會重新要一次它的步驟，讓 `cantus serve` 對所有人變慢。

做完後，已經結束的 run，步驟太大或逾時沒收到時，`cantus tui` 不會再自動重新要，畫面會寫明這件事，按 `Enter` 或重新選那個 run 才會再要一次。還在執行的 run、其他錯誤和一般的 run 都和以前一樣。

仍有的限制：每個 dashboard 第一次要的那一次還是會讓 server 變慢。要完全避免，得在 `cantus serve` 設上限，留給 epic 0003。

## Comments

- 2026-12-27, **decision of the user,** in the coordinating session. Question: 「「超大紀錄拖慢 server」這個問題，要照建議開票，並在 0.7.2 之前修好嗎？」 Answer: 「照建議開票」. The user was told afterwards, the same day, that the scope also covers a request that times out, and that such a run then needs `Enter`; no question was put then, the approval of the test plan covers it. No spec and no stage 3; the test plan and the merge need the user's own approval.
- 2026-12-27, **the test plan is approved by the user** at `03823b6`, relayed by the coordinating session: 「核准，開始實作」. The question and what was shown are in the plan.
- **Contract items** (ticket-rules, section 2), against 0.7.1; to be completed when the ticket closes:
  - After `timed out` or `response too large` the app does not call `workflow()` again at a refresh, for a run that has ended or while `snapshot()` fails.
  - `InspectorPane.show_run()` gets two new texts in `problem`. `FetchResult.error` is unchanged.
  - `CantusTUI` binds `enter`; it acts only in the Inspector while the asking has stopped.
