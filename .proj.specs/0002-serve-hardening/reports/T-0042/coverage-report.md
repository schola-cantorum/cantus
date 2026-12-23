# T-0042: coverage report (stage 5)

Measured on `c91014b`, macOS arm64, Python 3.13.11. Mutations: `mutations.txt` beside this file (26, all killed,
each after a passing control). "Red" is the failure each R row's test gave before its implementation.

| Rows | Seam | Tests | Measured coverage | Acceptance criterion | Uncovered, and why |
|---|---|---|---|---|---|
| 1 R, 2 G, 3 G | cli, app | `tests/cli/test_serve_documentation_check.py` (2), `tests/serve/test_documentation_routes.py` (existing) | red: `RuntimeError` left `main`. M2 (CLI catches `RuntimeError`) fails 1; M3 (class derives from `Exception`) fails 3. The changed lines of `cantus/serve/app.py` and `cantus/cli.py` are all executed | S-11, D42 | a real process: S8-4 |
| 4 R, 5 G, 6 G | harness, runner | `tests/docs/test_page_runner.py` (34), `test_in_scope_pages.py` | red: `import ssl` raised `TypeError`. M5a (constructor check removed) fails 3 (TCP, UDP, AF_UNIX); M5b (`create_connection` patch removed) fails 1; M6 (wrong name in the last `del`) fails the 14 pages of that time | AC-12, D43 | Windows; pages reaching the network through `grpc`, DNS or a subprocess (not an egress control). Linux: CI run 51222703604 on `e960e25`, Python 3.10, 3.11 and 3.12 pass |
| 7 R, 8 R, 9 G | runner | `test_in_scope_pages.py` (45), `test_skip_ratchet.py` (7) | red: no expected-output block; then 15 skips over 13, and the page over its entry. M8a (skips booked on another page) fails the new assertion only; M8b (a third marker) fails 2; M9a to M9d (each guard check off) fail the page test, each naming its missing line | TR-68, AC-12 | two blocks are skipped: one starts uvicorn, one reads the reader's shell variables |
| 10 R, 11 R | docs | `tests/docs/test_serve_reference.py` (5) | red: exactly three table rows missing in both locales; `--allow-unauthenticated-remote` missing on three pages | TR-67, AC-12 | the "Purpose" text of a row: row 12 |
| 12 P | docs | none | the new statements were probed against the code before they were written (own app with the route helpers, mounted app, `CORSMiddleware`, base URLs, `websocket_connect`) | TR-67, AC-12 | wording in both languages: stage 6 |
| 13 R | docs | `tests/docs/test_migration_guide.py` (15), helper `tests/docs/guide.py` | red: no checker; fixtures green, then the real file missing. 12 series, 2 exempt fences and 8 prose entries, counted by the test. M13a (before and after swapped), M13b (status changed), M13c (exemption removed) each fail | TR-69, AC-13 | what 0.7.0 prints, and the guide's `curl` step: S8-3. The 8 prose entries: row 16 |
| 14 R, 15 R | docs | `tests/docs/test_release_records.py` (6) | red: guide not linked in three lists; no CHANGELOG section linked it. The guide's half of the token test was green at first run, because the guide existed; M15c proves it. M15a (missing file), M15b (missing heading), M15c and M15d (a token deleted from the guide, `Forwarded` from the CHANGELOG) each fail | TR-69, D50, AC-13 | GitHub's own anchors: S8-1 |
| 16 P | docs | none | `contract-items.md`: 55 items, each mapped or with a reason | D47, AC-13 | stage 6, item by item |
| 17 G, 18 R | docs | `test_serve_reference.py` (8), `test_serve_cross_site_statements.py` | M17a to M17h (each statement put back, per locale) each fail one case; no other docs test caught them. Row 18 red: `-sd` was not seen as a body | TR-66, AC-12 | a rephrased false statement: `sweep.md`, row 19 |
| 19 P | docs | none | `sweep.md`: 13 pages, five subjects | TR-66, D48 | stage 6 |

Whole repository on `c91014b`: the suite in six parallel parts gave serve 911, docs 380, top level 695 (2 skipped),
legacy 446 and the other directories 508 (1 skipped) passed. In the CLI part, 78 passed and
`test_keyboard_interrupt_exits_0` failed: it sends SIGINT 1.5 s after starting a server, while seven test processes
were starting. Alone it passed three times out of three, and the CLI part run alone gave 79 passed. `ruff check .`
and `mypy cantus` pass.

Existing tests and files changed that the plan did not list: none beyond its list. New files: the tests above and
`tests/docs/guide.py`.

Not covered by any row: see "Not verified by any row" in `test-plan.md`.
