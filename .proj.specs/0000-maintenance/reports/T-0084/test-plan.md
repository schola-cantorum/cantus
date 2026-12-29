# T-0084 test plan

Ticket: `.proj.tickets/0000-maintenance/T-0084-head-follows-fastapi.md` (lightweight path; stage 7 does not run).
Status: **settled on 2026-12-29 by the committee that the user named; the user has not read it.** Three members approved the plan as
it stood (`2b54de2`), two with changes; the three changes are worked in and marked "settlement". Record:
`.proj.specs/_reports/committee-2026-12-29-test-plans/`.

**Who settles it.** The user gave the approval of the test plans to the committee of five models. Question, 2026-12-29:
「要啟動這四個 session，並讓委員會審定 epic 0003 之前各票（包括 T-0084 和 T-0072）的測試計畫嗎？」 Answer: 「啟動，由委員會審定」.
Relayed by the coordinating session; it holds for the tickets before epic 0003. The user has not read this plan. The same committee
asked for changes to the first version, which are worked in here; the user named it after that.

## Measured before the plan (2026-12-29, `2580608`, macOS arm64, Python 3.13.14)

`raw-head-probe.py`, beside this file: a real `cantus serve` on loopback, bearer token made up, answers read from the socket.
Status of `GET` / `HEAD`, the same in each group:

| Routes | FastAPI | right token | none or wrong | foreign `Host` | foreign `Origin` |
|---|---|---|---|---|---|
| `/tools`, `/skills`, `/introspection/tools`, `/introspection/skills`, `/health` | 0.169.1 | 200 / 405 | 401 / 405 | 400 / 400 | 403 / 403 |
| the same | 0.170.1 | 200 / 200 | 401 / 401 | 400 / 400 | 403 / 403 |
| `/tools/add`, `/skills/add` (`POST` only) | both | 405 / 405 | 405 / 405 | 400 / 400 | 403 / 403 |

No answer to `HEAD` had content. The old names carry the two headers whenever the route takes the request, and not when the guard
refuses it, for `GET` and `HEAD` alike. The test client drops the content of `HEAD` itself (an app that sends 7 bytes shows none), so
a test with it cannot show criterion 4.

## Rows

All in `tests/legacy/test_alias_routes.py`. **The expectation:** a bare FastAPI application with one `GET` route, made in the test
module, is asked with `HEAD`. Its answer, 200 or 405, says what the installed FastAPI does. No version number is compared.

| # | Kind | Test intent | Criterion | Boundary conditions |
|---|---|---|---|---|
| 1 | R | The answers that are 405 with every FastAPI carry both headers on the old names; `HEAD` is among them only for a `POST` route | 1, 3 | red today: `test_alias_405_responses_carry_both_headers`. `GET`, `OPTIONS` and `POST` stay as they are |
| 2 | R | A first request that is `HEAD` logs the first use once, whichever status it gets | 1, 3 | red today: `test_a_first_request_that_fails_with_500_or_405_still_logs`; the cases for 500, `GET` and `OPTIONS` stay |
| 3 | G | On every `GET` route of the application `HEAD` is 405, or has the status of `GET` with the same credential, as the bare application says; without the right credential 401, never 2xx | 2 | *settlement:* cantus' own routes only, without FastAPI's pages; the refusal only where a credential is asked for. Routes read from the application, old names included, at least the five above; `none`, `bearer`, `api-key`; no, wrong and right credential; old and new name alike; both headers on the old names only |
| 4 | G | `HEAD` on `/tools/add` and `/skills/add` is 405 | 2 | *settlement:* the two paths are named, not picked from the routes; every mode and credential |
| 5 | G | A foreign `Host` and a foreign `Origin` refuse `HEAD` as they refuse `GET` | 2 | with the right credential, so that only the guard can refuse |
| 6 | P | The migration guide's sentence is true for both behaviours, and the paragraph still says what counts as a first use | 2 | judged at stage 6 |

FastAPI's own pages (`/docs`, `/openapi.json`, `/redoc`) answered `HEAD` before; `tests/serve/test_documentation_routes.py:322` covers them.

**Mutations for rows 3 to 5**, each with 0.169.1 and 0.170.1 where it applies, and an unmutated control:
a `HEAD` route for `/skills` without the credential check; the same route answering 204; a `HEAD` route on `/tools/{name}`; the notice left out for `HEAD`;
the guard passing `HEAD` through; the bare application's answer turned around.

## Stage 8

- The probe above on the built wheel in fresh environments with FastAPI 0.169.1 and the newest: criteria 2 and 4. It shows what goes over the
  wire; uvicorn may drop content that an application sends, so it does not say who left it out.
- *Settlement:* the whole suite with FastAPI 0.169.1 as well, on this computer; the FastAPI version of every whole run is recorded.
- CI on the pull request: 3.10 runs the old behaviour, 3.11 and 3.12 the new one.

## Costs and risks

- No cost for users. `HEAD` on the server differs with the installed FastAPI; the sentence in the guide says so.
- Once the minimum is Python 3.12 (v0.8.0), no CI job installs a FastAPI that refuses `HEAD`; T-0034 (lowest versions) would again.

# Coverage report

| Seam | Tests | Measured coverage | Criterion | Uncovered, and why |
|---|---|---|---|---|
| the old 405 assertions (1, 2) | 2 | red on `2580608` with FastAPI 0.170.1 ("assert 200 == 405"), green after it with 0.162.5, 0.169.1 and 0.170.1. Mutations: notice left out for `HEAD`; log left out for `HEAD` | 1, 3 | – |
| `HEAD` on cantus' `GET` routes (3) | 3 | all 12 routes, three modes, every credential. Mutations: an open `HEAD` route for `/skills`; one answering 204; the notice left out; the bare application's answer turned around | 2, 3 | the list routes with their `requires_auth` flag off: the credential is not asked for then |
| `HEAD` on `POST` routes (4) | 3 | mutation: `HEAD` added to both routes | 2 | other tool names: one loop registers them all |
| the request guard (5) | 6 | mutation: the guard lets `HEAD` through | 2 | relayed requests: refused as well, see the ticket |
| the migration guide (6) | – | read by three reviewers | – | – |
| a real `cantus serve` | `raw-head-probe.py` | five of the 12 `GET` routes and two `POST` routes, 35 pairs of answers with each of 0.169.1 and 0.170.1, none unexpected, no content after the headers of `HEAD`: `stage8.txt` | 2, 4 | – |

Every mutation is caught with each of the three FastAPI versions, and the control passes: `mutations.txt`.

**Whole suite** (criterion 1): 0.169.1 on Python 3.13.14, macOS, in eight parts: 5207 passed, 5 skipped, none failed (`c2552ec`; the changed file again at `3f2a176`).
CI on pull request 134, run 52431874528, commit `bdf9d7f`, Linux: Python 3.10 with 0.162.5, 5018 passed, 92 skipped; 3.11 with 0.170.1, 5129 passed,
83 skipped; 3.12 with 0.170.1, 5195 passed, 17 skipped. The commit after it changes records only.
