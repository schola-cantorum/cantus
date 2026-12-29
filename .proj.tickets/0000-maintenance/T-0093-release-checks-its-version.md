---
id: T-0093
title: The release workflow checks the version before it builds
epic: 0000-maintenance
status: done
blocked_by: [T-0072]
lightweight_reason: One small job in release.yml and its tests; no change to cantus/ runtime behaviour or public API. Stage 7 runs, because a workflow changes.
---

## Context

Decided by the committee on 2026-12-29, 5 to 0 (`.proj.specs/_reports/committee-2026-12-29-t-0082-t-0083/`, lands with T-0082): development versions such as `0.8.0.dev0` will stand in
`pyproject.toml` during epic 0003 (T-0082), and nothing in `.github/workflows/release.yml` keeps such a version, or one that differs from the tag, from being built and
sent to PyPI. A version on PyPI cannot be replaced. The ticket comes after T-0072 and before the first merge of epic 0003.

## Deliverable

A job in `release.yml` before the one that builds:

1. for the target `pypi`, the version in `pyproject.toml` is a plain `X.Y.Z`;
2. for the target `pypi`, the run stands on the tag `v` and that version, however it was started (settled by the committee, A2);
3. TestPyPI stays free: any version, any ref.

The tag is read through an environment variable, not written into the shell. The form of a version is the one T-0082 brings, if it fits a workflow and has landed;
T-0082 does not block this ticket.

## Acceptance criteria

- A development version, a branch, a wrong tag or a tag without `v` stops every run for `pypi`, before the approval is asked for and before anything is built. The log says why. (GitHub takes the workflow from the ref of the run: a
  tag or branch from before this ticket has no check.)
- A run for TestPyPI is not stopped by the version.
- The step itself is run in the tests, with each of these cases.
- Stage 7 is recorded.

## 給使用者（zh-TW）

發佈到 PyPI 之前，先自動檢查版本號：必須是像 `0.8.0` 這樣的正式版本，而且要從同名的 tag（`v0.8.0`）執行，否則就停下來，不會建置也不會上傳。上傳到 PyPI 的版本不能更換，所以這一步可以擋掉手誤。

## Comments

- 2026-12-29: opened with T-0072's pull request at the wish of the coordinating session, so that T-0082 can name it.
- 2026-12-29, from T-0072's review: `test_the_leaving_job_uses_the_python_it_names` in `tests/test_guardrail_config.py` is to look at `runs-on`, `if` and
  `continue-on-error` as well, as the test of the install smoke does.
- 2026-12-29, stage 8, on GitHub with the user's approval: run 52480328540 on `9ec04de`, a branch, target `pypi`. `version` failed with "For PyPI the run has to stand on the tag v0.7.2, not on the branch …"; `publish` was skipped, no approval was asked for, nothing was built.
- 2026-12-29: last run of CI on `9ec04de`: all checks green. Merged as `8267080` (#149). This close-out sets the status, which #149 left at `review`, and adds what the records lacked: the line above, the later commit in the security report, and the limit with old tags in the sign-off list.
