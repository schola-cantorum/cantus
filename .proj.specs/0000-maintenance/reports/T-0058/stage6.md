# T-0058 — stage 6 findings and dispositions

The user replaced texts A and B with a revision on 2026-12-23, after the reviews below up to section S.
It settles SP-1, SP-7 (version aside), ST-3 in part, F-1, F-3 and F-4 in part; those rows describe the
earlier wording.

One fresh `harness-reviewer` run on 2026-12-23, both axes, on commit `ce739e3` (base `60371a8`), without
a `model` argument; it ran `claude-opus-5-6` at `high` (`stage8.txt`). The reviewer has no shell. No
high-severity finding; it confirmed texts A and B word for word and the lightweight reason.

"Left to the user" marks findings about the approved wording or about rules this ticket may not change.

## Spec axis

| Id | Finding | Sev. | Disposition |
|---|---|---|---|
| SP-1 | Text B does not say that an edited role must first reach the main checkout; followed in a worktree, it repeats T-0050's failure. Text A is the missing condition but B does not point to it | med | fixed after the user's decision of 2026-12-23 (「補上這個條件」); reviewed below |
| SP-2 | The ticket omits that the official page says edits load within seconds without a restart | med | fixed in the ticket; the document does not say it (approved wording) |
| SP-3 | The evidence is in PR #103, and T-0050 on `main` still says "not met" | med | fixed: landing order in the ticket. `blocked_by` stays empty: the work was not blocked, only the merge order matters |
| SP-4 | The list of sentences had no acceptance criterion or place | med | fixed: AC 4 and the list below |
| SP-5 | Passing `model` does not help with a new role name, nor with an old effort, prompt or tools | low | left to the user (approved wording) |
| SP-6 | Text B does not say which file or field to read; `pickedEffortModel` in `meta.json` misleads | low | left to the user (approved wording) |
| SP-7 | Text A omits the attached `.proj.handoffs` and the version, 2.1.354 | low | left to the user (approved wording); both are in the ticket |
| SP-8 | The title stated the inference as a general rule | low | fixed |
| SP-9 | "nor would have shown this" has no evidence | low | fixed |
| SP-10 | The restart and the 13-second observation were described imprecisely | low | fixed |
| SP-11 | The zh-TW section left out limits and what done looks like | low | fixed |
| SP-12 | AC 3 cannot confirm text A | low | fixed: said in AC 3 and `stage8.txt` |

## Standards axis

| Id | Finding | Sev. | Disposition |
|---|---|---|---|
| ST-1 | The stage 4 `harness-challenger` gate was not run, and the rule has no exception for approved texts | med | fixed: run late, after the PR was opened (ticket, Comments) |
| ST-2 | The section uses both "new session" and "new Claude Code process" | low | left to the user: list below, 9 |
| ST-3 | Text A comes after text B, though it is B's condition | low | order unchanged; the clause added for SP-1 now points to text A |
| ST-4 | The test plan is only in the ticket | low | dropped: the rule is about an approved table, and T-0046, T-0047 and T-0050 did the same |

## Review of the fix for SP-1 (F)

One fresh `harness-reviewer` on 2026-12-23, Spec axis, on the fix diff alone, without a `model` argument;
its transcript records `claude-opus-5-6` at `high`. It confirmed that the clause closes SP-1 and that the
rest of both texts is unchanged.

| Id | Finding | Sev. | Disposition |
|---|---|---|---|
| F-1 | The clause does not say how the change gets there; suggested: "merge it and update the main checkout first" | med | left to the user: the clause states the condition the user chose, and the next paragraph says the main checkout stays on `main` |
| F-2 | The clause turns the conflict with `workflow.md:245-248` into an instruction | med | left to the user: list below, 1, now says so |
| F-3 | "Until then" now also covers the wait for the merge, when a new process runs the old definition too | low | left to the user. The gap comes from the added clause, whose wording is the agent's (S-6); a fix is proposed to the user with the scope change |
| F-4 | Adding and renaming were not tested | low | left to the user (approved wording); recorded here |
| F-5 | The zh-TW section did not say the clause's wording is the agent's | low | fixed |
| F-6 | Stage 8 ran before the amendment | low | fixed: the ticket says why it still applies |
| F-7 | Ticket comments out of date | low | fixed |
| F-8 | Long lines in the ticket | low | fixed |

## Second Spec review (S)

One fresh `harness-reviewer` on 2026-12-23, Spec axis only, on the whole diff at `4ddfa1f`, without a
`model` argument; its transcript records `claude-opus-5-6` at `high`. It confirmed text A word for word,
text B word for word plus the amendment, and AC 1 and AC 3 from its own reading. No high-severity finding.

| Id | Finding | Sev. | Disposition |
|---|---|---|---|
| S-1 | The list misses `docs/agents/issue-tracker.md:104`, the same rule as `workflow.md:245-248` | med | fixed: entry 1 |
| S-2 | The zh-TW section does not say that the next ticket editing a role will be stuck | med | fixed in the ticket; the conflict itself is outside this ticket |
| S-3 | Run 1 did not record the main checkout's state | low | fixed: said in the ticket's limits |
| S-4 | Two limits of the evidence missing | low | fixed |
| S-5 | zh-TW omits the version | low | fixed |
| S-6 | F-3 was filed as approved wording, but the added clause caused it | low | fixed above |
| S-7 | Entry 2 of the list may be in tension only | low | fixed: said in the entry |
| S-8 | "cannot pass stage 8" is too absolute | low | fixed: entry 1 |
| S-9 | Check results have no output on file | low | dropped: the raw output is in the report to the user, as in earlier tickets |
| S-10 | The coverage table counted one review | low | fixed |
| S-11 | `stage8.txt` did not name the attached `.proj.handoffs` | low | fixed |
| S-12 | The file and branch names still state the inference as fact | low | dropped: the branch name embeds the slug and is pushed |

## Review of the revision (R)

One fresh `harness-reviewer` on 2026-12-23, Spec axis, on the diff that put the revised texts in, without a
`model` argument; its transcript records `claude-opus-5-6` at `high`. It confirmed both texts word for word
and that nothing else in the document changed beyond wrapping. No high-severity finding.

| Id | Finding | Sev. | Disposition |
|---|---|---|---|
| R-1 | Passing `model` takes an alias only, and an alias of the parent's family runs the parent's version, so a session on Opus 5.5 would still run 5.5 | med | left to the user (approved wording) |
| R-2 | AC 3 called the revised steps the same | low | fixed |
| R-3 | The coverage table cited a sentence text A no longer has | low | fixed |
| R-4 | Ticket comments predated the revision | low | fixed |
| R-5 | "T-0050's stage 8 runs agree with this" covers role files only, not skills, hooks or settings | low | left to the user (approved wording) |
| R-6 | For other worktree sessions the page says "only that copy loads" of skills, agents and commands, not of hooks or settings | low | left to the user (approved wording); the zh-TW section now has the "when it has one" condition |
| R-7 | Text A does not say that `CLAUDE.md` and `.claude/rules/` still load from the worktree, nor that added directories load their own agents | low | left to the user (approved wording) |
| R-8 | In text B the desktop condition comes after the steps it precedes | low | left to the user (approved wording) |
| R-9 | "Texts A and B" is ambiguous between versions | low | fixed in the ticket and `stage8.txt` |
| R-10 | On this branch T-0050's record is still the old one | low | dropped: `main` has it since PR #103; resolved on landing |

## Other sentences the two texts contradict or repeat

Not changed in this ticket. Line numbers are those of commit `ce739e3`. The parent searched the same files
separately; entries 1, 2, 7, 8, 9 and 10 were in both lists.

Contradicted, or no longer accurate as written:

1. `docs/agents/workflow.md:245-248`: "the agent sets `status: done` in the ticket branch's last commit
   before opening the PR", and stage 8 before stage 9 (`AGENTS.md:94-95`). `docs/agents/issue-tracker.md:104`
   states the same rule for `done`. Following texts A and B, a ticket that edits a role file cannot pass
   stage 8 from a desktop worktree session before it is merged and the main checkout updated; text B asks
   for that order outright. By the official worktrees page (ticket, Context) a terminal session
   in the worktree reads its own copy, so it could run the check before the merge; not tested here.
2. `docs/agents/runtime.md:97`: "Keep the role's existing model and read tools." Text B asks for a `model`
   argument until the check is done. In tension only, if the model passed is the one the role names.
3. `CLAUDE.md:9`: "Project roles in `.claude/agents/` run on assigned Claude models". It does not say
   whose copy.
4. `docs/agents/review.md:11-12`: "Claude's role runs on the model assigned in" `claude-orchestration.md`.
   The same.
5. `docs/agents/claude-orchestration.md:9-15` (the role table) and `:147`: "Model IDs live in each role's
   `model:` frontmatter". The same.
6. `docs/agents/claude-orchestration.md:98`: "The critic and executor models read their role files in
   `.claude/agents/`". The same.

Repeats the replaced advice:

7. `docs/agents/runtime.md:68`: "Use `/skills` and `/agents` to inspect discovery after a fresh session."
   The official sub-agents page (read 2026-12-23) says `/agents` now only prints a reminder.
8. `docs/agents/runtime.md:208-209`: "Fresh sessions should confirm skills and native roles in their
   actual host; a long-running session may have an old catalog."
9. `docs/agents/claude-orchestration.md:150-151`: "update Claude Code and start a new session".

In tension, not contradicted:

10. `docs/agents/runtime.md:174-175` ("One writer owns a ticket checkout …") and
    `docs/agents/workflow.md:111` ("Branch first"): both allow a ticket branch in the main checkout, which
    text A wants on `main`.
11. `docs/agents/review.md:36-37`: the per-axis record does not include the model that ran.

Outside the files asked about: `docs/guide.md:19`, `docs/guide.md:50` and `scripts/verify-project.py:127`.
