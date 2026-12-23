---
id: T-0036
title: Install hints name "cantus-agent" in a form every shell accepts
epic: 0002-serve-hardening
status: done
blocked_by: [T-0031]
---

## Context

Install hints across `cantus/` still say `pip install cantus[...]` or `'cantus[...]'`, which installs
a different PyPI project (OQ-012). Spec AC-11, traceability TR-65. Shared rules:
`.proj.specs/0002-serve-hardening/ticket-rules.md`.

## Deliverable

Every install hint under `cantus/` — raised in any exception type, printed by the CLI, stated in a
docstring, including hints split across string literals — reads
`pip install "cantus-agent[<extra>]"`, and the published pages that quote the old hint are updated.

## Acceptance criteria

- AC-11 (TR-65), read with the adjudicated quoting: double quotes, which work in `cmd.exe`,
  PowerShell, bash and zsh and match the existing docs (R2-F3).
- The ticket lists every hint site explicitly; a test checks each one positively, by triggering the
  message or reading its constant (V2-F9, C2-19).
- The ticket lists the mentions of `cantus[` that are not install hints (for example notes that an
  extra does not exist, version pins in comments) and decides for each: rewrite to name
  `cantus-agent`, or exempt by an explicit allow-list in the scan test (C2-19).
- The hint text for environments without `pip` (uv-created venvs) is decided and stated (R2-F15).
- `docs/site/protocols/serve.md:11` and any other page quoting an old hint, with zh-tw mirrors, quote
  the new text (TR-66 hint part, C2-20, V2-F17).

## Review findings carried

R2-F3, V2-F9 (P1); C2-19, R2-F15 (P2).

## Stage 8

Installed ticket build in a fresh venv without the `serve` extra: `cantus serve` prints the new hint;
`import cantus.serve` raises with it.

## 給使用者（zh-TW）

把 `cantus/` 裡所有安裝提示改成雙引號的 `pip install "cantus-agent[...]"`，不管是哪種例外、CLI 文字或 docstring，也包括被拆成兩段字串的提示。逐處列出提示位置並逐一測試；不是提示的 `cantus[` 字樣逐條決定改寫或豁免；文件頁裡引用舊提示的地方一起改。

## Comments

- 2026-12-16: contract items for T-0042 (ticket-rules §2; D31 in `reports/T-0036/test-plan.md`):
  every install hint cantus raises or prints now reads
  `pip install "cantus-agent[<extra>]" (in a uv environment: uv pip install "cantus-agent[<extra>]")`
  (the full message of each site is in D27); `cantus serve` and `cantus tui` print
  `cantus serve: error: the serve extra is not installed. Run: …` and
  `cantus tui: error: the tui extra is not installed. Run: …` (D28); `cantus tui --help` names the
  command; no message contains `cantus[` any more, so code matching the old substring breaks;
  `cantus tui` and every `--help` work without the `serve` extra, and `cantus serve` reports a
  missing `fastapi` or `pydantic-settings` as it reports `uvicorn` (D32, which also fixes a crash
  added by T-0038 and not released: a base or `[tui]`-only install died with
  `ModuleNotFoundError: pydantic_settings`).
- 2026-12-16: the explicit list of hint sites and mentions the acceptance criteria ask for is the
  Inventory of `reports/T-0036/test-plan.md` (H1–H17, P1–P11, mentions, pages). Records: stage 6
  `reports/T-0036/stage6.md`, stage 7 `review/security-T-0036.md` (0 findings at the report
  threshold), stage 8 `reports/T-0036/stage8/`, mutations `reports/T-0036/mutations.txt`. One more
  contract item for T-0042: `cantus tui` with an installed but broken `textual` now shows that error
  instead of the install hint; so does `cantus serve` for a broken `uvicorn`, `fastapi` or
  `pydantic-settings`, unless the registry or channel module itself imports `cantus.serve`, whose
  import gate still gives the hint.
- 2026-12-22: CI on Python 3.10 found that the serve check imported FastAPI before the registry
  module; fixed in `27c73ce` (`reports/T-0036/stage6.md`).
