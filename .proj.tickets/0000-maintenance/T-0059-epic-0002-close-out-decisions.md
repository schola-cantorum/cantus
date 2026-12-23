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
<<<<<<< HEAD
2026-12-23, in four rounds. The first two were put and relayed by the coordinating session; the last two were put and answered in this one:
=======
2026-12-23, in two rounds. Both were put and relayed by the coordinating session, not said in this one:
>>>>>>> origin/main

1. Four points: the pointer of OQ-023; where the code for K2, K3, K4 and K7 goes 「（建議現在記為例外，之後另開 epic）」; whether K5, K8 to K12, K15, K16, K17, K22 and K23 are accepted
   on conditions; whether h11 is a known issue. 「這四項要照我的建議處理嗎（保留指標、K2/K3/K4/K7 記為例外、其餘照條件接受、h11 列入已知問題）？」 — 「照建議處理」.
2. Three points: 「1. K17、K22、K23：接受，serve 頁不再寫明這些風險時重新檢視。 2. K2、K3、K4、K7 的例外：最遲由 0.7.1 之後第一個進入 stage 1 或 stage 4 的 epic 開票或決定歸屬。
   3. K6 剩下的部分（當掉畫面印出 proxy 網址裡的密碼）：擴大 T-0054 處理。 三項都照建議嗎？」 — 「三項都照建議」.
<<<<<<< HEAD
3. Three points, as the session's message put them, and the question of its last line:

   > 1. **接受 K1 剩下的情形**：你自己寫的 middleware 若把 `/channels/` 底下某條路由的請求改寫到 Tool，外站網頁就能執行那個 Tool。實測確認要兩者同時存在才會發生，只有 middleware 時網頁仍會被擋下。serve 頁已寫明，我建議接受。
   > 2. **確認 K8 條件的讀法**：你接受的條件之一是「某頁把 persistence 與旗標放在一起，就重新檢視」。照字面，現在就成立了，因為 serve 頁分別教了怎麼關旗標、怎麼接 persistence。我們讀成「某頁建議兩件一起做」才算，這比你看過的句子窄。你不同意的話，K8 就要開票。
   > 3. **可以關閉**，連帶確認兩件事：T-0054 擴大後的文字目前在它的分支上，要到 0.7.1 之後才進 `main`。依規則的字面不必等，但這是我的解讀。第二台 LAN 機器那項驗收維持不跑，照你 12 月 10 日的決定。

   「這三點都同意，並在 PR #112 合入後關閉 epic 0002 嗎？」 — 「三點都同意」.
4. The review of the record found that point 1 had told only part of it. The session's next message, shortened to its substance:

   > 我漏講的是另外兩種，剛才都實測過，**開了 bearer 也擋不住**：1. middleware 改寫到你自己的另一條路由。2. 自訂路由類別、改寫了 `matches()`：它拒絕某個請求後，同一個 router 裡範圍較寬的路由會接手，而且不受檢查。我建議比照接受：serve 頁不再寫明這些風險時，就重新檢視。這個條件也適用於你已同意的那一種，先前同樣沒有講清楚。

   「K1 剩下的另外兩種情形，也比照接受嗎？」 — 「也接受」.
=======
>>>>>>> origin/main

h11 has its own ticket, T-0062.

## Deliverable

<<<<<<< HEAD
- `OPEN-QUESTIONS.md`: OQ-023 confirmed; OQ-024 with the second case; OQ-026, the terms of the twelve accepted risks; OQ-027, the exception for K2, K3, K4 and K7.
- `chain-analysis.md`: the outcome under each decision, and that the epic is closed. `retrospective.md` and the HTML report point at it.
- `reports/T-0059/`: the reopening conditions, evaluated on `main`.

Not here: the text of T-0054 (epic 0005's session is the only writer of that epic's tickets), the 17 process proposals, and any code or shipped text.

## Acceptance criteria

1. Every acceptance and exception quotes the user's words, the text they answered, the date, and whether they were relayed. Nothing the user did not see is written as approved.
=======
- `OPEN-QUESTIONS.md`: OQ-023 confirmed; OQ-024 with the second case; OQ-026, the terms of the eleven accepted chains; OQ-027, the exception for K2, K3, K4 and K7.
- `chain-analysis.md`: the outcome under each decision, and what the epic still needs. `retrospective.md` and the HTML report point at it.
- `reports/T-0059/`: the reopening conditions, evaluated on `main`.

Not here: the text of T-0054 (epic 0005's session is the only writer of that epic's tickets), the 17 process proposals, any code or shipped text, and closing the epic.

## Acceptance criteria

1. Every acceptance and exception quotes the user's words, the text they answered, the date, and that they were relayed. Nothing the user did not see is written as approved.
>>>>>>> origin/main
2. Each crossing chain has a ticket or an exception, or is named as still open.
3. Each reopening condition was evaluated on `main`, and the result is in `reports/T-0059/conditions.md`.
4. Only `.proj.*` changes. `verify-project.py` and the record tests pass.
5. Stage 8: the HTML report is read in a browser. The other records run nowhere.

## 給使用者（zh-TW）

把你 2026-12-23 的決定寫進紀錄：

- T-0013 的三行更正指標保留（OQ-023）。
- K2、K3、K4、K7（`cantus tui` 的憑證被不該收到的人收到，或被 server 送回來顯示在畫面上）先記為例外，最遲由 0.7.1 之後第一個進入 stage 1 或 stage 4 的 epic 處理（OQ-027）。
<<<<<<< HEAD
- K5、K8 到 K12、K15 到 K17、K22、K23 接受，每條都寫明什麼情況要重新檢視（OQ-026）；K1 剩下的情形也一樣。K8 與 K12 保留你看過的句子，另外列出最少要查什麼。十二條的條件我逐一查過，目前都沒有成立；其中 K8 有一句照字面已經成立，你確認了我們的讀法。
- K6 剩下的部分由擴大後的 T-0054 處理；epic 0005 的 session 已在它的分支上改好（`e877223`），要到 0.7.1 之後才進 `main`。

你同意關閉 epic 0002，條件都已具備，所以紀錄寫成已關閉。
=======
- K5、K8 到 K12、K15 到 K17、K22、K23 接受，每條都寫明什麼情況要重新檢視（OQ-026）。K8 與 K12 保留你看過的句子，另外列出最少要查什麼。十一條的條件我逐一查過，目前都沒有成立；其中 K8 有一句照字面已經成立，請你確認我們的讀法。
- K6 剩下的部分由擴大後的 T-0054 處理；epic 0005 的 session 已在它的分支上改好（`e877223`），要到 0.7.1 之後才進 `main`。

這張票不會關閉 epic 0002。關閉前還需要你的三句話，寫在 `chain-analysis.md` 最後的「給使用者」。
>>>>>>> origin/main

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
<<<<<<< HEAD
  | conditions | `conditions.py`, `s3.py` and reading | twelve of twelve judged, none holds, K8's by the reading the user confirmed | AC 3 | `conditions.md` says what was only read |
  | content | two stage-6 axes | `reports/T-0059/stage6.md` | AC 1, AC 2, AC 3 | the first two answers are known only through the relay |
=======
  | conditions | `conditions.py`, `s3.py` and reading | eleven of eleven judged, none holds, K8's by a reading still to be confirmed | AC 3 | `conditions.md` says what was only read |
  | content | two stage-6 axes | `reports/T-0059/stage6.md` | AC 1, AC 2, AC 3 | the user's words are known only through the relay |
>>>>>>> origin/main
  | the HTML report | read in Chromium | see stage 8 | AC 5 | – |
- Stage 6 (2026-12-23): two axes, 0 high; findings and dispositions in `reports/T-0059/stage6.md`. Only `.proj.*` changed after it, so no delta review was run.
- Stage 8 (2026-12-23), in Chromium 156 on the file of `2ccc3f6`: the HTML report shows the new opening, the section on the decisions and the note above the questions; no sideways scroll, no
  external request.
<<<<<<< HEAD
- Third and fourth answers (2026-12-23), after stage 8: the records were changed for it on the same branch, before the merge. The report's changed sentences were checked in the file, not on screen.
- One more fresh `harness-reviewer` read the record of the third answer: 1 high, 3 medium, 9 low (`reports/T-0059/stage6.md`). The high led to the fourth question.
=======
>>>>>>> origin/main
- Two pull requests (2026-12-23): #112 was merged at `98ecc62`, with the first two answers. The third and fourth answers and the closing of the epic were written after that head and come in a second pull
  request from the same branch. The ticket was `done` on `main` in between, with a text that said the epic was not closed.
