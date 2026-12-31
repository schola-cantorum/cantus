# T-0050 — stage 6 findings and dispositions

Reviews on 2026-12-22 of the uncommitted change on `tickets/T-0050/role-models-latest` (HEAD =
`origin/main` `e4d6957`). Reviewers have no shell.

| Review | Role and argument | Model that ran (subagent transcript) |
|---|---|---|
| Stage 4 gate | `harness-challenger`, `model: "opus"` | `claude-opus-5-6`, `xhigh` |
| Standards axis (S) | `harness-reviewer`, `model: "opus"` | `claude-opus-5-6`, `high` |
| Spec axis (P) | `harness-reviewer`, `model: "opus"` | `claude-opus-5-6`, `high` |
| Review of the fixes (D) | `harness-reviewer`, no argument | `claude-opus-5-5`, `high` (the old model: see stage 8) |
| Review of the second fixes (E) | `harness-reviewer`, `model: "opus"` | `claude-opus-5-6`, `high` |

## Standards axis (S)

| Id | Finding | Sev. | Disposition |
|---|---|---|---|
| S1 | No coverage report table before stage 6 | med | fixed after the review started: added to the ticket |
| S2 | The `claude update` step before the merge was only in the zh-TW section | med | fixed: in Comments |
| S3 | The minimum version is not where someone delegating would read it | low | dropped: the error itself names the version and the remedy |
| S4 | "check" is not a row kind of workflow.md | low | fixed in part: the note T-0046 and T-0047 carry; changing workflow.md is not this ticket |
| S5 | AC 4 and parts of AC 2 had no row | low | fixed |
| S6 | Efforts kept against the official starting point, without saying whose choice | low | fixed: the user's choice; no reason is invented for `high` and `medium` |
| S7 | One customer's claim generalized to all reviews | low | fixed: the quotes are out of the document |
| S8 | The Verification note gave no instruction for Opus 5.6 | low | fixed |
| S9 | Read dates and the error's source missing | low | fixed |
| S10 | Reloading, the `model` override and data retention are only in the ticket | low | left to the user: operating rules beyond the model swap |
| S11 | Wording, line length, id sequence | low | a, b, c, d fixed; e: T-0048 and T-0049 are reserved for other work |
| J1 | The model IDs live in the role files and the table | judgement | not here: a check in `verify-project.py` is a guard-script change |
| J2 | Executor report requirements in two places | judgement | dropped: one is a rule, the other a note about the model |

## Spec axis (P)

| Id | Finding | Sev. | Disposition |
|---|---|---|---|
| P1 | "The closest official source is a customer quote" is wrong: the post has CVE Rediscovery | med | fixed; figures checked in the post |
| P2 | "Helped less on coding tasks" applied to stopping to ask as well; its side effect omitted | med | fixed |
| P3 | "Start a new session and confirm it in `/agents`" does not match the official page | med | left to the user; stage 8 ran the old models in the session that made the edit |
| P4 | Environment variables and an `effort` argument also override the role file | low | fixed in the stage 8 record: none was set or passed |
| P5 | The Opus 5.6 page is for direct API use | low | fixed |
| P6 | "Ask if a report comes back thin" cannot be done inside stage 3 | low | fixed |
| P7 | Reading too much, and treating warnings as rules, were not mentioned | low | the first added; the second dropped (see D8) |
| P8 | The effort page's condition for higher levels omitted | low | added, then removed (see D6) |
| P9 | Remedy for an old version incomplete | low | fixed: new session in the document, stable channel in the ticket |
| P10 | 30-day data retention only in the ticket | low | left to the user, in the zh-TW section |
| P11 | zh-TW dropped "known" vulnerabilities | low | fixed |
| P12 | A flagged security pass can run on another model | low | fixed (see D1) |

## Review of the fixes (D)

| Id | Finding | Grade | Disposition |
|---|---|---|---|
| D1 | The CVE figure was measured with safeguards off; Claude Code runs with them on | P1 | fixed: said, with the official link |
| D2 | Asking for full evidence by default contradicts "change only where seen" | P2 | fixed: conditional again |
| D3 | The two customer quotes do not disagree; they are different tasks | P2 | fixed: out of the document; the ticket says different work |
| D4 | The Sonnet page's limits still imprecise | P2 | fixed |
| D5 | "The nearest is" is a judgement | P2 | fixed: removed |
| D6 | "Only where the gain is worth the cost" is stronger than the page | P2 | fixed: removed |
| D7 | "Sources below" covers too much | P2 | fixed: "in this paragraph" |
| D8 | Behaviours listed without their qualifier or what to do | P2 | fixed: qualifier added, the warning clause removed |
| D9 | The error link seemed to support `inherit` | P2 | fixed: link moved |
| D10 | English and zh-TW parts of the ticket differ | P2 | fixed |
| D11 | Was the link check run after the fix? | P2 | yes, and again on the final text |

## Review of the second fixes (E)

| Id | Finding | Grade | Disposition |
|---|---|---|---|
| E1 | The ticket stated "not reloaded" as fact; an attached checkout with old role files is another possible cause | P1 | fixed: both named as candidates, and the remaining run excludes the second |
| E2 | Stage 3 cannot react to a thin report before its prompt is frozen | P2 | fixed |
| E3 | No source says a transcript shows the fallback model | P2 | fixed: removed |
| E4 | A flagged request is not limited to stage 7 | P2 | fixed |
| E5 | The document does not cover editing an existing role's `model:` | P2 | left to the user, with P3 |
| W1, W2 | Two wordings | wording | fixed |

The fixes for E1 to E4 follow the reviewer's own suggestions or remove text; the parent checked them
against the sources and no further review was run.

## Review of the stage 8 retest records (F), 2026-12-23

Records only, on `tickets/T-0050/stage8-retest-record` (base `60371a8`). One `harness-reviewer`, both
axes, `model: "opus"`; its transcript records `claude-opus-5-6` at `high`. It checked the recorded
fields against the transcripts and found AC 4 met by run 4.

| Id | Finding | Sev. | Disposition |
|---|---|---|---|
| F1 | The ticket generalized the inference and left out that every tested session had `.proj.handoffs` attached | med | fixed, zh-TW section too |
| F2 | "Differs from the official page" holds only for one of the two routes | low–med | fixed |
| F3 | Context read run 1 as evidence about reloading | low | fixed |
| F4 | The two causes considered after run 1 were dropped without their outcome | low | fixed |
| F5 | Run 4 did not state the attached checkout's role files | low | fixed |
| F6 | "15 seconds" was the first answer, not the start | low | fixed |
| F7 | This review had no record | low | fixed: this section |
| F8 | The `model` argument advice sits only in a closed ticket | low | added to the open item for the user |
