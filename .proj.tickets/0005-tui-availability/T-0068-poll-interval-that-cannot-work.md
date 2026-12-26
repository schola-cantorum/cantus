---
id: T-0068
title: A poll interval that cannot work is refused before anything is drawn
epic: 0005-tui-availability
status: review
blocked_by: [T-0054]
---

## Context

Found while T-0054 was verified; on `main` (`1d5e8e4`) and in 0.7.1. `cantus tui --poll-interval=-1` draws nothing, takes a whole
CPU, and no key works, Ctrl+C included: the process has to be killed. `cantus/cli.py` takes any float and
`cantus/tui/app.py` hands it to Textual's `set_interval`, whose `Timer._run` never waits for such a value.
Shared rules: `.proj.specs/0005-tui-availability/ticket-rules.md`. This ticket has no spec and no stage 3 (decision below).

## Deliverable

`cantus tui` starts only with an interval that works. For any other it says so in one line and ends with status 2, as for
other mistyped arguments. A Python caller gets a `ValueError` before anything is drawn.

## Acceptance criteria

- **A1.** `--poll-interval` with a negative number, `0`, `-0.0`, `nan`, `inf`, `-inf`, `1e999`, text or nothing after `=`: the usage, one
  line with the reason, status 2, no traceback, nothing drawn.
- **A2.** The same for a finite number above 0 that is too small to be safe from the hang; the bound is in the test plan.
- **A3.** An accepted value draws, refreshes by itself at that interval, and `q` works.
- **A4.** `CantusTUI(poll_interval=…)` and `run_tui(poll_interval=…)` raise `ValueError` for the same values.
- **A5.** `--help` and both TUI pages say which values are accepted.
- **A6.** `repr` of the client never shows a user name in front of `://`: only `http://` and `https://` are kept (from Codex, see Comments).
- **A7.** The test of TR-54 gives a cancelled request 1 s in all, for `CancelledError` and the closed connection (from Codex, see Comments).

## Stage 8

Scenario `interval` in the harness, on an installed wheel, with 0.7.1 as the control: see the test plan.

## 給使用者（zh-TW）

現在 `cantus tui --poll-interval=-1` 會讓畫面空白、CPU 滿載，按什麼鍵都沒用，只能從別的地方強制結束。做完後，不能用的間隔會在
啟動前就被拒絕：印出一行說明，結束代碼是 2，和其他打錯的參數一樣。

## Comments

- 2026-12-26, **decision of the user,** relayed by the coordinating session. Question: 「1. 下一版的版號：建議 0.7.2。2. `--poll-interval` 設成負數或 `nan` 會卡死：建議先開小票 T-0068 修好，再做 T-0057。都同意的話，回「都照建議」就可以」. Answer: 「都照建議 並且把 epic 一路做到結束」.
  Shown with it: only finite numbers above 0 are accepted; any other value gets one line and exit status 2, like other mistyped arguments; `0` and `inf`, which start today, are refused too; no spec and no stage 3; the user approves the test plan, and reviews and stage 8 are as usual.
- 2026-12-26, measured (`.proj.specs/0005-tui-availability/reports/T-0068/probes/intervals.txt`): "finite and above 0" is not enough, `1e-9` hangs like `-1`. `0` and `inf` draw, but never refresh by themselves. On 0.7.1 `nan` draws and refreshes without a pause, and `q` worked in one of two runs; on `main` it hangs.
- 2026-12-26, **who settles the test plan,** relayed by the coordinating session. The user wrote: 「後面都按照你的建議處理 但我希望你能夠增加讓 codex gpt 6.3 high 來協助審查」. So the coordinating session settles the plan, the bound and the question about `run_tui` and `CantusTUI` included. The user keeps the merge. Overtaken by the next line.
- 2026-12-26, **the test plan is approved by the user** in this ticket's session, at `eab4108`: 「照計畫開始」. The question and what was shown are in the plan. It includes the bound of 0.01, the `ValueError`, and A6 and A7.
- 2026-12-26, **A6 and A7 were added by the coordinating session.** Codex found both while it reviewed the merged code of this epic, and that session checked them. They have nothing to do with the interval; they are here because they are small. T-0054 (R2-6) and T-0052 (TR-54) are the tickets they correct.
- **Contract items for T-0057** (ticket-rules, section 2), against 0.7.1:
  - `--poll-interval` takes a finite number of seconds, at least 0.01. For anything else `cantus tui` prints the usage and one line, and exits with status 2 before it draws. In 0.7.1 a negative number or `1e-9` hung the TUI until it was killed; `nan` refreshed without a pause, and `q` did not always work; `0` and `inf` started but never refreshed by themselves.
  - Refused now although they ran in 0.7.1: numbers above 0 and below 0.01.
  - The words for a value that is no number are new; they were `invalid float value: 'abc'`.
  - `run_tui(poll_interval=…)` and `CantusTUI(poll_interval=…)` raise `ValueError` for the same values, and for anything that is not an `int` or `float`. `0` and `float("inf")`, used to switch automatic refresh off, raise; a large number does the same.
  - `repr` of the client masks the whole login of a URL without `http://` or `https://`, also when the password begins with `//`. New with T-0054, so 0.7.1 did not mask at all.
- **Stage 5 coverage report**, at `6565443`; the product code is that of `9f77cda`.

  | Seam | Tests | Measured coverage | Acceptance criterion | Uncovered, and why |
  |---|---|---|---|---|
  | `main(["tui", …])`, rows 1, 2, 6, 7 | `tests/tui/test_cli_tui.py` | every line and branch of `_poll_interval` and `_check_interval`; 12 mutations caught | A1, A2, A3, A5 | - |
  | `CantusTUI(…)`, `run_tui(…)`, rows 3 and 4 | the same file | 2 of those mutations | A4 | - |
  | the app refreshes by itself, row 5 | `test_background.py`, there before | one mutation caught | A3 | an interval of hours |
  | both pages, row 8 | `tests/docs/test_tui_page.py` | one mutation caught | A5 | the prose, row 9, is judged at stage 6 |
  | the harness's verdict, row 10 | `stage8-probe/test_harness.py`, by name: 119 passed | - | A1 to A3 | - |
  | `repr` of the client, row 11 | `test_no_secret.py` | two mutations caught | A6 | - |
  | a cancelled request, row 13 | `test_client_deadline.py` | one mutation caught; the old helper lets it pass | A7 | - |
  | full suite | 4870 passed, 4 skipped, Python 3.13, macOS, in four parts | - | - | - |
  | Python 3.10 with httpx 0.27.0 | the changed files, `test_background.py`, `test_crash.py`, `test_install_hints.py`: 890 passed, 23 skipped (eager tasks need 3.12) | - | - | - |

  17 mutations, three controls: `reports/T-0068/mutations.txt`. Red before green: `reports/T-0068/red-green.txt`. Row 12 was taken out, see the plan.
