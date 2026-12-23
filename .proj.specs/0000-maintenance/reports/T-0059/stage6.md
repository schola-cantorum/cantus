# T-0059: stage-6 review

Two fresh `harness-reviewer` runs, Spec (SP) and Standards (M, L), on commit `b58f4ce` against `main` `cd95d55`, without a `model` argument; both transcripts say `claude-opus-5-6`, effort
`high`, Claude Code 2.1.354. The checkout did not change while they read. No high-severity finding, 12 medium (several raised by both), 30 low. All are fixed in the commit that adds this file, except where the last column says otherwise. Only
`.proj.*` changed, so no delta review is due (`workflow.md`, "Fixes after stage 6 or 7"), and none was run.

| Id | Finding | Sev. | Disposition |
|---|---|---|---|
<<<<<<< HEAD
| SP-1, M2 | K8's "shows together" was given a meaning narrower than the sentence the user read; by the letter the serve page meets it | med | OQ-026 says so, and the user was asked and confirmed the reading (third answer) |
=======
| SP-1, M2 | K8's "shows together" was given a meaning narrower than the sentence the user read; by the letter the serve page meets it | med | OQ-026 says so, and the user is asked to confirm the reading |
>>>>>>> origin/main
| SP-2, L17a | `/skills` missing from K8's list, so it held at the baseline | med | added |
| SP-3 | K12's list added two triggers, against its own "add no condition" | med | removed |
| SP-4, M1 | "Questions 1 to 5 answered", "every decision taken": question 3 was never put to the user, question 2 in part | med | corrected in the report and the analysis, with who decided what |
| SP-5, M3 | The promise that a release review rereads the terms was dropped without a word | med | OQ-026 and the analysis say that it was wrong and what replaces it; the coordinating session is asked to put it on the 0.7.1 checklist |
| SP-6, L1 | OQ-024 asks for approval case by case; this was two blanket answers | med | said there; "Revisit when" updated |
| SP-7, SP-8, M4 | Sentences that T-0060, T-0061 or the acceptance made false | med | corrected, and the analysis says as of when it speaks |
| M5, SP-11 | What the epic still needs was copied to four places, and none said what "a small case" is | med | one list in the analysis with its Chinese summary; the report and the ticket point at it |
| SP-9 | S3 said to need a route under `/channels/`: half true | low | run (`s3.py`): true for a web page, not for the JSON rule; the text says both |
| SP-10, L7 | S5 and S2 of T-0060 not placed; "left open, by decision" is not the user's | low | said |
| SP-12, L8 | W-1 left out S3 | low | added |
| SP-13 | OQ-027: an epic of its own, and what happens if 0003 is earlier than 0.7.1 | low | added |
| SP-14 | K7 also through trace summaries and gated paths | low | added |
| SP-15, L14 to L16, SP-19 | `conditions.py`: checks that could not fail, a crash on HTML, unnamed exclusions, the caller's environment | low | rewritten: an attached store, a control search, the number of pages, a cleared environment |
| SP-16, SP-17, SP-18, L11 to L13 | `conditions.md`: "without delay" not measured, unrecorded commands, matches not judged one by one | low | fixed |
| L2, L5, L6, SP-20 | Order, punctuation, wording | low | fixed |
| L3, L4 | No "verified" and "inferred" marks; the disclosure column gone | low | marks added; OQ-026 points at the column and names the three chains the CHANGELOG leaves out |
| L9, L10 | The report's update was not in its evidence table and contradicted its opening | low | fixed |
| L17b to L17d | No stage-1 line; how the user got the challenger's report; no stage-8 row | low | fixed |
| L17e, L17f | Long lines; few English glosses for Chinese quotations | low | one gloss added where the acceptance itself is quoted; lines not rewrapped, since the neighbouring records of this epic have the same width |
<<<<<<< HEAD

## The record of the third answer (`e34c9c4`)

One fresh `harness-reviewer` (`claude-opus-5-6`, `high`, 2.1.354): 1 high, 3 medium, 9 low, all fixed in the commit that adds this section, which was not reviewed again.

- **High:** S3's `matches()` form was recorded as accepted although the user had been told of the middleware only, and as leading to a Tool, which it does not. Run (`s3.py`): it leads to the student's own wider route,
  with auth on too, and so does middleware with such a target. The user was told, and accepted them in a fourth answer.
- **Medium:** eleven conditions for twelve in the Chinese summary; the reopening condition of S3 had not been put to the user (it was, in the fourth question); no source for "the user was told that the lists exist" (the messages of
  T-0059's session on 2026-12-23).
- **Low:** the user's question quoted in full, the auth mode of S3, two sentences on the relay, the report's list of what changed, and wording.
=======
>>>>>>> origin/main
