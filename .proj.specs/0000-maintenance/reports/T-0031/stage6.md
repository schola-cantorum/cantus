# T-0031 — stage 6 findings and dispositions

Review of the working-tree change on `tickets/T-0031/epic1-retrospective-process` against base
`cb6628a` (committed and staged layers empty; unstaged diff SHA-256
`df86b44895e11ef447e0551d8f3d9e525373bce082d1d9f2ce79220ad02a5946`, plus the untracked
`reports/T-0031/test-plan.md`). Two fresh `harness-reviewer` invocations, one per axis, read the same
packet. Neither had a shell; neither could read the local branches `specs/0002-serve-hardening` and
`specs/0003-async-core`. The main session checked those branches with Git where a finding depended on
them. Dispositions: **fixed** (in the commit that adds this file), **ticket/OQ** (with id), **dropped** (with
reason). Severity as the reviewer graded it.

## Standards axis (ST)

| Id | Finding | Sev. | Disposition |
|---|---|---|---|
| ST-01 | `status: done` paragraph merged into the Auto-fix paragraph | med | fixed: blank line and its own bold lead |
| ST-02 | Close-out item 1 still "trust boundaries the spec describes" | med | fixed: "the spec lists (stage 2 gate)" |
| ST-03 | runtime.md Claude paragraph restated the user-invoked and project-copy rules | med | fixed: paragraph removed; "rather than carrying out the skill's steps by hand" added to the existing invocation sentence |
| ST-04 | "handoff" means both a session handoff and an executor brief | med | fixed: runtime.md says "session handoff"; the executor bullet says "a handoff to the executor (a brief, not a session handoff)" |
| ST-05 | Shell pitfalls had no pointer | med | fixed: moved under the shared contract, which AGENTS.md points at |
| ST-06 | review.md table repeated the P1 threshold | low–med | fixed: table points at workflow.md |
| ST-07 | 0000-maintenance reports path stated three times | low | fixed: lightweight bullet points at stage 5; issue-tracker.md keeps the layout entry (layout descriptions are that file's role) |
| ST-08 | AGENTS.md hard rule 2 restated R/G/P | low–med | fixed: pointer only |
| ST-09 | ticket still `processing` | low–med | fixed: `review` |
| ST-10 | ticket zh-TW section not synced with Deliverable 6 | low–med | fixed |
| ST-11 | `lightweight_reason` incomplete; hard rule 1 pointer outside Deliverable 6 | low | fixed: reason lists the reports and the retrospective status lines; the hard rule 1 pointer removed |
| ST-12 | retrospective zh-TW section not synced | low–med | fixed: 2026-12-05 status paragraph added |
| ST-13 | "the twelve deferred decisions were taken" is inexact | low | fixed: eleven taken, 17 moved, details on 2026-12-06 |
| ST-14 | OQ-025 date contradiction; Evidence labels; section names instead of path:line | low | fixed: OQ-021–025 dated 2026-12-06; labels and path:line added |
| ST-15 | OQ-021, 023, 024, 025 are not architecture-level | low–med | dropped: Deliverable 4 asks for these entries; OQ-016 set the precedent "by analogy" |
| ST-16 | Decision 17 wording; OQ-014 on `main` stale until specs/0003 lands; specs branch carries an OQ edit | med | fixed: wording says "deferred again" and states the window. The specs/0003 OQ edits are records of that epic's stage 1, decided before the new rule; workflow.md's transition rule does not reopen them |
| ST-17 | stale line references and a now-false "Verified" in OQ-016 | low | fixed for OQ-016 (Evidence dated "as of 2026-11-28"); other references are dated records and stay as written |
| ST-18 | OQ-001 Reason and Revisit not narrowed | low | fixed: new Revisit with the old one kept as superseded; the note covers the Reason sentence |
| ST-19 | ADR-0018 context sentence is historical | low | dropped: an ADR's context records the situation when it was written; the Amendment governs |
| ST-20 | ADR-0017 Enforcement placed after the Amendment; Amendment heading style | low | fixed: Enforcement before Considered options. Heading style dropped: no convention requires a subtitle |
| ST-21 | ADR-0017 `manual` though tests exist | low–med | dropped: the ticket and the user chose `enforcement: manual` |
| ST-22 | ADR-0018 listed under harness-agile adoption decisions | low | fixed: own group "epic 0001 期間新增的流程決策" |
| ST-23 | new Verifiability question has no grade | low–med | dropped: grading follows the existing table (P0 cannot be implemented, P1 resolvable in a ticket); a fixed grade would change the frozen ruler and needs its own decision |
| ST-24 | language of the new report files not stated | low | fixed: row added to docs/agents/language.md |
| ST-25 | test plan row "Check (not R/G/P)" | low | fixed: kept as approved, annotated in test-plan.md |
| ST-26 | coverage report table missing | low | fixed: in the ticket's Comments |
| ST-27 | bare `ruff`/`mypy` in the pre-push rule | low | fixed: "invoked as AGENTS.md's Build and test commands shows" |
| ST-28 | prefactor carve-out ambiguous; stage 4 vs stage 9 criterion | low–med | fixed: ticket file only, its work on its own branch; both stages say `blocked_by` |
| ST-29 | handoff skill paraphrase differs from runtime.md | low | fixed: skill now points at runtime.md only |
| ST-30 | tdd "One slice at a time" unconditional; AGENTS.md pipeline table | low | fixed in tdd (both trees, "(R rows)"); pipeline table dropped: hard rule 2 points at the row kinds |
| ST-31 | probe timing for lightweight tickets undefined | low | dropped after the delta review: the first fix added an obligation the user had not approved (delta F6, N2) and was reverted; listed for the user at landing |
| ST-32 | transition rule covered only workflow.md | low | dropped after the delta review: widening it went beyond what the user approved (delta F3) and was reverted to the approved wording; listed for the user at landing |
| Smells | duplication of handoff/R-G-P text; "about eight"; negation; AGENTS.md context load | judgment | duplication reduced by ST-08, ST-29, ST-03; "about eight" kept (the user's "soft cap ~8"; the gate asks the user, not a test); negation rewritten (ST-03) |

## Spec axis (SP)

| Id | Finding | Sev. | Disposition |
|---|---|---|---|
| SP-01 | observation 11 put in resolved OQ-016 | med | fixed: moved to OQ-025 |
| SP-02 | observation 1 (per-ticket P1/P2 record) and 16 (security "not covered" dispositions) unowned | low | fixed: added to OQ-025 |
| SP-03 | = ST-08 | — | fixed |
| SP-04 | hard rule 1 pointer outside Deliverable 6 | low | fixed: removed |
| SP-05 | = ST-06 | — | fixed |
| SP-06 | ADR-0017 order vs ADR-0016 (MCP in async core) | med | dropped here: specs/0003's ADR-0016 Amendment moves MCP to `0004-async-surfaces` (verified with `git diff main...specs/0003-async-core`); T-0031 does not edit ADR-0015/0016 (Deliverable 2) |
| SP-07 | ADR-0017 added a v0.8.0 release condition | med | fixed: sentence removed |
| SP-08 | "replaced item (2)" inexact | low | fixed |
| SP-09 | OQ ordinals ("third in ADR-0017's order") now ambiguous | med | fixed: the Amendment says ordinals in earlier OQs count the original list |
| SP-10 | OQ-011 premise outdated | low–med | fixed: note in OQ-011 |
| SP-11 | transition rule not requested | low | dropped: shown to the user in the stage-5 objections table and approved with the plan |
| SP-12 | npm dependency files not covered | low–med | fixed: lock files and `package.json` named |
| SP-13 | non-ticket failure may not qualify as lightweight | low | fixed: "its own ticket … 0000-maintenance when it qualifies" |
| SP-14 | delta-review axis for automated fixes | low | fixed: stage 6 Spec axis |
| SP-15 | = ST-01, plus the retrospective status line | low | fixed |
| SP-16 | = ST-28; ADR-0012/0014 not pointed | low–med | fixed by clarifying "ticket file only"; with that reading the ADRs hold as written |
| SP-17 | = ST-10 | — | fixed |
| SP-18 | = ST-26 | — | fixed |
| SP-19 | = ST-09 | — | fixed |
| SP-20 | = ST-25 | — | fixed |
| SP-21 | = ST-11 | — | fixed |
| SP-22 | full pytest and docs build not in the packet | low | fixed: results in the coverage report (1961 passed, 3 skipped; docs build complete) |
| SP-23 | = ST-16 | — | fixed |
| SP-24 | outcomes recorded only on unmerged branches | med | dropped: the entries cite the branches by name; both branches exist locally and land through their own PRs (handoff order: specs/0002 after T-0031) |
| SP-25 | OQ-023's revisit condition already met | low–med | fixed: the user decides at T-0031's landing gate |
| SP-26 | = ST-17 | — | fixed |
| SP-27 | = ST-18 | — | fixed |
| SP-28 | OQ-021 misattributed runtime.md's memory sentence | low | fixed: cites review.md:44-47 and runtime.md:131 (Codex section) |
| SP-29 | T-0021 note said the comment was deleted | low | fixed: "replaced their 14-line comment with a 3-line one" |
| SP-30 | = ST-13/ST-14 dates | — | fixed |
| SP-31 | line references shifted by this change | low | fixed in this ticket's own text (retrospective:349 → section name); others are dated records |
| SP-32 | = ST-22 | — | fixed |
| SP-33 | ticket said "each" decision | low | fixed |
| SP-34 | = ST-12 | — | fixed |
| AC2 extra | security-review skill and to-spec template do not point at the new rules | low | dropped: the user's stage-5 decision kept to-spec and to-tickets out of scope; security-review was not in the approved list |
| AC2 extra | ADR-0018 "What does not count" body unmarked | low | fixed: one-line pointer to the Amendment |

## Delta review of the fixes

Fixes after stage 6 changed shipped files, so the fix diff (stage-6 snapshot to the fixed tree,
SHA-256 `fc68cf68f652…`) went to two new `harness-reviewer` invocations, one per axis, as
`docs/agents/workflow.md` ("Fixes after stage 6 or 7") requires. Spec axis: 17 findings (F1–F17);
Standards axis: 23 (N1–N23). Several overlap. Dispositions:

| Id | Finding | Disposition |
|---|---|---|
| F4, N1 | AGENTS.md hard rule 2 still unconditional | fixed: "for R rows" |
| F3 | ST-32 widened the transition rule beyond approval | fixed: reverted to the approved wording |
| F6, N2 | ST-31 added an unapproved lightweight-probe obligation, with an undefined trigger | fixed: reverted |
| F7, N11 | mutations not rerun after fixes | fixed: M1–M7 and all checks rerun on the final tree; coverage report updated |
| F1 | OQ-014 on `main` keeps the old revisit condition until `specs/0003-async-core` lands | dropped: editing OQ-014 here conflicts with that branch's rewrite of the same lines; the window is stated in OQ-016; landing order is the user's call |
| F2 | ADR-0017 vs ADR-0016 on the MCP fix until specs/0003 lands | fixed: the Amendment states the window |
| F5, N19 | hard rule 1 now lacks a pointer to the new carve-out | open for the user: Deliverable 6 lists the AGENTS.md pointers, and hard rule 1 is not among them |
| F8 | OQ-023's reason invited a note on another ticket | fixed: the pointer would go on its own lightweight ticket |
| F9 | OQ-025 observation 11 partly already a rule | fixed: names only what is missing and cites the existing gate |
| F10 | observation 1's P1 half already a rule | fixed: P2 only |
| F11, N10 | approved row 3 reworded without a note | fixed: noted in test-plan.md |
| F12 | T-0021 note missed the reworded shared comment | fixed (verified with `git show bcffb2d`) |
| F13, N21 | lightweight stage-7 trigger lists only `pyproject.toml` | dropped: a gap in the existing rule (ADR-0012), outside this ticket's decisions |
| F14 | ordinal-reading rule named only open questions | fixed: "records written before this amendment" |
| F15, N4 | dates: OQ-016 resolved 12-05 but lists 12-06 outcomes; retrospective heading | fixed: OQ-016 resolved 2026-12-06 (settled 12-05, recorded 12-06); heading 2026-12-06 |
| F16, N7 | OQ-011 note format and window | fixed: own bold Note paragraph naming ADR-0016's amendment and the window |
| F17, N3, N12, N15, N18 | small wording: skill-sources tdd entry, pitfalls heading and pointer, ticket's owner reference, "brief" naming | fixed |
| N5 | OQ-025 items added at stage 6 recorded as the user's deferral | fixed: marked as placed by the 2026-12-06 rule, to be confirmed by the user at landing |
| N6 | OQ-025 without line numbers | fixed |
| N8 | OQ-001 Reason and Blocks stale | fixed: the 2026-12-05 note names the superseded sentences |
| N9 | OQ-016 Reason line numbers | fixed: the entry's line numbers are dated 2026-11-28 |
| N13 | handoff skill lost its leading words | fixed: "A handoff carries state only" restored with the pointer |
| N14 | language.md row sits in the template table; migrate guidance | dropped: the row is a cantus path in a cantus document; template-migration guidance is outside this ticket |
| N16 | Amendment and Enforcement order differs between the two ADRs | fixed in part: ADR-0017's Enforcement points at the Amendment; section order dropped (no convention places an Amendment) |
| N17 | pointer inserted in ADR-0018's body vs ST-19's reason | dropped: a one-line pointer does not rewrite the context ST-19 kept |
| N20 | dispositions lack a commit id | fixed: "the commit that adds this file" |
| N22 | line widths | dropped: cosmetic |
| N23 | observations 1 and 16 appear twice in OQ-016 | dropped: the parentheses name which part goes where |
| SP-24 again | outcomes on unmerged branches | dropped, as at stage 6; landing order is listed for the user |

The delta review is one round by rule; findings it raised about its own fixes are recorded here and
were not sent to a further round.
