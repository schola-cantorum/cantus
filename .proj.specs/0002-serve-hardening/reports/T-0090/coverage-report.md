# T-0090: coverage report

macOS arm64, 2026-12-29. Red: `red-first.txt` (before any code, then after the top-level half; "low" is Python 3.10 with FastAPI 0.115.0, "new" Python 3.13 with 0.170.1; its third part leaves out `test_head_beside_a_wider_get_route_is_checked`, which is in the first two), `red-after-stage-7.txt` (the later tests on `1f4a75f`). Mutations: `mutations.py`, `mutations.txt`, 14 on `3ca7e4d`, all caught, the control passes; on the newest FastAPI, where the rule matters.

| Rows | Seam | Tests in `tests/serve/test_channels_exemption.py` | Measured | Criterion | Uncovered, and why |
|---|---|---|---|---|---|
| 1, 1b | app | `test_head_beside_a_wider_get_route_is_checked`, `..._one_included_router_holds_both_routes`, `..._shipped_channel_is_checked...`, `..._mounted_in_another_application`, `..._wider_starlette_route...` | red on both versions; 4 mutations | G1 | - |
| 2 | app | `test_head_for_a_channels_own_get_route_is_exempt...`, `test_a_channel_that_takes_head_is_exempt...` | red | G2 | - |
| 2b | app | `test_a_middleware_that_turns_head_into_get...` | red | G1 | a channel that takes `HEAD` itself |
| 3, 4 | app | `test_the_guard_agrees_with_the_route_that_runs_for_every_method`, `..._in_random_applications` | mutations | G1, G2 | see the plan's end |
| 5, G3 | app | existing tests; `test_head_on_a_shipped_channel_alone_gets_its_405` | mutation "no fallback" | G3 | - |
| 8, 9 | app | `test_a_relayed_head_without_a_credential_runs_no_open_route`, `test_head_is_checked_when_the_second_look_fails` | mutations | G1 | - |
| stage 7 | app | `test_a_channels_route_that_declines_head...` (2), `test_a_channels_route_of_another_class...` | red on `1f4a75f`: 30 | G1 | - |
| 10 | process | `stage8/` | see there | G1 to G3 | a real chat platform |

`fuzz-output.txt`: 1500 applications, 21 000 requests for each version: no hole and no channel's handler refused on 0.115.0, 0.143.1, 0.169.1 and 0.170.1. The old rule has 12 holes and 15 wrong refusals on 0.170.1.

`tests/serve` on `1f4a75f`: 0.115.0 1602 passed, 1 failed (`test_a_credential_exempts_a_relayed_request_where_the_route_lookup_is_blind[/included]`, on `main` too), 0.143.1, 0.169.1 and 0.170.1 1612 passed. The changed test file on the last commit: 421 passed on 0.170.1, 406 and 15 skipped on 0.115.0. The whole folder on the last commit: 0.115.0 1454 passed, 15 skipped and the same failure as `main`; 0.143.1, 0.169.1 and 0.170.1 1470 passed. The number fell because one test for each shape now goes through all methods.
