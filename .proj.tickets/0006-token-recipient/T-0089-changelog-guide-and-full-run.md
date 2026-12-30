---
id: T-0089
title: Changelog, migration guide, open questions and one full run for the epic
epic: 0006-token-recipient
status: done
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
- **Answered by the user, 2026-12-30:** the ten points that had not been named, the two of #155 and the five test gaps. Questions, answers and what the user was shown: `reports/T-0089/risks.md`. OQ-027 is resolved with it.
- Test plan, stage 6, stage 8: `.proj.specs/0006-token-recipient/reports/T-0089/`; stage 7: `.proj.specs/0006-token-recipient/review/security-T-0089.md`. What goes where: `contract-items.md` there.
- **Epic 0005:** its AC-14, TR-56, section 2.4 and TR-83 no longer hold where they speak of Textual's traceback (K2-7). AC-06 of this epic has the controls; the frozen files stay.
- **Moved to T-0099,** by "one branch, one ticket" and because the workflow puts it after the last ticket: the close-out of the epic, the records of T-0093 and T-0098, the signoff list, and the comment in `googlechat.py`.
- For the release ticket: date the section and raise the version; turn the link to the guide on `docs/site/tui.md` and its mirror from `main` to the tag; "What was not verified" speaks of this epic's own runs.
- **Coverage report** (final; no product code changed, so there is no line coverage to measure):

  | Seam | Tests | Measured coverage | Acceptance criterion | Uncovered, and why |
  |---|---|---|---|---|
  | both records, rows 1 to 4 | `tests/docs/test_release_records.py` | each word that a test looks for was taken out, put into a comment, and moved elsewhere | AC-14 | that a sentence is true: the reviews, and `twice.txt`, `ssh_forward.txt` |
  | the guide's code and commands, rows 5 to 7, 11 | `tests/docs/test_migration_guide_0_7_3.py` | 4 entries on 0.7.2 from PyPI and on the build, Python 3.13 and 3.10: `guide-blocks.txt` | AC-14 | blocks that need a server or a terminal: stage 8 has their cases |
  | the pages, row 8 | `tests/docs/test_tui_page.py` | with the two rows above and row 10: all mutations caught, all controls pass (numbers in `mutations-records.txt`) | AC-10 | the prose was read by a reviewer in both languages |
  | the CHANGELOG against `main`, row 9 | `compare_changelog.py` | 2 mutations | - | - |
  | the five gaps of T-0088, row 18 | `test_masked.py`, `test_crash_report.py`, `test_no_token_over_http.py` | 5 mutations, 4 controls (`mutations.txt`) | AC-01, AC-03, AC-08 | the old `idna` is replaced, as in T-0088 |
  | the installed command, row 16 | `reports/probe/probe.py` | every case in four environments, 66 and three times 56; the control fails exactly what it has to (`stage8.txt`) | AC-15 | the command on Windows, Linux x86_64, a real proxy or second computer |

  All tests, macOS, Python 3.13, side by side, on `ce1a38c`: 6749 passed, 12 skipped. What changed afterwards are texts, records and tests of `tests/docs`, which ran again on each head.
- **To name when the merge is asked for:**
  1. **Not put to the user before, half of risk 5:** `FetchResult.data`, widgets of one's own and a client of one's own show a token that a server sends back. It concerns students who write such code. As in 0.7.2; the page and the guide say so.
  2. **A reading of the project's own condition:** risks 9 and 16 are to be looked at again when "a page shows a login in `--url`". The guide shows one in Python code that is refused, and says that a login with `api-key` is possible. By the letter that meets the condition. Looked at again: nothing about the two risks changed, so both stay as accepted.
  3. Known and not repaired: in a report of a mistake in CSS, `[b]`, `[i]`, `[/]` and the like of the student's own text are missing in the second line. The token stays hidden.
  4. Stage 7 found that the TUI page, since T-0086, advised `ssh -L` without saying how a token can still go to another program. Measured and repaired here, not released before.
  5. Python 3.15 is new in the full run, and everything passes there. It is not declared as supported.
  6. The tests of the texts were written with the texts, not before them; the mutations are the proof. The fixes had four reviews before the pull request and one after it.
  7. Point 5 of the ten was told too widely: a proxy does not get a login when the address has no host at all. It does get that of `http://user:12345` (`risks.md`, at the end).
