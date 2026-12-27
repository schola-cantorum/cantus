---
id: T-0079
title: Settle the process rules and small texts that the release review of 0.7.2 questioned
epic: 0000-maintenance
status: pending
blocked_by: []
pending_reason: Low findings of the release review of 0.7.2, which the user moved to tickets after the release (2026-12-27). They are the user's rules, so each needs the user's answer before a text changes.
pending_evidence: docs/agents/workflow.md, stage 5 "A delegated approval", "Fixes after stage 6 or 7" and "Lightweight path"; docs/adr/0012-lightweight-path.md; docs/adr/0014-commit-and-landing-authority.md; docs/DOCS_RELEASE_SIGNOFF.md
pending_on: 2026-12-27
revisit_when: The next retrospective, or the user takes up the process rules.
lightweight_reason: Rules and texts only, once the user has decided. No change to cantus/, workflows, dependencies or guard scripts.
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

The user's answer to each question, and the texts changed accordingly.

## Acceptance criteria

- Each question has an answer with its date.
- `verify-project.py` and `tests/test_collaboration_workflow.py` pass.

## 給使用者（zh-TW）

安全審查對流程規則提出九個問題，例如哪些事不能由 session 代替你核准、修改 agent 規則時要不要做安全審查、核准時要不要一定寫明 commit。都不影響 0.7.2 的使用者。每一題要你回答之後才會改文字。

## Comments
