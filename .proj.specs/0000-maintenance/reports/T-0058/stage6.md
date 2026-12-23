# T-0058 — stage 6 findings and dispositions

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
| ST-1 | The stage 4 `harness-challenger` gate was not run, and the rule has no exception for approved texts | med | left to the user: disclosed in the ticket and the report |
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
| F-3 | "Until then" now also covers the wait for the merge, when a new process runs the old definition too | low | left to the user (approved wording) |
| F-4 | Adding and renaming were not tested | low | left to the user (approved wording); recorded here |
| F-5 | The zh-TW section did not say the clause's wording is the agent's | low | fixed |
| F-6 | Stage 8 ran before the amendment | low | fixed: the ticket says why it still applies |
| F-7 | Ticket comments out of date | low | fixed |
| F-8 | Long lines in the ticket | low | fixed |

## Other sentences the two texts contradict or repeat

Not changed in this ticket. Line numbers are those of commit `ce739e3`. The parent searched the same files
separately; entries 1, 2, 7, 8, 9 and 10 were in both lists.

Contradicted, or no longer accurate as written:

1. `docs/agents/workflow.md:245-248`: "the agent sets `status: done` in the ticket branch's last commit
   before opening the PR", and stage 8 before stage 9 (`AGENTS.md:94-95`). If text A holds, a ticket that
   edits a role file cannot pass stage 8 from a worktree before it is merged and the main checkout updated.
   The amended text B now asks for that order outright.
2. `docs/agents/runtime.md:97`: "Keep the role's existing model and read tools." Text B asks for a `model`
   argument until the check is done.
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
8. `docs/agents/runtime.md:208-209`: "Fresh sessions should confirm skills and native roles in their
   actual host; a long-running session may have an old catalog."
9. `docs/agents/claude-orchestration.md:150-151`: "update Claude Code and start a new session".

In tension, not contradicted:

10. `docs/agents/runtime.md:174-175` ("One writer owns a ticket checkout …") and
    `docs/agents/workflow.md:111` ("Branch first"): both allow a ticket branch in the main checkout, which
    text A wants on `main`.
11. `docs/agents/review.md:36-37`: the per-axis record does not include the model that ran.

Outside the files asked about: `docs/guide.md:19`, `docs/guide.md:50` and `scripts/verify-project.py:127`.
