---
id: T-0090
title: The /channels/ exemption follows the route that serves a HEAD request
epic: 0002-serve-hardening
status: done
blocked_by: []
---

## Context

Found on 2026-12-29 at stage 6 of T-0084. From FastAPI 0.170.0 on, a `HEAD` on a channel's path can be served by a later, wider `GET` route of the host application, while the request guard still takes the channel's route for the one that answers and exempts the request (T-0060). The host's handler then runs without the `Host`, `Origin` and remote checks. 0.7.2 with a fresh install has it. cantus' own routes alone are not affected, and the answer to `HEAD` has no body.

## Deliverable

The exemption holds exactly when the route that will serve the request was declared under `/channels/`, on the lowest and the newest FastAPI the `serve` extra allows, for every method and for WebSockets.

## Acceptance criteria

- **G1** A foreign request runs no handler that is declared outside `/channels/`.
- **G2** A channel's own handler is not refused by mistake; the limits of T-0060 (D51) stay.
- **G3** No route of cantus changes its answers but in the faulty case; other changes of a status are named in the test plan.

## 給使用者（zh-TW）

新版 FastAPI（0.170 起）改了 `HEAD` 請求的處理方式。如果你的程式同時掛了 channel，又自己加了一條範圍很廣的 `GET` 路由，別的網站或別台電腦可以用 `HEAD` 讓你那條路由執行，跳過來源檢查。對方看不到回應內容，但你的函式會被執行。這張票讓檢查跟著真正回應的路由走。

## Comments

- 2026-12-29, the user's decision, reported by the coordinating session: no spec, in 0.7.3, not public before, the plan settled by two Claude models. Question and answer: `reports/T-0090/test-plan.md`.
- 2026-12-29, stages 5 to 8: `reports/T-0090/` (`test-plan.md` with the departures at its end, `coverage-report.md`, `stage6.md`, `stage8/README.md`) and `review/security-T-0090.md`.
- 2026-12-30, before the release, on the newest FastAPI 0.170.5 and Starlette 1.11.2: `tests/serve` 1591 passed; `fuzz.py 1500` with the seeds 61231001 and 73500000: no hole and no wrong refusal, while the old rule has some in both. `cantus/` changes in one file, `cantus/serve/_guard.py`.
- For the user at the merge: only `HEAD` changes; for a foreign `HEAD` 200 becomes 400 or 403 on FastAPI 0.170 and later, and 405 can change to 400 or 403 and back on older ones. A second look at the routes for such a `HEAD`, some microseconds; nothing for other methods. Limits, one of them new and for FastAPI before 0.170 only: the end of the test plan. Everyone with 0.7.2, a channel and a wide `GET` route behind it is exposed until they upgrade.
- 2026-12-29, checked by the coordinating session on `fa51e6f` with a fuzz of its own, 90,000 foreign requests on each of three FastAPI versions: `main` has 67 holes on 0.170.1, this branch none without a middleware that rewrites the request. It confirmed the new limit (a route class of the host's own, FastAPI before 0.170: refused before, now that class's handler runs); the user accepted it on 2026-12-30 (OQ-026, K1, form (d)).

- **2026-12-30, by the decision of the user** (「都照建議」, relayed by the coordinating session): T-0090, T-0094 and T-0097 land together on the release day of 0.7.3, 2026-12-30, as one pull request, from the branch `tickets/T-0097/three-security-fixes`. Until then they were kept on local branches; the commits that the records name were there and are not in the history of this repository.
- 2026-12-30: pull request https://github.com/schola-cantorum/cantus/pull/159. The user said yes to making the fixes public on the same day (「開始發佈，三項檢查都沒問題」, 「今晚就發」); the merge is a question of its own.
