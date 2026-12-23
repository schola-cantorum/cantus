# T-0035 test plan

Ticket: `.proj.tickets/0000-maintenance/T-0035-serve-tests-loopback-base-url.md` (lightweight path).
Approved by the user in conversation on 2026-12-08, with the rows below unchanged.

| Kind | Seam | Test intent | Scope | Acceptance criterion | Boundary conditions |
|---|---|---|---|---|---|
| R | The ASGI app returned by `serve()`, called through an in-process client | A temporary stub guard, kept out of `tests/` and committed as evidence in this folder (`stub_guard_plugin.py`), wraps `serve()` and answers 403 to a guarded request whose `scope["server"]` host is not a loopback address. Red: the full suite run with the plugin before the change fails many serve tests with 403. Green: after the clients use `LOOPBACK_BASE_URL`, the same run has zero failures. | The eight areas the ticket lists, plus the parent mount (`tests/legacy/test_alias_routes.py`, the prefix-mount test) and the `httpx.ASGITransport` client in the same file | AC1 (behavioural proof that no client was missed) | Paths starting with `/channels/` pass, as in the spec's guarded-request definition; the `lifespan` scope passes; hand-assembled FastAPI apps do not go through the stub and are covered by the P row's grep |
| P | Test source | The ticket's Comments list a grep of every remaining `TestClient(` / `ASGITransport(` construction without `base_url`, each with its exemption reason (channel tests' own apps, providers, TUI, realtime lifecycle) | All of `tests/` | AC1 | Judged by the stage-6 reviewer |
| G | pytest's test count | The full-suite count is the same before and after. Mutation: temporarily delete one converted test; the comparison must show a difference of one. Control: unmutated, the counts are equal. | Whole suite | AC2 | Baseline: 1961 passed, 3 skipped at `f375590` (2026-12-08, `--no-cov`); `--no-cov` does not change the count |

Decisions approved with the table:

- Hand-assembled FastAPI apps in the converted files (`tests/serve/test_introspection.py`'s
  `_app_with_routes`, the dashboard-and-introspection app in `tests/legacy/test_alias_routes.py`) are
  converted too, so each file uses one style.
- The constant lives in a new module `tests/serve_helpers.py`, following `tests/agent_helpers.py`.

Notes added after approval (stage 6, 2026-12-08; the rows above are unchanged):

- G row: the first run renamed the test instead of deleting it and compared `--collect-only`
  counts by eye (stage-6 findings S-4, S-5). It was redone as approved on the final tree: the test
  was deleted and a shell comparison of the full run's summary exits 1 on a mismatch. The results
  are in the ticket's coverage report.
- The run commands are the ones AGENTS.md's "Build and test commands" shows (finding S-3).

