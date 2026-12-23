---
id: T-0058
title: Keep the main checkout on main for the role files, and check which model a role ran on
epic: 0000-maintenance
status: done
blocked_by: []
lightweight_reason: Documentation of the collaboration process only, in docs/agents/claude-orchestration.md. No change to cantus/ runtime behaviour or public API, and no workflow, dependency, guard-script or test change, so stage 7 does not run either.
---

## Context

T-0050 moved three Claude roles to new models. Its stage 8 needed four runs: sessions in worktrees that
held the new role files still ran the old models while the main checkout sat on an old branch, and ran
the new ones after the main checkout moved to `main`. The advice in
`docs/agents/claude-orchestration.md` ("start a new session and confirm it in `/agents`") did not
cover an edited role and did not ask for the model that ran.

The evidence is `.proj.specs/0000-maintenance/reports/T-0050/stage8.txt` on the branch of
<https://github.com/schola-cantorum/cantus/pull/103>, not merged when this ticket was written. It is an
inference from before-and-after runs:

- the load path was never observed;
- every tested session had the main checkout's `.proj.handoffs` attached, so whether the main checkout
  is reached as the project root or through that directory is not told apart;
- whether a running process reloads role files is unknown. A session already running when the main
  checkout moved still ran the old model about 13 seconds later, but its own role files were old too.
  One conversation ran the old models, then the new one after its process had restarted following the
  move;
- the official page says an edited role file is picked up "within a few seconds" without a restart (read
  for T-0050 on 2026-12-22, recorded in that ticket). Text B is stricter than that page;
- every run was on Claude Code 2.1.354 in the desktop app;
- the first of T-0050's four runs did not record the main checkout's state. For runs 2 to 4, which role
  files were new or old is as reported by the sessions that ran them. The run that isolates the main
  checkout from the other attached directory (run 3) delegated only to the reviewer.

**Found after the texts were approved.** The official worktrees page
(<https://code.claude.com/docs/en/worktrees>, read 2026-12-23) documents the load path: "In a worktree
session you start from the desktop app, Claude Code reads project configuration such as settings, hooks,
skills, agents, commands, and `.mcp.json` servers from the main checkout's root." For other worktree
sessions it says of `.claude/skills` that in a worktree with its own directory "only that copy loads", and
that "the same read-through covers `.claude/agents`". So, by that page, texts A and B as first
approved and amended hold for desktop sessions only. No terminal session was tested here. `.proj.handoffs` holds no `.claude` directory, which
makes it an unlikely source. The user then chose the revision below, which states this scope.

**Decision.** On 2026-12-23 the user approved the two texts below and this ticket's id
(「採用並開 T-0058」), as relayed by the coordinating session.

Text A, added:

> Keep the main checkout on an up-to-date `main`. In T-0050's stage 8, sessions in worktrees ran the role definitions of the main checkout, not their own copy, so a main checkout left on an old branch kept the old models in use. This is inferred from before-and-after runs; the load path was not observed.

Text B, replacing the sentence that begins "After adding or renaming a role, start a new session" and ends
"may not see new role files.":

> After adding, renaming or editing a role, start a new Claude Code process, then delegate once without a `model` argument and read `model` and `effort` in that subagent's transcript. Until then, pass `model` when delegating: a process that was already running may still use the old definition.

**Amendment, 2026-12-23.** The stage 6 review found that text B did not say an edited role must first
reach the main checkout (SP-1). Asked whether text B should say so, the user answered 「補上這個條件」. The
wording of the added clause is the agent's. Text B as amended:

> After adding, renaming or editing a role, get the change into the main checkout first (see the next paragraph), start a new Claude Code process, then delegate once without a `model` argument and read `model` and `effort` in that subagent's transcript. Until then, pass `model` when delegating: a process that was already running may still use the old definition.

**Revision, 2026-12-23.** With the official worktrees page and the challenger's report in front of them,
the user was shown both texts below in full and answered 「採用修訂版」. They replace all earlier versions.

Text A, revised:

> Keep the main checkout on an up-to-date `main`. In a worktree session started from the desktop app, Claude Code reads agents, skills, hooks and settings from the main checkout's root, not from the worktree ([worktrees page](https://code.claude.com/docs/en/worktrees#what-worktrees-share-with-the-main-checkout), read 2026-12-23), so a main checkout left on an old branch keeps the old models in use. T-0050's stage 8 runs agree with this. By the same page, any other worktree session loads the worktree's own copy when it has one; this has not been tested here.

Text B, revised:

> After adding, renaming or editing a role, start a new Claude Code process, delegate once without a `model` argument, and read `model` and `effort` in that subagent's transcript. This confirms those two fields only, not a changed prompt or tool list. For desktop worktree sessions, merge the change and update the main checkout first (see the next paragraph). Until the check is done, pass `model` when delegating: the session may still use the old definition.

## Deliverable

- `docs/agents/claude-orchestration.md`, section "Changing the assignment": the revised texts A and B,
  re-wrapped to the file's width and not reworded.
- A list, for the user, of the other sentences in `docs/agents/`, `AGENTS.md` and `CLAUDE.md` that the
  two texts contradict or repeat, in `reports/T-0058/stage6.md`. None of them is changed here: each is
  a further process-rule change.
- Unchanged: `docs/agents/template-source.json`. It records the hash of the template's original file,
  not of the edited one, and T-0025, T-0043 and T-0050 left it too; `scripts/verify-project.py` does
  not compare it with this document.

## Acceptance criteria

1. With line breaks collapsed, the section contains the revised texts A and B exactly, the replaced
   sentence is gone, and nothing else in the document changes except line wrapping.
2. `python3 scripts/verify-project.py` passes, and no file changes outside
   `docs/agents/claude-orchestration.md`, this ticket and `.proj.specs/0000-maintenance/reports/T-0058/`.
3. Stage 8: the procedure of text B (as first approved), performed once. The revised
   text adds, for desktop sessions, that the main checkout is updated first; that was already so. In a Claude Code process started after the main
   checkout moved to `main`, one delegation to `harness-reviewer` without a `model` argument records
   `claude-opus-5-6` at `high` in that subagent's own transcript. This shows only that the
   steps can be carried out: every copy of the role file was the same, so the old procedure would have
   given the same result, and it cannot confirm text A.
4. `reports/T-0058/stage6.md` holds the list of other sentences, each with its file and line.

## 給使用者（zh-TW）

這張票把 T-0050 實測之後的兩項做法寫進 `docs/agents/claude-orchestration.md`：

- 主 checkout 要停在最新的 `main`。從桌面版 app 開的 worktree session，用的是主 checkout 的角色檔、skills、hooks 和設定，
  不是 worktree 自己那一份（官方 worktrees 頁，2026-12-23 讀取）；主 checkout 留在舊 branch，就會繼續用舊模型。
  照同一頁，其他 worktree session 在 worktree 有自己那一份時就用那一份，這點沒有實測。
- 新增、改名或修改角色之後，開新的 Claude Code process，不帶 `model` 委派一次，從那個 subagent 的紀錄檔確認模型和
  effort。這只能確認這兩個欄位。桌面版的 worktree session 要先合入修改並更新主 checkout。確認之前，委派時自己帶上 `model`。

桌面版的 session 要先合入才驗得到新角色，但流程要求 stage 8 在合入前完成。這個衝突不在這張票處理。

其他限制：實測都在 Claude Code 2.1.354 的桌面版；實測的 session 都掛了主 checkout 的 `.proj.handoffs`
（裡面沒有 `.claude`，不太可能是來源）；執行中的 process 會不會自己重新載入角色檔，還不知道；官方頁面說改過的角色檔幾秒內就會生效、不必重啟，所以這裡的做法比官方說法保守。

完成的樣子：文件寫的是你 2026-12-23 採用的修訂版，只重新斷行。照新步驟實際委派一次 reviewer（在修訂之前跑的，當時角色檔的
修改已經在主 checkout，條件也符合），紀錄檔顯示 Opus 5.6、effort `high`。其他文件裡和這兩段重複或衝突的句子列在 `reports/T-0058/stage6.md` 給你決定，這張票不改。

文件引用的 T-0050 實測紀錄已隨 PR #103 在 2026-12-23 合入 `main`。

## Comments

- Stages 1 and 4 (2026-12-23): the user's decision above, recorded instead of a new interview. One
  ticket, no split. The stage 4 `harness-challenger` gate was missed
  and was run late, after the PR was opened (stage 4 gate 補跑於 PR 開啟之後), on 2026-12-23. It ran
  `claude-opus-5-6` at `xhigh`. Verdict: conditional (「有條件」); it found the official page quoted above.
  The report and its dispositions went to the user in the conversation.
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
  | wording | three stage-6 reviews | `reports/T-0058/stage6.md` | AC 1 | the load path was not observed here; text A cites the official page |

- Stage 6 (2026-12-23): one fresh `harness-reviewer` run covering both axes, as the coordinating session
  asked, instead of the two runs `/code-review` describes. No high-severity finding. Dispositions and the
  list of other sentences: `.proj.specs/0000-maintenance/reports/T-0058/stage6.md`. A second full review, Spec axis only, ran
  the same day after the PR was opened, so the Spec axis has its own independent run. The first fixes touched
  only `.proj.*` files. The amendment of text B changed the document, so a fresh `harness-reviewer` read
  that fix diff on the Spec axis: no high-severity finding, dispositions in the same file. The one-off
  check of the texts was rerun against the amended text B and passed, and again
  against the revised texts A and B. A fresh `harness-reviewer` read the diff of that revision too: no
  high-severity finding, dispositions in the same file. Stage 7 does not run: the diff has no workflow,
  dependency or guard-script change.
- Stage 8 (2026-12-23): AC 3 met. The stage 6 delegation, without a `model` argument, ran
  `claude-opus-5-6` at `high` on Claude Code 2.1.354. Record: `reports/T-0058/stage8.txt`. It ran before
  text B was amended and revised and still satisfies the added condition: T-0050's role files were already in the main
  checkout when the process started.
- Landing order: PR #103, which holds the evidence this change cites, landed on `main` on 2026-12-23.
- 2026-12-23: status went back to `review` while the scope of the texts was open, and to `done` after the
  user chose the revision. Findings about the revised wording are listed in `stage6.md` for the user.
