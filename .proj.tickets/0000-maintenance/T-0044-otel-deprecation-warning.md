---
id: T-0044
title: Star-import test fails only on cantus warnings, not on fastapi's OpenTelemetry DeprecationWarning
epic: 0000-maintenance
status: done
blocked_by: []
lightweight_reason: Changes one test script in tests/legacy/test_w01_w02_w03_construction.py. No change to cantus/ runtime behaviour or public API, no workflow, dependency or guard-script change.
---

## Context

On 2026-12-05 the three `pytest` CI jobs failed on PR #81 (run 47520243116) with no related code
change. CI installs extras without a lock and now resolves `fastapi-0.165.1`, which depends on
`opentelemetry-api`; `opentelemetry-api` 1.46.0 deprecated `opentelemetry._logs` and warns on
import. `test_star_import_defines_the_three_legacy_functions_and_not_skill` runs
`from cantus import *` (which lazily imports `cantus.serve` and so `fastapi`) under
`warnings.simplefilter("error")`, so the third-party `DeprecationWarning` became an exception.
Reproduced in a clean Python 3.11 venv: fails with `opentelemetry-api` 1.46.1, passes with 1.45.3.
Users run under default warning filters, where this warning is not shown, so runtime behaviour
is unaffected.

Options weighed with the user: (A) narrow the filter to `CantusDeprecationWarning`, (B) cap
`opentelemetry-api<1.46` in the `serve` extra (a dependency change that would hold users on an
old OTel for a harmless notice), (C) ignore this one message by regex (breaks on the next
third-party warning). The user approved A on 2026-12-05.

## Deliverable

The star-import script turns only `CantusDeprecationWarning` (and subclasses) into errors, so it
still proves the star import emits no cantus legacy warning while ignoring third-party warnings.

## Acceptance criteria

Test plan approved by the user on 2026-12-05:

| # | Check | How | Expected |
|---|---|---|---|
| 1 | Red | run the test with fastapi 0.165.1 + opentelemetry-api 1.46.1 | FAIL before the change |
| 2 | Green | same environment after the change | PASS |
| 3 | Still catches cantus regressions | temporarily make the star import emit `CantusDeprecationWarning` (not committed) | FAIL |
| 4 | No collateral | full pytest, ruff, mypy | all pass |

## 給使用者（zh-TW）

fastapi 0.165 開始依賴 OpenTelemetry，而 OpenTelemetry 1.46 匯入時會發出棄用警告。star import
測試原本把所有警告都當錯誤，於是被第三方警告弄壞。這張票把測試改成只對 cantus 自己的
`CantusDeprecationWarning` 報錯，測試原本要確認的事情不變；不動執行期程式碼，也不鎖依賴版本。

## Comments

- Coverage report (2026-12-05, Python 3.11 scratch venv with the CI extras and
  opentelemetry-api 1.46.1):

  | # | Result |
  |---|---|
  | 1 | FAIL (1 failed) |
  | 2 | PASS (1 passed) |
  | 3 | FAIL (1 failed) with the mutation; source restored afterwards |
  | 4 | pytest 1957 passed / 7 skipped; ruff clean; mypy clean (89 files); `verify-project.py` PASS |

- Stage 8 (2026-12-05), surface: GitHub Actions `test.yml` on PR #82, run 47521631890 at head
  `f6a4ad1`: `pytest on Python 3.10`, `3.11` and `3.12` passed, as did all ten checks on the PR.
- Landed: PR #82 merged into `main` as `cb27eff` on 2026-12-05 with the user's approval.
- After it landed, `main` was merged into PR #81 (T-0043) as `d5d3d0e` to re-run its pytest jobs.
- Process gap: this final record was written after the merge instead of in the ticket branch's
  last commit, so it lands through a separate close-out PR.
