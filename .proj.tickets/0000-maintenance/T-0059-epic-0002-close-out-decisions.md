---
id: T-0059
title: Record the user's close-out decisions of epic 0002
epic: 0000-maintenance
status: done
blocked_by: []
lightweight_reason: Records under .proj.* only. No change to cantus/, to a shipped page, to the CHANGELOG, or to a workflow, dependency, guard script or test, so stage 7 does not run.
---

## Context

Epic 0002's close-out left decisions for the user (`.proj.specs/0002-serve-hardening/review/chain-analysis.md`, "Decisions for the user"). The user answered on
2026-12-23, in three rounds. The first two were put and relayed by the coordinating session; the third was put and answered in this one, on the open pull request:

1. Four points: the pointer of OQ-023; where the code for K2, K3, K4 and K7 goes 「（建議現在記為例外，之後另開 epic）」; whether K5, K8 to K12, K15, K16, K17, K22 and K23 are accepted
   on conditions; whether h11 is a known issue. 「這四項要照我的建議處理嗎（保留指標、K2/K3/K4/K7 記為例外、其餘照條件接受、h11 列入已知問題）？」 — 「照建議處理」.
2. Three points: 「1. K17、K22、K23：接受，serve 頁不再寫明這些風險時重新檢視。 2. K2、K3、K4、K7 的例外：最遲由 0.7.1 之後第一個進入 stage 1 或 stage 4 的 epic 開票或決定歸屬。
   3. K6 剩下的部分（當掉畫面印出 proxy 網址裡的密碼）：擴大 T-0054 處理。 三項都照建議嗎？」 — 「三項都照建議」.
3. Three points: accept K1's remainder (S3); read K8's condition as "a page that recommends doing both", which is narrower than the sentence and which the letter already meets; close the epic, with
   T-0054's wider text on its branch and AC-15's second machine unrun. 「這三點都同意，並在 PR #112 合入後關閉 epic 0002 嗎？」 — 「三點都同意」.

h11 has its own ticket, T-0062.

## Deliverable

- `OPEN-QUESTIONS.md`: OQ-023 confirmed; OQ-024 with the second case; OQ-026, the terms of the twelve accepted risks; OQ-027, the exception for K2, K3, K4 and K7.
- `chain-analysis.md`: the outcome under each decision, and that the epic is closed with this ticket's pull request. `retrospective.md` and the HTML report point at it.
- `reports/T-0059/`: the reopening conditions, evaluated on `main`.

Not here: the text of T-0054 (epic 0005's session is the only writer of that epic's tickets), the 17 process proposals, and any code or shipped text.

## Acceptance criteria

1. Every acceptance and exception quotes the user's words, the text they answered, the date, and that they were relayed. Nothing the user did not see is written as approved.
2. Each crossing chain has a ticket or an exception, or is named as still open.
3. Each reopening condition was evaluated on `main`, and the result is in `reports/T-0059/conditions.md`.
4. Only `.proj.*` changes. `verify-project.py` and the record tests pass.
5. Stage 8: the HTML report is read in a browser. The other records run nowhere.

## 給使用者（zh-TW）

把你 2026-12-23 的決定寫進紀錄：

- T-0013 的三行更正指標保留（OQ-023）。
- K2、K3、K4、K7（`cantus tui` 的憑證被不該收到的人收到，或被 server 送回來顯示在畫面上）先記為例外，最遲由 0.7.1 之後第一個進入 stage 1 或 stage 4 的 epic 處理（OQ-027）。
- K5、K8 到 K12、K15 到 K17、K22、K23 接受，每條都寫明什麼情況要重新檢視（OQ-026）；K1 剩下的情形也一樣。K8 與 K12 保留你看過的句子，另外列出最少要查什麼。十一條的條件我逐一查過，目前都沒有成立；其中 K8 有一句照字面已經成立，你確認了我們的讀法。
- K6 剩下的部分由擴大後的 T-0054 處理；epic 0005 的 session 已在它的分支上改好（`e877223`），要到 0.7.1 之後才進 `main`。

你同意關閉 epic 0002。這張票的 PR 合入時，epic 就關閉。

## Comments

- Stage 1 (2026-12-23): the user's two answers above, recorded instead of a new interview; the coordinating session gave the id and the scope. The user approves the pull request, not the ticket by itself.
- Stage 4 (2026-12-23): `harness-challenger` (`claude-opus-5-6`, `xhigh`, 2.1.354) examined a first draft: conditional. The user was given a link to the full report and a table of dispositions the same day.
  Its main objection was right: the draft had rewritten the conditions of K8 and K12 in a way that changed when the risks come back, and recorded K17, K22 and K23 as accepted on terms
  the user had not seen. Hence the second round of questions, and the rule in OQ-026 that the user's sentence governs. Taken as well: h11 in a ticket of its own; K6's uncovered part; K1's
  remainder (S3); OQ-024; no claim that a release review rereads the conditions; the wrong statement that the CHANGELOG covers K7; evidence for every condition, not for two.
- Stage 5: no test code changes, so there is no table to approve (`workflow.md`, lightweight path). "check" is an existing or one-off check outside R, G and P.

  | Kind | Seam | Test intent | Scope | Acceptance criterion | Boundary conditions |
  |---|---|---|---|---|---|
  | check (existing) | `verify-project.py`, `tests/test_collaboration_workflow.py`, `tests/test_check_no_dev_paths.py` | the records keep their form | repository | AC 4 | says nothing about the content |
  | check (one-off) | `git diff --name-only` against `main` | only `.proj.*` | branch | AC 4 | – |
  | check (one-off) | `reports/T-0059/conditions.py` | what the code and the pages say about each condition | `cantus.serve`, English pages, READMEs, notebooks | AC 3 | the zh-tw mirror is not searched |
  | P | the records | against the two answers, the analysis, T-0060, T-0061 and `main` | the diff | AC 1, AC 2, AC 3 | judged at stage 6 |

- Coverage report (2026-12-23).

  | Seam | Tests | Measured coverage | Acceptance criterion | Uncovered, and why |
  |---|---|---|---|---|
  | record form | the three checks above | pass | AC 4 | – |
  | paths | `git diff --name-only` | only `.proj.*` | AC 4 | – |
  | conditions | `conditions.py`, `s3.py` and reading | twelve of twelve judged, none holds, K8's by the reading the user confirmed | AC 3 | `conditions.md` says what was only read |
  | content | two stage-6 axes | `reports/T-0059/stage6.md` | AC 1, AC 2, AC 3 | the user's words are known only through the relay |
  | the HTML report | read in Chromium | see stage 8 | AC 5 | – |
- Stage 6 (2026-12-23): two axes, 0 high; findings and dispositions in `reports/T-0059/stage6.md`. Only `.proj.*` changed after it, so no delta review was run.
- Stage 8 (2026-12-23), in Chromium 156 on the file of `2ccc3f6`: the HTML report shows the new opening, the section on the decisions and the note above the questions; no sideways scroll, no
  external request.
- Third answer (2026-12-23), after stage 8: the records were changed for it on the same branch, before the merge. The report's changed sentences were checked in the file, not on screen.
