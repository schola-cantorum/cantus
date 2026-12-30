# T-0090 test plan (settled)

Kept back until the release day of 0.7.3, 2026-12-30. **Settled on 2026-12-29 by two Claude models with a fresh context,** approved with changes, relayed by the coordinating session; the changes are worked in. **The user has not read this plan.** The user decided the same day (question 「要核准合入 PR 134（`ae76df9`），並且九題都照建議嗎？」, row 7; answer 「核准合入，九題都照建議」): a ticket of its own, no spec, shipped with 0.7.3, not public before, the plan settled by Sonnet and Opus.

**Departures and corrections after stages 6 and 7** are at the end.

## The rule and the fault
The exemption for `/channels/` holds exactly when the route that will serve the request was declared under `/channels/`.
From FastAPI 0.170.0 a `HEAD` that no route takes by itself goes to the first route that takes `GET`, even when an earlier route matches the path only. The guard's lookup took the earlier one. With a channel at `POST /channels/line` and a later `GET /{path:path}` of the host, a foreign `HEAD /channels/line` ran the host's handler: `Host`, `Origin` and the remote gate were passed over.

## Design: form (E)
In `_first_match`: when no route matches fully and the request is an HTTP `HEAD`, look once more over the same routes with a copy of the scope whose method is `GET`; first full match, else first partial one. At the top level and for the routes of an included router. `_exempt` stays synchronous; other methods and WebSockets are untouched.

| Form, 2500 random applications per version | 0.115.0, 0.143.1, 0.169.1 | 0.170.1 |
|---|---|---|
| before | no hole | 33 holes, 21 of a channel's own handlers refused |
| **(E)** | no hole, none refused; `HEAD` where no handler runs: 405 to 400 in 33, 400 to 405 in 21 to 24 | **no hole, none refused; no 405 changes** |
| (H) `HEAD` exempt on a full match only | no hole; 548 to 571 times 405 to 400 | no hole; 162 own handlers refused, 374 times 405 to 400 |

This table is from the prototype, before any code, 2500 applications from seed 500000; the script was rewritten since. `fuzz.py` and `fuzz-output.txt` measure the product against the old rule. No method but `HEAD` differs in any form. Two forms that let the installed router choose among stand-ins (C, D) were exact too; the settlers refused them: every webhook would pay up to 100 microseconds before its signature is checked, and inside an included router they simulate as well. (E) looks twice for `HEAD` only.

**Status codes that change,** foreign requests only, `HEAD` only. From 0.170: beside a later wider `GET` route 200 becomes 400 or 403 (the fault); a channel's own `GET` route behind an earlier wider route without `GET`: 400 or 403 becomes 200. Before 0.170 the same two places change between 405 and 400 or 403; no handler runs there. cantus' own routes alone: nothing changes.

**Where it ends** (T-0060, D51; older than this ticket; each can let a request through): middleware of the host that rewrites a request after the guard, but for `HEAD` to `GET` in the cases of row 2b; a route class or router with its own `matches()` inside an included router; a router that chooses in `handle()`; `app.router` replaced after the first request. A FastAPI with a new rule can bring the fault back: rows 1 to 4 and `fuzz.py` are run on the newest FastAPI and Starlette before the release of 0.7.3 on 2026-12-30.

## Siblings
`_route_demands_credential` takes the first full match, which every version serves first: it can refuse too much, not too little (row 8). `is_tool_call`: `POST` only. `_aliases.py` predicts nothing, it reads what the router wrote. A small separate point in `app_path`: T-0094.

## Rows
In process, `tests/serve/test_channels_exemption.py`. Foreign: `Host`, `Origin`, relayed; auth `none` and `bearer`.

| # | Kind | Test intent | Boundary conditions |
|---|---|---|---|
| 1 | R, every FastAPI | `HEAD` on a channel's path beside a later wider `GET` route: refused, one record, no handler runs | catch-all, `/{a}/{b}`, included, nested, channel and wide route in one included router; `root_path`; LINE's shipped channel; mounted in another application |
| 1b | G | the same with a Starlette route, which takes `HEAD` by itself | mutation: partial matches before full ones |
| 2 | R, every FastAPI | `HEAD` for a channel's own `GET` route is exempt when an earlier wider route has another method | route, included router. 200 from 0.170, 405 before |
| 2b | R, every FastAPI | a middleware of the host turns `HEAD` into `GET`, beside a later wider `GET` route: refused, no handler runs | |
| 3 | G | where a handler runs, the guard agrees with its declared path | the table of shapes, each with every method and WebSocket. Where none runs, refusal and 405 are both right |
| 4 | G | the same for 200 random applications | the sample holds at least five `HEAD` requests that a host's route serves on a channel's path (from 0.170) |
| 5 | G | existing tests pass unchanged | |
| 8 | G | relayed `HEAD` without a credential: `POST` with `require_auth` first, then an open wide `GET` route: refused, no handler runs | mutation: a partial match counts in `_route_demands_credential` |
| 9 | G | a matcher that raises, also only at the second look: checked | mutation: exempt by default |
| 10 | stage 8 | real `cantus serve` with a host's route, raw requests on loopback | FastAPI 0.115.0, 0.169.1, 0.170.1; 0.7.2 from PyPI as the control |

Mutations for 1 to 4: the second look removed at the top level only; inside the included router only; for both (the old rule); `HEAD` always taken as `GET`; the listing left a generator. Rows 6, 7 and 9b of the draft were dropped by the settlers.
The suite of `tests/serve` runs on 0.115.0, 0.143.1, 0.169.1 and 0.170.1, locally only.

## Departures and corrections

- **Form (E) is narrower as built** (stage 7, C1 and C2): the second look asks only the routes that matched the `HEAD` partially, and only FastAPI's own route class and included routers. Without that, a route class that declines other methods, or a `GET` route of another class, was exempt although a wider route answered. The listing is not read to its end for other methods, so they are untouched.
- Kinds: the half of row 9 with the second look was red first. Row 5: no existing test changed, but the helper `_http` got a header and two helpers moved.
- Row 3: WebSockets are compared for the shapes that are WebSockets. Row 4: the sample has no nested router, mount or WebSocket; `fuzz.py` has them. Rows 1 (mounted), 2, 3, 4 and 9 run with auth `none`; rows 3 and 4 with a foreign `Origin`.
- One more change of a status: when a matcher raises only for `GET`, a foreign `HEAD` gets 400 or 403 in place of 405. And "200" in "Status codes that change" stands for what the handler answers, 401 where it asks for a credential.
- **"Where it ends", completed.** New with this ticket, before FastAPI 0.170 only: an earlier route of the host whose class has its own `handle()` that serves a `HEAD` it matched partially, followed by a channel's `GET` route; the request is exempt now and was checked before. On 0.170 and later: a class whose `matches()` hides from FastAPI that the route takes `GET`. A channel that takes `HEAD` itself, beside a middleware that turns `HEAD` into `GET`. All need classes or a middleware written for it; the serve page already says not to override `matches()`.
- The brief to this plan's author: the coordinating session's task text of 2026-12-29 (the rule wanted, siblings to look at, limits) and its message with form (E). `T-0094` is the ticket for `root_path`.
