# T-0032: challenger (stage 4) and stage 6, findings and dispositions

Reviewed: `eae5d77` against `origin/main` `7246102`, 2026-12-29. One `harness-challenger`, one
`harness-reviewer` for the Spec axis and then the Standards axis. The reviewer had no shell; what needed
a run was run by the main session. Every id of decision 4 was found once. No high finding.

"Fixed" means in the commit that adds this file. All changes are in ticket files under `.proj.*`, so no
delta review is due (`workflow.md`, "Fixes after stage 6 or 7").

## Challenger

| Objection | Answer |
|---|---|
| O1: T-0092 is `blocked_by` T-0081, whose file is not on `main` | Fixed. Run: `test_tickets_follow_adr_0005_0006_and_0012` failed. The order is now in the text |
| O2: the reason for dropping SEC-T0017-3 contradicts the chain analysis | Fixed: deferred to `0004-async-surfaces` |
| O3, O15: F-01 is medium, its places were incomplete, most can be fixed now | Fixed: all of it goes to T-0091, nothing waits for epic 0003 |
| O4: T-0091 point 1 missed places with the same claim | Fixed; the acceptance criterion now asks for siblings |
| O5: "it can" run an agent on MLX is not shown | Fixed: no function calling needed, the JSON shape has to be tried |
| O6: overlap with T-0033, whose criteria know no "moved" | Fixed in T-0092's text; T-0033 names the departure in its Comments |
| O7: point 11 reversed T-0020's decision D1 | Fixed: the point is gone |
| O8: three reasons were inaccurate | Fixed |
| O9: SEC-T0014-2 fell between the lists | Fixed: one sentence in T-0091, one line in T-0032 |
| O10: S-14 and S-15 answered by half | Fixed: the accepted risk is named |
| O11: `delete` tells the model something untrue | Fixed: part of the open question that T-0091 records |
| O12: merge T-0092 into T-0033 | Set aside: the coordinating session told T-0033 not to touch the install pages |
| O13: T-0092 need not wait for T-0072 | Accepted |
| O14: the MCP examples do not work and the page does not say so | Accepted. Run with 0.7.2 from PyPI and `mcp` 1.30.0: both directions fail. T-0091, point 10 |

O12 is the only objection set aside.

## Reviewer

| Finding | Severity | Disposition |
|---|---|---|
| M1: siblings of the Anthropic claim missing | medium | fixed (as O4) |
| M2: siblings of "can delete" missing; a test asserts the quoted text | medium | fixed: T-0091, points 1 and 8 |
| M3: overlap with T-0033 | medium | fixed (as O6); the D1 lines left T-0091 |
| M4: T-0081 not in this checkout; are the ids free? | medium | fixed (as O1). No branch holds a ticket T-0091 or T-0092 |
| L1: F-01's places incomplete | low | fixed |
| L2: F-01's deferral is recorded nowhere epic 0003 looks | low | gone: not deferred any more |
| L3: S-14 and S-10 answered by half | low | fixed |
| L4: SEC-T0017-3 answered in part | low | fixed (as O2) |
| L5: old line numbers read like lines of the ticket files | low | fixed |
| L6: ADR-0015 plans native function calling for agents later | low | dropped: true for the shipped versions; the epic that changes it updates the page |
| L7: `generate` does pass keyword arguments on | low | fixed: the text cites the agent's call |
| L8: this record was missing | low | fixed |
| L9: T-0091's title did not fit point 1 | low | fixed |
