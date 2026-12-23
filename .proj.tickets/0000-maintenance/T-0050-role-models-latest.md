---
id: T-0050
title: Move the reviewer, challenger and executor roles to Opus 5.6 and Sonnet 5.6
epic: 0000-maintenance
status: done
blocked_by: []
lightweight_reason: Changes the model frontmatter value in three .claude/agents/ role files and the matching role table, reasons and prompting notes in docs/agents/claude-orchestration.md. No change to cantus/ runtime behaviour or public API, and no workflow, dependency, guard-script or test change, so stage 7 does not run either.
---

## Context

The user decided on 2026-12-22, verbatim: 「驗證角色（challenger、reviewer、executor）的分工不變，但都要升級成最新的模型。這件事本身要走一張輕量票」.
The reviewer and the challenger go to `claude-opus-5-6`; the executor goes to the newest Sonnet,
to be confirmed against the official documentation; the researcher keeps `inherit`; the pinned
efforts stay (`high`, `xhigh`, `medium`).

Official pages read on 2026-12-22:

- <https://platform.claude.com/docs/en/models/overview>: the "Latest models" table gives the Claude
  API IDs `claude-opus-5-6` and `claude-sonnet-5-6`. No newer Opus or Sonnet is listed. Both default
  to effort `medium`.
- <https://platform.claude.com/docs/en/build-with-claude/prompt-engineering/prompting-claude-opus-5-6>
  and <https://platform.claude.com/docs/en/build-with-claude/prompt-engineering/prompting-claude-sonnet-5-6>:
  both exist. Neither says anything about code review, so the reason this project gives today for the
  reviewer's model (the Opus 5.5 page's code-review results) cannot be carried over to 5.6.
- <https://www.anthropic.com/claude-opus-5-6-and-sonnet-5-6> (launch post): on Anthropic's
  internal CVE Rediscovery evaluation, run with cyber and bio safeguards off, Opus 5.6 scores 91.2%
  and Opus 5.5 81.2%. One customer, searching for known vulnerabilities from source, reports 75.4%
  against 46% and "more false positives"; another, replaying nine production investigations, reports
  "about a third of the false or unsupported claims". None of this is about code or spec review.
- <https://platform.claude.com/docs/en/build-with-claude/effort>: a level does not produce the same
  amount of thinking on 5.6 as on 5.5; start at `medium` and test other levels.
- <https://code.claude.com/docs/en/model-config>: "Use Claude Code v2.1.354 or later with Opus 5.6
  and Sonnet 5.6." Below a model's minimum the API answers 400 "Claude Code … does not support this
  model" (<https://code.claude.com/docs/en/errors>), not the "unrecognized model error" that
  `claude-orchestration.md` names today.
- <https://code.claude.com/docs/en/sub-agents>: an edited role file is picked up "within a few
  seconds" without a restart. Stage 8's run 1 did not see that, but the edited copy may not
  have been the one in use (runs 2 to 4). A `model` argument on
  the delegation overrides the role file.
- <https://code.claude.com/docs/en/model-config>, "Subagents switch or fail without asking": a request
  the safety classifiers flag re-runs on another model or fails. For cybersecurity the fallback of
  Opus 5.6 is Opus 4.8, as it was for Opus 5.5.
- <https://platform.claude.com/docs/en/models/opus-5-6/whats-new-opus-5-6>: Opus 5.6 requires 30-day
  data retention unless the organization is eligible for zero data retention; Opus 5.5 does not.

## Deliverable

- `.claude/agents/harness-reviewer.md`, `.claude/agents/harness-challenger.md`:
  `model: claude-opus-5-6`.
- `.claude/agents/harness-executor.md`: `model: claude-sonnet-5-6`.
- `docs/agents/claude-orchestration.md`: the role table, the reasons, the list of prompting pages,
  the notes under "The differences that most often change the text", and, in "Changing the
  assignment", the minimum Claude Code version and the error an older one gives. Each statement about
  a 5.6 model comes from a page above.
- Unchanged: every `effort:` value, role names, tools and prompts; `harness-researcher`; `.codex/`
  (its roles pin no model); `scripts/`; `tests/`; `docs/agents/template-source.json`, whose hashes
  record the template's original files (T-0025 and T-0043 left them too); and
  `docs/agents/skill-sources.json`, whose `claude_tuned_for` records a `/tune-skills` run.

## Acceptance criteria

1. The three role files differ from `main` in their `model:` line only, with the IDs above.
2. In `docs/agents/claude-orchestration.md` the table matches the role files, no reason attributes a
   5.5 page's result to a 5.6 model, every added link resolves, and the statement that none of this
   has been measured here stays.
3. `python3 scripts/verify-project.py` passes, and no file changes outside `.claude/agents/`,
   `docs/agents/claude-orchestration.md`, this ticket and
   `.proj.specs/0000-maintenance/reports/T-0050/`.
4. Stage 8, on the surface that runs the behaviour: in a Claude Code session of version 2.1.354 or
   later on a checkout that holds this change, one delegation to each of the three roles without a
   `model` argument succeeds, and each subagent's own transcript
   (`~/.claude/projects/<project>/<session>/subagents/agent-<id>.jsonl`) records the expected model
   and effort: `claude-opus-5-6` at `high` (reviewer) and `xhigh` (challenger), `claude-sonnet-5-6`
   at `medium` (executor). The main session's transcript is not evidence: that session can itself
   run Opus 5.6.

## 給使用者（zh-TW）

這張票把三個驗證角色換成目前最新的模型：reviewer 和 challenger 用 Opus 5.6，executor 用 Sonnet 5.6
（官方模型列表於 2026-12-22 確認）。分工、effort、工具和角色說明都不變，researcher 仍然跟著 session 的模型。

文件裡關於如何替這三個角色寫交辦內容的提醒，也依 5.6 的官方頁面更新。

有五件事要知道：

- 官方的 Opus 5.6 prompting 頁沒有提到 code review 的表現。文件原本用「5.5 的 code review 比較強」當理由，
  這次改寫成「這是使用者的選擇，沒有實測」。發布公告也沒有，跟審查比較接近的是找漏洞的表現：Anthropic 內部評測中 5.6 是 91.2%、5.5 是
  81.2%（評測時關閉了資安與生物類的安全防護）。公告裡有兩則不同工作的客戶說法：一家找已知漏洞，找到的變多
  （75.4% 對 46%），誤報也變多；另一家重查正式環境的問題，錯誤或沒有根據的說法只剩約三分之一。
- 實際使用時安全防護是開著的：資安審查的請求如果被攔下，會改用 Opus 4.8 重跑或直接失敗，這點和 5.5 時相同。
- 主 session 若也跑 Opus 5.6，它和 reviewer、challenger 就是同一個模型，獨立性只剩全新的 context、角色與
  effort。主 session 跑 Fable 5.2 時沒有這個問題。
- 官方要求 Claude Code 2.1.354 以上才能用這兩個模型。桌面版 app 內建的已經是 2.1.354；終端機的 `claude`
  在 2026-12-22 是 2.1.345，合入前要先執行 `claude update`、
  確認版本到了 2.1.354 並重開 session，否則從終端機委派這三個角色可能會失敗（沒有實測）。
- Opus 5.6 要求保留資料 30 天（符合零保留資格的組織除外），Opus 5.5 沒有這項要求。

**最後的實測在 2026-12-23 通過。** 前三輪委派跑的都還是舊模型，把主 checkout 切到新的 `main` 之後，新開的
session 三個角色都跑在新模型上。前後對照強烈支持這個推論：這幾個在 worktree 裡開的 session，用的是主 checkout 的
角色檔，不是 worktree 自己的那份。測試的 session 都附加了主 checkout 裡的 `.proj.handoffs`，所以還分不出是哪條路徑載入的。
在這種設定下，主 checkout 停在舊 branch 時，角色可能也會是舊的。

## Comments

- Stage 1 and 4 (2026-12-22): the user's decision above, recorded instead of a new interview. One
  ticket, no split. The stage 4 `harness-challenger` gate ran before this went to the user; verdict
  conditional (「有條件」), and its conditions are worked into this text. The user approved the ticket and the proposed
  wording on 2026-12-22.
- Stage 5 (2026-12-22). No test code changes, so the table needed no approval (workflow.md,
  lightweight path; T-0046 and T-0047 did the same); it is recorded here.

  | Kind | Seam | Test intent | Scope | Acceptance criterion | Boundary conditions |
  |---|---|---|---|---|---|
  | check (one-off, no mutation claimed) | `git diff` against `main` | only the `model:` line changes in each role file; only the listed paths change | whole branch | AC 1, AC 3 | — |
  | check (one-off, no mutation claimed) | links in `claude-orchestration.md` | every external link answers 200 | that file | AC 2 | says nothing about the content |
  | check (existing) | `python3 scripts/verify-project.py` | passes | repository | AC 3 | it does not read the Claude roles' `model:` |
  | P | `claude-orchestration.md` | each 5.6 statement matches its source page; the table matches the role files; "None of this has been measured here" stays | reasons, table and notes | AC 2 | judged at stage 6 against the fetched pages |

  "check" rows are outside R/G/P, as in T-0046 and T-0047. AC 4 is stage 8, below.

- Coverage report (2026-12-22).

  | Seam | Tests | Measured coverage | Acceptance criterion | Uncovered, and why |
  |---|---|---|---|---|
  | role files | `git diff` against `main` | one line changed in each of three files, `model:` only | AC 1 | — |
  | links | `curl` on every external link in the document | all 12 answer 200 | AC 2 | content is the P row's |
  | structure | `scripts/verify-project.py` | PASS | AC 3 | no committed check compares the table with the role files |
  | wording | two stage-6 reviewers and a review of the fix | `reports/T-0050/stage6.md` | AC 2 | what the pages say may change after 2026-12-22 |

- Before the merge, for the user: the terminal `claude` on the maintainer's machine is 2.1.345 (seen
  2026-12-22; the desktop app bundles 2.1.354). Run `claude update` and check that the version is at
  least 2.1.354 (the stable channel may lag behind), then start a new session. Whether 2.1.345 really fails was not tested.

- Follow-up for the user: `claude_tuned_for` in `skill-sources.json` still names `claude-opus-5-5`,
  while the main session now runs another model. Whether to run `/tune-skills` is the user's decision.

- Stage 6 (2026-12-22): Standards and Spec reviews and a review of the fixes. Dispositions:
  `.proj.specs/0000-maintenance/reports/T-0050/stage6.md`. Stage 7 does not run (lightweight path: no
  workflow, dependency or guard-script change).

- Stage 8, run 1 (2026-12-22): **not met.** In the session that made the edit (desktop app, Claude Code
  2.1.354), about five minutes after it, one delegation to each role without a `model` or `effort`
  argument ran `claude-opus-5-5` at `high`, `claude-opus-5-5` at `xhigh` and `claude-sonnet-5-5` at
  `medium`. Two causes were considered then: the session had not reloaded the files (still not settled),
  or an attached checkout supplied old copies (not enough: in run 3 that checkout was new and the old
  model still ran). PR #97 merged on 2026-12-22 on the user's instruction, with the ticket at `review`.

- Stage 8, runs 2 to 4 (2026-12-23): **AC 4 is met by run 4.** Runs 2 and 3, in new sessions on
  worktrees that held the change, still ran the old models; the main checkout was on an old branch.
  The user had it switched to `main`. Run 4, in a session started after that, on `60371a8` with version
  2.1.354 and no `model` or `effort` argument: reviewer `claude-opus-5-6` at `high`, challenger
  `claude-opus-5-6` at `xhigh`, executor `claude-sonnet-5-6` at `medium`. Agent ids and field values:
  `reports/T-0050/stage8.txt`.
  - Inference, not observed directly: these worktree sessions took their role definitions from the main
    checkout's `.claude/agents/`, ahead of the worktree's own copy. All of them also had the main
    checkout's `.proj.handoffs` attached, so the route is not known. If it is the project root, this
    differs from the official page (the definition closest to the working directory is used); if it is
    the attached directory, the page does not say which copy wins.
  - Not settled: whether a running Claude Code process picks up a change. Until a process has started
    after the main checkout was updated, pass a `model` argument when delegating.

- Open for the user, not changed here because they are process rules: `claude-orchestration.md` does not
  say that the main checkout must stay on an up-to-date `main` for the pinned models to apply, and its
  "After adding or renaming a role, start a new session" does not cover editing an existing role.
  Where to state the interim `model` argument advice above belongs to the same decision.
