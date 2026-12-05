---
id: T-0031
title: Apply epic 0001's retrospective process decisions (ADR statuses, workflow rules) and open their follow-up tickets
epic: 0000-maintenance
status: todo
blocked_by: []
lightweight_reason: Changes ADRs, docs/agents/*.md, the /tdd skill text, OPEN-QUESTIONS.md and ticket files only; no change to cantus/ runtime behaviour or public API.
---

## Context

At epic 0001's close-out the user deferred twelve retrospective decisions to the next epic's stage 1
(OQ-016). That stage 1 ran on 2026-12-05 for epics `0002-serve-hardening` and `0003-async-core`, and
the user accepted the retrospective's suggested option for each (`.proj.specs/0001-tool-rename-phase-one/review/retrospective.md`, "Decisions for the user").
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
   - stage 2/3 rule (`.proj.specs/0001-tool-rename-phase-one/review/retrospective.md:349`): an AC whose stage-8 surface has never been run gets a feasibility
     probe and an in-AC vacuity rule before the spec freezes;
   - unrelated records do not ride on another ticket's or epic's branch.
4. **OPEN-QUESTIONS.md**: OQ-016 resolved with these outcomes; new entries, each with its reason for
   deferral, for the retrospective's two open-question candidates (reviewer-context isolation;
   phase-two inputs with no owner), the pointer from T-0013 to T-0020's D19, and the candidate
   exception clause for review.md's chain rule.
5. **Open the follow-up tickets** T-0032 (decision 4), T-0033 (decision 5) and T-0034 (decision 13),
   as files in this directory with `status: todo` (this commit already adds them).

## Acceptance criteria

- `tests/test_guardrail_config.py` and `python3 scripts/verify-project.py` pass with ADR-0017 and
  ADR-0018 accepted.
- Each rule in Deliverable 3 appears in exactly one committed document, and the documents that
  previously stated the old practice point at it.
- OQ-016 is resolved and every item it indexes has an outcome or a recorded deferral.

## 給使用者（zh-TW）

把 epic 0001 retrospective 延到這次 stage 1 的流程決定落地：ADR-0018 改為 accepted 並允許「目標 OS runner 上裝好套件、跑真實行程的 CI job」在探測證明非空洞時算 stage 8 證據；ADR-0017 改為 accepted 並以名稱重寫交付順序；把 test plan table 入版控、stage 6／7 之後的修正要 delta review、Auto-fix 的權限、handoff 只記狀態、epic 大小規則、R/G/P 標記、信任邊界、探測規則等寫進流程文件；OQ-016 結案並把剩下的候選項目寫成待決問題；同時開出 T-0032～T-0034。

## Comments
