# T-0070 stage 6

2026-12-27, `6a686bc...c30784f`. Two fresh `harness-reviewer`, one axis each; both read files and ran nothing. **Standards:** no P0, 4 P1, 19 P2. **Spec:** no P0, no P1, 12 P2. The provisional coverage table was missing when they began (S4).
"Fixed" means the commit after `c30784f` that has this file. The review of the fixes is at the end.

| ID | Finding | Disposition |
|---|---|---|
| S1, F3 | Both pages: "steps stay" follows the sentence on running runs and reads as if it held for them; it also needs that the steps came after the end | fixed on both pages and in the guide |
| S2, F5 | The CHANGELOG lists what stays of large runs under "0.7.1 has it too", against the measurements; two cases of asking again were missing | fixed: a paragraph of its own, with all cases |
| S3, F6 | The key and the new texts of `show_run()` are not in the CHANGELOG | fixed |
| S4 | No provisional coverage table before stage 6 | too late for this review; the table is in the ticket now. The mutations were there |
| S5, F2 | `_final` is set before drawing: `?` can stay, and refreshes stop; the same for an answer without steps, and for a header that failed to draw | fixed, red first, four mutations. Siblings: the flags for "asked again" were right already |
| S6 | A simpler form of `_start_trace` | fixed as proposed |
| S7 | "and the row still says ended" had no test and is not in A1 | fixed: taken out; noted in the plan |
| S8, S9 | Docstring and comments of `_start_trace` and the flags | fixed |
| S10 | Three booleans where a small type would do | dropped: judgement, and S6 made it simpler |
| S11 | The outputs do not name their commit | fixed for the mutations; `red-green.txt` names it where the state was a commit, the steps between were none |
| S12 | Red for the zh-tw page was not shown | fixed: a case for each page, see `red-green.txt` |
| S13 | "the same" for a case that was not run | fixed |
| S14, S16 | Row 2b without eager tasks; an empty test id | fixed |
| S15 | Wording in `challenger.md` | fixed |
| S17, F7 | Statements that are too wide: the guide on when a refresh asks, on `problem`; the CHANGELOG on what the Inspector says | fixed |
| S18 | The paragraph on crash reports: "it", three cases called two, J7 without its condition | fixed |
| S19 | Wording for students | fixed, with one exception: 「要步驟」 stays, the pages use it throughout |
| S20, F11, F12 | Sentences in the chain analysis that are no longer true, or too wide | fixed |
| S21 | The records say "done" before stage 8 | kept: they are written to be true on `main`, as the coordinating session asked. If stage 8 fails they change |
| S22 | "No spec and no stage 3" stands under the user's decision, who was not asked that | fixed: attributed to the brief |
| S23 | Records of T-0073 and T-0074 on this branch | kept: assigned by the coordinating session, told to the user with the plan |
| S23, F9 | OQ-028 was read again for J9 and J11 only | fixed: J6 and J7 too |
| F1 | `Enter` in the Inspector does nothing while the asking pauses for lack of a list | kept, and written into A2, the plan and the guide: that text names no key, and the next list brings the asking back. `Enter` in the Sessions list works |
| F4 | The guide's N4 and C1 promise more for `--url` than J6 allows | fixed |
| F8 | Criteria of the frozen spec that read differently now are not named | fixed: in the ticket and the evidence report |
| F10 | The chain analysis does not cover the last two tickets' findings | fixed: read against the chains, a sentence in "The closing" |

## Review of the fixes

One fresh `harness-reviewer` on `c30784f..53a1747`, all three axes: no P0, no P1, 9 P2. It found the other fixes right.

| ID | Finding | Disposition |
|---|---|---|
| D1 | Steps that failed to draw once and are drawn by the next refresh were still taken away when the request after that is late; the new test asserted just that | fixed, red first: steps count as shown when the last drawing succeeded. The test now lets the refresh fail to draw too, and another holds the case where it succeeds |
| D2, D5, D6 | The CHANGELOG lacks conditions that pages and guide have: steps from before the end, the second first request, `Enter` for ended runs only | fixed |
| D3 | The sentence on a mistyped login says too much (most do not start) and misses the form with `/` | fixed: the conditions of J6 as T-0054 and the close-out ran them |
| D4 | An IP address stands beside `https://` as if it were as safe | fixed: not encrypted, trusted networks only |
| D7, D8, D9 | A count, a file with a broken character, unwrapped lines | fixed |

**Second review,** another fresh `harness-reviewer` on `53a1747..5060d65`: the code and the tests are right; no P0, no P1, 3 P2, all about sentences.

| ID | Finding | Disposition |
|---|---|---|
| N1 | The mistyped login that sends the token away stands under what this version fixed | fixed: it is among the known issues now |
| N2 | "Steps that came after the end": what counts is when they were asked for | fixed in four places |
| N3 | The sentence on the mistyped login does not say `http://`, the only form that was run | fixed |

**Third review,** a fresh `harness-reviewer` on the sentences of N1 to N3: 2 low findings. The user is told the count.

| ID | Finding | Disposition |
|---|---|---|
| R1 | "After the run had ended" means: when the list already said so. Between the end and the next refresh it is not so | dropped: at most one refresh long, and the screen says what happened. The guide has the exact condition for code (A4) |
| R2 | The Chinese sentence on the proxy sounds more certain than the English one | fixed with the reviewer's words; not reviewed again |

## Checks of the pull request

At `e447675`: the coordinating session with several verifiers (its record is not in the repository), and a reviewer of another model (Codex, started by that session). The behaviour held: random sequences of events against a model of the plan without a difference, and real servers. What they found:

| ID | Finding | Disposition |
|---|---|---|
| P1 | `mutations.py` crashed at the head: the last fix had changed a line that it looks for, and it was not run again. One mutation, once repaired, survived, and one failed for another reason than it names. So "23 mutations caught" in the ticket and the pull request was not true of the head | fixed: repaired, 10 added, run on the last commit that touches `cantus/`; the numbers are corrected |
| P2 | A client of one's own that hands over steps together with an error: they counted as shown, and `HTTP 500` stayed | fixed, red first. The built-in client never does that |
| P3 | After a text that failed to draw, the next refresh drew "not asked again" while it asked | fixed, red first |
| P4 | The private action could hide an `action_ask_again()` of a subclass | fixed, red first: another name |
| P5 | Cases without a test: steps that come after the end but were asked for before it; steps, `500`, late; `Enter` while paused, and while only the list is missing; a body that is no object; the header of steps that stay; a row that says `running` again | fixed: a test and a mutation for each. The code was right |
| P6 | `watched.py` did not look at the status of an answer; `slow_tool.py` did not check that the Tool ran | fixed, and run again |
| P7 | The mistyped login stands in the paragraph on crashes, and not in the guide | fixed: an item of its own in both token warnings and in the guide; what a report can hold is a list |
| P8 | The guide on `Enter`, on steps that stay, and on the token in the variables of a report | fixed |
| P9 | The cost of the first requests is too low for a busy machine | fixed: ranges, in the ticket |
| P10 | Records of the close-out that read as if T-0057 were the last ticket, or J13 open | fixed |
| P11 | The comparison of merged pull requests and tickets belongs to the closing, after the landing | the coordinating session makes it at the landing; "The closing" says so |
| P12 | The exemption from stages 2 and 3 was never put to the user | asked with the merge; in the ticket |
| P13 | S-9 of the security review: "`Enter` sends no request" is too strong | corrected there |

**Review of these corrections,** a fresh `harness-reviewer` on `e447675..3d1028b`: no P0, no P1, 10 P2. The code is right.

| ID | Finding | Disposition |
|---|---|---|
| E1 | The sentence in bold on the zh-tw page shows its asterisks, because no space follows | fixed, with a clearer wording |
| E2 | A failed answer without a status, with steps: the pane shows them, and the test said it does not | the behaviour stays: an answer that failed never counts. Test, plan and docstring say that now. Only a client of one's own can do it |
| E3 | The guide on `show_run()`: "such steps" points at the wrong ones | fixed |
| E4, E7, E8 | A count, a reference, "without a pause" | fixed |
| E5, E6 | Replace the password too; "these lines" is unclear now | fixed on both pages, and in the guide |
| E9 | No source for the upper ends of the cost | fixed: the ticket names whose readings they are |
| E10 | `slow_tool.py` leaves its terminal when the Tool fails | fixed |

The corrected sentences of E1, E3, E5 and E6 and the test of E2 were read by one more fresh reviewer: no finding. After that only the test that finds a page's sentence by its first words was brought up to date.
