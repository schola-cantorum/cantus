---
id: T-0046
title: mypy 2.5.0 rejects the to_dict branch of _as_dict
epic: 0000-maintenance
status: done
blocked_by: []
lightweight_reason: Gives one local variable in cantus/model/providers/_translate.py its own annotated name. The function makes the same calls and returns the same object, so neither the runtime behaviour of cantus/ nor its public API changes (_as_dict is a private helper). No test, workflow, dependency or guard-script change.
---

## Context

On 2026-12-22 the `ruff + mypy` job failed on PR #93 (run 50942074131) with mypy 2.5.0:
`cantus/model/providers/_translate.py:338: error: Returning Any from function declared to return
"dict[str, Any]"  [no-any-return]`. PR #93 does not touch that file. CI installs the `dev` extra
(`mypy>=1.10`) without a lock, so a new mypy reaches every branch, `main` included; mypy 2.4.1
accepts the same code.

`_as_dict` declares `dumped: dict[str, Any]` in its `model_dump` branch and assigns to the same
variable again in its `to_dict` branch. mypy 2.5.0 reports only the second branch; the first, where
the annotation is on the assignment itself, passes. Which mypy change causes this was not looked up.

## Deliverable

The `to_dict` branch uses its own annotated variable, the form the `model_dump` branch already has.
No `# type: ignore`, no `cast`, no change to the mypy configuration, no version cap on mypy.

## Acceptance criteria

- `mypy cantus` (strict, the project's configuration) reports no issue with 2.4.1 and with 2.5.0,
  over the whole package.
- `_as_dict` returns the same object as before for a dict, a `model_dump` object, a `to_dict` object
  and an object with both, and still raises `TypeError` for anything else.
- The existing test suite passes unchanged.
- `ruff + mypy` passes on this ticket's PR.

## 給使用者（zh-TW）

CI 每次都裝最新版的 mypy，2.5.0 對 `_as_dict` 裡一行程式多報了一個型別錯誤，所以每個 PR 的
`ruff + mypy` 都會紅。這張票只把 `to_dict` 那個分支的區域變數換成有自己型別註記的名稱，函式做的事和回傳的物件
都不變；沒有加忽略註解，也沒有限制 mypy 版本。因為執行期行為與公開 API 都沒變，走輕量路徑。

## Comments

- Stage 1 and 4 (2026-12-22): the user asked for this repair as its own ticket and PR, in a session
  separate from T-0036.

- Stage 5 (2026-12-22). No test code changes, so the table needed no approval (workflow.md,
  lightweight path); it is recorded here.

  | Kind | Seam | Test intent | Scope | Acceptance criterion | Boundary conditions |
  |---|---|---|---|---|---|
  | R | `mypy cantus` with 2.5.0 | fails before the change with the one error CI shows, passes after | whole package | AC 1 | fresh mypy cache |
  | G | `mypy cantus` with 2.4.1 | still passes; mutation: the new variable annotated `list[Any]` | whole package | AC 1 | fresh mypy cache |
  | check (outside R/G/P: a one-off comparison, no mutation claimed) | `_as_dict`, before and after | same object returned by identity; `model_dump` wins over `to_dict`; `TypeError` otherwise | throwaway script, not committed | AC 2 | the `to_dict` branch has no committed test |

- Coverage report (2026-12-22, Python 3.13 environment with the CI extras).

  | Seam | Tests | Measured coverage | Acceptance criterion | Uncovered, and why |
  |---|---|---|---|---|
  | type check | mypy 2.5.0, `reports/T-0046/mypy-runs.txt` | before: 1 error in 1 file (90 checked); after: no issues in 90 files, so nothing was hidden behind the first error | AC 1 | CI's job runs Python 3.12 and resolves its own versions: AC 4 covers it |
  | type check | mypy 2.4.1, same file | before and after: no issues in 90 files; mutation: 1 error, `[return-value]` at line 338 | AC 1 | other mypy versions were not run |
  | `_as_dict` | throwaway script loading the `origin/main` file and the changed file | same result from both for a dict, a `model_dump` object, a `to_dict` object, an object with both, a `to_dict` that returns a list, and the `TypeError` case; the bytecode differs only in the second branch's local variable | AC 2 | no committed test calls the `to_dict` branch; that gap is older than this ticket and is not filled here |
  | suite | `pytest`, in parts | 2694 passed, 3 skipped (`mlx_lm`, `rank_bm25` and `sentence_transformers` are not installed). `test_keyboard_interrupt_exits_0` timed out once while six other parts ran at the same time, and passed in the run before and in the rerun with nothing beside it | AC 3 | — |

- Stage 6 (2026-12-22): two `harness-reviewer` invocations, Standards and Spec, read the uncommitted
  change. No finding on the code; the findings on the records and their dispositions are in
  `.proj.specs/0000-maintenance/reports/T-0046/stage6.md`. Stage 7 does not run: no workflow,
  dependency or guard-script change (workflow.md, lightweight path).

- Stage 8 (2026-12-22), on the real surface: `test.yml` on PR #94, run 50944290815, head `72f2d99`.
  `ruff + mypy` passed with mypy 2.5.0 ("Success: no issues found in 90 source files"), as did pytest
  on 3.10, 3.11 and 3.12. AC 4 is met. The PR's other checks passed except `pip-audit (main)` and
  `pip-audit (openhands)`, which fail on pillow's CVE-2026-137940 and are T-0047's. The commit that
  adds this record changes the ticket only.
