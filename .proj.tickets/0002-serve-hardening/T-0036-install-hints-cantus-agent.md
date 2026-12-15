---
id: T-0036
title: Install hints name "cantus-agent" in a form every shell accepts
epic: 0002-serve-hardening
status: processing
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
