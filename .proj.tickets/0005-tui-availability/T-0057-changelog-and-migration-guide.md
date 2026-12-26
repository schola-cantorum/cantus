---
id: T-0057
title: Changelog, migration guide and one full harness run for the epic
epic: 0005-tui-availability
status: review
blocked_by: [T-0052, T-0053, T-0054, T-0049, T-0055, T-0056, T-0042, T-0068]
---

## Context

User story 8 and AC-16: the epic changes texts, limits, timing and exported symbols that students build on.
Shared rules: `.proj.specs/0005-tui-availability/ticket-rules.md`.

## Deliverable

A student who upgrades finds every changed behaviour in one place, and one build is shown to pass every
real-terminal scenario.

## Acceptance criteria

- AC-16 (TR-61). The entries are built from the running contract lists in the Comments of every ticket, and
  name at least the spec's twelve items; each list item is either in the guide or listed here with the
  reason it is not.
- Migration code blocks have been run, before and after.
- **The version** (K2-10): the user names it when this ticket starts. Without an answer the ticket is
  `pending`, not finished under a made-up name.
- All scenarios of the harness pass on one build of this branch. A failure that needs a change under
  `cantus/` gets a ticket of its own, which blocks this one.

## Review findings carried

K2-10 (P2).

## Stage 8

AC-17, AC-18 and AC-19 together on one build, `quit-` scenarios on Python 3.13 and 3.10.

## 給使用者（zh-TW）

把這個 epic 改變的所有行為寫進 CHANGELOG 和 migration guide，讓升級的學生知道要改什麼，並在同一個版本上把所有真實
終端機情境完整跑過一次。開始時會請你決定版本號。

## Comments

- 2026-12-23, from T-0061 by way of the coordinating session: three sentences of `docs/site/tui.md` and its mirror that T-0061 leaves alone, to put right here (search for the words; the line
  numbers differ between branches): the paragraph near line 95 also says that a web page cannot run a Tool, like the sentence that T-0061 corrects on the serve page; line 3 is too hopeful about a "misbehaving server"; the
  `pip install` block at line 12 does not work in an environment that `uv venv` made, which has no pip. T-0061 changes lines 38 and 52, and 89 to 95.
- 2026-12-23, from the review of `main` (0.7.1) merged into T-0052's branch: both TUI pages say above the table of Health texts that the 5 seconds, the 1 MiB (T-0053) and their texts come with the release after 0.7.1. **Take that
  sentence out, or give it the version, when that release is made;** the same for the one at the start of "When a server sends a lot" (T-0056), and "in version 0.7.1" at the broken redirect in the warning about tokens (T-0053). The next guide also has to correct T4 of the guide for 0.7.1: `reachable` is true for an endpoint that timed out, too.
- 2026-12-26: **the version is 0.7.2, decided by the user,** reported by the coordinating session. Question: 「1. 下一版的版號：建議 0.7.2。2. `--poll-interval` 設成負數或 `nan` 會卡死：建議先開小票 T-0068 修好，再做 T-0057。都同意的話，回「都照建議」就可以」. Answer: 「都照建議 並且把 epic 一路做到結束」.
- 2026-12-26: every contract item of the epic, its place, and the reason where it has none: `.proj.specs/0005-tui-availability/reports/T-0057/contract-items.md`. That file is the list that the acceptance criterion asks for "here".
- 2026-12-26, **T-0052's contract list missed an item:** `IntrospectionClient` is tied to asyncio now. In 0.7.1 it also worked under Trio, which was never documented; a request there now raises `RuntimeError: no running event loop` (`reports/T-0057/trio_probe.py`, both builds). Found by Codex in a review of the merged epic.
  **The user keeps it so,** reported by the coordinating session. The proposal put to them: `IntrospectionClient` stays tied to asyncio, and the guide says that it needs asyncio. Answer: 「照建議維持 asyncio，繼續做 epic」. T-0052's ticket is not changed.
- 2026-12-26: the test plan, `reports/T-0057/test-plan.md`, was settled by the coordinating session under the user's delegation, after a review of its own and one by Codex (`reports/T-0057/reviews.md`). The user has not read it.
- 2026-12-26, **0.7.2 announces the next minimum of Python, decided by the user,** reported by the coordinating session. Question: 「核准合入 T-0068（121 號，版本 `fce114e`），而且 Python 六項都照建議嗎？」 Answer: 「核准合入，六項照建議」. Shown with it, as far as it concerns this ticket: in v0.8.0 the minimum rises to 3.12; 0.7.2 stays as it is, and its CHANGELOG announces it.
  It stands once in the CHANGELOG and once in the guide. `requires-python` and the install pages do not change here.
