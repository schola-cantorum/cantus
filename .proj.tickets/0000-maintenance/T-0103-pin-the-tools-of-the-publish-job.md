---
id: T-0103
title: The publish job uses build tools of fixed versions
epic: 0000-maintenance
status: done
blocked_by: [T-0101]
lightweight_reason: Changes .github/workflows/release.yml, the list of its tools, its guard tests and the release checklist only. No change to cantus/ or its public API. Stage 7 runs, because a workflow changes (ADR-0012).
---

## Context

C4 of `.proj.specs/0000-maintenance/review/security-T-0093.md` (medium, known since 0.7.1): in `release.yml`, the job `publish` holds the token that can publish to PyPI (`id-token: write`) and installs `pip`, `build` and `twine` without versions, takes the build backend from `pyproject.toml` without one, and uses the publishing action by a tag that can move. Whoever takes over one of them could publish a changed cantus.

On 2026-12-30 the coordinating session asked, among other points: 「發佈工具沒有固定版本的問題另外開票，0.7.3 之後處理。」, with 「三項都照建議嗎？」 at the end. The user: 「都照建議」. So 0.7.3 is published with the job as it is.

## Deliverable

What runs beside the token is fixed: the tools by version and hash, the actions by commit. Better, if it stays small: the package is built in a job without the token, and `publish` only uploads what that job made.

## Acceptance criteria

1. No step of a job with `id-token: write` installs or uses something whose content can change without a commit here; a test in `tests/test_guardrail_config.py` holds that, with a mutation for each kind.
2. The version check of T-0093 and the approval of `pypi` stand before the upload as today.
3. A run against `testpypi`, started with the user's approval, uploads what was built, or the record says that it was not run.
4. The way to raise the versions is written down where the next release finds it.

## 給使用者（zh-TW）

發佈到 PyPI 的那個步驟，會臨時安裝沒有固定版本的工具。如果其中一個工具被人動了手腳，就可能發佈出被改過的 cantus。這張票把工具固定在確認過的版本。你同意排在 0.7.3 之後處理。

## Comments

- Opened by T-0101's session on 2026-12-30; the number was given by the coordinating session.
- 2026-12-31, question to the user, sent by the coordinating session: 「要核准合入 PR 162（head `d28b532`）、接受它的兩點，並核准用 `5a4749c` 在 TestPyPI 上傳 0.7.3 試跑嗎？」 Answer: 「核准」.
- 2026-12-31: done. Plan, coverage, reviews and the trial on TestPyPI: `.proj.specs/0000-maintenance/reports/T-0103/`; stage 7: `.proj.specs/0000-maintenance/review/security-T-0103.md`; committee: `.proj.specs/_reports/committee-2026-12-31-t-0103/`. Stage 8: the run on GitHub (`testpypi.txt`). To name with the merge: S5, S6, S8.
