# T-0071: the rules, and what became of each proposal

Proposals: `.proj.specs/0005-tui-availability/review/retrospective.md`, adopted by the user on 2026-12-27; the originals are in `.proj.specs/0002-serve-hardening/review/retrospective.md`. The exact text is in the files named; the user sees each sentence before the merge.
Rows marked **cut** say less than the user adopted (question G). The first draft had 21 sentences. A `harness-challenger` read it (verdict: conditional); its objections and the answers are below. The report itself stays in the conversation, as `claude-orchestration.md` says.

## Written

| # | From | File, place | The rule in short | Against the adopted text |
|---|---|---|---|---|
| 1 | P-1 (a) | `review.md`, Adjudication | a finding closed by a ruling says what the ruling lets through; the worst input it allows is tried | "worst input" added; after round 2 the row stands in the test plan, because the traceability is frozen |
| 2 | P-1 (b) | `workflow.md`, stage 6 | a fix of behaviour names its siblings | narrowed to fixes of behaviour |
| 3 | P-11 | `claude-orchestration.md`, "Overseeing another session" | the brief lists gates and what stays with the user, and sets no rule aside; the overseer reruns and reads; an answer is quoted with its question and covers no more | **cut:** "no number before its run", which happened once and binds every session, not overseers. Delegation: question B. Merge notes and `challenger.md`: below |
| 4 | P-17 | `docs/DOCS_RELEASE_SIGNOFF.md` | type each quickstart's commands against the wheel | `UV_FIND_LINKS` added, else the page's command installs the version on PyPI (tried, below) |
| 5 | P-2 | `review.md`, stage 7 | "no path does this" is run, or stays open as "read only"; every auth mode | says who runs it: the reviewer has no shell |
| 6 | Q-1, OQ-025 obs. 16 | `workflow.md`, stage 6 | an accepted cost names its unit and rate, and is named to the user at the merge | moved from the security review: T-0053 accepted J13's cost in its plan and stage 6, not there. **cut:** the second half (a ticket that changes a rate lists the costs): T-0052 changed the rate before the cost was accepted, and no list exists |
| 7 | P-14 | `review.md`, chain analysis | an exception, accepted by the user by name, with four things recorded | "by name" added |
| 8 | P-3 | `workflow.md`, stage 2 | each secret, and who may receive it | - |
| 9 | Q-3 | `workflow.md`, stage 2 | a row for each option and variable of a command | "the unchanged ones included": `--poll-interval` was one |
| 10 | P-4 | `workflow.md`, stage 3 | `round-2.md` records count, threshold, answer | - |
| 11 | P-15, OQ-025 obs. 1 and 7 | `workflow.md`, stage 4 | P2 goes by id into a ticket, or is shown to the user as not taken | the receiving ticket searches for what was moved to it, so that a moved item is found also when the ticket it came from did not write it there |
| 12 | Q-2, P-12 | `workflow.md`, stage 5 | a measured limit names its shapes, is measured on the lowest and newest Python, and is attacked by an agent with a shell | **cut** from "every supported Python": the failures of epic 0005 all showed on the lowest. The sentence of P-12 stands here and not under "Before every push", beside the limits it speaks of |
| 13 | Q-4 | `workflow.md`, stage 5 | provisional coverage table before stage 6, final before the pull request | - |
| 14 | P-8 | `workflow.md`, fixes after stage 6 or 7 | another review only when code or a statement about behaviour changes; the count goes to the user from the third round | **this loosens a review,** as adopted; so do rows 7 and 13 a little (an exception in place of a ticket; the final table after stage 6). "goes on" reworded: it could be read as "stops reviewing" |
| 15 | P-5, P-6, OQ-025 obs. 8 | `workflow.md`, stage 8 | the drawn screen is judged; evidence is tracked and names its commit; later commits are listed with the checks they affect | "why the evidence still holds" became "which checks they affect": ADR-0018 has those run again |
| 16 | P-7 | `runtime.md`, concurrent work | a mutation run is a write | - |
| 17 | P-10 | `workflow.md`, close-out | merged pull requests against ticket statuses | `--limit`, because the default lists 30 |
| 18 | Q-5 | `workflow.md`, close-out | optional reader of another model | before the CHANGELOG ticket: that is where it found the Trio item. Needs the user's permission |
| 19 | P-13 | `AGENTS.md`, build commands | `python` may be an alias; call by path | the command of `verify-project.py` says so too |

## Not written

| Proposal | Why |
|---|---|
| P-11, `challenger.md` is committed | contradicts `language.md` (records are English; the role reports in Chinese) and the path guard (reports quote local paths). `claude-orchestration.md` and `CLAUDE.md` stay as they are. Question F |
| **cut:** P-10 and P-11, merge notes | no rule asks for them today, and nothing was lost by the missing ones: GitHub has the pull request, head and squash commit. Only the user's words are not there |
| P-2 and Q-4 in the four skill files | `security-review/SKILL.md` sends its reader to `review.md`, and `implement/SKILL.md` to `workflow.md`. Copies would drift |
| P-13 in `workflow.md` and `runtime.md` | `workflow.md` points to AGENTS.md. `runtime.md` still writes `python3 scripts/verify-project.py` twice, after its own pointer to AGENTS.md; left as it is |
| P-9 | waits for the next ticket of its kind |
| P-16, ST-31 and ST-32 | dropped by the user's decision |

## Questions for the user

| # | Question | Recommendation |
|---|---|---|
| A | P-16: hard rule 1 of `AGENTS.md` gets "What else a ticket branch may carry: workflow.md, stage 9" | yes. It changes no meaning, but it is a hard rule |
| B | P-11: may a session settle a test plan when the user has delegated that in words? Hard rule 2 says that the user approves it | yes, within limits: the words name the tickets and the end; a session that did not write the plan settles it; departures from a spec, contract surface, designs that users see, merges and releases stay with the user; the plan says that the user has not read it |
| C | OQ-025, observation 11, five leftovers: (1) facts of a plan are checked by running before the stage-5 gate; (2) a throwaway prototype before the plan when the design rests on a library's behaviour; (3) an axis for the facts of a page in documentation tickets; (4) less ceremony for small tickets; (5) "the smallest change that meets the criterion, wider options labelled" | (2) yes, one sentence. The others no: (1) was done where it was needed (T-0042, T-0053) without a rule, and neither epic shows a loss that a rule would have prevented |
| D | OQ-026 and OQ-028 are read "by hand" before a release, and no document says so | one item in `docs/DOCS_RELEASE_SIGNOFF.md` |
| F | `challenger.md`: commit the objections and the answers, in English, in the test plan, as T-0052 and T-0053 did, and not the report? | yes |
| G | Four adopted points are cut: "no number before its run" (P-11); merge notes (P-10, P-11); a ticket that changes a rate lists the costs that use it (Q-1); "every supported Python", now the lowest and the newest (Q-2) | accept the cuts. The reasons are in the tables; each is one sentence to write if the user wants it |

E was a question about ADR-0018. It is withdrawn (below).

## The challenger's objections and the answers

| Objection | Answer |
|---|---|
| the duties cost, not the words; AGENTS.md is the dearest place | taken: one clause there |
| no rule here would have found J16 | true, and told to the user. It was found by an independent check that ran things, which row 3 asks for |
| rules in briefs were kept, rules in general documents often broken | true of epic 0005. Rows were cut and placed where the work is done; the next retrospective says which were kept. A fixed section for `ticket-rules.md` was not adopted and is not written |
| P1 could be dropped by a session (first draft of 11) | taken: P2 only, and shown to the user |
| a delegation sentence answers question B in advance | taken: removed |
| "sub session" is unknown | taken: defined |
| rows 1, 2, 5 to 7, 9, 12, 14, 17, 18 miss their case or read two ways | taken, as the last column of "Written" shows |
| amending ADR-0018 for docstrings is unsafe: `cantus/model/factory.py:100-103` formats one at import, and `cantus/protocols/tool.py` shows them to the model | taken: the question is withdrawn, the ADR stays |
| cut rows 10 and 19 (value small) | kept: adopted by the user, one clause each |
| when do the rules begin? `workflow.md` answers for itself only | in the ticket: they bind stages not yet started; T-0069 and T-0070 go on as they are |

**T-0058's list** (`.proj.specs/0000-maintenance/reports/T-0058/stage6.md:96-131`) was read. Its entry 1 (a ticket that edits a role file cannot be `done` before its merge) is why row 17 says "or the close-out records why not". Its entry 10 is about the paragraph of `runtime.md` that row 16 extends; the two do not conflict. No other entry touches these rules; W-12 stays open.

**Tried for row 4** (2026-12-27, uv, a wheel built from this checkout and numbered 0.7.2, dry runs): `uv pip install "cantus-agent[openai]"` chose 0.7.1 from PyPI; with `UV_FIND_LINKS` 0.7.2. `pip` with `PIP_FIND_LINKS`: the same. Not tried: a real install, Windows.
