# T-0079: stage 6

Two fresh `harness-reviewer` runs on `6c106e6`: Standards 1 high, 11 medium, 22 low; Spec 0 high, 4 medium, 11 low. Neither had a shell.
The Spec reviewer compared every vote in the record's README with the JSON of the ten answers: no difference; the main session did the same by script.

| Finding | Disposition |
|---|---|
| S1, F2 (high): do tickets opened later, and until when, fall to the committee | fixed: not the later ones; until work on epic 0003 is taken up again; the author does not put the plan. The user is asked (ticket) |
| S2 "a guard" is a kind of test row | fixed: "a guard script or another protection" |
| S3 no threshold for a committee | fixed: only what would otherwise be put to the user |
| S4 model names in workflow.md | dropped: the user named the members, and claude-orchestration.md does not apply to Codex |
| S5 stage 9 and ADR-0014 do not repeat hard rule 6 | fixed: both point to it |
| S6 who names the head | fixed: in the question or in the answer |
| S7, F8 three shorter lists of what keeps stage 7 | fixed: they point to workflow.md; `docs/agents/README.md` too |
| S8 later rounds do not name approval rules | dropped: question 5 decided on workflow and dependency only |
| S9, F4 K7 could read "from the 8th character on" | fixed |
| S10 `pending` is the user's decision | dropped: the user paused these tickets; the committee changed when they come back |
| S11 decisions without a home | fixed: T-0034, OQ-015, a list in the ticket. T-0080 to T-0084 come on their own branches |
| S12, F6 T-0077 still holds what moved | fixed; its two other small points wait with the rest |
| F1, F12, F13, L18, L19, L20 the README of the record | corrected in a dated section at its end, on the word of the coordinating session, which wrote it; F13 and L18 to L19 dropped |
| F3 K4 is a risk that the user accepts | fixed |
| F5, L17 where the committee's terms come from | fixed: in the ticket |
| F7, L12 version markers | fixed: `docs/site/tui.md`, `docs/README.md`. `uv.lock` is not tracked |
| F9, F10, F11, F14, F15, L1, L4, L6, L8, L9, L11, L13, L14 | fixed |
| L2 a new package as a "source" | dropped: the words that were voted on; "in doubt, the user" |
| L3 a list in place of the paragraph; L5; L7; L10; L16; L21 | dropped: taste, or a cost without a wrong reading that matters |
| L15 a ticket number reserved in a text | fixed: number removed |
| L22 long lines | fixed where touched |

## Second round, on the fixes (`6c106e6..569dfde`)

One fresh reviewer, both axes: 0 high, 3 medium, 12 low.

| Finding | Disposition |
|---|---|
| M1 T-0065's condition for epic 0003 stood in a comment only | fixed: in `revisit_when` |
| M2 may the committee speak on what is the user's | fixed: it may recommend |
| M3 0.7.3 and the first step of 0003 had no home | fixed: OQ-015 |
| L1 to L9, L11, L12 | fixed; of L3, the reasons named at K4 are left to epic 0006 |
| L10 `pending_reason` of T-0077 says "in part, the Python API" | dropped: harmless |

## Third round, on `569dfde..0e31448`

One fresh reviewer, on the approval rules and the facts in the records: 0 high, 1 medium, 6 low, all taken. No sentence lets a session or the committee approve a merge, tag, release or deployment.

- R1 (medium): tickets named in the user's words but opened after them were shut out. Fixed: "and not named with them".
- R2 the release 0.7.3 read as decided by the committee; R3 a member can only read pasted files; R4, R5 the old condition and the reach of T-0065; R6, R7 these records. Fixed.

The fixes of this round use the reviewer's wording and were not reviewed again. The user is told the count, three rounds, with the pull request.

## Reading of the pull request by the coordinating session, at `749f8ef`

0 high, 0 medium. Three small corrections, all taken: the README's correction section; "(or a delegate's, stage 5)" in workflow.md, "Lightweight path", which contradicted stage 5; the four sessions named in the ticket. Not reviewed again.

## Fourth round, on the user's answers of 2026-12-29

They replace S1 and R1: the committee also settles the plans of tickets opened later, until work on epic 0003 is taken up again. One fresh reviewer on that diff: 0 high, 1 medium, 2 low.

- F1 (medium): K10's condition had become narrower than what the user was asked. Fixed: any other way that cantus offers reopens it, at the latest OQ-011's epic.
- F2: this record still told the old rule. Fixed by this section.
- F3: T-0076's `pending_reason` still reads as if a word were awaited. Left to that ticket's own branch, on the word of the coordinating session.

These fixes were not reviewed again. The user is told the count, four rounds.
