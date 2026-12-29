---
id: T-0079
title: Settle the process rules and small texts that the release review of 0.7.2 questioned
epic: 0000-maintenance
status: done
blocked_by: []
lightweight_reason: Rules, records and tickets only, and one ruff exception in pyproject.toml for two evidence scripts. No change to cantus/, workflows, dependencies, guard scripts or tests. Stage 7 runs, because approval rules change (question 4).
---

## Context

Questions for the user, each with what the rules say now:

1. **Delegated test plans.** What stays with the user (workflow.md, stage 5) names no workflow, no dependency, no guard script and no accepted security finding. Add them?
2. **Who settles.** A session that started the author of a plan may settle it, as long as its brief held no part of the plan, and it judges that itself. Keep?
3. **ADR-0012 and ADR-0014** do not mention that a test plan can be approved by delegation. Add a dated line?
4. **Stage 7** does not run when the rules or settings of the agents change (`AGENTS.md`, `docs/agents/`, `.claude/`, `.agents/`, `.codex/`, `.mcp.json`). Should it?
5. **Later rounds.** A second fix is reviewed again when it changes code, tests or what a text says about behaviour. A workflow or a dependency is not named. Add them?
6. **An approval** names its head commit in practice, not in hard rule 6. Write it down? And should the session that acts read the user's answer at its source?
7. **The release checklist** reads OQ-026 and OQ-028 again, not OQ-027, and does not say that only the user signs. Add both?
8. **`scripts/check_no_dev_paths.sh`** looks for home folders and, in `docs/site` only, for some shapes of credentials. Widen it to temporary folders and to the whole repository, with a list of exceptions? That part is a guard script: stage 7, and a ticket of its own.
9. **The version string** of a release is changed by hand in about ten files. A test that they agree?

Beside them one text: `notebooks/task_template.ipynb` offers `main` as a version, which Colab does not support for now. The badges open the `v0.7.1` tag, so it matters only when Colab comes back.

## Deliverable

An answer to each question, by the committee to which the user gave them, and the texts changed accordingly; the committee's record, a rule for the committee, and its decisions in the tickets and open questions they belong to.

## Acceptance criteria

- Each question has an answer with its date.
- `verify-project.py` and `tests/test_collaboration_workflow.py` pass.

## 給使用者（zh-TW）

安全審查對流程規則提出九個問題，例如哪些事不能由 session 代替你核准、修改 agent 規則時要不要做安全審查、核准時要不要一定寫明 commit。都不影響 0.7.2 的使用者。你把這些題目交給五個模型的委員會決定，這張票照它們的決議修改文字，收錄紀錄，並新增一條委員會的規則。

你在 2026-12-29 決定：之後才開的票，測試計畫也由委員會審定，到 epic 0003 開始為止；之後遇到選擇仍開委員會，直到你說停；T-0065（掛了 LINE 或 Discord channel 時，webhook 大小沒有上限）延後，最晚在課堂公開 webhook 之前做；K10（bot 程式和 server 一起執行的風險）重新看過後繼續接受。

## Comments

**The user's words**, relayed by the coordinating session.

- 2026-12-28, the task: 「直接做到 epic 3 前，所有問題都照你的建議，但是你要找 astra、sol、sonnet、neon 與你（clean context）做委員會確認」, then 「當要選擇是，開委員會先各自調查，然後討論決議，都要留下紀錄」.
- 2026-12-29, question 「要啟動這四個 session，並讓委員會審定 epic 0003 之前各票（包括 T-0084 和 T-0072）的測試計畫嗎？」, answer 「啟動，由委員會審定」. The four sessions of that message: T-0080, T-0079 with T-0043, T-0081, and epic 0006.

**Answers of the committee, 2026-12-29.** Votes, minority opinions and all texts: `.proj.specs/_reports/committee-2026-12-29-before-0003/`. The votes in its README agree with the JSON at the end of each of the ten answers (compared by a script).

| Question | Answer | Vote | Text |
|---|---|---|---|
| 1 | only what widens the permissions or secrets of CI, adds or loosens a source of dependencies, weakens a guard or accepts a security finding; in doubt, the user | 5:0 | workflow.md, "A delegated approval" |
| 2 | stays; the record says in one sentence what the brief held | 5:0 | the same |
| 3 | one dated line in each | 5:0 | ADR-0012, ADR-0014 |
| 4 | only for permissions, tools, hooks, executable commands, MCP servers or approval rules | 5:0 | workflow.md, "Lightweight path"; AGENTS.md; ADR-0012 |
| 5 | yes | 5:0 | workflow.md, "Fixes after stage 6 or 7" |
| 6 | PR and head commit are named; the acting session reads the original answer; a new head is asked again | 4:1 (Opus: a quoted relay is enough) | AGENTS.md, hard rule 6; claude-orchestration.md |
| 7 | both | 5:0 | DOCS_RELEASE_SIGNOFF.md |
| 8 | no | 5:0 | none |
| 9 | at a release only, over a named list | 5:0 | DOCS_RELEASE_SIGNOFF.md |

The other decisions of the record: OQ-027, OQ-015 (0.7.3, and the first step of epic 0003), T-0065, T-0076, T-0077, T-0078, and T-0034 (waits for T-0072). The crash at exit, the channel pages, the version tests and the interrupt tests get tickets on branches of their own.

The notebook was not voted on. Two members (Astra, Opus) would leave it until Colab comes back, and so it is; noted at OQ-015.

**Beyond the nine.** workflow.md has a section on the committee. From the user's words above: who sits on it, alone first, then a discussion, a record, the test plans. From the coordinating session's brief: majority, public content only for other vendors, and that it stands until the user ends it. From this ticket, after the reviews: when it is asked, three votes, nothing secret or unpublished in the record, a read-only public clone or pasted files, that it may only recommend on what is the user's, not its own powers, who puts a plan to it.

**Answers of the user, 2026-12-29**, relayed by the coordinating session. Question: 「要核准合入 PR 134（`ae76df9`），並且九題都照建議嗎？」, below a table of the nine. Answer: 「核准合入，九題都照建議」. The rows for this ticket:

- 「bot 程式和 server 一起執行的風險（K10），重新看過後繼續接受」: OQ-026.
- 「之後才開的票，測試計畫也由委員會審定，到 epic 0003 開始為止」: workflow.md, "The committee"; stage 5 allows it when the words say so.
- 「epic 0003 開始後，遇到選擇仍開委員會，直到你說停」: as written. They had been told that who settles the test plans then is asked again.
- 「webhook 大小上限（T-0065）延後，最晚在課堂公開 webhook 之前做」: T-0065.
- 「修 proxy 密碼外洩（T-0076）不寫 spec，審查照做」: T-0076, on its own branch.

**The record's README** differed from the answers in three places and left one file name unexplained. The coordinating session, which wrote it, asked for a dated correction at its end; the table and the answers are unchanged.

**Stage 5.** No test code changes, so no test plan needed approval. Checks: `verify-project.py`, `tests/test_collaboration_workflow.py`, `tests/test_distribution_config.py`, ruff, mypy, `check_no_dev_paths.sh`.

**Stages 6 and 7.** `.proj.specs/0000-maintenance/reports/T-0079/stage6.md`, `.proj.specs/0000-maintenance/review/security-T-0079.md`.

**Stage 8.** Texts have no running surface. Read by reviewers (stage 6).
