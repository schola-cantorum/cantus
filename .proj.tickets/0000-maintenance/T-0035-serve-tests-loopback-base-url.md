---
id: T-0035
title: Serve tests call the app through a loopback base URL
epic: 0000-maintenance
status: todo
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
