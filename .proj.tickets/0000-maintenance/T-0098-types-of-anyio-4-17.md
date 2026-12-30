---
id: T-0098
title: mypy rejects cantus/tui/_tls.py with anyio 4.17
epic: 0000-maintenance
status: done
blocked_by: []
lightweight_reason: Changes comments and one docstring in cantus/tui/_tls.py; the code is the same (the syntax trees were compared). Neither the runtime behaviour of cantus/ nor its public API changes. No test, workflow, dependency or guard-script change.
---

## Context

On 2026-12-30 the `ruff + mypy` job failed on `main` at `dc1d806` (run 52649082475), with 3 errors in `cantus/tui/_tls.py`, lines 128 and 132. That commit does not touch the file. The job installs without a lock and got anyio 4.17.0.

anyio 4.17.0 needs Python 3.11 and imports `Unpack` and `TypeVarTuple` from `typing` without a condition. mypy checks cantus for Python 3.10 (`python_version` in `pyproject.toml`), where `typing` has neither, and reads other types in the
signature of `TLSStream._call_sslobject_method`, which cantus overrides. Then the `# type: ignore[override]` is unused, and the `lambda` does not fit. With `--python-version 3.12` the old code has no error with 4.17.0. The code of anyio's
method is the same in both versions.

So every pull request is red, whatever it changes. The pytest jobs on Python 3.11 and later passed with 4.17.0; 3.10 still gets 4.16.0.

## Deliverable

Comments with which mypy accepts the override with both versions. No change to the mypy configuration, no version cap on anyio.

## Acceptance criteria

1. `mypy cantus` with the project's configuration reports no issue with anyio 4.16.0 (the declared lower bound) and with 4.17.0.
2. The tests of the TLS part pass with both.
3. `ruff + mypy` passes on this ticket's pull request.

## 給使用者（zh-TW）

CI 每次都裝最新版的套件。`anyio` 4.17.0 不再支援 Python 3.10，而 cantus 的型別檢查是以 3.10 為準，所以每個 PR 的 `ruff + mypy` 都會變紅，和 PR 改了什麼無關。
這張票只改 `cantus/tui/_tls.py` 裡的註解，讓新舊兩版都通過；程式完全沒有改變，也沒有限制 `anyio` 的版本。

## Comments

- Opened by the coordinating session on 2026-12-30, after T-0088's session reported the red job. A ticket of its own, because `_tls.py` is not part of T-0088 and every branch needs the repair.
- For v0.8.0, which raises the lowest Python and with it mypy's `python_version`: then `unused-ignore` and the second comment can go. mypy will not say so by itself; the comment in the file does.
- Stage 5. No test code changes, so the table needed no approval (`workflow.md`, lightweight path).

  | Kind | Seam | Test intent | Criterion | Boundary conditions |
  |---|---|---|---|---|
  | R | `mypy cantus` with anyio 4.17.0 | fails before the change with the 3 errors of CI, passes after | 1 | no mypy cache |
  | G | `mypy cantus` with anyio 4.16.0 | passes before and after; mutation: without `override` in the comment it fails | 1 | no mypy cache |
  | G | the TLS tests of the TUI | pass with both versions | 2 | `test_client_tls.py`, `test_which_server.py`, `test_client_deadline.py` |

- Coverage report (2026-12-30, macOS, Python 3.13, mypy 2.5.0).

  | Seam | Measured | Criterion | Uncovered, and why |
  |---|---|---|---|
  | type check | 4.17.0: 3 errors before, none in 96 files after. 4.16.0: none before, none after. The same with `--python-version 3.12` | 1 | other versions of mypy were not run |
  | TLS tests | 182 passed, 1 skipped, with each version | 2 | they ran on a first form of this change, which had one more local variable; the code is now that of `main`. The rest of the suite runs in CI |

- Stage 6 (2026-12-30): one `harness-reviewer` read a first form of the change, on both axes. No finding on the behaviour. Its five findings are taken: the cause was described wrongly (medium; checked with `--python-version 3.12`), a smaller
  form that leaves the code alone, the docstring that names the versions tried, and two sentences of this ticket. The form that is committed was not reviewed again. Stage 7 does not run: no workflow, dependency or guard script changes.
- 2026-12-30: merged as `2326178` (#154), 30 checks green, `ruff + mypy` among them. Set to `done` by T-0099, because #154 left it at `review`.
