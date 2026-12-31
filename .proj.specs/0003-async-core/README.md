# Epic 0003, async core: paused

**Status, 2026-12-31: paused after stage 3, planned as v0.9.0, after epic `0007-loop-that-works` (v0.8.0). Nothing here is approved for tickets.** Stage 3 passed (round 2: 0 P0, 29 P1); an attack on the repairs then found five more P1 in the background loop, and the user decided to split the epic (`reports/user-questions.md`, last entry).

## What stays here

The background loop behind `run()`, `arun()`, `async def` Tools, hooks and seam methods, `_dispatch_tool` as `async def`, models that take turns. Everything else moved to `0007-loop-that-works`, whose spec wins where both speak of the same thing.

## What to take up again

Its next stage 1 starts from these, not from the spec alone:

| What | Where |
|---|---|
| The open faults: attack P1 1 and 6 to 10, P2 6, 7, 9 to 18, 21, 23 | `review/ticket-rules-attack.md` |
| Rules 1 to 6 and 9, and what they still let through | `ticket-rules.md`, section 2 |
| Findings of round 2 on the loop, its locks and its criteria | `review/round-2.md` |
| The newest prototype, `runner4.py`, with 29 cases on three Pythons. It has the faults of the attack | `reports/prototype-loop/round-2/` |
| Ctrl-C on Linux and Windows. The repair for a slow second Ctrl-C on Windows with 3.12 has not been tried there | `reports/ctrl-c-probe/`, `reports/windows-ctrl-c-probe/` |
| Decisions of the user that hold: synchronous Tools on the caller's thread; an overridden `step` raises | `reports/user-questions.md` |
| Never confirmed by the user: Q1 to Q3 (turns of models, no cooperative stop, seams off the loop) | `ticket-rules.md`, section 1 |

What 0007 has changed by then has to be read first: the assembler, `allow_tool` and the validation exist, as `def`. Texts and tables here that say 0.8.0 mean this epic's own release.

## 給使用者（zh-TW）

這個 epic 暫停了。規格通過了審查，但背景 loop 每修一輪就出現新的問題，所以你在 2026-12-31 決定拆成兩個：先做 `0007-loop-that-works`（v0.8.0），再回來做這一個（預計 v0.9.0）。這裡的文件是紀錄，不能據此開票。
