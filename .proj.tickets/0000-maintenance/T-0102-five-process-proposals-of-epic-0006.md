---
id: T-0102
title: Write the five adopted process proposals of epic 0006 into the rules
epic: 0000-maintenance
status: done
blocked_by: [T-0101]
lightweight_reason: Process documents and one small check script. No change to cantus/, its public API or a dependency. W-2 lets a reviewer run things and W-4 adds a guard script, so stage 7 runs for both (ADR-0012).
---

## Context

The retrospective of epic 0006 (`.proj.specs/0006-token-recipient/review/retrospective.md`) made five proposals. On 2026-12-30 the coordinating session asked, among other points: 「採用五項流程改進，在 0.7.3 發佈後做。」, with 「都照建議嗎？」 at the end. The user: 「都照建議」.

## Deliverable

- **W-1:** a statement about what the program or a system does is marked *run* (with its file) or *read*; one that is only *read* goes into no page, guide or question to the user. `docs/agents/review.md`, `workflow.md` stages 6 and 7.
- **W-2:** one reviewer of stage 6 or 7 has a shell and a copy of the checkout, and tries the claims that matter most. The others go on reading only, and the committee's limits on what runs stay. `docs/agents/claude-orchestration.md`. (A role file was built and given up on 2026-12-31: `reports/T-0102/test-plan.md`.)
- **W-3:** fixes of texts are collected and reviewed once, with their whole paragraph, before the push; after that only what a reviewer calls P0 or P1 gets another review. Fixes of code stay under today's rule. `workflow.md`, "Fixes after stage 6 or 7".
- **W-4:** a small script stops stage 6 when a record is missing or not from the commit under review. `scripts/`, `workflow.md`.
- **W-5:** a question to the user is stored word for word as sent, with the answer, in the ticket on the same day. `workflow.md` stage 5; `review.md`, "Output".

## Acceptance criteria

1. Each of the five stands in the file named for it, in one place, and contradicts no other rule there or in `AGENTS.md`.
2. The script of W-4 fails for each kind of missing or stale record, shown by a test, and passes on the records of the last ticket that follows the rule.
3. The Codex copies of the skills and roles say the same where they repeat a rule.

## 給使用者（zh-TW）

把你同意的五項流程改進寫進規則：沒有實際執行過的說法不寫進頁面；審查者至少一位能執行程式；文字的修正集中起來只複查一次；用小程式檢查紀錄是否齊全；問你的問題和回答當天一字不差存下來。0.7.3 發佈之後才做，不影響 cantus 本身。

## Comments

- Opened by T-0101's session on 2026-12-30; the number was given by the coordinating session.
- 2026-12-31: done. Plan, coverage and why W-2 changed: `.proj.specs/0000-maintenance/reports/T-0102/`; stage 7: `.proj.specs/0000-maintenance/review/security-T-0102.md`; committee: `.proj.specs/_reports/committee-2026-12-31-t-0102/`. Stage 8: no surface of ADR-0018; the script was run on this branch (`check.txt`). Fixes were reviewed four times. The user is told with the merge: the limits of a reviewer that runs things rest on trust; F12 and F13 are accepted.
