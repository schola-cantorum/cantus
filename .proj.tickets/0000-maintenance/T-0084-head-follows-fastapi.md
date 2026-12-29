---
id: T-0084
title: The tests accept that FastAPI answers HEAD, and check that HEAD passes no access check
epic: 0000-maintenance
status: done
blocked_by: []
lightweight_reason: Tests and one sentence of a migration guide; no change to cantus/ runtime behaviour or public API, no workflow and no dependency declaration, so stage 7 does not run.
---

## Context

FastAPI 0.170.0 (2026-12-28) answers `HEAD` on every `GET` route (its pull request 17052). CI installs without a lock, so
two tests in `tests/legacy/test_alias_routes.py` that expect 405 for `HEAD /skills` fail on Python 3.11 and later, and every
pull request is red, whatever it changes. Python 3.10 gets FastAPI 0.162.5 and passes. Found while T-0072 was planned.

On the routes that cantus adds itself the credential, `Host` and `Origin` are checked for `HEAD` as for `GET`: measured on a real
`cantus serve` with 0.169.1 and 0.170.1, table in the test plan.

Decided by the committee of five models on 2026-12-29 (`.proj.specs/_reports/committee-2026-12-29-t-0072/`), 5 to 0 each:
cantus stays as it is, no upper bound for FastAPI, and this ticket lands before T-0072.

## Deliverable

1. The tests take what the installed FastAPI does with `HEAD` as the expectation, and check access on it.
2. `docs/migrations/MIGRATION_v0.6.0_to_v0.7.0.md`, section R7: a point that says the answer to `HEAD` depends on the FastAPI version.
3. The committee's record.

## Acceptance criteria

1. The suite passes with FastAPI 0.162.5, 0.169.1 and 0.170.1 or later.
2. `HEAD` on a `GET` route of cantus is 405, or, for a local request, has the status of `GET` with the same credential; without the right credential it is never 2xx;
   a foreign `Host` or `Origin` is refused as for `GET`. On a route that takes only `POST` it is 405.
3. The old names carry both headers and log the first use, with either behaviour. The other 405 assertions stay.
4. A real `cantus serve` sends no content after the headers of an answer to `HEAD`.

## 給使用者（zh-TW）

FastAPI 在 12 月 28 日的新版改了行為，讓 cantus 有兩個測試失敗，所以現在每個 PR 的 CI 都會紅。這張票只改測試，再補一句升級說明，出貨的程式不變。測試會檢查：在 cantus 自己加的路由上，新的行為一樣要通過登入驗證。

## Comments

- 2026-12-29: test plan settled by the committee, stage 5, stage 6 and stage 8 done: `.proj.specs/0000-maintenance/reports/T-0084/`
  (`test-plan.md` with the coverage report, `mutations.txt`, `stage6.md`, `stage8.txt`).
- Stage 8 ran on macOS arm64, Python 3.13.14, on the wheel of this branch. Not run by hand: Windows and Linux.
- CI on pull request 134 (run 52431874528) green: the suite with FastAPI 0.162.5 on Python 3.10 and 0.170.1 on 3.11 and 3.12.
