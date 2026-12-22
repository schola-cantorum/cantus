# T-0051: stage 6 findings and dispositions

Review of the staged work on `3222741` (tree `b72a038`) against base `d1aba7f`, 2026-12-22. Two fresh
`harness-reviewer` invocations, one per axis (`claude-opus-5-6`), without a shell. The tree was unchanged when both
had reported. No high finding. Fixes are in the commit that adds this file; as only files under `.proj.*` change,
they need no delta review (workflow.md, "Fixes after stage 6 or 7"). Verdict fixes were made red first.

## Standards axis (5 medium, 9 low, 9 smells)

| Id | Finding | Disposition |
|---|---|---|
| S1 | Stray check misses a real `cantus serve` | fixed |
| S2 | A server that does not start is left running | fixed: `Run` is a context manager that stops both |
| S3 | `VACUOUS` in the spec, `NOT VERIFIED` in the harness | fixed: the ticket and the README state the reading |
| S4 | Docstring names a table that does not exist; steps for a new scenario incomplete | fixed: README rewritten, `SPECIAL` table |
| S5 | Row 7 changed after approval | **put to the user** with the report of this ticket |
| S6 | Ticket status | fixed: `review` |
| S7 | Screens of the digit keys not in the record | fixed: all times and the slowest screen are kept and committed |
| S8 | `Authorization` value in a committed screen | dropped: it is the harness's fake token, and showing that it is printed is the scenario's purpose |
| S9 | "Bound" only means that someone listens on the port | dropped: random free port, checked free before and child alive after; the log would lack every request |
| S10 | `assert` for checks, swallowed errors | fixed for the server, the environment and git; tmux output stays unchecked, a dead terminal fails every scenario |
| S11 | Test command not as in AGENTS.md | fixed |
| S12 | Five statements that do not match | fixed |
| S13 | Coverage table credits V2-4 to the verdict tests | fixed |
| S14 | Docstring style, quotes | dropped: the rule is about the package's API |
| M1, M2, M3, M4, M5, M8, M9 | Repeated names and code, dead field, names, auth guessed from a string | fixed |
| M6, M7 | One long file; pairs of strings | dropped: one harness, read in one go; `Measured` is built with keywords now |

## Spec axis (7 medium, 14 low)

| Id | Finding | Disposition |
|---|---|---|
| F1 | `late-answer` passes when the program crashes afterwards | fixed: how it ended counts, and the last screen has to be r1 with its trace |
| F2 | r1's header over r0's steps passes when it comes first | fixed |
| F3 | "6.5 s after the request" printed, not judged | fixed: read at 6.5 s between two batches of keys; later than 6.7 s is not verified |
| F4 | The late request's log line is not kept | fixed: printed for every scenario |
| F5 | Two texts were on the screen before the answer | fixed, and a test checks the table |
| F6 | `quit-` scenarios name no text; a program that ended early passes | fixed |
| F7 | Row 14 not met | fixed, see S4; `read_by` serves `(loading…)` |
| F8 | Further statements in the documents | fixed |
| F9 | No positive control in a real terminal | fixed: a test through tmux |
| F10 | A blank screen counts for `2` to `5` | fixed: the tab bar has to be there. Which tab came is not checked: stated in the README |
| F11 | "Not verified" hides failures that were measured | fixed: both are printed |
| F12, F13, F14 | Files of the digit keys, request, server's command not printed | fixed |
| F15 | `real-server` accepts the wrong header or both runs' steps | fixed |
| F16 | `bad-token`: message without the variable, `q` never pressed, a constant time, wrapped lines | fixed |
| F17 | A control without key presses passes | fixed |
| F18 | Order of the digit keys differs from the plan | fixed: noted in the plan |
| F19 | As S5 | **put to the user** |
| F20 | Three claims in the Comments without evidence | fixed: reworded; the refusals and the earlier runs are named as not committed |
| F21 | "Stage 8" of the ticket against the approved table; the finding is not in T-0056 | fixed: the Comments say which list holds, and the README that T-0056 uses has the finding. T-0056's file is another ticket's and is not edited here |
