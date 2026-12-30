---
id: T-0088
title: A token that a server sends back is shown as ***
epic: 0006-token-recipient
status: done
blocked_by: [T-0085, T-0087]
---

## Context

A server that repeats the token gets it drawn on every tab, in the reason of a `401` and in a crash report (K7, J7, J8). `requirement.md`, D8 to D10.

Read `.proj.specs/0006-token-recipient/ticket-rules.md` first; the numbers of readings below are its section 2.

## Deliverable

On the screen that a teacher projects, and in a crash report that a student shares, the complete token of at least 8 characters is `***`. The dashboard works as before: it asks for the right run and marks the right tool. A server cannot slow the keys down with it.

## Acceptance criteria

- AC-07 (TR-40 to TR-44, TR-59), AC-08 (TR-46, TR-47, TR-52), AC-09 (TR-48 to TR-50).
- AC-06: its third control and "masked" in TR-55, which completes it.
- Readings 6 to 12 and 15. Reading 7 is tested by counting characters, with both kinds of value.
- The pages: what is masked and what is not, the advice to use a random token, and that `FetchResult.data` is not masked.
- From stage 7 of T-0085: a very long message does not keep a crash report from being drawn quickly; it is cut after masking and escaping (Comments).

## Review findings carried

V2-2 (P1), V2-4 (P1), C2-8, C2-9, C2-13 (`detail`, `FetchResult.data`), V2-14, V2-15, V2-19 (`SyntaxError`), R2-2 (P1, the masking), R2-3, R2-10, R2-12, R2-1 (P1).

## Stage 8

Every `k7-*`, and those of the tickets before, in the three environments.

## 給使用者（zh-TW）

server 如果把你的 token 原樣送回來，畫面和當機報告會顯示 `***`，投影時全班看不到。

只保證這一點：至少 8 個字元、完整、照原樣送回的 token。比較短、被拆開、截短或換過編碼的，仍可能出現，頁面會寫明。

## Comments
- From the reviews of T-0085, for the report (`cantus/tui/_crash.py`):
  - **Cut every message as well,** after masking and escaping. Rich colours a message in time that grows with the square of its length: 20,000 times `<` take 3.7 s, 100,000 letters more than 40 s, on 0.7.2 too, and no key works meanwhile. The built-in client's exceptions are short; one of a client or an app of one's own can hold a whole answer.
  - A message stands in five places: `exc_value`, the notes, the line and the message of a `SyntaxError`, the errors that led to it, and the members of a group. The drawing of a CSS mistake is put into `exc_value` first, so mask after that. Decide whether a `Traceback` that comes through `panic()` is masked too, and an exception that draws itself when a subclass passes it to `super().panic()` later, through `call_later()`.
- Test plan, stage 6 and stage 8: `reports/T-0088/`; stage 7: `review/security-T-0088.md`.
- **Three points from the coordinating session's check of #153** are in this branch (rows 22 to 24 of the plan): "this computer" is judged by the name that is looked up (`idna` 2.8 reads `xn--127-.0.0.1` as `127.0.0.1`); tests that `CantusTUI` and `run_tui` refuse without the argument, and that no variable stands in for it.
- **Contract list** (for T-0089; items are those of section 4 of the matrix):
  1. A token of 8 characters or more, without the spaces at its start, is `***` in the seven panes, in `FetchResult.error` and in the messages of a crash report, when a server sends it back whole. (Item 8.) Numbers that hold it too: `9123456789` is `9***9` with the token `12345678`, in columns for counts as well.
  2. Not masked: a shorter, split, shortened or otherwise encoded token; `FetchResult.data`; widgets and clients of one's own; `panic()`, `exit(message=…)`; names of types and files and lines of source in a report; Textual's log.
  3. In a message the token is also found as in a `repr` and as `urllib.parse.quote()` writes it, with and without `/`.
  4. A message in a report is escaped as on the screen, line breaks stay, a tab becomes spaces. (Item 9.)
  5. It has no colours, and the report has limits: 10,000 characters for a message and for all notes of one exception, 50,000 for all messages, then 80 each, 500 for the line of a `SyntaxError`; `…` marks a cut.
  6. A mistake in CSS is told in three lines (place, sentence, line of CSS), ten at most, then `and N more`. Textual's drawing with the lines around it and its hints is gone.
  7. Exceptions that lead back to themselves are drawn once each; before, the program never ended. In a worker Textual itself still does not end.
  8. The notes of the outermost exception are drawn once; Rich repeats them under each cause.
  9. `SyntaxError()` and one with a line of `bytes` have a report; before, the line that it was left out.
  10. A host that begins with `xn--` is never this computer, whatever an old `idna` makes of it.
- **Stage 5 coverage report** (final):

  | Seam | Tests | Measured coverage | Acceptance criterion | Uncovered, and why |
  |---|---|---|---|---|
  | `Mask`, `Bounded`, the seven panes, the app; rows 1 to 6, 9, 11 | `tests/tui/test_masked.py` | `_text.py` 97 %; `widgets.py` 93 % by this file and two old ones; 27 mutations | AC-07, AC-09 | that `q` ends within a second is stage 8 |
  | `FetchResult.error` and `.data`; rows 7, 8, 10 | the same | both new expressions of `client.py` run; 8 mutations | AC-07, AC-09 | a `repr` of a `repr` is not promised |
  | the report; rows 12 to 16, 18, 19 | `tests/tui/test_crash_report.py` | `_crash.py` 94 %, without what runs in processes of their own (the circles, the app that crashes); 44 mutations | AC-06, AC-08 | members of a group on Python 3.10: Rich draws none. The number of exceptions has no limit |
  | nothing shows the token; row 17 | `test_token_kept.py`, `test_masked.py` | 1 mutation | AC-06 | - |
  | the pages; rows 20, 21 | `tests/docs/test_tui_page.py` | 2 mutations | AC-10 | the prose was judged in the reviews |
  | rows 22 to 24 | `test_no_token_over_http.py` | 4 mutations | AC-03, AC-04 | `idna` 2.8 was run by hand |

  All tests, macOS, Python 3.13, side by side: 6632 passed, 13 skipped. 87 mutations, 57 controls. The new tests also with the lowest packages (Python 3.10, Rich 14.2.0, Textual 8.0.0, httpx 0.27.0) and with Rich 15.0.0.
- **To name when the merge is asked for:**
  1. **A library can shorten a text before the mask sees it,** and then a readable part of the token can stand in a crash report. It needs code of the student's own: a widget that reads the server's text as markup, or `int()` of it. The app's own tabs do not do that. The page says so.
  2. The limits, no colours, three lines for a CSS mistake, each exception once, and no mask in `panic()`: accepted on 2026-12-30. New beside them: **the notes of the outermost exception are drawn once** and not again under each cause.
  3. Rows 22 to 24 of the plan came with the brief; the committee has not seen them.
  4. The fixes had five reviews, the last two of tests only, and the security pass. One old test outside the plan changed (`stage6.md`).
  5. The inputs that are not public were run by the coordinating session on the wheel of `c2b8dd1`: 32 inputs, at most 0.37 s on a very busy computer.
  6. As before: a report with three hundred exceptions takes one to three seconds, and 7 to 13 s were seen on a very busy computer; a circle in a worker never ends, in Textual itself.
