---
id: T-0068
title: A poll interval that cannot work is refused before anything is drawn
epic: 0005-tui-availability
status: done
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

現在 `cantus tui --poll-interval=-1` 會讓畫面空白、CPU 滿載，按什麼鍵都沒用，只能從另一個終端機強制結束它。

做完後：

- `--poll-interval` 只接受至少 0.01 秒的有限數字。設成其他值時不會啟動，會印出用法，在最後一行說明原因，結束代碼是 2，和其他
  打錯的參數一樣。
- 今天能啟動的 `0`、`inf`，以及大約 `1e-7` 以上、小於 0.01 的值，之後會被拒絕。`0` 和 `inf` 本來就不會自動刷新；更小的值
  本來就會卡死或不會自動刷新。
- 在 Python 裡呼叫 `run_tui` 或 `CantusTUI` 時，同樣的值會丟出 `ValueError`。
- 另外有兩個和間隔無關的小修正，來自 Codex 的審查：網址少了 `http://` 時，client 的 `repr` 不再露出使用者名稱；取消請求的測試改用
  同一個 1 秒期限。

## Comments

- 2026-12-26, **decision of the user,** relayed by the coordinating session. Question: 「1. 下一版的版號：建議 0.7.2。2. `--poll-interval` 設成負數或 `nan` 會卡死：建議先開小票 T-0068 修好，再做 T-0057。都同意的話，回「都照建議」就可以」. Answer: 「都照建議 並且把 epic 一路做到結束」.
  Shown with it: only finite numbers above 0 are accepted; any other value gets one line and exit status 2, like other mistyped arguments; `0` and `inf`, which start today, are refused too; no spec and no stage 3; the user approves the test plan, and reviews and stage 8 are as usual.
- 2026-12-26, measured (`.proj.specs/0005-tui-availability/reports/T-0068/probes/intervals.txt`): "finite and above 0" is not enough, `1e-9` hangs like `-1`. `0` and `inf` draw, but never refresh by themselves. On 0.7.1 `nan` draws and refreshes without a pause, and `q` worked in one of two runs; on `main` it hangs.
- 2026-12-26, **who settles the test plan,** relayed by the coordinating session. The user wrote: 「後面都按照你的建議處理 但我希望你能夠增加讓 codex gpt 6.3 high 來協助審查」. So the coordinating session settles the plan, the bound and the question about `run_tui` and `CantusTUI` included. The user keeps the merge. Overtaken by the next line.
- 2026-12-26, **the test plan is approved by the user** in this ticket's session, at `eab4108`: 「照計畫開始」. The question and what was shown are in the plan. It includes the bound of 0.01, the `ValueError`, and A6 and A7.
- 2026-12-26, **A6 and A7 were added by the coordinating session.** Codex found both while it reviewed the merged code of this epic, and that session checked them. They have nothing to do with the interval; they are here because they are small. T-0054 (R2-6) and T-0052 (TR-54) are the tickets they correct.
- **Contract items for T-0057** (ticket-rules, section 2), against 0.7.1:
  - `--poll-interval` takes a finite number of seconds, at least 0.01. For anything else `cantus tui` prints the usage and one line, and exits with status 2 before it draws. In 0.7.1 a negative number or `1e-9` hung the TUI until it was killed; `nan` refreshed without a pause, and `q` did not always work; `0` and `inf` started but never refreshed by themselves.
  - Refused now although they ran in 0.7.1: numbers from about 1e-7 up to 0.01. Smaller ones hung, or never refreshed by themselves.
  - The words for a value that is no number are new; they were `invalid float value: 'abc'`. A negative special value needs the `=`: `--poll-interval -inf` with a space says `expected one argument`, as before.
  - `run_tui(poll_interval=…)` and `CantusTUI(poll_interval=…)` raise `ValueError` for the same values, for anything that is not an `int` or `float`, and for a `bool`. Whoever passed `0` or `float("inf")` to switch automatic refresh off can pass `1e9` instead.
  - `repr` of the client masks the whole login of a URL without `http://` or `https://`, also when the password begins with `//`. New with T-0054, so 0.7.1 did not mask at all.
  - **At the release:** the cell of `--poll-interval` on both TUI pages has a sentence with "the release after 0.7.1" (「0.7.1 的下一版」). It needs the version, or goes.
- **Stage 5 coverage report**, before the reviews at `6565443`, and brought up to date after them; the product code is that of `98c1f91`.

  | Seam | Tests | Measured coverage | Acceptance criterion | Uncovered, and why |
  |---|---|---|---|---|
  | `main(["tui", …])`, rows 1, 2, 6, 7 | `tests/tui/test_cli_tui.py`, with `--cov=cantus.cli --cov=cantus.tui --cov-branch` | every line and branch of `_poll_interval` and `_check_interval`; 11 mutations caught | A1, A2, A3, A5 | - |
  | `CantusTUI(…)`, `run_tui(…)`, rows 3 and 4 | the same file | 3 mutations caught | A4 | - |
  | the app refreshes by itself, row 5 | `test_background.py`, there before | one mutation caught | A3 | an interval of hours; the rate is in the record of stage 8 |
  | both pages, row 8 | `tests/docs/test_tui_page.py` | one mutation caught | A5 | the prose, row 9, was judged in the reviews |
  | the harness's verdict, row 10 | `stage8-probe/test_harness.py`, by name: 121 passed | - | A1 to A3 | - |
  | `repr` of the client, row 11 | `test_no_secret.py` | 3 mutations caught | A6 | - |
  | a cancelled request, row 13 | `test_client_deadline.py` | one mutation caught; the old helper lets it pass | A7 | - |
  | full suite | 4871 passed, 4 skipped, Python 3.13, macOS, in seven parts at the same time, on `98c1f91` | - | - | - |
  | Python 3.10 with httpx 0.27.0 | `test_no_secret.py`, `test_client_deadline.py`, `test_cli_tui.py`, `test_crash.py`, `test_background.py`, `test_tui_page.py`, `test_install_hints.py`: 891 passed, 23 skipped (eager tasks need 3.12) | - | - | - |

  20 mutations, three controls: `reports/T-0068/mutations.txt`. Red before green: `reports/T-0068/red-green.txt`. Row 12 was taken out, see the plan.
- Stage 6: `reports/T-0068/stage6.md`, with two reviews of what changed after it. Stage 7: `review/security-T-0068.md`. No finding is open.
- **Stage 8,** on the wheel of `98c1f91`, the last commit with a shipped file (`reports/T-0068/stage8/`), in tmux on one Mac; surface: the installed `cantus tui` in a terminal.
  - Python 3.13 with httpx 0.29.0, and 3.10 with httpx 0.27.0: `interval`, `real-server` and `control` pass. `-1`, `-inf`, `1e-9`, `nan`, `0`, `inf`, `abc` and nothing each end with the line and status 2, and no request reaches the server. `0.01` draws, refreshes 64 to 77 times in two seconds, keys take at most 0.06 s, `q` ends with status 0; `1e300` draws and `q` works.
  - 0.7.1, built from its tag, as the control: `interval` fails for each refused value: `-1`, `-inf` and `1e-9` draw nothing, and neither `q` nor Ctrl+C ends them; `nan` refreshes without a pause; `0` and `inf` start and never refresh by themselves; for text only the words differ. `control` and `real-server` pass.
  - A script that calls `run_tui(poll_interval=-1)` or `CantusTUI(poll_interval=-1)` ends with the `ValueError`, and the terminal never changes to the full screen. On 0.7.1 it hangs until `alarm` ends it.
  - Only these three scenarios were run; T-0057 runs all of them. Not verified: Windows, Linux, other terminals.
- **Records of other tickets on this branch,** as the brief of the coordinating session asks: the merge note of T-0054, and pieces of a local path taken out of `reports/T-0053/stage8/baseline-redirect.1.txt` and `.2.txt` and `0002-serve-hardening/reports/T-0036/stage8/run.txt`.
- 2026-12-26: **merged** as `b3697f4` (pull request 121, squash), same tree as its head `fce114e`. Question: 「核准合入 T-0068（121 號，版本 `fce114e`），而且 Python 六項都照建議嗎？」 Answer: 「核准合入，六項照建議」. The first half is about this merge only.
  This note was added on the branch of T-0057, with a correction of the zh-TW section above: which of the values below 0.01 start in 0.7.1.
