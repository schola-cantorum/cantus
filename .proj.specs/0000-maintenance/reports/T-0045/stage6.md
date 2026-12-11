# T-0045 — stage 6 findings and dispositions

Review of the uncommitted change on `tickets/T-0045/orjson-advisories` (HEAD = `origin/main`
`1145413`) on 2026-12-11: `.github/workflows/supply-chain.yml`, the ticket, the research report, the
local run and the backlog log line. Two fresh `harness-reviewer` invocations, one per axis, read the
same packet; neither had a shell. The fixes are in the commit that adds this file. Stage 7 is in
`.proj.specs/0000-maintenance/review/security-T-0045.md`.

Dispositions: **fixed**, **dropped** (with reason), **left to the user**. Severity as graded.

## Standards axis (S)

| Id | Finding | Sev. | Disposition |
|---|---|---|---|
| S-1 | Both comments said to delete the fields "here and on the other group", against the per-group rule and the step's own message; the groups can change version separately | med | fixed: each entry says to delete its own fields and that the other lapses separately |
| S-2 | "the LiteLLM proxy" had no source in the research report | low | fixed: the report now records it (read from the litellm wheel by the exposure verifier; litellm names orjson under its `proxy` extra) |
| S-3 | lmnr's `<4` and the mapping of version floors to parents had no source | low | fixed: the report quotes each parent's requirement from PyPI's JSON API |
| S-4 | The new rule for choosing the form was a judgement call | low | fixed: the matrix entry is the form for every new acknowledgement; the shared list holds only entries that predate it |
| S-5 | "bumped past the fix version" did not fit matrix entries | low | fixed |
| S-6 | Two near-identical 15-line comments | low | fixed: the `openhands` entry refers to `main` for the advisories and states only what differs |
| S-7 | YAML and script handling checked: no problem | — | no action |
| S-8 | The research report is in English; the research skill asks for the language of "research for the user" | low | left to the user: `docs/agents/language.md` also puts `reports/<ticket-id>/*.md` in English, and the ticket's zh-TW section carries the conclusions |
| S-9 | Several claims in the report had no source | low | fixed for the run, the article, the parents' requirements, `mlx` and the openhands adapter claim (now marked unverified); the remaining exposure statements are marked as a reading of the wheels |
| S-10 | The conventions section described the rule before this change without saying so | low | fixed |
| S-11 | The first test-plan row was a G row without a mutation | low | fixed: it is recorded as a regression check, not as evidence |
| S-12 | "control" named the failing case | low | fixed |
| S-13 | Kind `S8` undefined in the ticket | low | fixed |
| S-14 | The table lives in the ticket's Comments, not in `test-plan.md` | low | dropped: no test code changes, so no approved plan exists to commit; T-0003 and T-0021 did the same |
| S-15 | "Revisit when" sat under Acceptance criteria | low | fixed: moved to Comments, with what is enforced and what is by hand |
| S-16 | `lightweight_reason` did not mention the rule change | low | fixed |
| S-17 | ADR-0001 does not describe the per-group form | low | dropped here, recorded in the ticket: the ADR decides where the audit runs; the forms are documented in the workflow |
| S-18 | A log line in the frozen backlog ticket; a trailing blank line | low | kept (the workflow's comment points readers to that log, and T-0003 logged there); blank line removed |
| S-19 | Frontmatter and zh-TW section checked: no problem | — | no action |

## Spec axis (P)

| Id | Finding | Sev. | Disposition |
|---|---|---|---|
| P-1 | = S-1 | P2 | fixed |
| P-2 | = S-2 | P2 | fixed |
| P-3 | = S-3 | P2 | fixed |
| P-4 | "Revisit when" is only partly enforced and was not in the workflow | P2 | fixed: the ticket says which part the version check enforces; both comments point to it and name the case that stays green |
| P-5 | The "second package" sentence added a rule that pushed entries to the shared list | P2 | fixed: it now says to extend the step |
| P-6 | The script does not enforce one package per entry or that an id belongs to the package | P2 | dropped: the step's code is unchanged by this ticket; accepted at T-0021 and now stated in the rule comment |
| P-7 | The selection rule was replaced, not just widened | P2 | fixed: the ticket's `lightweight_reason` and Deliverable say the rule is rewritten; the rule is now decidable (S-4) |
| P-8 | `--ignore-vuln` matches ids across packages, aliases included | P2 | fixed in the comment (the matching rule is stated again); not tested against alias data |
| P-9 | When the package is absent the message reads "orjson none is installed" after a traceback | P2 | dropped: fail-closed, and the step's code is not changed here; recorded in the ticket |
| P-10 | "Nothing in the resolution changed" was stronger than the report's own caveat | P2 | fixed: stated as an inference |
| P-11 | `mlx` "has no orjson" rested on a Linux resolution, where the extra installs nothing | P2 | fixed: the evidence named is the macOS CI job passing |
| P-12 | "A version bound can do nothing" covered only bounds on orjson | P2 | fixed: retitled; bounds on the parents are listed as not evaluated |
| P-13 | The comments read as a complete list of paths | P2 | fixed: "As of 2026-12-11 … the known paths" |
| P-14 | "An install without those extras has no orjson" went beyond what was resolved | P2 | fixed: narrowed to the extras resolved alone |
| P-15 | AC 3 and the stage-7 report were not marked as pending | P2 | fixed: the ticket says AC 3 is open until the PR's run; the report exists |
