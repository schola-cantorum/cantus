# T-0094: plan, coverage, stages 6 and 8

The coordinating session settled the short plan on 2026-12-29. macOS arm64.

| # | Kind | Test | Measured |
|---|---|---|---|
| 1 | R on Starlette 0.38.6, G above | `tests/serve/test_json_only.py::test_a_root_path_is_read_literally_by_the_guard_and_by_routing` (P1) | red: 200 in place of 404; green on 0.40.0 and 1.11.2; mutation: `app_path` with the pattern of the old Starlette, caught |
| 2 | R | `tests/test_distribution_config.py::test_serve_asks_for_a_starlette_that_reads_a_root_path_literally` (P2) | red, then green |

`red.txt`, `green.txt`. Resolved with the lowest versions: FastAPI 0.115.2, Starlette 0.40.0. `tests/serve` on those, Python 3.10: 1314 passed, 9 skipped, and the failure that `main` has with FastAPI 0.115.0 as well (`test_a_credential_exempts_a_relayed_request_where_the_route_lookup_is_blind[/included]`).

**Stage 8,** `stage8/run.py` and `output.txt`: an application of `serve()` with `app.root_path` under uvicorn, raw requests. 0.7.2 with FastAPI 0.115.0: the route runs. The wheel of this branch installed over that environment moves Starlette to 1.7.0: 404. A fresh environment: 404. A first run with uvicorn's own `root_path` said nothing, because uvicorn puts the prefix before every path; it was thrown away. Not covered: a proxy in front, Windows, Linux.

The three environments all say `cantus 0.7.2`, because the version does not change before the release; the second and the third have this branch's wheel, whose metadata asks for `starlette>=0.40.0`. Only the second shows the effect of the bound: a fresh install of 0.7.2 gets a new Starlette as well.

`mounted-with-a-parameter.txt`: the second way in, on Starlette 0.38.6 (runs), 0.40.0 and 1.11.2 (404).

**The failing test at the lowest versions** expects 400 where the guard cannot see `require_auth` on an included router. FastAPI 0.115 copies the routes of such a router, so the guard does see it and lets the request on to the 401. The test's assumption is wrong there, not the guard; for T-0034, the job with the lowest versions.

**Stages 6 and 7:** one fresh reviewer for this small change, F1 to F8; no high or blocking point. F1 (no upper bound in FastAPI), F2 (mounted with a parameter), F3 (only with the extra), F5, F7 and the wording of F8: corrected. F4: lands on the release day, 2026-12-30. F6: the paragraph above. F8: the second test is skipped on Python 3.10, which has no `tomllib`; that it would not see a bound of `<10` is accepted. See `review/security-T-0094.md`. The corrections are words in the comment, the CHANGELOG and the records; the bound and the tests did not change, so no further review.

## On `main` with T-0034, 2026-12-29

- P2 has a second half: `fastapi>=0.115.2`, the first version that allows Starlette 0.40.0. Without it `scripts/lowest_versions.py` fails ("fastapi is 0.115.2, not 0.115"). `test_serve_extras_pins_fastapi_uvicorn_pydantic_settings` asked for the old bound word for word and was changed with it, as the coordinating session asked.
- `lowest_versions.py dev serve providers tui huggingface` and `--core`: status 0; Starlette is a direct dependency now, so the script checks it by itself. Nothing in `LIFTED` or `tests/test_guardrail_config.py` has to change.
- `tests/serve` with the tests of the bounds: lowest versions (Python 3.10, FastAPI 0.115.2, Starlette 0.40.0) 1429 passed, 18 skipped; newest (Python 3.13, FastAPI 0.170.2, Starlette 1.11.2) 1657 passed, 6 skipped. The failure at the lowest versions that is named above is gone: T-0034 repaired the test.
