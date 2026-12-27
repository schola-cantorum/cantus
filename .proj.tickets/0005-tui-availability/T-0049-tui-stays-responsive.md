---
id: T-0049
title: Keys keep working while requests run
epic: 0005-tui-availability
status: done
blocked_by: [T-0052]
---

## Context

User stories 1 and 6 and AC-07, AC-08, AC-13: startup, `r`, a cursor move and Enter wait for the server
inside the message handler, so no key works meanwhile, not even `q`. This id was announced for "time and
selection"; the breakdown moved the deadline (D2) to T-0052 and what the Inspector shows for a selection (D8,
most of D6) to T-0055. Shared rules: `.proj.specs/0005-tui-availability/ticket-rules.md`.

## Deliverable

Against a server of any speed, every key takes effect at once, `q` leaves cleanly, and an answer for a run
that is no longer selected is not drawn.

## Acceptance criteria

- AC-07 (TR-22 to TR-24, TR-73). `Down` after `r` is part of TR-23 (K2-8).
- AC-08 (TR-25 to TR-29, TR-74), with the number of ticks and the time watched fixed in the test plan
  (V2-16).
- AC-13 (TR-53; TR-54 is T-0052's) and TR-55.
- From AC-09: TR-33 and TR-34, so that a poll neither repeats nor restarts a slow trace. A rebuild posts no
  highlight event (C2-13).
- **The cancelling half of TR-42 and TR-43:** when the list becomes empty or the cursor's row has no usable
  id, the request in flight is cancelled and its answer is not drawn. Without it, this ticket would let a
  late answer overwrite a correct screen, which today's waiting poll cannot.
- An Inspector request that a subclass cancelled frees its slot: the next refresh, `r` or Enter asks again
  (C2-4, R2-9).
- `late-answer` passes only when the Inspector showed r1 and its trace, and never r0 afterwards (V2-2).
- The contract list also names: `run_test()` raises Textual's `WorkerFailed` around the original exception
  (K2-3); an injected client's calls are now cancelled (K2-4); `on_worker_state_changed` sees the app's
  workers (C2-13).
- Until T-0055 lands, the Inspector keeps the previous trace on screen until the new one arrives, as today.
- The TUI page and its mirror: `r` does nothing while a refresh runs; the shell prompt can wait for a name
  lookup after `q` (TR-58, TR-59).

- **M4's 1 s with the slowest answer known** (moved here from T-0056 by the user on 2026-12-23): four runs of `reports/T-0056/measure/keys.py`, with CPython
  3.13 on the machine that runs stage 8 and the wheel of this ticket's last commit: `poll` and `r`, each at 140x40 and at 80x24, 20 pairs of presses each.
  **Each run has to end with status 0:** no press over 1 s, of either key, and a quiet machine.
  - Status 1 (a press over 1 s, or one without an effect in 30 s) is a failure. It is not run again until it passes: the ticket is not done, and the promise goes back to the user.
  - Status 2 (the machine was not quiet, or no result) is run again, three times at most for each of the four; after that the user is asked. **A press over 1 s in
    such a run is reported to them too.** `r` without a refresh of its own is what this ticket wants while another runs; the script does not count such a press.
  - The output of every run is kept, also of those that do not count. The script, its data and this rule are not made easier.

## Review findings carried

V2-2 (P1); C2-4 (part), C2-13 (part), V2-16, K2-3, K2-4, K2-8, R2-9 (P2).

## Stage 8

AC-17 (TR-62): `startup`, `startup-health`, `refresh`, `highlight`, `select`. TR-65: `late-answer`. TR-66: the four
`quit-` scenarios on Python 3.13 and 3.10. `control`.

The four runs of `measure/keys.py` (above), with their output in this ticket's records.

## 給使用者（zh-TW）

現在只要 server 很慢，啟動時、按 `r`、移動游標或按 Enter 之後，所有按鍵都沒有反應，連 `q` 也不能離開。做完後等待都在
背景進行，按鍵隨時有作用，`q` 能乾淨離開，也不會再發生「選了新的 run，畫面卻跳回舊的」。「載入中」的顯示由另一張票
（T-0055）處理。

## Comments

- 2026-12-23, from the outside check of T-0056, confirmed by T-0056's session: **`r` and a digit 20 ms later takes over 1 s** within the limits of T-0056 (median 1.04 s, 20 of 25, on a quiet M1), because
  `action_refresh` awaits `_fetch()` in the message queue. In a worker the same answer gave no key over 1 s. T-0056 therefore does not claim M4's 1 s after `r`; **this ticket has to show it**, see the acceptance criteria, which have the rule. Figures: `reports/T-0056/measure/refresh-key.txt`.
  **The user agreed to this on 2026-12-23.** Asked: 「上限維持 50,000，「1 秒」改由 T-0049 達成，可以嗎？」 Answer: 「可以，維持 50,000」.
- 2026-12-24: test plan, third draft, `reports/T-0049/test-plan.md`, with the challenger's report and two probes. Settled by this session under the user's delegation (below) and agreed to by the coordinating session after two agents had built the second draft; the user has not read it.
  One question in it was the user's: an exception that an injected client raises while it is being cancelled, when the user leaves.
  **Decided by the user on 2026-12-24.** Asked: 「離開時，自製連線程式在取消中出錯，要照樣正常結束嗎？」 Answer: 「照樣正常結束」. It departs from AC-14 of the frozen spec, which stays as it is.
- **The delegation.** The coordinating session put a table to the user, who answered 「按照建議」, and to this session 「可以，之後也照表」 (2026-12-24). Until epic 0005 is complete this session pushes branches, opens pull requests, and settles the test plans of T-0049, T-0054, T-0055 and T-0057, each reviewed first by the
  coordinating session. The user keeps design choices such as the environment's proxy or a promise that users see, every departure from the spec, every merge, and releases. The user approved the merges of #100 (「核准合入 #100，…」) and #102 (「核准合入 #102」), which name the merges, not the test plans.
- TR-30, TR-31 and the request count of TR-32 are met here, although `ticket-rules.md` gives them to T-0055: the Deliverable and `late-answer` need them.
- Contract items for T-0057 (ticket-rules, section 2):
  - While the TUI waits for the server, every key works: at startup, after `r`, after a cursor move and after Enter. `r` does nothing while a refresh runs. The poll timer runs from the start.
  - `await app.action_refresh()` returns before the refresh is done, and so do the handlers of the Sessions table. An exception of the client no longer comes out of them: it ends the app with return code 1, and `run_test()` raises Textual's `WorkerFailed` with the original in `error` (K2-3).
  - The calls of an injected client are cancelled (K2-4): that for a trace when a run is selected, also the same run again with Enter, and when the selected run is gone or its row has no usable id; all of them when the app is left or crashes. Two calls can be under way at once, one of a refresh and one for a trace,
    beside calls that were cancelled and have not ended yet.
  - A call that has been cancelled may still answer: nothing is drawn or sent then. The app waits for it 0.5 s at most when it is left, and `aclose` can be called while it still runs. **A client that swallows every cancellation still holds `app.run()`.**
  - An answer for a trace is drawn only for the run under the cursor, with the values that its row has at that moment.
  - A rebuild of the Sessions table posts no `RowHighlighted` (C2-13). `on_worker_state_changed` of a subclass sees two more workers, and `app.workers.wait_for_complete()` waits for them; the names of their groups are not promised.
  - **What a call raises after the user has begun to leave is written to Textual's log, by the name of its class, and dropped: return code 0.** Everywhere else it ends the app with return code 1, also when a cursor move cancelled the call, and also when `q` or `exit()` comes after the crash (another return code than 0 and a result given to `exit()` are kept; of a message Textual shows only that there is one, behind the traceback). When the `repr` of the exception raises, `WorkerFailed.error` is a `RuntimeError` with the name of its class, and the exception is its `__cause__`.
    `aclose` is not a call in this sense: an exception from it comes out of `app.run()`, as before, and then takes the place of the traceback of a crash.
  - A return code other than 0 that the app has, from any crash or an earlier `exit()`, is not replaced by 0. "Leaving" begins with `q`, `ctrl+q` or `exit()`, or when the app is unmounted; a program that cancels `run_async()` itself has not left yet when the calls are cancelled.
  - **There is no pause before a request for a trace.** The spec accepts that; the reader has to be told. Holding `Down` for 5 s against a server that takes 6 s for a trace sent 150 requests, and the server worked on up to 150 at once, because it does not notice that they were cancelled; before, 2 were sent
    (measured by the coordinating session's reviewer). At a fast server nothing changes.
  - For subclasses that use private methods, a hint only: `_refresh_inspector` is gone, `_tick` is no coroutine, `_fetch` works only in a worker.
  - An injected client has to raise an `Exception`. With another `BaseException`, such as that of `pytest.fail` (not `SystemExit` or `KeyboardInterrupt`, which end the program, nor `CancelledError`, after which the next refresh asks again), the worker is gone without a word, and with it the refreshes.
  - The shipped client: an exception that it does not turn into a `FetchResult`, such as those of `socksio`, is not shown or logged when it meets the cancellation of its call.
- 2026-12-24, **stage 5 coverage report**, on the final files.

  | Seam | Tests | Measured | Acceptance criterion | Uncovered, and why |
  |---|---|---|---|---|
  | `CantusTUI` through the pilot with a client that the test holds, rows 1 to 16 | `tests/tui/test_background.py`, 155 cases; the rebuild's events in the same file | with three older files of `tests/tui`: every line of `app.py`, 97 % with branches. 53 mutations, `reports/T-0049/mutations.txt`, each caught | AC-07, AC-08, AC-13, TR-22 to TR-31, TR-33, TR-34, TR-42, TR-43, TR-53, TR-55, TR-73, TR-74, TR-76, C2-4, R2-9, C2-13 | a name lookup that hangs after `q`; Windows |
  | `app.run()` in a process of its own: leaving, leaving with a client that fails, a crash | in the same file, 6 cases | - | AC-13, AC-14 | - |
  | exceptions and subclasses, rows 17 and 18 | in the same file | - | AC-14, K2-3, K2-4 | - |
  | pages, row 19 | `tests/docs/test_tui_page.py`; the prose was judged in the reviews | - | AC-15, TR-58, TR-59 | - |
  | full suite | 4080 passed, 4 skipped (Python 3.13, macOS), on `1adc81f`, with T-0053 and T-0066 from `main` | - | - | - |
  | the same on Python 3.10 with httpx 0.27.0 | `test_background.py`, `test_client_deadline.py`: 191 passed, 23 skipped (eager tasks need 3.12) | - | - | - |

  Red and green, counted before the reviews: on the code before this ticket 104 of 113 cases failed. Counted again from outside at `a20cd4c`: 139 of 142, **117 of them only because the app hangs until the outer limit,** 22 by an assertion or the exception. That is weaker than the plan asked for; the mutations are what shows that each case can fail. The cases for a client that fails while leaving were red before their change, 47 of them, then 3, 1 and 20 for the three repairs that the reviews asked for.
- Stage 6: `reports/T-0049/stage6.md`, with the reviews of what changed after it and the check from outside. Stage 7: `review/security-T-0049.md`; no finding is open here, C2 is T-0054's.
- **Stage 8**, on the wheel of `1adc81f` (`reports/T-0049/stage8/`), in tmux on one Mac: all 31 scenarios pass on Python 3.13, the slowest key took 0.51 s; `control` and the four `quit-` scenarios pass on Python 3.10. On the wheel of #110 (`5340198`) nine of the ten scenarios of this ticket fail:
  keys and `q` take 3.6 to 5.2 s, and `late-answer` shows r0 after r1; `quit-poll` passes there too. Not verified on other terminals or systems.
- **M4's 1 s is met** (`reports/T-0049/measure/keys-last-wheel.txt`, same wheel): `poll` and `r`, at 140x40 and 80x24, each status 0: **0 of 160 presses over 1 s, the slowest 0.91 s.** Each run counted at once. Two earlier wheels gave the same: `measure/keys-first-slice.txt`, and `keys-wheel-00a5872.txt`, where `r` at 80x24 had status 2 once and the slowest press took 0.93 s. On a busy machine a key can take longer (T-0056, T-0053).
- 2026-12-24: **merged** as `ec8de4c` (pull request 118); its tree is that of `bbec7ff`. Every check ran on `1adc81f`, which has the same product code. The user approved this merge only, reported by the coordinating session: 「要核准合入 #118 嗎？」, with `bbec7ff` and the two departures named before it. Answer: 「核准」.
  This note was added on the branch of T-0055.
- 2026-12-27, **the user accepts** that one request can still begin in the moment of `q`, although AC-13 says that nothing is sent afterwards (`review/security-T-0049.md`, C6). Asked with four others at the close-out of the epic: Question: 「Epic 0005 的八項收尾決定都照建議嗎？」, below a table of the eight with a recommendation, a reason and what happens without a decision. Answer: 「都照建議」 (2026-12-27, in the close-out's session). The row said only 「五件由 session 決定、沒單獨問過使用者的事（列在報告）」; this item was named in the evidence report alone.
- 2026-12-27, **the user accepts** that no test waits the half second of TR-25 (AC-08). The user's words at the close-out: 「其餘未決的也都照建議接受」 (decision F).
