# T-0071: stage 6

One fresh `harness-reviewer` read the whole diff on both axes: 0 high, 8 medium, 13 low, all taken. It had no shell; the trial of `UV_FIND_LINKS` was not checked by it. The fixes were not reviewed again. The challenger's objections, before the text was written, are in `rules.md`.

| Id | Finding | Disposition |
|---|---|---|
| M1 | "tests and harness included" against "`.proj.*` needs none" | fixed: "code or tests"; a harness under `.proj.*` needs none, as before |
| M2 | the ticket exempted T-0069 and T-0070 against `workflow.md:10-11` | fixed: no exemption |
| M3 | P-12 lost "and Pythons", and its place moved unsaid | fixed, and said in `rules.md` |
| M4 | four adopted points left out for their value, not for a conflict | marked **cut**, question G; the ticket says which criteria are met in part |
| M5 | OQ-025 did not name "smallest change" as open | fixed, question C (5) |
| M6 | observation 7 closed by a rule that was there before | fixed: said as it is |
| M7 | "one row" against type x field x boundary | fixed: "rows" |
| M8 | AGENTS.md names `python3` and warns of it | fixed: the command asks for a path |
| L1, L2 | "whoever made it"; round 1 can be the last | fixed |
| L3 | "stays open" against "triaged and resolved" | fixed: triaged for this ticket, recorded in the report |
| L4, L5, L6, L7, L8, L12 | `rules.md`: wrong tickets for F, "nobody does them", entry 10, "the only rule that loosens", the reason of row 11, E missing | fixed |
| L9 | old sentences in OQ-024 and OQ-026 | dated notes added |
| L10, L11, L13 | "the brief", "the records", long lines | fixed |
