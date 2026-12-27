# T-0071: stage 6

One fresh `harness-reviewer` read the whole diff on both axes: 0 high, 8 medium, 13 low, all taken. It had no shell; the trial of `UV_FIND_LINKS` was not checked by it. The challenger's objections, before the text was written, are in `rules.md`.

| Id | Finding | Disposition |
|---|---|---|
| M1 | "tests and harness included" against "`.proj.*` needs none" | fixed: "code or tests"; a harness under `.proj.*` needs none, as before |
| M2 | the ticket exempted T-0069 and T-0070 against `workflow.md:10-11` | fixed: no exemption |
| M3 | P-12 lost "and Pythons", and its place moved unsaid | fixed, and said in `rules.md` |
| M4 | four adopted points left out for their value, not for a conflict | marked **cut**, question G; the ticket says which criteria are met in part |
| M5 | OQ-025 did not name "smallest change" as open | fixed, question C5 |
| M6 | observation 7 closed by a rule that was there before | fixed: said as it is |
| M7 | "one row" against type x field x boundary | fixed: "rows" |
| M8 | AGENTS.md names `python3` and warns of it | fixed: the command asks for a path |
| L1, L2 | "whoever made it"; round 1 can be the last | fixed |
| L3 | "stays open" against "triaged and resolved" | fixed: triaged for this ticket, recorded in the report |
| L4, L5, L6, L7, L8, L12 | `rules.md`: wrong tickets for F, "nobody does them", entry 10, "the only rule that loosens", the reason of row 11, E missing | fixed |
| L9 | old sentences in OQ-024 and OQ-026 | dated notes added |
| L10, L11, L13 | "the brief", "the records", long lines | fixed |

## Second reading, of `f8da806`

Codex (`gpt-6.3-astra`, read only) and the coordinating session read the whole pull request: 0 P0, 7 P1, 8 P2 from Codex. The coordinating session ruled on them; together they are the second reading.

| Finding | Disposition |
|---|---|
| one reviewer took both axes, and the fixes were not reviewed | another full review: not taken, by the coordinating session's ruling, because this reading is the second. The diff of the corrections below got a fresh reviewer. Shown to the user in the pull request |
| the wheel against a page's own pin; failed and skipped commands are one | fixed |
| the handover rests on a skill that only the user starts | fixed: a written handover, no skill named |
| three bare `python3` | fixed |
| the exception in "Fixes after stage 6 or 7" is not called one | fixed |
| 200 pull requests; assumes GitHub | by date since the epic began. The repository is on GitHub; a local merge is not covered |
| `rules.md` still reads as an exemption of T-0069 and T-0070 | fixed |
| P-1 (b) left out dropped and moved findings | restored |
| Q-1 asks for a rate where a risk has none | fixed: trigger and who is exposed |
| P-6 lost the reason for evidence that stays | restored, within ADR-0018 |
| observation 16 closed for accepted costs only | fixed: a clause in stage 7 |
| "worst input" cannot be verified | fixed: a concrete adverse input |
| Q-2 shuts out a person | fixed |
| C is five questions; P-16 is listed as dropped | fixed |
| B needs an amendment of hard rule 2; G is four decisions | answered by the user, one by one: `rules.md` |

The reviewer of the corrections: 0 high, 3 medium, 8 low, all taken. The mediums: a risk was no longer named to the user (restored); "not covered" went beyond the ruling (removed); P-1 (b) was still narrower than adopted (widened to every disposition about behaviour). The fixes of these change no rule beyond that and were not reviewed again.

**The diff with the user's answers** changes hard rule 2, so a fresh reviewer read it on two points: does a sentence allow more than the limits the user was shown, and do the rules agree. 0 high, 4 medium, 6 low, all taken, each a tightening or a place: who may settle; what happens to a plan with a reserved point; "public interface" is the contract surface;
the challenger under a delegation; later tickets and the end; "of nothing else"; who gave the approval; `language.md`; the prototype's place; a changed cost goes to the user. The fixes were not reviewed again.

Seen on the way, not of this ticket: `docs/site/quickstart-agent.md` begins with `uv pip install cantus-agent` and names no environment. Typed in an empty folder (uv 0.11.21, macOS): "No virtual environment found", status 2. `quickstart-providers.md` is the same: its first command, typed there, ends with status 2, and the page names no environment. The zh-tw mirrors of both have none either (read). Reported to the coordinating session.
