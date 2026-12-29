---
id: T-0083
title: The test of Ctrl-C on cantus serve waits for the server instead of a fixed time and port
epic: 0000-maintenance
status: done
blocked_by: []
lightweight_reason: Tests only; nothing under cantus/, no workflow and no dependency declaration, so stage 7 does not run.
---

## Context

`tests/cli/test_signal_handling.py` starts `cantus serve` on port 18081, sleeps 1.5 s and sends SIGINT. Under load the signal
arrives before the server handles it, and the test fails on correct code (epic 0002's retrospective, item 12; T-0038's and T-0042's
records). Epic 0003 changes the event loop, cancelling and SIGINT, and needs a test that fails only when `cantus serve` is wrong.
Decided by the committee of five models on 2026-12-29 (D11 b, 5 to 0; T-0079 commits the record).

T-0054's records name a test that depends on the order: `test_bearer_kebab_maps_to_bearer_enum` fails when `tests/serve` runs before `tests/cli`.

## Deliverable

1. The interrupt test takes a port from the system and sends the signal once the server has answered a request.
2. `test_bearer_kebab_maps_to_bearer_enum` passes in either order.
3. A list of the other tests that start a process, and whether they have the same habits (in the test plan).

## Acceptance criteria

1. The interrupt test passes when the start takes 3 s longer, while another program holds port 18081, and in a test run that ignores SIGINT.
2. It fails when `cantus serve` answers SIGINT with another status, does not end, ends without its shutdown, prints a traceback, or had
   ended before the signal; also in a test run that ignores SIGINT.
3. `tests/cli/test_auth_mode_mapping.py` passes after `tests/serve` and alone.

## 給使用者（zh-TW）

有一個測試會啟動 `cantus serve`、等 1.5 秒、再送出 Ctrl-C。電腦忙的時候 1.5 秒不夠，程式沒錯，測試也會失敗。這張票讓測試等到 server 真的回應了才送 Ctrl-C，並且能抓到更多種「沒有正常關閉」的錯誤。另外修好一個換了執行順序就會失敗的測試。出貨的程式不變。

## Comments

- 2026-12-29: the test plan was settled by the committee that the user named. Stages 5, 6 and 8 are done: `.proj.specs/0000-maintenance/reports/T-0083/`
  (`test-plan.md` with the coverage report and stage 8, `stage6.md`, `starts.txt`, `mutations.txt`, `mutations_row4.txt`).
- Added to what the plan says, from stage 6: the api-key test has the same check as the bearer test, and a process that the server leaves behind fails the test.
- For epic 0003: no test covers Ctrl-C on Windows, SIGTERM, a second Ctrl-C, or Ctrl-C while a tool runs.
