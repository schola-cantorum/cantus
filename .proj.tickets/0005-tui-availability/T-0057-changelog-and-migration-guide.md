---
id: T-0057
title: Changelog, migration guide and one full harness run for the epic
epic: 0005-tui-availability
status: done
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
  **The user keeps it so,** reported by the coordinating session. It was a recommendation, not a question. In the words of that session: 「建議：cantus 繼續用 asyncio，不要自己寫。… 現在：維持目前寫法，升版指南寫明 `IntrospectionClient` 需要 asyncio。」 The user: 「照建議維持 asyncio，繼續做 epic」. T-0052's ticket is not changed.
- 2026-12-26: the test plan, `reports/T-0057/test-plan.md`, was settled by the coordinating session under the user's delegation, after a review of its own and one by Codex (`reports/T-0057/reviews.md`). The user has not read it.
- 2026-12-26, **0.7.2 announces the next minimum of Python, decided by the user,** reported by the coordinating session. Question: 「核准合入 T-0068（121 號，版本 `fce114e`），而且 Python 六項都照建議嗎？」 Answer: 「核准合入，六項照建議」. Shown with it, as far as it concerns this ticket: in v0.8.0 the minimum rises to 3.12; 0.7.2 stays as it is, and its CHANGELOG announces it.
  It stands once in the CHANGELOG and once in the guide. `requires-python` and the install pages do not change here.
- 2026-12-26, **stage 5 coverage report,** on `092fe53`, brought up to date after the check of the pull request. It should have been there before stage 6 (`stage6.md`, B4). No code under `cantus/` changes, so there is no coverage of lines; the measure is the mutations.

  | Seam | Tests | Measured | Acceptance criterion | Uncovered, and why |
  |---|---|---|---|---|
  | the lists of guides, rows 1 and 7 | `tests/docs/test_release_records.py` | 4 mutations | AC-16 | - |
  | CHANGELOG and guide name every item, rows 2, 3 and 7 | the same file: 50 cases for the items, the known issues and how to stay on 0.7.1 | 71 mutations, one for each sentence or entry of an item among them | AC-16 (TR-61) | that a sentence is true: read by reviewers, row 12. That T-0066's entries are all there: compared by hand, row 8 |
  | the guide's format and blocks, rows 4 to 6 | `tests/docs/test_migration_guide_0_7_2.py` | 10 mutations | AC-16, "after" | the blocks of C3, N2, A1 (the loop) and A3: by hand, below |
  | the guide's blocks on 0.7.1, row 10 | `guide_blocks.py`, by hand | 30 of 30 runs on Python 3.13 and on 3.10, 0.7.1 from PyPI and the wheel | AC-16, "before" | other systems than macOS |
  | what no block shows, rows 10 and 11 | `guide_by_hand.py`, `c3_in_a_terminal.py`, `trio_probe.py`, `contract_probe.py`, by hand | both builds; the last three on the wheel give what the table says | AC-16 | read, not run: `contract-items.md`, letter C |
  | sentences on the pages, row 9 | `tests/docs/test_version_sentences.py`, `test_discord_page.py` | 3 mutations | the ticket's Comments | - |

  88 mutations, all caught, two clean controls: `reports/T-0057/mutations.txt`. Red before green: `red-green.txt`.
- **Full suite:** 4937 passed, 4 skipped, Python 3.13, macOS, in four parts at the same time, on `ecca433`; after its last change of texts `tests/docs` and the rename sweep again: 747 passed. Python 3.10: the changed tests, and the files of the CLI, the crash, the client's answers, the background work and the Inspector: 677 passed, 45 skipped.
- Stage 6: `reports/T-0057/stage6.md`, with the review of the fixes. Stage 7: `review/security-T-0057.md`. No finding is open.
- **Stage 8,** AC-17, AC-18 and AC-19 together on one wheel, that of `092fe53` (`reports/T-0057/stage8/`), in tmux on one Mac; surface: the installed `cantus tui` in a terminal.
  - Python 3.13, httpx 0.29.0: all 48 scenarios that run without a name pass, `control`, `real-server` and the new `interval` among them. The slowest digit key took 0.50 s, the slowest `q` 0.54 s.
  - `label` with its `control`, and `socks-crash` with `socksio` and its `control`, pass. So every scenario of the harness has passed on this wheel, each run once.
  - Python 3.10, httpx 0.29.0: the four `quit-` scenarios and `control` pass.
  - Not verified: Windows, Linux, other terminals, a real proxy, a system proxy that is turned on while the TUI runs.
- The plan has not been read by the user; the coordinating session reads the finished texts, with Codex, before it asks about the merge.
- 2026-12-26, after the pull request was opened: the coordinating session and Codex checked it at `2d5a5ca`; the answers are in `reports/T-0057/reviews.md`. Only texts, tests and records changed after that, so stage 8 was not run again: `cantus/` is that of its wheel.
- **Seen, not of this ticket:** the sections of 0.5.0 and 0.6.0 in the CHANGELOG name 19 pull requests, such as `[#14]`, without an address, so they show as plain text.
- **Merged on 2026-12-27** as `2e2979f`, by squash, https://github.com/schola-cantorum/cantus/pull/122; same tree as its head `03b1b36`, 10 of 10 checks green before the merge. The user approved that merge in the coordinating session. Question: 「要核准把 T-0057 的 PR（122 號，版本 `03b1b36`）以 squash 合入 main 嗎？」 Answer: 「核准合入」. It covers that merge only.
  This note was added on the branch of the epic's close-out.
- 2026-12-27, **the user accepts** that the texts of AC-17 were read 5.4 s after the request and not at 6.5 s. Asked with four others at the close-out of the epic: Question: 「Epic 0005 的八項收尾決定都照建議嗎？」, below a table of the eight with a recommendation, a reason and what happens without a decision. Answer: 「都照建議」 (2026-12-27, in the close-out's session). The row said only 「五件由 session 決定、沒單獨問過使用者的事（列在報告）」; this item was named in the evidence report alone.
- 2026-12-27, **the user accepts** that the screens of AC-17 to AC-19 were kept only in part. The user's words at the close-out: 「其餘未決的也都照建議接受」 (decision F).
