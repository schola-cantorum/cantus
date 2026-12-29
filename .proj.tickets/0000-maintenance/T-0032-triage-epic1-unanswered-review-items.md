---
id: T-0032
title: Triage the review items left unanswered at push in T-0014 to T-0019
epic: 0000-maintenance
status: done
blocked_by: []
lightweight_reason: Produces a triage record and at most three follow-up maintenance tickets; no change to cantus/ runtime behaviour or public API.
---

## Context

Retrospective decision 4 (`.proj.specs/0001-tool-rename-phase-one/review/retrospective.md`), accepted by the user on 2026-12-05 at the stage 1 of
`0002-serve-hardening` and `0003-async-core` (opened by T-0031): the items listed there in seven
groups (page-content defects, migration-guide structure, test hygiene, docstrings, docs/api generator
and checker self-tests, optional hardening sentences, declined refactors) are triaged once.

## Deliverable

A disposition for every item (fix / record as known and drop / defer to a named epic), recorded in
this ticket's Comments, and at most three new `0000-maintenance` tickets for the fixes. The declined
refactors (T-0012 S6-19, T-0013 S-10) are dropped.

## Acceptance criteria

- Every item named in decision 4's groups has exactly one disposition.
- No more than three new tickets are opened.

## 給使用者（zh-TW）

把 T-0014～T-0019 推送時沒處理的 review 項目一次分類完畢：每項標成修、記為已知後放掉、或延到指定 epic；需要修的最多整理成三張 maintenance 票，已婉拒的 refactor 直接放掉。

## Comments

- **Dispositions (2026-12-29), each checked on `main` at `7246102`.** Default: drop. An item is kept when
  it misleads a student or hides a real fault. "Gone" means that a later change removed the cause.

  Group 1, page content:

  | Item | Today | Disposition |
  |---|---|---|
  | T-0017 F-13 (zh-tw meaning inversion) | still there, zh-tw `protocols/adapters.md:331` | fix: T-0091 |
  | T-0018 FB-01 (medium) | still there, site `quickstart-desktop.md:208`, `:231`, `:253` | fix: T-0092 |
  | T-0017 F-01 (medium; "system prompt" for a prompt that is sent as a user message) | still there on seven pages with their mirrors and in four docstrings | fix: T-0091. "Prompt" is right today and after epic `0003-async-core` |
  | T-0017 F-04 | still there, `adapters.md:95` | fix: T-0091 |
  | T-0017 F-18 | still there, `memory.md:145` | fix: T-0091 |
  | T-0017 F-19 | still there, `memory.md:133-139` | fix: T-0091 |
  | T-0017 F-21 (was "not verified") | now confirmed against Anthropic's documentation: the dict is not the documented tool entry | fix the page and docstring: T-0091; whether the function is repaired is an open question that T-0091 records |
  | T-0018 FA-05 (`@debug` prints "registered") | the Debug page now says that nothing is added to any registry (`debug.md:33`) | drop: the page explains it; the printed word is runtime output |
  | T-0018 FA-09 (Inspector is called a "manual tool") | still there, `inspector.md:5` | drop: word choice, no false statement |
  | T-0018 FB-06 (zh-tw 「工具」 beside "tool") | still there, for example `quickstart-agent.md:71` | drop: word choice, no false statement |
  | T-0018 FB-12 (interactive manual teaches `@skill`) | gone from the site: T-0073 took the manual off it | drop |

  Group 2, structure of the v0.6.0 → v0.7.0 migration guide:

  | Item | Disposition |
  |---|---|
  | T-0019 S-07 (commit the V2-4 table) | drop: a record of how a finished ticket decided; the guide holds the results |
  | T-0019 S-18 (Checklist and Index to the top) | drop: "How to read this guide" links the index; reordering 2207 released lines helps little |
  | T-0019 S-21 (F1 beside W11/W12, X1 beside I8) | drop: repeated, not contradictory |
  | T-0019 S-17 (section names) | drop: the letter legend that T-0019 added explains the groups |
  | T-0019 P-17 (the Checklist was not in the plan) | drop: it stays, as recommended then |

  Group 3, test hygiene. One of these, S-14, can let a test pass that should fail:

  | Item | Disposition |
  |---|---|
  | T-0014 S-03 (registry tests look at kind `"tool"` only) | drop: it is the only kind, and mutations proved them |
  | T-0014 S-04 (a test name that no longer fits) | drop: the docstring under it says what it checks |
  | T-0014 S-15 (inline agent instead of the helper) | drop: refactor |
  | T-0014 S-16 (two repeated assertions) | drop: harmless |
  | T-0015 S-10 (`@skill()` shares a tag with `@skill`) | drop: one code path, covered with a hook; the case that `cantus.protocols.skill` lacks runs the same function |
  | T-0015 S-14 (a subprocess test finds warnings by their text) | drop: a reworded template fails in `tests/legacy` first. A warning inside a broad `except` of cantus would stay unseen; accepted, because the test also asserts each command's result |
  | T-0015 S-15 (repeated fake-SDK fixture, which leaves adapter modules on the package) | drop: refactor; no test depends on what is left |
  | T-0015 S-16 (repeated setup strings) | drop: refactor |
  | T-0015 S-17 (short helper names) | drop: refactor |
  | T-0015 S-18 (mixed meaning in a tuple field) | drop: refactor |
  | T-0015 S-21 and P-11 (export checks of new names live in `tests/legacy/`) | drop: `tests/test_public_api.py` and the serve and TUI tests use the new names; whoever removes `tests/legacy/` reads its files |
  | T-0015 S-24 (port chosen before the server binds it) | drop: a rare false failure, never a false pass |
  | T-0015 S-25 (two classes only imported in one test) | drop: used in the serve and TUI tests |

  Group 4, docstrings:

  | Item | Disposition |
  |---|---|
  | T-0014 S-05 (`validator.py`) | fix: T-0091 |
  | T-0014 S-06 (`memory_auto.py`, "private closure") | fix: T-0091 |
  | T-0014 S-07 (`memory_auto.py`, the LLM can delete) | fix: T-0091 |
  | SEC-T0014-1 ("anything that looks like a password") | fix: T-0091; the Memory page repeats it |
  | SEC-T0014-4 (`str_replace` also writes) | drop: the example does not hand it out, and the Memory page says that it stores a copy |

  Group 5, `docs/api` generator and checker self-tests:

  | Item | Disposition |
  |---|---|
  | T-0017 S-26 and P-14 (relative links and `{#…}` anchors in `docs/api`) | drop: still there (five links to four pages outside the corpus, three anchors); the site is what students read, and `docs/api` is uploaded to NotebookLM as separate files |
  | T-0017 S-11 (self-tests of the moved-page checker) | drop: one page of two lines, which the test reads in both languages |

  Group 6, optional sentences:

  | Item | Disposition |
  |---|---|
  | SEC-T0017-2 (proxy rules and encoded paths) | drop: the same before the rename; for operators, not students |
  | SEC-T0017-3 (names, descriptions and results of remote tools are untrusted) | defer to epic `0004-async-surfaces`, which repairs the MCP adapters: the path does not work today (T-0091, point 10), and `chain-analysis.md` already makes it an input of that work. `adapters.md:91` covers the schema only |
  | T-0016's three sentences (teaching gate; print `cantus.__file__`; no suitable interpreter) | drop: they belong to a migration document for another repository |
  | T-0016, Skill wording in ludus files | drop: another repository, and none of it calls a legacy name |

  Group 7, declined refactors: T-0012 S6-19 and T-0013 S-10 are dropped, as decision 4 says.

- **Named near the lists, not in decision 4's groups.** SEC-T0018-5 (channel pages started `cantus serve`
  without auth) was settled by T-0027; T-0081 rewrites those pages.
  SEC-T0014-2 (`view` returns stored text unfiltered) was left for the retrospective by T-0017 and is not in
  decision 4; T-0091 adds one sentence.
- **New tickets:** T-0091 and T-0092, two of the three allowed. T-0091 also takes two points found while
  checking: the MCP examples fail (measured), and two docstrings repeat a claim that T-0033 corrects.
- **Stage 4 and stage 6:** the challenger's objections, the findings and the answers are in
  `.proj.specs/0000-maintenance/reports/T-0032/stage6.md`.
