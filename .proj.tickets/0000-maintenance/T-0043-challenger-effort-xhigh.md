---
id: T-0043
title: Raise harness-challenger effort from high to xhigh
epic: 0000-maintenance
status: done
blocked_by: []
lightweight_reason: Changes one frontmatter value in .claude/agents/harness-challenger.md and the matching role table row and rationale in docs/agents/claude-orchestration.md. No change to cantus/ runtime behaviour or public API, no workflow, dependency or guard-script change, no test code.
---

## Context

T-0025 pinned `harness-challenger` (the metacognition role) to `claude-opus-5-5` at effort
`high`, the same effort as `harness-reviewer`. The maintainer asked on 2026-12-05 to raise the
challenger to `xhigh`.

## Deliverable

- `.claude/agents/harness-challenger.md`: `effort: xhigh`; model, name, tools and prompt unchanged.
- `docs/agents/claude-orchestration.md`: the role table row reads effort `xhigh`, and the
  rationale says the challenger runs one step above the reviewer.
- Unchanged: `harness-reviewer`, `harness-executor`, `harness-researcher`, `.codex/`, `.agents/`,
  scripts and tests.

## Acceptance criteria

- `python3 scripts/verify-project.py` passes.
- No file under `cantus/`, `.codex/`, `.agents/`, `scripts/` or `tests/` changes.
- Stage 8, on the surface that runs the behaviour: in a new Claude Code session, one delegation
  to `harness-challenger` succeeds with the role at `xhigh`.

## 給使用者（zh-TW）

這張票把 `harness-challenger`（後設認知角色）的 effort 從 `high` 提高到 `xhigh`，模型仍是
Opus 5.5，比 reviewer 高一級。`claude-orchestration.md` 的角色表和說明同步更新。
新設定要在新開的 Claude Code session 才生效。

## Comments

- 2026-12-05: `python3 scripts/verify-project.py` PASS (static checks only).
- 2026-12-05: stage 8 not yet run: needs a new Claude Code session.
- 2026-12-29: **stage 8 is met by run 4 of T-0050** (`.proj.specs/0000-maintenance/reports/T-0050/stage8.txt`, "RUN 4", 2026-12-23), so it was not run again. Surface: Claude Code 2.1.354 in the desktop app, a session started
  after the main checkout had this change, no `model` or `effort` argument. The transcript of the delegation to `harness-challenger` was read again on 2026-12-29: `effort` is `xhigh` in both of its answers (four records), the model is `claude-opus-5-6`, and it ended by returning its result.
  T-0050 had moved the model from Opus 5.5 to 5.6 in between; the effort is what this ticket changed, and the role file on `main` still says `xhigh`.
