---
id: T-0033
title: Fix the factual errors in the 'Known, not changed' lists of T-0018 and T-0020
epic: 0000-maintenance
status: todo
blocked_by: []
lightweight_reason: Documentation only; no change to cantus/ runtime behaviour or public API.
---

## Context

Retrospective decision 5, option (b) (`.proj.specs/0001-tool-rename-phase-one/review/retrospective.md`), accepted by the user on 2026-12-05 (opened by T-0031):
the pre-existing inaccuracies recorded as "Known, not changed" in T-0018 (R14,
`.proj.tickets/0001-tool-rename-phase-one/T-0018-remaining-site-pages.md:181-195`) and T-0020
(`:275-287`) are split. Factual errors are fixed now; claims about the action grammar or the prompt
wait for the epic that resolves OQ-015. T-0027 and T-0028 already handled two items (decision 5's
note); they are not repeated.

## Deliverable

Each factual error on the two lists corrected on its page and its zh-tw mirror, with the page
runner and the documentation build passing.

## Acceptance criteria

- Every list item is marked in Comments as fixed here, already fixed (T-0027/T-0028), or deferred to
  the OQ-015 epic as a grammar/prompt claim.

## 給使用者（zh-TW）

T-0018、T-0020 記為「已知、未改」的既有錯誤，事實性錯誤現在就修（含 zh-tw 鏡像頁）；跟 action 文法或 prompt 有關的說法等修 OQ-015 的 epic 再處理。

## Comments
