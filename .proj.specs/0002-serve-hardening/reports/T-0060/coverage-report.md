# T-0060: coverage report (stage 5, brought up to date after the review fixes)

macOS arm64, Python 3.13.11, fastapi 0.168.4, 2026-12-23. New tests: `tests/serve/test_channels_exemption.py` (274
cases) and `tests/docs/test_serve_channels_statements.py` (29). "Red" is the failing output kept beside this file, produced
before the code or the pages changed (`red-slices-1-3.txt`, `red-slice-5.txt`, `red-slice-6.txt`). Mutations: `mutations.txt`,
on `d0c2b7d`: 27, all killed; the unmutated control passes. `cantus/` has not changed since `1574426`.

| Rows | Seam | Tests | Measured coverage | Acceptance criterion | Uncovered, and why |
|---|---|---|---|---|---|
| 1, 2, 3, 8b, 11 (R) | app | `test_a_parameterised_first_segment_...`, `test_a_static_mount_...`, `test_other_routes_...`, `test_the_app_mounted_...`, `test_a_students_route_on_a_channel_path_...`, `test_a_route_that_cannot_be_placed_...` | red: 200 instead of the refusal, or the matcher's own error. M1, M12, M13, M18, M19, M26 | K1-a | that no handler ran is asserted for row 1; for row 2 the refusal's body and record stand for it |
| 9 (R) | app | `test_a_websocket_...` (2), `test_without_the_denial_extension_...` | red: the handshake was accepted. M1 | K1-a | none |
| 10 (R) | app | `test_a_path_under_channels_that_no_route_serves_...`, `test_a_frontend_at_the_root_...`; `test_the_channels_exemption_is_matched_at_path_boundaries` now has channels mounted | red: 404, 307, and the file. M17 | K1-c | none |
| 4 to 7, 8a (G) | app | `test_a_custom_channels_http_route_...`, `..._websocket_...`, `test_the_wrong_method_...`, `test_a_channel_route_...` (2), `test_the_shipped_channels_...` | green on the unchanged code. M2 to M11, M25, M27 | K1-b | Google Chat has no route (Pub/Sub only) |
| 12 (G) | app | `test_the_lookup_runs_on_a_copy_...` | M14, M15 | K1-b | none |
| 18 (G) | app | `test_the_guard_agrees_with_the_route_that_really_runs` (29 shapes), `test_a_channels_own_frontend_is_checked`, `test_a_preflight_...` | M16 (design A) fails only `router-with-its-own-matcher`, M21 only `student-before-the-channel`; M22 to M24 (no boundary slash) fail the look-alike shapes; M1 to M3, M6 and M17 to M19 fail others | K1-a, K1-b | a `Host` route: `bypass_attempts.py` only; a middleware that answers a path itself: read, not run |
| 19 (G) | app | `test_a_students_route_that_needs_a_credential_...` | M20 | K1-a | none |
| 13 (R) | app | `tests/serve/test_documentation_routes.py` (two tests changed) | red: 12 cases | K1-d | none |
| 14 (R) | docs | `tests/docs/test_serve_channels_statements.py` | red: 27 cases, the nine sentences of D55 included; the two added later quote this ticket's own first wording | K1-d | none |
| 15, 16, 17 (P) | docs | none | judged at stage 6: met after the fixes (`stage6.md`) | K1-d | not applicable |
| S8-1, S8-2, S8-3 | process, browser | `stage8/` | see `stage8/README.md` | K1-a to K1-c | a real chat platform (OQ-001) |

`cantus/serve/_guard.py` on `1574426`: 337 statements, none missed, 99% with branches. The two partial branches are the end of
the log cut, which existed before, and the listing when FastAPI has no `iter_route_contexts`, which the runs on 0.115.0 and
0.128.0 cover.

Other FastAPI versions (Python 3.12), on `d0c2b7d`: 0.115.0, 0.128.0, 0.137.1, 0.137.2, 0.143.0, 0.143.1 and 0.162.5 pass with the version skips. Without
them, 0.137.2 and 0.143.0 fail only the included-router WebSocket cases, and 0.143.1 fails none.

Whole repository on `1574426`: serve 1177, docs 537, cli and legacy 525, top level 695 (2 skipped), the other directories 508
(1 skipped); no failure. When the top-level tests and `tests/providers` run in one process, in that order, two cases of
`test_nvidia_adapter.py` fail; they fail the same way on `main` (`2e59aac`), so this ticket did not cause it. The files
changed since then were rerun on each commit.

## Departures from the plan's text

- Rows 1, 2, 3, 8b, 9, 10 and 11 were written and seen red together, not one slice at a time.
- Line 213 of the serve page needed no change, nor did CHANGELOG line 23.
- Row 15 added a bullet the plan did not name, "A channel of your own", with D51's exceptions, because the plan leaves
  each exception to "the serve page or here" and a student does not read the plan.
- Added after review: one `DEBUG` record with the error's type when a matcher raises, and a sentence on middleware that
  rewrites a request.
