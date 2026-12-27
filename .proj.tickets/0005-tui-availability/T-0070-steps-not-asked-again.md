---
id: T-0070
title: Steps of a finished run that were too large or late are not asked for again at every refresh
epic: 0005-tui-availability
status: done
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
- **A2.** `Enter`, or selecting the run anew, asks once more. `Enter` works where the text stands, in the Inspector, and on the run in the Sessions list. While the asking pauses only because the server gives no list, `Enter` in the Inspector does nothing: the text there names no key, and the next list brings the asking back.
- **A3.** The Inspector says that the steps are not asked for again; after `timed out` also which key asks. While it asks again it says `(loading…)`. Steps that stay on the screen (A4) stay without a remark.
- **A4.** Steps of an ended run that are on the screen stay there when a later request for them is late.
- **A5.** As before: a run that is still going, also one whose request was late just before it ended; every other error; usual runs.
- **A6.** With three dashboards on such a run, another client of `cantus serve` waits no longer than with a small run once the first requests are over, for a name of 50 MB and for one of 200 MB, whose request times out.
- **A7.** CHANGELOG, guide, both TUI pages, the records of T-0074 and the closing of the epic say what is true after this change (the list is in the test plan).

## What stays

Not for this ticket, and named to the user:

- The first request of each dashboard, also after a restart of the TUI or of the server, one more when the run was still going at the first, and each `Enter`. The size is in the test plan.
- A caller who makes many different large runs. The list holds 100. Once it is full each new call, an ordinary one of somebody else too, pushes out the oldest, which is the row where the cursor is at the start; so each dashboard asks once for each large run, one after the other, and the caller need not be there.
- A caller who holds the server just when the steps of somebody else's finished run are asked for the first time: they stay away until somebody presses `Enter`, where they came by themselves before. The Inspector says so.
- An answer that is refused for another reason, such as one that a proxy compressed or replaced by its own `502`, or that breaks off: it is asked for again at every refresh, as today.
- Dashboards of 0.7.1, or of any client that asks by itself.

Only a limit in `cantus serve` for what it keeps of a call bounds these. That is an input for epic 0003 (async core).

## Criteria of the epic that read differently now

By ticket-rules, section 1. The frozen spec stays as it is; these hold with this exception, which the user decided with this ticket:

- **AC-09, TR-33, TR-35** (each refresh asks for the steps once, also when `/introspection` failed): not after an answer that was too large or late, as A1 says.
- **AC-10** (`Enter` on the run that is shown keeps what is there until the answer comes): the text that the asking has stopped gives way to `(loading…)`; steps stay.
- **AC-06, TR-21** (the texts `timed out` and `response too large`): for a run that has ended the line goes on after them.

## Stage 8

See the test plan.

## 給使用者（zh-TW）

現在，如果有人呼叫 Tool 時用了非常大的參數名稱，每個正在看那個 run 的 `cantus tui` 每 2 秒就會重新要一次它的步驟，讓 `cantus serve` 對所有人變慢。

做完後，已經結束的 run，步驟太大或逾時沒收到時，`cantus tui` 不會再自動重新要，畫面會寫明這件事，按 `Enter` 或重新選那個 run 才會再要一次。還在執行的 run、其他錯誤和一般的 run 都和以前一樣。

仍有的限制：每個 dashboard 第一次要的那一次還是會讓 server 變慢。要完全避免，得在 `cantus serve` 設上限，留給 epic 0003。

## Comments

- 2026-12-27, **decision of the user,** in the coordinating session. Question: 「「超大紀錄拖慢 server」這個問題，要照建議開票，並在 0.7.2 之前修好嗎？」 Answer: 「照建議開票」. The user was told afterwards, the same day, that the scope also covers a request that times out, and that such a run then needs `Enter`; no question was put then, the approval of the test plan covers it. **That there is no spec and no stage 3 was set by the coordinating session in its brief** and never put to the user; it is asked together with the merge. The test plan and the merge need the user's own approval.
- 2026-12-27, **the user agrees to that.** The coordinating session asked 「要核准以 squash 合入 PR 128（`2eed262`），並同意這三點嗎？」; the three were: the first request can still slow the server; T-0069 and T-0070 had no spec and no stage 3; the TUI now uses `Enter`. Answer: 「核准合入，三點都同意」. In this ticket's session the user also wrote 「核准並同意」. (Added by T-0075.)
- 2026-12-27, **the test plan is approved by the user** at `03823b6`, relayed by the coordinating session: 「核准，開始實作」. The question and what was shown are in the plan.
- **Contract items** (ticket-rules, section 2), against 0.7.1; in the CHANGELOG and the guide (C5, A4, P4):
  - After `timed out` or `response too large` the app does not call `workflow()` again at a refresh, for a run that has ended or while `snapshot()` fails.
  - `InspectorPane.show_run()` gets two new texts in `problem`. `FetchResult.error` is unchanged.
  - `CantusTUI` binds `enter`; it acts only in the Inspector while the asking has stopped.
- **Stage 5 coverage report** (final; the provisional one came after the first reviews, see `stage6.md`, S4)

  | Seam | Tests | Measured coverage | Acceptance criterion | Uncovered, and why |
  |---|---|---|---|---|
  | `CantusTUI` with a held client, rows 1 to 12 | `tests/tui/test_not_asked_again.py` (97) | every line and branch of `app.py` that this ticket changed; 33 mutations caught | A1 to A5 | - |
  | the same, not in the plan: a pane that fails to draw, answers without steps or that failed with steps, a row that says `running` again | the same file (16 of the 97) | nine of the 33 mutations | A3, A4 | - |
  | both pages, row 13 | `tests/docs/test_tui_page.py` (4 new) | red with the pages of `6a686bc` | A7 | the prose, row 14, is judged in the reviews |
  | another client of a real `cantus serve` | `probes/watched.py`, stage 8 | 0 % after the first requests, on 3.13 and 3.10; most of the time on `main` | A6 | - |

  34 lines in `reports/T-0070/mutations.txt`: 33 mutations and the control, on `3d1028b`, the last commit that touches `cantus/`. Red before green: `red-green.txt`.
  Full suite, Python 3.13, macOS, in seven parts, at `1cc8ff2`: 5178 passed, 10 skipped, 2 failed: `test_version_sentences.py` looked for a sentence of both pages by its old first words; corrected, and it passes.
  Python 3.10 with httpx 0.27.0: the new tests, those of the Inspector and of the background work, and the page: 399 passed, 65 skipped (eager tasks need 3.12).
- Stage 6: `reports/T-0070/stage6.md`, with five reviews of what changed after it. Stage 7: `review/security-T-0070.md`, nothing of medium severity or above. No finding is open.
- **Stage 8** (`reports/T-0070/stage8/README.md`), the wheel of `3d1028b` in tmux on one Mac: with three dashboards on a run of 50 or 200 MB another client waits 0 % once the first requests are over; on `main` most of the time. All default scenarios pass on 3.13; on 3.10 one fails as before this ticket.
- **Costs that are accepted,** to be named when the merge is asked for:
  - The first request of each dashboard: others wait in the meantime, and how long depends on the machine and what else it does. With 50 MB about 0.6 to 1 s for each dashboard. With 200 MB and three dashboards 10 to 19 s in all, and 15 to 30 s, the call itself included, when they were open before it; that is 3.5 to 6 s for each. (The lower ends are in `stage8/watched.txt`; the upper ones are readings of the coordinating session on the same Mac under load, not in the repository.) It comes once more when the run had not ended in the list yet, and at each `Enter`. For 30 dashboards that makes 20 to 30 s and 100 to 180 s by calculation, a lower estimate: nobody ran it.
  - The steps of a usual finished run that are asked for the first time while the server is held for more than 5 s stay away until `Enter`. Somebody who may run Tools can cause that on purpose (S-3).
  - Up to 100 large runs in the list are asked for one after the other (S-4). Answers that a proxy compresses, cuts off or refuses are asked for at every refresh, as before (S-2).
  - A server that adds steps to a run it calls ended shows the old ones until `Enter`.
