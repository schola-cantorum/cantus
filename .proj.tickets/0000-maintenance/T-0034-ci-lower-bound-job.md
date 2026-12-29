---
id: T-0034
title: Add a CI job that tests the declared lower bounds of direct dependencies
epic: 0000-maintenance
status: done
blocked_by: [T-0072]
lightweight_reason: Adds a CI job and a script it runs, and raises eight lower bounds; no change to cantus/ runtime behaviour or public API. A workflow, a script and dependency declarations change, so stage 7 runs.
---

## Context

Retrospective decision 13, option (a) (`.proj.specs/0001-tool-rename-phase-one/review/retrospective.md`), accepted by the user on 2026-12-05 (opened by T-0031):
declared lower bounds such as FastAPI 0.115 and Textual 8.0 are never installed in CI (T-0012:201,
:270; T-0013:135, :168).

## Deliverable

A CI job that resolves direct dependencies at their lowest declared versions (`uv` resolution
`lowest-direct`) and runs the test suite for the extras that declare those bounds.

## Acceptance criteria

- The job runs on pull requests and on `main`, and fails when a declared lower bound does not work.
- Stage 7 (workflow change) is recorded.

## 給使用者（zh-TW）

加一個 CI job，用各直接相依套件宣告的最低版本（`lowest-direct`）安裝並跑測試，確認 FastAPI 0.115、Textual 8.0 這類下限真的能用。這是 workflow 變更，要過 stage 7。

## Comments

- 2026-12-29: waits for T-0072, by the committee (`.proj.specs/_reports/committee-2026-12-29-before-0003/README.md`, first row).
- 2026-12-29: test plan settled by the committee; what the first run found beside it is in the plan ("Found by the red run, after the settlement"). Records: `.proj.specs/0000-maintenance/reports/T-0034/`.
- Raised: `websockets>=14.1`, `uvicorn>=0.30.3` (`serve`); `openai>=1.55.3`, `groq>=0.13`, `google-genai>=0.7` (the extras of the same names, `google` for the last); `pyyaml>=6.0.2`, `pytest-cov>=7.0` (`dev`). `pydantic>=2.0.3` (core): the core alone ran with 2.0 as well, but `google-genai` cannot be imported below 2.0.3.
- Two tests needed a repair for the lowest versions or a slow machine, `test_real_sdks.py` and `test_no_secret.py`: the plan says why. No product code changed for them.
- Stages 6 and 7: `reports/T-0034/stage6.md`, `.proj.specs/0000-maintenance/review/security-T-0034.md`.
- Not covered: the lowest versions of `runtime`, `memory`, `mcp`, `langchain`, `dspy`, `openhands` and `mlx`; anything between lowest and newest; an old package of `serve`, `tui`, `huggingface` or `dev` beside the newest of a package that it does not cap (known, read and not run: respx 0.21 of `dev` with httpx 0.28 or newer, which concerns the tests of developers only); the lowest versions on Windows, macOS and Pythons above 3.10.
