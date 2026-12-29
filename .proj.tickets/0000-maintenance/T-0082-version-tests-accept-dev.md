---
id: T-0082
title: The version tests accept a development version X.Y.Z.devN
epic: 0000-maintenance
status: done
blocked_by: []
lightweight_reason: Tests only; nothing under cantus/, no workflow and no dependency declaration, so stage 7 does not run.
---

## Context

`main` becomes `0.8.0.dev0` with the first merge of epic 0003 (OQ-016, observation 15). `tests/test_distribution_config.py` and
`tests/test_public_api.py` accept `X.Y.Z` only, so that merge would be red. Decided by the committee of five models on 2026-12-29
(D11 a, 4 to 1: the fifth would do it inside epic 0003's first pull request; T-0079 commits the record).

## Deliverable

1. Both tests accept `X.Y.Z` and `X.Y.Z.devN`, and nothing else.
2. A list of the other places where a development version matters, and what is decided about each (in the test plan).

## Acceptance criteria

1. With the version `0.8.0.dev0` in `pyproject.toml` and `cantus/__init__.py` the whole suite passes; with `0.7.2` too.
2. Other forms are refused, also those that packaging tools would write differently (`0.8.0-dev0`, `0.8.0.dev01`).
3. `cantus.__version__` must still equal the version in `pyproject.toml`.

## 給使用者（zh-TW）

epic 0003 開工後，`main` 的版本會是 `0.8.0.dev0`，意思是「0.8.0 的開發中版本」。現在有兩個測試只認得 `0.7.2` 這種正式版號，會因此失敗。這張票讓它們也接受開發版號，其他寫法照樣拒絕。正式發佈應該只用 `X.Y.Z`，但目前沒有任何檢查會擋下開發版被誤發到 PyPI；委員會決定在發佈流程加一道檢查，由 T-0093 處理。

## Comments

- 2026-12-29: the test plan was settled by the committee that the user named. Stages 5, 6 and 8 are done: `.proj.specs/0000-maintenance/reports/T-0082/`
  (`test-plan.md` with the coverage report and stage 8, `stage6.md`, `mutations.txt`).
- Nothing stops a development version from being published until T-0093 lands. That has to be before the first merge of epic 0003.
