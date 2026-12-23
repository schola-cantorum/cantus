# T-0042: coverage report (stage 5)

First written on `818014f` before stage 6; brought up to date after the review fixes. Tests were counted and the
suite and the mutations were run on `9a3f57e`; the last commit that changes a shipped file, `898fb6d`, differs from it by three phrases of
`CHANGELOG.md`.
macOS arm64, Python 3.13.11. Mutations: `mutations.txt` beside this file (30, all killed, each after a passing control).
"Red" is the failure each R row's test gave before its implementation.

| Rows | Seam | Tests | Measured coverage | Acceptance criterion | Uncovered, and why |
|---|---|---|---|---|---|
| 1 R, 2 G, 3 G | cli, app | `tests/cli/test_serve_documentation_check.py` (2), `tests/serve/test_documentation_routes.py` (existing) | red: `RuntimeError` left `main`. M2 (CLI catches `RuntimeError`) fails 1; M3 (class derives from `Exception`) fails 3. Lines covered by `tests/serve`, `tests/cli` and `tests/legacy`: `cantus/serve/app.py` 98%, `cantus/cli.py` 92%; every line this ticket changed is among them | S-11, D42 | a real process: S8-4 |
| 4 R, 5 G, 6 G | harness, runner | `tests/docs/test_page_runner.py` (34), `test_in_scope_pages.py` | red: `import ssl` raised `TypeError`. M5a (constructor check removed) fails 3 (TCP, UDP, AF_UNIX); M5b (`create_connection` patch removed) fails 1 with `gaierror`; M6 (wrong name in the last `del`) fails the 14 pages of that time | AC-12, D43 | Windows; pages reaching the network through `grpc`, DNS or a subprocess (not an egress control). Linux: CI run 51222703604 on `e960e25`, Python 3.10, 3.11 and 3.12 pass; that commit is older than the serve page's place in the runner, so rows 7 to 9 have their Linux run in CI run 51231070436 on `d903891`, which passes on all three |
| 7 R, 8 R, 9 G | runner | `test_in_scope_pages.py` (45), `test_skip_ratchet.py` (7) | red: no expected-output block; then 15 skips over 13, and the page over its entry. M8a (skips booked on another page) fails the new assertion only; M8b (a third marker) fails 2; M9a to M9d (each guard check off) fail the page test, each naming its missing line | TR-68, AC-12 | two blocks are skipped: one starts uvicorn, one reads the reader's shell variables |
| 10 R, 11 R | docs | `tests/docs/test_serve_reference.py` (7) | red: exactly three table rows missing in both locales; `--allow-unauthenticated-remote` missing on three pages. Added after review: the type column (M10) and the error text the page quotes from its own block (M12) | TR-67, AC-12 | the "Purpose" text of a row: row 12 |
| 12 P | docs | none | the new statements were run against the code (own app with the route helpers, mounted app, `CORSMiddleware`, base URLs, `websocket_connect`; after review the opt-out, preflight and container cases). One sentence is not named by the plan: that `client.websocket_connect("/ws")` ignores the base URL | TR-67, AC-12 | judged at stage 6: met after fixes |
| 13 R | docs | `tests/docs/test_migration_guide.py` (20), helper `tests/docs/guide.py` | red: no checker; fixtures green, then the real file missing. 12 series, 2 exempt fences and 8 prose entries, counted by the test. M13a (before and after swapped), M13b (status changed), M13c (exemption removed) each fail. Added after review: a before block that prints the same on both versions (M13e), dead links inside the guide (M13d), any unmarked fence other than `text` and `json`. The counts did not change with the fixes | TR-69, AC-13 | what 0.7.0 prints, and the guide's `curl` step: S8-3. The 8 prose entries: row 16 |
| 14 R, 15 R | docs | `tests/docs/test_release_records.py` (6) | red: guide not linked in three lists; no CHANGELOG section linked it. The guide's half of the token test was green at first run, because the guide existed; M15c proves it. M15a (missing file), M15b (missing heading), M15c and M15d (a token deleted from the guide, `Forwarded` from the CHANGELOG) each fail | TR-69, D50, AC-13 | GitHub's own anchors: S8-1 |
| 16 P | docs | none | `contract-items.md`: 55 items, each mapped or with a reason | D47, AC-13 | judged at stage 6, item by item: met after fixes |
| 17 G, 18 R | docs | `test_serve_reference.py` (9), `test_serve_cross_site_statements.py` | M17a to M17h (each statement put back, per locale) each fail one case; no other docs test caught them. Row 18 red: `-sd` was not seen as a body. Added after review: spellings such as `pip install -U`, `--url=` and `-sOd` | TR-66, AC-12 | a rephrased false statement: `sweep.md`, row 19 |
| 19 P | docs | none | `sweep.md`: 13 pages, five subjects | TR-66, D48 | judged at stage 6: met after fixes |

Whole repository on `9a3f57e`, in six parallel parts: serve 911, docs 388, top level 695 (2 skipped), legacy 446, the other
directories 508 (1 skipped) and CLI 79; no failure. Two earlier local runs, on `c91014b` and `b95ddbb`, each had one failure,
`test_keyboard_interrupt_exits_0`: it sends SIGINT 1.5 s after it starts a server. Run four times on the base `60371a8` and four
times on this branch under the same CPU load (24 busy processes on 8 cores), it failed every time on both, with exit status -2, so
the wait is too short on a loaded machine whatever the branch. The test is left as it is. `ruff check .` and `mypy cantus` pass.

Files changed that the plan does not list: `docs/site/protocols/tool.md`, its mirror and `docs/api/protocols/tool.md` (moved to this ticket by
T-0039's P-15), and one clause in `docs/site/tui.md` and its mirror (A2 in `stage6.md`). No existing test beyond the plan's list changed. New files: the tests above and
`tests/docs/guide.py`.

Not covered by any row: see "Not verified by any row" in `test-plan.md`.
