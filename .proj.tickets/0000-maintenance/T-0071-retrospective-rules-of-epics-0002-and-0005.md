---
id: T-0071
title: Apply the adopted process proposals of the retrospectives of epics 0002 and 0005
epic: 0000-maintenance
status: todo
blocked_by: []
lightweight_reason: Changes AGENTS.md, CLAUDE.md, files under docs/agents/, docs/DOCS_RELEASE_SIGNOFF.md, the security-review and implement skill text in both runtime trees with docs/agents/skill-sources.json, OPEN-QUESTIONS.md and records only; no change to cantus/ runtime behaviour or public API.
---

## Context

None of the 17 proposals of epic 0002's retrospective was adopted, and epic 0005 ran into several of the same problems. On 2026-12-27 the user took the recommendations of `.proj.specs/0005-tui-availability/review/retrospective.md` (Comments).
That file's two tables hold each proposal, the recommendation and the file it changes; they are the scope of this ticket.

## Deliverable

The rules stand in the documents that the sessions read, and OQ-024 and OQ-025 can be closed.

## Acceptance criteria

- **A1, first:** P-1 (a ruling says what it lets through; a disposition names the siblings) and P-11 (oversight of sub sessions: its four points of epic 0002 and what epic 0005 adds).
- **A2, before 0.7.2 is released:** P-17, the quickstart's commands are typed as written before a release.
- **A3.** The others recommended "adopt": P-2 to P-8, P-10, P-12 (reworded), P-13 to P-15, the link of P-16, and Q-1 to Q-5, as the tables word them. Q-4 keeps a provisional coverage table for stage 6.
- **A4.** ST-31 and ST-32 of P-16 are recorded as dropped; P-9 waits for the next ticket of its kind.
- **A5.** OQ-024 is resolved by the clause of P-14. OQ-025 is closed item by item; what is left of its observation 11 is put to the user, one line each.
- **A6.** No sentence contradicts another rule: the list in `.proj.specs/0000-maintenance/reports/T-0058/stage6.md:96-131` is read first.
- Each new sentence is shown to the user before it lands.

## 給使用者（zh-TW）

把你同意的流程提案寫進規則文件，不改程式。先寫兩項最急的：裁定時要說清楚放行了什麼，以及主 session 監督子 session 的規則。發佈 0.7.2 之前，會加上「照 quickstart 逐條輸入指令」的檢查。每一句新規則合入前都會先給你看。

## Comments

- 2026-12-27, **opened by the user's decision.** Question: 「Epic 0005 的八項收尾決定都照建議嗎？」, below a table of the eight with a recommendation, a reason and what happens without a decision. Answer: 「都照建議」 (2026-12-27, in the close-out's session). The row said: 「流程提案」, recommendation 「用一張輕量票處理，先做 P-1、P-11；P-17 在 0.7.2 之前」.
- After that answer, reviews changed the wording of the rows of P-2, P-6, P-11, Q-4 and of OQ-025's observations 11 and 16 (`retrospective.md`). The user has not seen the new wording; it is shown with the sentences of this ticket.
