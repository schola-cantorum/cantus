# T-0060: coverage report (stage 5)

macOS arm64, Python 3.13.11, fastapi 0.168.4, 2026-12-23. New tests: `tests/serve/test_channels_exemption.py`
(241 cases) and `tests/docs/test_serve_channels_statements.py` (27). "Red" is the failing output kept beside this
file (`red-slices-1-3.txt`, `red-slice-5.txt`, `red-slice-6.txt`). Mutations: `mutations.txt` (20, all killed; the
unmutated control passes).

| Rows | Seam | Tests | Measured coverage | Acceptance criterion | Uncovered, and why |
|---|---|---|---|---|---|
| 1, 2, 3, 8b, 11 (R) | app | `test_a_parameterised_first_segment_...`, `test_a_static_mount_...`, `test_other_routes_...`, `test_the_app_mounted_...`, `test_a_students_route_on_a_channel_path_...`, `test_a_route_that_cannot_be_placed_...` | red: 200 instead of the refusal, or the matcher's own error. Mutations M1, M12, M13, M16, M18, M19 | K1-a | none |
| 9 (R) | app | `test_a_websocket_...` (2), `test_without_the_denial_extension_...` | red: the handshake was accepted | K1-a | none |
| 10 (R) | app | `test_a_path_under_channels_that_no_route_serves_...`, `test_a_frontend_at_the_root_...`; `test_the_channels_exemption_is_matched_at_path_boundaries` now has channels mounted | red: 404, 307, and the file. M17 | K1-c | none |
| 4 to 7, 8a (G) | app | `test_a_custom_channels_http_route_...`, `..._websocket_...`, `test_the_wrong_method_...`, `test_a_channel_route_...` (2), `test_the_shipped_channels_...` | green on the unchanged code. M2 to M11 | K1-b | Google Chat has no route (Pub/Sub only) |
| 12 (G) | app | `test_the_lookup_runs_on_a_copy_...` | M14, M15 | K1-b | none |
| 18 (G) | app | `test_the_guard_agrees_with_the_route_that_really_runs` (10 shapes), `test_a_channels_own_frontend_is_checked`, `test_a_preflight_...` | M16 (design A) fails only the student's router class | K1-a, K1-b | a middleware that answers a path itself, and a `Host` route: read, not run |
| 19 (G) | app | `test_a_students_route_that_needs_a_credential_...` | M20 | K1-a | none |
| 13 (R) | app | `tests/serve/test_documentation_routes.py` (two tests changed) | red: 12 cases | K1-d | none |
| 14 (R) | docs | `tests/docs/test_serve_channels_statements.py` | red: 27 cases, the nine sentences of D55 included | K1-d | none |
| 15, 16, 17 (P) | docs | none | judged at stage 6 | K1-d | not applicable |

`cantus/serve/_guard.py`: 336 statements, none missed, 99% with branches; the two partial branches (130, 322) are
the end of the log cut that existed before, and the listing function when FastAPI has no `iter_route_contexts`, which
the runs on 0.115.0 and 0.128.0 cover.

Older FastAPI versions (Python 3.12): 0.115.0, 0.128.0 and 0.162.5 pass; 0.137.1 fails 36 cases and 0.143.0 fails 12,
all of them `include_router` shapes that D51 accepts as checked.

Whole repository, in five parts: serve 1152, docs 536, cli and legacy 525, top level 695 (2 skipped), the other
directories 508 (1 skipped); no failure. `ruff check .`, `mypy cantus` clean.

## Departures from the plan's text

- Rows 9 and 10 were written and seen red before slice 1's code, not in slices of their own.
- Line 213 of the serve page needed no change: its sentence is true again. CHANGELOG line 23 likewise.
- Row 15 added a paragraph the plan did not name, "A channel of your own", with D51's exceptions.
