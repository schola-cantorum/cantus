---
id: T-0085
title: A client keeps the token it was made with, and a crash report prints no variables
epic: 0006-token-recipient
status: review
blocked_by: []
---

## Context

With two clients in one program the first server gets the second server's token (K5). When the client keeps its token, the variables that Textual prints after a crash become more dangerous, so both change together (`requirement.md`, D6, D7, D9).

Read `.proj.specs/0006-token-recipient/ticket-rules.md` first; the numbers of readings below are its section 2.

## Deliverable

Each `IntrospectionClient` sends the token of the moment it was made, whatever happens to the environment later. When `cantus tui` crashes, the report names the kind of error, its message and the places in the code, and no variable. When Textual would print a report of its own, one fixed line stands there.

## Acceptance criteria

- AC-05 (TR-30 to TR-35, TR-64).
- AC-06 (TR-36 to TR-39, TR-53 to TR-58) but for the masking of a message, which T-0088 completes: `ticket-rules.md`, section 3, names the crash cases that wait.
- From AC-08, TR-52: what the TUI writes to Textual's log about an error is its type.
- Readings 11 (the drawing of a CSS error stays, as text), 13, 14, 16, 19, 20.
- The docstrings of TR-76 that speak of the token and of reports; the pages of TR-70 on crash reports.

## Review findings carried

C2-5, C2-6, C2-10, V2-12, V2-19 (TR-36), K2-6, K2-11, R2-2 (P1), R2-1 (P1).

## Stage 8

The cases that section 3 of `ticket-rules.md` gives to this ticket, in the three environments, with the control on `2580608`.

## 給使用者（zh-TW）

做兩件事：

1. 在 Python 裡，每個 client 一直使用建立時的 token。同時看兩個 server 時，不會再把第二個 server 的 token 送給第一個。
2. `cantus tui` 當掉時，報告不再印出變數，只寫錯誤種類、訊息和程式位置。

要換 token，就重新建立 client。改寫 `CantusTUI` 的學生，之後在報告裡看不到變數值。

## Comments

- T-0080 lands first (`ticket-rules.md`, section 1): it wants one whole traceback after a crash of the app, which is the report of this ticket from then on.
- The controls of `tests/tui/test_no_secret.py` and `test_crash.py` find the token in the variables of a report. Without variables they show nothing any more; AC-06 names the new ones.
- **Contract list** (for T-0089):
  1. `IntrospectionClient` reads its token once, when it is made, "no token" included. A variable that is set or changed later has no effect; make a new client. (Item 3 of section 4.)
  2. A request no longer raises `ValueError` because the token in the environment went bad.
  3. `CantusTUI(url=…)` without `client=` reads the token when it runs (as before), and then keeps it.
  4. A crash report has no variables: the kind, the message and notes, the errors that led to it, the places with some lines of source. Also with a client of one's own. (Item 9.)
  5. An exception with `__rich__` gets that report and not its drawing. Textual's own mistakes in CSS keep what the drawing says, as text without colour. The text given to `set_styles()` is no longer in it, unless Textual's message has it.
  6. LEFT-OUT, on stderr, status 1: when there can be no report, or Textual prints one of its own. A text that a subclass gives to `App.exit(self, message=…)` or `App.panic(self, …)`, past the methods of `CantusTUI`, becomes this line too. A program that calls `exit(return_code=2)` and then `panic(error)` while it handles `error`, one that draws itself, gets a report and status 1.
  7. The note about more errors has only the numbers: `NOTE: 1 of 2 errors shown.`
  8. `app.error_console` is a console of cantus. What a program prints there is printed as before, but for a broken pipe: nothing happens, where Rich ended the program.
  9. A stderr that cannot take the report no longer lets `OSError`, `UnicodeEncodeError` or `SystemExit` out of `run()`.
  10. After a crash the same `CantusTUI` object does not start again: `run()` returns at once, status 1. In 0.7.2 it drew a dashboard that never got any data. After `q` neither does.
  11. What the TUI logs about a pane that failed is the type of the error.
- Test plan: `.proj.specs/0006-token-recipient/reports/T-0085/test-plan.md`. Stage 6: `stage6.md` beside it. Stage 7: `.proj.specs/0006-token-recipient/review/security-T-0085.md`. Stage 8: `stage8.txt` beside the plan.
