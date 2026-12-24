---
id: T-0057
title: Changelog, migration guide and one full harness run for the epic
epic: 0005-tui-availability
status: todo
blocked_by: [T-0052, T-0053, T-0054, T-0049, T-0055, T-0056, T-0042]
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
