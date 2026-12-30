---
id: T-0089
title: Changelog, migration guide, open questions and one full run for the epic
epic: 0006-token-recipient
status: processing
blocked_by: [T-0085, T-0086, T-0087, T-0088]
---

## Context

Four tickets change what the command, the Python API and the pages say, some of it in a way that breaks working commands. Whoever upgrades to 0.7.3 needs it in one place. OQ-027 is answered by this epic.

Read `.proj.specs/0006-token-recipient/ticket-rules.md` first; the numbers of readings below are its section 2.

## Deliverable

A student or teacher who upgrades finds every change with what to do; the open questions hold the risks that the user accepted; one build is shown to pass every case. Two or three plain sentences in Traditional Chinese tell teachers about the flag; they go out with 0.7.3.

## Acceptance criteria

- AC-14 (TR-31, TR-72, TR-73): built from the contract lists of the four tickets; at least the eleven items of section 4 of the matrix, with readings 5 and 11 in place of the older words; the risks; what was not verified.
- AC-10 (TR-45, TR-47, TR-50 to TR-52, TR-70, TR-71, TR-76): the pages read as a whole, in both languages, with the question of `ticket-rules.md` about a reader on 0.7.2.
- AC-15 (TR-74): the whole harness on one build, in the three environments.
- `OPEN-QUESTIONS.md`: OQ-027 resolved; the risks of `requirement.md` and of `ticket-rules.md`, section 6, each with the user's words; OQ-026 (K5) and OQ-028 (J6, J7, J9) say what changed.
- ADR-0020 names the tests that check it; its front matter changes from `manual`.
- Epic 0005: its AC-14, TR-56, section 2.4 and TR-83 no longer hold where they speak of Textual's traceback; the CHANGELOG or the record of this epic says so, the frozen files stay.

## Review findings carried

C2-4, C2-11, C2-12, K2-8, V2-11, V2-17, K2-4, K2-7, R2-4, R2-5, R2-6, R2-8, R2-1 (P1).

## Stage 8

AC-15, on one build with the four tickets in it.

## 給使用者（zh-TW）

把這個 epic 改變的所有行為寫進 CHANGELOG 和 0.7.2 到 0.7.3 的升級指南，尤其是老師要加的旗標。記下你接受的各項風險與重新檢視的條件，並在同一個版本上把所有實測案例完整跑過一次。

## Comments

- The user on computers with several people logged in at once, 2026-12-29: 「B 不會」. K4 is recorded with that condition.
- **To put to the user by name before the epic is closed:** the risks of `requirement.md` and of `ticket-rules.md`, section 6, that were not named on 2026-12-29 (section 1 there): a server on `[::1]` or on the network's address only with another program on `127.0.0.1`; Textual's own log; a login without `@host`; a login without a token over `http://`; every row of section 6.
- The release 0.7.3 itself has its own ticket and the gate of ADR-0013.
- From T-0085, to name to the user among the risks, in these words: **a later Textual 8.x** could hand a report of its own with variables to `panic()` or `exit(message=…)`, or print it through another console, a callback or a thread; cantus would let it through (8.2.8 does the first already when its keyboard thread fails, without variables), and 0.7.3 is the last release for Python 3.10 and 3.11 (the committee: named, not built, 3 to 2).
- From T-0085's stage 7: with `DEBUG` logging of `httpcore` switched on, the login of a SOCKS proxy is written in clear, as in 0.7.2. It belongs to the sentence on logging.
