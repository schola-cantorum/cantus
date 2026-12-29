---
id: T-0034
title: Add a CI job that tests the declared lower bounds of direct dependencies
epic: 0000-maintenance
status: processing
blocked_by: [T-0072]
lightweight_reason: Adds a CI job and a script it runs, and raises three lower bounds; no change to cantus/ runtime behaviour or public API. A workflow, a script and dependency declarations change, so stage 7 runs.
---

## Context

Retrospective decision 13, option (a) (`.proj.specs/0001-tool-rename-phase-one/review/retrospective.md`), accepted by the user on 2026-12-05 (opened by T-0031):
declared lower bounds such as FastAPI 0.115 and Textual 8.0 are never installed in CI (T-0012:201,
:270; T-0013:135, :168).

## Deliverable

A CI job that resolves direct dependencies at their lowest declared versions (`uv` resolution
`lowest-direct`) and runs the test suite for the extras that declare those bounds.

## Acceptance criteria

- The job runs on pull requests and on `main`, and fails when a declared lower bound does not work.
- Stage 7 (workflow change) is recorded.

## 給使用者（zh-TW）

加一個 CI job，用各直接相依套件宣告的最低版本（`lowest-direct`）安裝並跑測試，確認 FastAPI 0.115、Textual 8.0 這類下限真的能用。這是 workflow 變更，要過 stage 7。

## Comments

- 2026-12-29: waits for T-0072, by the committee (`.proj.specs/_reports/committee-2026-12-29-before-0003/README.md`, first row).
