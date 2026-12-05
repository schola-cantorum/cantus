---
id: T-0031
title: Apply epic 0001's retrospective process decisions (ADR statuses, workflow rules) and open their follow-up tickets
epic: 0000-maintenance
status: review
blocked_by: []
lightweight_reason: Changes ADRs, docs/agents/*.md, docs/guide.md, pointer clauses in AGENTS.md, the tdd, implement and handoff skill text in both runtime trees, docs/agents/skill-sources.json, OPEN-QUESTIONS.md, the epic 0001 retrospective's status lines and Decision lines, the ticket's records under .proj.specs/0000-maintenance/reports/T-0031/ and ticket files only; no change to cantus/ runtime behaviour or public API.
---

## Context

At epic 0001's close-out the user deferred twelve retrospective decisions to the next epic's stage 1
(OQ-016). That stage 1 ran on 2026-12-05 for epics `0002-serve-hardening` and `0003-async-core`, and
the user accepted the retrospective's suggested option for each decision except 11 (options a and c) and 17 (moved to the alias-removal epic's stage 1) (`.proj.specs/0001-tool-rename-phase-one/review/retrospective.md`, "Decisions for the user").
The user also decided that ADR status changes and process-document changes land through this one
maintenance ticket, not on an epic's spec branch, before epic 0002 reaches stage 5.

## Deliverable

1. **ADR-0018 (decision 1, option a)**: status `accepted` as the general stage-8 rule, with
   `enforcement: manual` and an `## Enforcement` section; Scope restated in general terms (or an
   Amendment section); OQ-001 stays open for channel gateways and points at it. Amendment decided at
   the same stage 1: a CI job that installs the built package on the target OS runner and exercises a
   real process counts as stage-8 evidence for that OS surface when a feasibility probe has shown it
   non-vacuous (precedent: `.proj.specs/0003-async-core/reports/windows-ctrl-c-probe/`).
2. **ADR-0017 (decision 3, option a)**: status `accepted`, with `enforcement: manual` and an
   `## Enforcement` section so `tests/test_guardrail_config.py:750-778` passes; an Amendment that
   restates the delivery order by name: `0002-serve-hardening`, `0003-async-core`,
   `0004-async-surfaces`, a Gemma prompt epic only if needed (OQ-015), OQ-011's worker epic, then tool
   calling, context, permissions, session, Agent Skill loading with alias removal, subagents, lifecycle
   hooks. ADR-0015 and ADR-0016 stay `proposed` until `0003-async-core` lands.
3. **Process rules** (docs/agents/workflow.md, claude-orchestration.md, runtime.md, review.md and the
   project /tdd skill, both runtime trees where the rule is shared):
   - decision 6 (c): commit the approved test plan table and the stage-6 dispositions under
     `.proj.specs/<epic>/reports/T-NNNN/`;
   - decision 7 (a): a fix made after stage 6 or 7 that touches shipped files gets one fresh-context
     delta review of the fix diff before push;
   - decision 8 (a): Auto-fix on a ticket PR is limited to failures the ticket caused and never edits
     `.github/workflows/`, `scripts/` or dependency files; for #71, option (i): annotate T-0021 that
     its acknowledgement was removed in #71;
   - decision 10 (a): durable procedure moves into committed docs; handoffs carry state only and never
     reference archived handoffs;
   - decision 11 (a + c): epic size soft cap of about 8 tickets checked at stage 4, and a high round-2
     P1 count as a split signal;
   - decision 12 (a): R/G/P marking of test plan rows, with mutation results as evidence for G rows;
   - observation 16: every spec lists its trust boundaries;
   - stage 2/3 rule (`.proj.specs/0001-tool-rename-phase-one/review/retrospective.md`, "Candidate ADRs and rule changes", stage 2/3 rule): an AC whose stage-8 surface has never been run gets a feasibility
     probe and an in-AC vacuity rule before the spec freezes;
   - unrelated records do not ride on another ticket's or epic's branch.
4. **OPEN-QUESTIONS.md**: OQ-016 resolved with these outcomes; new entries, each with its reason for
   deferral, for the retrospective's two open-question candidates (reviewer-context isolation;
   phase-two inputs with no owner), the pointer from T-0013 to T-0020's D19, and the candidate
   exception clause for review.md's chain rule.
5. **Open the follow-up tickets** T-0032 (decision 4), T-0033 (decision 5) and T-0034 (decision 13),
   as files in this directory with `status: todo` (this commit already adds them).

6. **Scope widened at the stage-5 gate (user, 2026-12-06).** AGENTS.md gets pointer clauses only
   (hard rules 2 and 3, the layout, automated CI fixing); the implement and handoff skills in both
   trees and `docs/guide.md` point at the new rules; `docs/agents/skill-sources.json` records the
   skill edits. The process rules also carry over the standing rules that lived only in handoffs and
   session prompts (decision 10), the stage-8 harness hygiene (decision 1's sub-choice, written as
   procedure in workflow.md, not in the ADR) and the executor-brief rules (observation 5). Thresholds
   decided at the same gate: round 2 carrying more than five P1 findings is the split signal; 0000-maintenance
   prefactor tickets do not count toward the soft cap; "shipped files" are files outside `.proj.*`.
   An epic's `specs/` branch may carry the ticket file of a 0000-maintenance prefactor ticket that the epic's tickets are
   `blocked_by` (workflow.md, stage 9). Observations left without a rule go to a
   new open question with a revisit condition, not into OQ-016's resolution.

## Acceptance criteria

- `tests/test_guardrail_config.py` and `python3 scripts/verify-project.py` pass with ADR-0017 and
  ADR-0018 accepted.
- Each rule in Deliverable 3 appears in exactly one committed document, and the documents that
  previously stated the old practice point at it.
- OQ-016 is resolved and every item it indexes has an outcome or a recorded deferral.

## 給使用者（zh-TW）

把 epic 0001 retrospective 延到這次 stage 1 的流程決定落地：ADR-0018 改為 accepted 並允許「目標 OS runner 上裝好套件、跑真實行程的 CI job」在探測證明非空洞時算 stage 8 證據；ADR-0017 改為 accepted 並以名稱重寫交付順序；把 test plan table 入版控、stage 6／7 之後的修正要 delta review、Auto-fix 的權限、handoff 只記狀態、epic 大小規則、R/G/P 標記、信任邊界、探測規則等寫進流程文件；OQ-016 結案並把剩下的候選項目寫成待決問題；同時開出 T-0032～T-0034。

在 stage 5 關卡（2026-12-06）你核准擴大範圍：AGENTS.md 只加指向文字；兩棵樹的 implement、handoff skill、`docs/guide.md` 與
`skill-sources.json` 一起更新；handoff 與 session prompt 裡長期有效的規則、stage 8 harness 的操作程序、executor 交辦規則寫進
committed 文件。門檻：round 2 帶出超過五個 P1 是拆 epic 的訊號、prefactor 票不計入約 8 張的上限、「已出貨的檔案」指
`.proj.*` 以外的檔案。spec 分支可以帶自己的票 `blocked_by` 的 prefactor 票檔。沒有寫成規則的觀察放進新的待決問題 OQ-025。

## Comments

- Stage 5 coverage report (2026-12-06). The ticket changes no code or test code, so line coverage does
  not apply; G rows are measured by mutation (raw output was kept outside the repository and is
  summarised here). All mutations and checks were run again on the final tree, after the stage-6 and
  delta-review fixes; the results below are from that run.

  | Seam | Tests | Measured coverage | Acceptance criterion | Uncovered, and why |
  |---|---|---|---|---|
  | ADR check, `tests/test_guardrail_config.py` | the ADR loop (65 tests in the file) | control 65 passed; M1 `## Enforcement (amended)` in ADR-0018, M2 `enforcement: Manual`, M3 `enforcement` removed, M4 heading suffix in ADR-0017, M5 `enforcement` removed in ADR-0017: each 1 failed with the message naming that ADR's enforcement rule; each restored to 65 passed | AC1 | — |
  | `scripts/verify-project.py` | invocation-parity check | M6 `disable-model-invocation: true` added to the Claude tdd skill: `FAIL: Claude/Codex invocation policy differs: tdd`; restored: pass. A first attempt failed for the wrong reason (the backup file sat in the tree) and was redone with the backup outside it | AC1 | — |
  | `scripts/check_no_dev_paths.sh` | tracked-file scan | M7 an absolute home path (`/Users/` and a name) appended to workflow.md: exit 1 naming the line; restored: exit 0 | AC1 | untracked files are not scanned until committed; rerun before push |
  | whole repository | full pytest, ruff, mypy, docs build | 1961 passed, 3 skipped; ruff and mypy clean; `npm run docs:build` complete | AC1 | — |
  | rule inventory | stage 6 Spec axis, independent inventory | see `reports/T-0031/stage6.md` | AC2 | judged, not measured |
  | OQ-016 outcomes | stage 6 Spec axis | see `reports/T-0031/stage6.md` | AC3 | judged, not measured |
