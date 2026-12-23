---
id: T-0058
title: Say that worktree sessions run the main checkout's role files, and how to check which model ran
epic: 0000-maintenance
status: review
blocked_by: []
lightweight_reason: Documentation of the collaboration process only, in docs/agents/claude-orchestration.md. No change to cantus/ runtime behaviour or public API, and no workflow, dependency, guard-script or test change, so stage 7 does not run either.
---

## Context

T-0050 moved three Claude roles to new models. Its stage 8 needed four runs: sessions in worktrees that
held the new role files still ran the old models while the main checkout sat on an old branch, and ran
the new ones after the main checkout moved to `main`. The advice in
`docs/agents/claude-orchestration.md` ("start a new session and confirm it in `/agents`") neither
covered an edited role nor would have shown this.

The evidence is `.proj.specs/0000-maintenance/reports/T-0050/stage8.txt` on the branch of
<https://github.com/schola-cantorum/cantus/pull/103>, not merged when this ticket was written. It is an
inference from before-and-after runs:

- the load path was never observed;
- every tested session had the main checkout's `.proj.handoffs` attached, so whether the main checkout
  is reached as the project root or through that directory is not told apart;
- whether a running process reloads role files is unknown. One process that restarted after the main
  checkout was updated did read the new files.

**Decision.** On 2026-12-23 the user approved the two texts below and this ticket's id
(「採用並開 T-0058」), as relayed by the coordinating session.

Text A, added:

> Keep the main checkout on an up-to-date `main`. In T-0050's stage 8, sessions in worktrees ran the role definitions of the main checkout, not their own copy, so a main checkout left on an old branch kept the old models in use. This is inferred from before-and-after runs; the load path was not observed.

Text B, replacing the sentence that begins "After adding or renaming a role, start a new session" and ends
"may not see new role files.":

> After adding, renaming or editing a role, start a new Claude Code process, then delegate once without a `model` argument and read `model` and `effort` in that subagent's transcript. Until then, pass `model` when delegating: a process that was already running may still use the old definition.

## Deliverable

- `docs/agents/claude-orchestration.md`, section "Changing the assignment": texts A and B, re-wrapped to
  the file's width and not reworded.
- A list, for the user, of the other sentences in `docs/agents/`, `AGENTS.md` and `CLAUDE.md` that the
  two texts contradict or repeat. None of them is changed here: each is a further process-rule change.
- Unchanged: `docs/agents/template-source.json`. It records the hash of the template's original file,
  not of the edited one, and T-0025, T-0043 and T-0050 left it too; `scripts/verify-project.py` does
  not compare it with this document.

## Acceptance criteria

1. With line breaks collapsed, the section contains texts A and B exactly, the replaced sentence is gone,
   and nothing else in the document changes except line wrapping.
2. `python3 scripts/verify-project.py` passes, and no file changes outside
   `docs/agents/claude-orchestration.md`, this ticket and `.proj.specs/0000-maintenance/reports/T-0058/`.
3. Stage 8: the procedure of text B, performed once. In a Claude Code process started after the main
   checkout moved to `main`, one delegation to `harness-reviewer` without a `model` argument records
   `claude-opus-5-6` at `high` in that subagent's own transcript.

## 給使用者（zh-TW）

這張票把 T-0050 實測學到的兩件事寫進 `docs/agents/claude-orchestration.md`：

- 主 checkout 要停在最新的 `main`。在 worktree 開的 session，實測時用的是主 checkout 的角色檔，不是
  worktree 自己那一份；主 checkout 留在舊 branch，就會繼續用舊模型。這是從前後幾次執行推論的，沒有直接看到載入路徑。
- 新增、改名或修改角色之後，要開新的 Claude Code process，不帶 `model` 委派一次，再從那個 subagent 的紀錄檔
  確認模型和 effort。確認之前，委派時自己帶上 `model`。

兩段文字照你 2026-12-23 核准的版本，只重新斷行。其他文件裡和這兩段重複或衝突的句子只列出來給你決定，這張票不改。

## Comments

- Stages 1 and 4 (2026-12-23): the user's decision above, recorded instead of a new interview. One
  ticket, no split. No `harness-challenger` run was made in this session for the stage 4 gate: the user
  had already approved the exact texts and the ticket.
- Stage 5 (2026-12-23). No test code changes, so the table needs no approval (workflow.md, lightweight
  path; T-0046, T-0047 and T-0050 did the same); it is recorded here.

  | Kind | Seam | Test intent | Scope | Acceptance criterion | Boundary conditions |
  |---|---|---|---|---|---|
  | check (one-off, no mutation claimed) | the document against the quotes in this ticket, whitespace collapsed | texts A and B are present word for word; undoing them gives back `main`'s document | whole file | AC 1 | says nothing about whether the texts are true |
  | check (one-off, no mutation claimed) | `git diff --name-only` against `main` | only the listed paths change | whole branch | AC 2 | — |
  | check (existing) | `python3 scripts/verify-project.py` | passes | repository | AC 2 | it does not read this section |
  | P | the section in its context | the texts fit the section and match the T-0050 evidence | "Changing the assignment" | AC 1 | judged at stage 6 |

  "check" rows are outside R/G/P, as in T-0046, T-0047 and T-0050. AC 3 is stage 8.
- Coverage report (2026-12-23).

  | Seam | Tests | Measured coverage | Acceptance criterion | Uncovered, and why |
  |---|---|---|---|---|
  | the two texts | one-off script, whitespace collapsed | A and B present once each; the replaced sentence gone; undoing both gives `main`'s document | AC 1 | — |
  | paths | `git diff --name-only` against `main` | only the paths AC 2 lists | AC 2 | — |
  | structure | `scripts/verify-project.py` | PASS | AC 2 | it does not read this section |
  | wording | one stage-6 review | `reports/T-0058/stage6.md` | AC 1 | the load path itself stays unobserved, as text A says |
