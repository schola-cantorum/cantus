---
id: T-0032
title: Triage the review items left unanswered at push in T-0014 to T-0019
epic: 0000-maintenance
status: todo
blocked_by: []
lightweight_reason: Produces a triage record and at most three follow-up maintenance tickets; no change to cantus/ runtime behaviour or public API.
---

## Context

Retrospective decision 4 (`.proj.specs/0001-tool-rename-phase-one/review/retrospective.md`), accepted by the user on 2026-12-05 at the stage 1 of
`0002-serve-hardening` and `0003-async-core` (opened by T-0031): the items listed there in seven
groups (page-content defects, migration-guide structure, test hygiene, docstrings, docs/api generator
and checker self-tests, optional hardening sentences, declined refactors) are triaged once.

## Deliverable

A disposition for every item (fix / record as known and drop / defer to a named epic), recorded in
this ticket's Comments, and at most three new `0000-maintenance` tickets for the fixes. The declined
refactors (T-0012 S6-19, T-0013 S-10) are dropped.

## Acceptance criteria

- Every item named in decision 4's groups has exactly one disposition.
- No more than three new tickets are opened.

## 給使用者（zh-TW）

把 T-0014～T-0019 推送時沒處理的 review 項目一次分類完畢：每項標成修、記為已知後放掉、或延到指定 epic；需要修的最多整理成三張 maintenance 票，已婉拒的 refactor 直接放掉。

## Comments
