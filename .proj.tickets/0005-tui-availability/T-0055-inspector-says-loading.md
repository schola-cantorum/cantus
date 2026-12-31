---
id: T-0055
title: The Inspector says when it is loading and always names the row under the cursor
epic: 0005-tui-availability
status: done
blocked_by: [T-0049, T-0056]
---

## Context

User story 5 and AC-09, AC-10: after a new selection the Inspector still shows the previous run's steps
until the answer arrives, and a refresh can move the cursor when ids repeat. T-0056 comes first because "shown
row" and the title notice are defined there. Shared rules:
`.proj.specs/0005-tui-availability/ticket-rules.md`.

## Deliverable

What the Inspector shows always belongs to the row under the cursor: its header at once, `(loading…)` until
its trace arrives, and never another run's steps.

## Acceptance criteria

- AC-09 (TR-30 to TR-32, TR-35 to TR-37, TR-75, TR-76) and AC-10 (TR-38 to TR-43). `LOADING_TEXT` is exported.
- While another text stands in for a trace, the Inspector's title carries no notice of the run before
  (C2-3).
- `(loading…)` does not stay for ever: after a subclass cancelled the request, the next refresh, `r` or
  Enter replaces it (C2-4).
- The header also follows a row without a usable id whose values change (C2-8). When the old row had no
  usable id and its index is gone, the cursor goes to the first row as in TR-38 (C2-9).
- An update that raises leaves the Inspector as for "nothing selected"; Enter on a row of `?`, and on a row
  without a usable id, opens the tab and sends nothing (C2-10).
- A highlight event that was queued before a rebuild asks for the run under the cursor at the time it is
  handled, once (C2-16).
- A selection is a change of row: `move_cursor` to another column of the same row is none (K2-6), and to
  another row is one (C2-13). AC-09's "no `(loading…)`" holds for a run that stays under the cursor (K2-7).
- The TUI page and its mirror quote `(loading…)` (TR-57).

## Review findings carried

C2-3 (part), C2-4 (part), C2-8, C2-9, C2-10, C2-13 (part), C2-16, K2-6, K2-7 (P2).

## Stage 8

A new scenario: with the trace of r1 slow, the header of r1 and `(loading…)` are on the screen within 3 s of
the selection, without a line of r0's trace. `late-answer`, `real-server` and `control` again.

## 給使用者（zh-TW）

選取新的 run 之後，Inspector 會立刻換成那個 run 的標題並顯示「(loading…)」，不再留著上一個 run 的步驟讓人誤會。
自動更新時游標會留在原本那一列；如果那個 run 已經從清單消失，會移到第一列並重新載入。標題永遠顯示游標所在那一列的
最新狀態。

## Comments

- 2026-12-23, from T-0056: **TR-36 and TR-38 are read with the text limit.** A table draws at most 1000 rows and 50,000 characters, so the selected run can leave the drawn rows although its
  id and place did not change, only because other rows got longer. Then the cursor goes to the first row, as for a run past the 1000th (`test_a_selected_run_that_the_text_limit_hides_is_given_up`).
  "On no shown row" in TR-38 means: past the last row drawn, which can come before the 1000th. See the table of departures in `reports/T-0056/test-plan.md`.
- 2026-12-24, from T-0049: TR-30, TR-31 and the request count of TR-32 are met there. Here they are G rows; only the header and `(loading…)` are R. An answer is drawn there with the values that the row under the cursor has at that moment (TR-76).
- 2026-12-24, from T-0049's security review (C1): a server that gives every refresh new run ids and never answers a trace keeps the Inspector on the run of long ago, because each refresh cancels the request before its deadline. The header of the run now under the cursor and `(loading…)` end that. **Give it a row in
  the test plan:** new ids in every refresh, no trace ever answered.
- 2026-12-24, **a departure from the spec, approved by the user** (reported by the coordinating session). The spec says that beside the cursor assertions for repeated ids no existing assertion changes. Question: 「要核准把 `test_an_answer_between_the_cursor_and_its_event_is_not_drawn` 的最後一行改成符合 AC-10 嗎？」 Answer: 「核准修改」.
  Only that last line changes, to r1's header and `(loading…)`; the other assertions of the test stay. It covers nothing else.
- 2026-12-24: a refresh puts the cursor of the Sessions table back in its first column, as before this ticket, so a second click on the same cell right after a refresh does not open the Inspector; Enter does. Left as it is.
- 2026-12-24: the test plan, `reports/T-0055/test-plan.md`, was settled by the coordinating session under the user's delegation (「可以，之後也照表」, extended on 2026-12-24 by 「三項都照建議」). The user has not read it.
- Contract items for T-0057 (ticket-rules, section 2):
  - `LOADING_TEXT` in `cantus.tui.widgets` (additive).
  - `InspectorPane.show_run` is called more often: with `LOADING_TEXT` as `problem` when another run comes under the cursor, and with the same trace when a refresh changes the header. The same `data` object can come more than once: an override must not change it in place.
  - A `RowHighlighted` of the Sessions table that names no new selection sends no request any more: another column by click or `move_cursor(column=)`, or a cursor that is switched on again. It still reaches a subclass. Several moves that the app hears of together send one request.
  - After a refresh the cursor stays on its row when ids repeat, and on a row without a usable id. Before, it went to the first row with that id, or to the first row.
  - The Inspector's header changes at the refresh, before the answer.
  - An answer is drawn only when the cursor has not moved since it was asked for. After a move under `prevent`, the Inspector follows at the next refresh, `r` or Enter. That holds inside `update_sessions` too, when a subclass moves the cursor there after `super()` **and calls the method itself**; in the app's own refresh it is no move.
  - In the text panes a selection by mouse is forgotten when the new text has nothing at that place. `Ctrl+C` then does what it does without a selection. Before, the app ended with a traceback when the selection began just below the text, and the clipboard was emptied when it began elsewhere without text. `Ctrl+C` on a selection in a text pane never ends the app now. It empties the clipboard after a drag over a place without text: right of a line (as before), and where the app ended before, that is from the left border just below the text, or when the text got shorter during the drag. The crash is in 0.7.1 as well: T-0057 may name it. Agreed by the coordinating session.
  - `Up`, `PageDown` and `Ctrl+End` in an empty Sessions list change nothing, as before.
- 2026-12-24, **stage 5 coverage report**, on `85bf1ed`, the last commit with a shipped file. It should have been there before stage 6 (`stage6.md`, S-1).

  | Seam | Tests | Measured | Acceptance criterion | Uncovered, and why |
  |---|---|---|---|---|
  | `CantusTUI` and its panes through the pilot with a client that the test holds, rows 1 to 18, and the stage 6 and 7 fixes | `tests/tui/test_inspector.py`, 177 cases | with `test_background.py` and five older files: 98 % of `app.py` and of `widgets.py` with branches, every statement of `app.py`. 66 mutations, `reports/T-0055/mutations.txt`, each caught by the tests named with it | AC-09, AC-10; TR-30 to TR-43, TR-75, TR-76; C2-3, C2-4, C2-8 to C2-10, C2-13, C2-16, K2-6, K2-7 | the answer of a pane without width (a hidden tab): Textual did not ask for it in a test; three legacy names |
  | what T-0049 gave | `tests/tui/test_background.py`, 155 cases | its 53 mutations, ten of them in a new form: `mutations-T-0049.txt`, run on `46527aa`, which differs in a docstring | AC-07 to AC-10, AC-13, AC-14 | as there |
  | pages, rows 19 and 20 | `tests/docs/test_tui_page.py`; the prose was judged in the reviews | one mutation | AC-15, TR-57 | - |
  | full suite | 4258 passed, 4 skipped, Python 3.13, macOS | - | - | - |
  | Python 3.10 with httpx 0.27.0 | `test_inspector.py`, `test_background.py`, `test_bounds.py`, `test_malformed_data.py`: 439 passed, 44 skipped (eager tasks need 3.12) | - | - | - |

  Rows that were red first: 1, 2, 6, 6c (the cut), 7, 8, 9e, 14, 18, 19, and the fixes of stages 6 and 7; `red-green.txt`. Rows 3, 4b, 6b, 9b, 10, 12, 13b, 13c, 14b, 17b and most of 11 were green when they were written and count as G rows.
- Stage 6: `reports/T-0055/stage6.md`, with five small reviews of what changed after it. Stage 7: `review/security-T-0055.md`; no finding is open.
- **Stage 8**, on the wheel of `85bf1ed` (`reports/T-0055/stage8/`), in tmux on one Mac. The new scenario `loading`: 0.08 s after `Down` the Inspector shows r1's header and `(loading…)` and nothing of r0's trace. On the wheel of `ec8de4c` it fails: after 3 s r0's header and trace are still there. On Python 3.13 every other scenario passes, `late-answer`, `real-server` and `control` among them, the slowest digit key took 0.47 s;
  **`bad-token` fails, as before: it is T-0054's.** `label` was not run. On Python 3.10 `loading`, `late-answer`, `quit-trace` and `control` pass. Not verified on other terminals or systems.
- **M4's 1 s is met** (`reports/T-0055/measure/keys-last-wheel.txt`, same wheel): `r` and `poll`, at 140x40 and 80x24, and `r` at both sizes with a header that changes its number of lines: **0 of 240 presses over 1 s, the slowest 0.93 s, a margin of 0.07 s on one Mac** (M1). `poll` at 80x24 had status 2 once, because the machine was not quiet, and was repeated once. Keys while text is selected with the mouse were not timed.

- **Merged on 2026-12-25** as `945850b`, by squash, https://github.com/schola-cantorum/cantus/pull/119; same tree as its head `2805ac5`. The user approved that merge in this ticket's session. Question: 「要核准合入 schola-cantorum/cantus 的 PR #119（head 2805ac5）嗎？」 Answer: 「核准合入」. It covers that merge only.
