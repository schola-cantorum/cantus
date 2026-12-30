---
id: T-0097
title: MarkdownMemory reads back exactly the turns that were stored
epic: 0001-tool-rename-phase-one
status: done
blocked_by: []
---

> Kept back until the release day of 0.7.3, 2026-12-30.

## Context

`MarkdownMemory` writes each answer twice: as JSON, and as indented text for people. Up to 0.7.2 the writer indented after `\n` only, while the reader also ended a line at a lone `\r`,
and once out of step the reader took the text of an answer for fields. An answer could so hide later turns, add turns that nobody said, or make `recall` raise at every call. With a
byte order mark, a typed `---` or other damage, plain line ends in an answer were enough. Found at T-0096's stage 6; reproduced by the coordinating session.

It changes runtime behaviour without a change of signature or file format. It sits here beside T-0096, whose reviewer found it.

## Deliverable

The writer indents every line of an answer; the reader follows the four rules (a) to (d) of the test plan, `.proj.specs/0001-tool-rename-phase-one/reports/T-0097/test-plan.md`. Old files need no
conversion. A CHANGELOG entry under 安全性. Three facts of `str_replace` get tests (from T-0096's verification).

## Acceptance criteria

1. In a file that nothing but cantus has written, one process at a time, `recall` gives exactly the turns that were stored, written by 0.7.2 or by this version, with LF or CRLF. (Two
   halves of an emoji that are stored apart in `user` come back as one.)
2. After one damage (a `---` typed, a line lost, a write cut short), every text that `recall` returns was stored in that field, and it raises nothing but `UnicodeDecodeError`
   for a file with half a character. After two cuts in one block a stored text can come back cut, with a quotation mark; it stays in its field.
3. Files that a person has edited and that read right in 0.7.2 still do, but for the cases that the plan names under "What stays wrong".
4. Stage 7 runs, by Claude reviewers only.

## 給使用者（zh-TW）

`MarkdownMemory` 的記憶檔有一個安全問題：存進去的回覆如果含有特製的文字，之後的對話可能讀不到，可能多出沒有人說過的對話，或讓讀取每次都出錯。這張票讓 `recall` 讀回的就是當初存進去的對話，舊檔不用轉換。

**你在 2026-12-29 已接受的：** 舊檔被編輯器存過之後，假對話可能分不出來，升級後也一樣；agent 自己再存過的假對話不會消失；檔案損壞時可能少讀一筆；檔案斷在一個中文字中間時，每次讀取都會出錯；縮排四格以上的欄位，以及只用 `\r` 換行的檔案，不再讀得到。

**之後才發現的（標題區與沒有加引號的值這兩種，你在 2026-12-30 已接受）：** 用自己的程式把舊檔讀出來再寫回去，後果和編輯器一樣。新版寫的檔案把換行改成 LF 或 CRLF 沒有關係，但刪掉行首空白、折斷長行、多打一行 `---`、把檔案最後的換行全部刪掉，或用 Markdown 排版工具整理，仍可能出問題。自己加了 `---` 標題區、後面又接 `user:` 開頭的一行時，會多一筆，並少掉接下來的一筆。`user:` 或 `assistant:` 的值沒有加引號，又剛好是數字、`true`、清單或 `{…}`（例如 `assistant: 42`）時，會跳過那一筆，不會提醒；以前多半是 `recall` 丟出 `AttributeError`。

## Comments

- **Without a spec, by the user, 2026-12-29:** 「都照建議並核准合入」, to a question that named 「私下修 `MarkdownMemory`（放進 0.7.3、不寫 spec）」. Relayed by the coordinating session.
- **What stays wrong, accepted by the user, 2026-12-29.** Question: 「要核准合入 PR 149（`9ec04de`），並接受 T-0097 修好後留下的這些情況嗎？」. Answer: 「核准合入並接受」. The table told with it named points 1 to 5 of
  the plan's list. Point 6 (a header block of one's own, followed by `user:` notes) was not in it; the user was told on 2026-12-29 and did not object. Point 7 (a value without quotation marks, such as `assistant: 42`) was added at the verification; the same holds.
- **All four kinds of hand-edited file that are read in another way (points 5, 6 and 7 of the plan) accepted by the user, 2026-12-30.** Shown to the user: 「1. 四種手動改過的記憶檔，讀法會和以前不同。cantus 自己寫的檔案不受影響，升級指南也都有寫。只用 `\r` 換行，或 `user:`、`assistant:` 前面縮排四格以上或用 Tab：讀不到，不會提醒。自己加了 `---` 標題區，後面又接 `user:` 或 `assistant:`：會多出一筆，並少掉下一筆。值沒有加引號，又剛好是數字、`true`、清單或 `{…}`（例如 `assistant: 42`）：會跳過那一筆，不會提醒。」 The first of four points was 「接受上面第 1 項和第 2 項。」, the question 「這四項都同意嗎？」. The user: 「四項都同意」. Relayed by the coordinating session.
- **Stage 5, coverage report** (Python 3.13, macOS). R rows 1 to 6 each failed for the reason the plan names before their change; 32 mutations and a control, all as expected but the one that
  `stage6.md` explains; 0.7.2's file fails 28 of the 84 tests. Row 12 came after the settlement.

  | Seam | Tests | Measured | Criterion | Uncovered, and why |
  |---|---|---|---|---|
  | `recall` on a file that 0.7.2 wrote | rows 1, 4, 8 | R; CRLF and LF; mutations of (a) | 1, 3 | files written on a real Windows: made by hand here |
  | the bytes that `remember` writes | rows 2, 9 (ii), 12 | R; three mutations of the writer | 1 | - |
  | damage: BOM, typed `---`, a line lost, cut | rows 3 to 5, 9 (iii) | R; mutations of (b), (c), `utf-8-sig` | 2 | half a character, two processes at once |
  | fields of the wrong kind | row 6 and `type` nested deep | R (the last one on Python 3.14); mutations of (d) | 2 | - |
  | every field, random text | rows 7, 9 (i) | mutations, one per field | 1 | - |
  | `str_replace` | row 10 | four mutations | - | - |

- **Stage 8** (ADR-0018; surface: the Python API in a script, `python -I`, against the wheel of `851080d`, sha256 `acea4c8cbd13f56fcf194410ad4e06591ba0763a5a9b0293778b1d13e3dda758`, fresh venvs; control: 0.7.2 from PyPI). Five
  files by each writer, each with and without a byte order mark, on Python 3.10, 3.13, 3.14 and 3.15 (0.7.2 wrote on 3.10 and 3.13; 3.14 and 3.15 read the files of 3.13): the new reader gives
  all of them right; 0.7.2 reads 2 of 10 of its own. 0.7.2 reads the files of the new writer right, too, as long as they have no byte order mark. Later commits change pages, tests, the CHANGELOG
  and records, nothing under `cantus/`.
- **To be named when the merge is asked for:** what stays wrong, the points that the user was told of after the acceptance (above), and that no CI job runs these tests on Windows.
- **2026-12-30, by the decision of the user** (「都照建議」, relayed by the coordinating session): T-0090, T-0094 and T-0097 land together on the release day of 0.7.3, 2026-12-30, as one pull request, from the branch `tickets/T-0097/three-security-fixes`. Until then they were kept on local branches; the commits that the records name were there and are not in the history of this repository.
- 2026-12-30: pull request https://github.com/schola-cantorum/cantus/pull/159. The user said yes to making the fixes public on the same day (「開始發佈，三項檢查都沒問題」, 「今晚就發」); the merge is a question of its own.
