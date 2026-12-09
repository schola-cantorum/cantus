---
id: T-0035
title: Serve tests call the app through a loopback base URL
epic: 0000-maintenance
status: done
blocked_by: []
lightweight_reason: Changes test files only (the in-process client's base URL); no change to cantus/ runtime behaviour or public API.
---

## Context

Epic `0002-serve-hardening` adds a request guard that classifies a request as remote when its
connection address is not a loopback address (`.proj.specs/0002-serve-hardening/traceability.md`,
§1). The in-process test clients put the base URL's host into the ASGI `server` field, and their
default host `testserver` is not loopback, so once the guard lands every existing serve test would
receive 403. The stage-4 challenger counted about 89 client constructions in eight areas:
`tests/serve/test_app.py`, `test_dashboard.py`, `test_introspection.py`, `test_security.py`,
`tests/legacy/`, `test_internal_paths_silent.py`, `test_app_webhook_integration.py` and
`test_arch2_smoke.py`. Doing this first keeps the guard tickets' diffs about behaviour.

## Deliverable

Every in-process client that calls an app built by `serve()` uses the base URL
`http://127.0.0.1:8765` (or another loopback literal or `localhost` where a test needs it). A
shared fixture or helper may hold the URL. No assertion changes meaning.

## Acceptance criteria

- No test under `tests/` builds an in-process client against a `serve()` app with the default host;
  a grep in the ticket's Comments lists the remaining client constructions and why each is exempt.
- The full test suite passes before and after with the same test count.

## Stage 8

None: no runtime surface changes. CI on the ticket's PR is the check.

## 給使用者（zh-TW）

epic 0002 會加一道守門員，把「連線位址不是 loopback」的請求當成遠端。測試用的 client 預設主機是 `testserver`，守門員上線後所有 serve 測試都會收到 403。這張票先把約 89 處測試 client 的 base URL 改成 `http://127.0.0.1:8765`，只改測試、不改行為，讓後面的守門員票只需要處理行為本身。

## Comments

- Remaining in-process client constructions without `base_url` (2026-12-08, `grep -rn -E
  "TestClient\(|ASGITransport\(|AsyncClient\(" tests --include='*.py' | grep -v base_url`), and why
  each is exempt:

  | Location | Why exempt |
  |---|---|
  | `tests/legacy/test_alias_routes.py:468` `httpx.ASGITransport(app=app)` | the transport carries no URL; its `AsyncClient` on the next line uses `base_url=LOOPBACK_BASE_URL` |
  | `tests/serve/channels/test_line.py` (5), `test_telegram.py` (4), `test_discord_interactions.py` (7), `test_payload_pass_through.py` (2), `test_401_indistinguishability.py` (3), all `TestClient(app)` | each `app` is a bare `FastAPI()` with a channel's routes registered on it, not an app built by `serve()`; the paths are under `/channels/`, outside the guard |
  | `tests/serve/channels/test_line.py:207`, `test_telegram.py:241`, `test_googlechat_send.py:59`, `test_discord_send.py:46`, `httpx.AsyncClient(timeout=10.0)` | outbound clients to a mocked platform API, not a client of a cantus app |

  Outside the grep altogether, because no line in them matches the pattern: the providers' tests
  (they pass a `base_url` to a model constructor that talks to a fake SDK) and the TUI's tests (they
  mock HTTP with `respx.mock(base_url=...)`); neither builds an in-process client of an app made by
  `serve()`. Files that build `serve()` apps without opening an HTTP client:
  `tests/serve/channels/test_realtime_lifecycle.py` and `tests/serve/channels/test_googlechat_lifecycle.py`
  (they drive the lifespan directly), and `tests/serve/test_config.py:362,384` (they call
  `app.openapi()` directly).

- Stage 5 coverage report (2026-12-08). Only test code changes, so line coverage of `cantus/` does
  not apply; the R row is measured with the stub guard
  (`.proj.specs/0000-maintenance/reports/T-0035/stub_guard_plugin.py`, loaded from the repository
  root with `PATH="$PWD/.venv/bin:$PATH" PYTHONPATH=.proj.specs/0000-maintenance/reports/T-0035
  .venv/bin/python -m pytest -p stub_guard_plugin`). Every run below was repeated on the final tree,
  after the stage-6 fixes.

  | Seam | Tests | Measured coverage | Acceptance criterion | Uncovered, and why |
  |---|---|---|---|---|
  | `serve()` app through an in-process client | full suite under the stub guard | red, before the change (`f375590`): 105 failed, 1856 passed, 3 skipped, all in the nine converted files; 84 failures show the 403 directly and the other 21 are its consequences (`KeyError` on `paths`, `tools`, `components`, `nodes` of the 403 body, or a log record that was never written because no route ran). Green, after the change: 1961 passed, 3 skipped, 0 failed | AC1 | the subprocess script in `tests/test_internal_paths_silent.py` (it uses the literal `http://127.0.0.1:8765`, because the child process does not import `tests/`) runs outside the plugin; the grep row covers it. Hand-assembled `FastAPI()` apps do not pass through the stub; they were converted anyway and are covered by the grep. A test whose assertions are all negative passes against the stub's 403 body too, so the stub cannot show that its client was converted (for example `tests/serve/test_security.py`'s `test_secretstr_does_not_leak_in_repr_json_openapi_or_log`); the grep covers those |
  | test source | the grep and table above | every remaining construction listed with its reason | AC1 | judged at stage 6, not measured |
  | pytest's test count | full suite, `--no-cov` | before 1961 passed, 3 skipped; after 1961 passed, 3 skipped. Check: a shell comparison of the run's summary with `1961 passed, 3 skipped` that exits 1 on a mismatch. Mutation: `test_arch2_serve_composes_with_memory_and_agent_without_interference` deleted from `tests/serve/test_arch2_smoke.py`: `AC2 count mismatch: expected 1961 passed, 3 skipped; got 1960 passed, 3 skipped`, exit 1. Control, restored: `AC2 OK`, exit 0. (`--collect-only` reports 1963: the 1961 plus two function-level skips in `tests/test_memory.py`; the third skip is the module-level skip of `tests/integration/test_mlx_smoke.py`, which collects no test.) | AC2 | — |
