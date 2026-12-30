---
id: T-0094
title: The guard and routing read a root path alike
epic: 0002-serve-hardening
status: done
blocked_by: []
---

## Context

Found on 2026-12-29 by the challenger of T-0090. Starlette up to 0.39.0 takes the root path of an application for a regular expression; the request guard compares it literally. With `app.root_path = "/api/v1.0"`, a `text/plain` POST to `/api/v1x0/tools/<name>` is no Tool call for the guard, so it is not refused with 415, but the route runs. The remote gate, `Host` and `Origin` are still checked, so a foreign page is stopped by those. It needs one of two things: `app.root_path` with a character that means something in a pattern; or the application mounted under a path with a parameter, `parent.mount("/{tenant}", app)`, where whoever sends the request supplies the pattern (run). And it needs a Starlette that a fresh install no longer gets. `cantus serve` has no option for a root path, and uvicorn's own option puts the prefix in front of every path, so nothing passes the guard there.

## Deliverable

The `serve` extra asks for a Starlette that compares the root path literally.

## Acceptance criteria

- **P1** The request above gets 404 and runs nothing; under the right prefix it gets 415.
- **P2** The extra asks for `starlette>=0.40.0`, without an upper bound, and for `fastapi>=0.115.2`, the first that allows it.

## 給使用者（zh-TW）

很舊的 Starlette 會把網址前綴（root path）當成一種搜尋規則，和 cantus 的檢查不一致，某些不是 JSON 的請求因此可能執行你的 tool。這張票把 Starlette 的最低版本提高到 0.40.0。新安裝的環境本來就比這新，不受影響。

## Comments

- 2026-12-29: the coordinating session took the short plan with two changes, `>=0.40.0` in place of 0.39.1 and no upper bound, and asked for a ticket, two rows and stage 7. It tells the user of the new bound with the release. It lands with T-0090.
- **A premise of the plan was wrong,** found at stage 7: only the old FastAPI 0.115 sets an upper bound for Starlette, 0.136 and later set none (`>=1.6.0` in 0.170.1). Leaving it out changes nothing for a fresh install, which had no bound before either.
- Only an install that names the extra gets the bound: `pip install -U cantus-agent` without `[serve]` keeps an old Starlette. The CHANGELOG says so. Closing it without the bound would mean using Starlette's private function in the guard; not done.
- For the user: the lowest FastAPI becomes 0.115.2 (was 0.115.0). **0.40.0 is no version without known flaws:** OSV lists seven more for it on 2026-12-29, the last one repaired in 1.3.1; a fresh install gets 1.11.2 (Python 3.13). A higher bound is a decision of its own.
- Stages 5 to 8: `reports/T-0094/record.md`, `review/security-T-0094.md`.
- 2026-12-29: two Claude models (Sonnet, Opus) decided 2 to 0 that the bound stays at 0.40.0 in 0.7.3 and rises in v0.8.0, relayed by the coordinating session. The CHANGELOG tells who serves files or reads forms to install `fastapi>=0.133` and `starlette>=1.3.1` themselves, because 0.7.3 is the last release for Python 3.10 and 3.11. Checked: both upgrade on 3.10 and 3.11 from the lowest versions, and `serve()` answers.
- **2026-12-30, by the decision of the user** (「都照建議」, relayed by the coordinating session): T-0090, T-0094 and T-0097 land together on the release day of 0.7.3, 2026-12-30, as one pull request, from the branch `tickets/T-0097/three-security-fixes`. Until then they were kept on local branches; the commits that the records name were there and are not in the history of this repository.
- 2026-12-30: pull request https://github.com/schola-cantorum/cantus/pull/159. The user said yes to making the fixes public on the same day (「開始發佈，三項檢查都沒問題」, 「今晚就發」); the merge is a question of its own.
