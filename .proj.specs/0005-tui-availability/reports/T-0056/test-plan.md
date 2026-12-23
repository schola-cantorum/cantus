# T-0056 test plan

Ticket: `.proj.tickets/0005-tui-availability/T-0056-bounded-lists-and-text.md`.

**On 2026-12-23 the user approved the four limits, and the departures from the spec as far as they had been named to them** (「核准 50,000」, as the answer to 「T-0056 的顯示上限與偏離
spec 的清單，要核准嗎？」). Named were: the four numbers; that the 1 s holds with little room, with 0.92 s and the figures for a busy machine; and three groups of departures: tables that stop
before 1000 rows, 550 and 569 lines, a hidden run that cannot be selected; with a link to this plan. **Every other row of the table of departures was not named to them,** and
some came later: AC-15, D5 and M7 with the third challenge, TR-36 and the rows on the header with the outside check of pull request 102. They were asked once more, see below.

**Later that day the user confirmed the number and moved the 1 s after `r` to T-0049**, knowing the figures of "The 1 s" below. Asked: 「上限維持 50,000，「1 秒」改由 T-0049 達成，可以嗎？」 Answer: 「可以，維持 50,000」. 

**Then they approved the other departures too,** 「核准其餘偏離」, as the answer to 「T-0056 其餘與 spec 不同的地方，也核准嗎？」. Named to them this time, in a table: values cut at 500, 80 and 24 characters; argument names up to 500
and paths up to 50,000 together; the first 1000 lines or 50,000 characters, whichever comes first; the cursor that goes to the first row; `· long text cut`; the border and notice of
Permissions; the 50,000 on the page. **With the three groups named before, every row of the table of departures is approved.**

The rest of this plan was adopted that day by the session under the user's delegation (「授權一路做到 v0.7.1 結束 中間所有都可以自己做」). The epic ships after 0.7.1, so whether the delegation
reaches this ticket is an open question to the user as well. The code was written before the approval. Merging needs an approval of its own.

Three `harness-challenger` gates (`claude-opus-5-6`, all conditional; the objections are answered at the end) saw 200,000, 100,000 and these final
numbers. The third reported after the user's approval and recommends the same limit. One reviewer and one attacker have checked them (`stage6.md`).

Seams, all confirmed at `/to-spec`: the pane widgets and `CantusTUI` through Textual's pilot with an injected client; the
exported format helpers; the TUI page; the installed command in a terminal (stage 8). New tests are in
`tests/tui/test_bounds.py`.

## The limits (R2-4)

All count characters **as shown**, so after escaping. A cut never falls inside an escape, and `…` follows it.

| Limit | Applies to | Reason |
|---|---|---|
| **50,000** for one pane (600 more in Permissions and the Inspector, see below) | every table, Dataflow, Inspector, and `gated_routes` in Permissions. Whole rows, lines or routes in order while they fit; from the first that does not fit on, they are hidden and counted | speed: this is the limit R2-4 asks for |
| **500** for one value | a table cell, a field of a step, a node's label and kind, one route, `auth_mode` in Permissions; the argument names of a Tool, by whole names | speed: a step sideways in a table takes time by the square of a cell's length. One number for every value, so that there is one rule to know |
| **80** | the two values of a dataflow edge line (the spec's own number), and `source` and `status` in the Inspector's header | a long value could be repeated on 1000 lines; the trace below the header stays in view, also when the text is wide |
| **24** | the version, `auth_mode` and the queue depth in Health | Health has five lines of 48 columns on a terminal of 80×24. Layout, not speed |

What counts to the 50,000: the cells; the lines and the breaks between them; not the line `… N more not shown`, nor the lines above a trace or the
routes, so that the Inspector and Permissions can hold up to 600 more.

**How the numbers came about.** 200,000, then 100,000 were proposed, each on a worst case that was not the worst. The reviews, the second challenge and
new measurements each found a slower one: tables with text that is not all ASCII, values that all differ (the library remembers the width of
a text it has seen), all panes full at once, marks without a width. Of the three numbers tried, 50,000 is the only one with which
**an automatic refresh** stayed below 1 s against all of them on a quiet Apple M1 ("quiet" is defined below). **After `r` it does not hold,** see "The 1 s" below.

**Measured** on an Apple M1, processor time of the event loop, in seconds: the longest time without a chance for a key, and the sum of these times in
one poll, which a key pressed at its start can wait (`measure/measure.py` and its three outputs, measured again on 2026-12-23, each once and begun at a load below 2.5; Textual 8.2.8, Rich 15.0.0).
The first five rows fill the limit of their column with characters that differ and are two columns wide; 0.7.1 got the answer made for 50,000:

| Answer, each body at most 1 MiB | 0.7.1 | limit 100,000 | **50,000** |
|---|---|---|---|
| panes full, on Permissions | 0.25, sum 0.68 | 0.44, sum 1.09 | **0.26, sum 0.69** |
| panes full, on Dataflow | 0.24, sum 0.58 | 0.33, sum 0.91 | **0.26, sum 0.58** |
| panes full, on the Inspector, 80×24 | 0.26, sum 0.55 | 0.37, sum 1.11 | **0.23, sum 0.52** |
| the same with the cursor of Sessions on another row | 0.26, sum 0.58 | 0.69, sum 1.09 | **0.25, sum 0.54** |
| the same in short words, 30×10 | 0.24, sum 0.59 | 0.58, sum **1.44** | **0.24, sum 0.60** |
| every pane full of U+007F | 0.39, sum 1.03 | 0.14, sum 0.28 | **0.09, sum 0.17** |
| a trace of 270,000 distinct characters | 1.01, sum 2.04 | 0.34, sum 0.69 | **0.19, sum 0.37** |
| one cell of 900,000 × U+007F | 0.64, sum 1.57 | 0.02 | **0.01** |
| `auth_mode` of 1,000,000 × U+007F | 1.08, sum 2.54 | 0.01 | **0.00** |
| `gated_routes` of 200,000 × U+007F | 0.16, sum 0.34 | 0.09, sum 0.13 | **0.06, sum 0.12** |
| the slowest step sideways in a table past marks without a width | 4.64 | 0.29 | **0.29** |

In 1 MiB there is room for about 255,000 such characters, so with a limit of 100,000 not every pane is full. The first five rows are no faster than
0.7.1 for 50,000, because their answers just fill that limit: they show what the limit itself lets through.

**The slowest known** came from the agent that attacked the final code: tables of many short cells, the other panes in words of three characters, the
cursor on another row, 30×10. Measured six times each (`measure/slowest.txt`), while other work ran on the machine; the least of six is nearest to an idle one:

| One refresh, sum of the standstills | least | all six |
|---|---|---|
| 0.7.1 | 1.35 | 1.35 to 2.13 |
| limit 100,000 | 1.96 | 1.96 to 3.85 (body of 1.2 MiB) |
| **50,000** | **0.91** | 0.91 to 1.84 |
| 50,000 with Rich 14.2.0 | 0.84 | 0.84 to 1.26 |

Once more on the quiet machine, one run each: 0.7.1 1.13, limit 100,000 1.36, **50,000 0.69**.

**The 1 s.** The outside check of pull request 102 found a slower answer and a slower order of keys (`measure/refresh-key.txt`): `r`, and a digit 20 ms later, in a terminal of 140×40.

Measured since then with `measure/keys.py` in this branch, whose docstring says what a **quiet** machine is (a load below 2.5 at the start, and a fixed loop of 0.08 s that takes less than 0.1 s, before and after);
Apple M1, 20 presses of `3` each, output in `measure/keys.txt`:

| `3` pressed | 140×40: least / median / most | over 1 s | 80×24 | over 1 s | quiet |
|---|---|---|---|---|---|
| during an automatic refresh | 0.64 / 0.68 / 0.75 | **0 of 20** | 0.63 / 0.68 / 0.76 | **0 of 20** | yes, both |
| **20 ms after `r`** | 0.74 / 1.09 / 1.20 | **19 of 20** | 0.71 / 1.11 / 1.31 | **19 of 20** | 80×24 yes; 140×40 not at its end (0.108 s) |

On a machine with other work (outside checks, their own scripts): during an automatic refresh 0 of 20 over 1 s at a load of about 5, and 10 of 22, 13 of 22 and 1 of 22 at loads of 4 to 6.5; after `r` 20 of 25, and 20 of 20 at both sizes.

**So this ticket does not keep M4's 1 s after `r`.** Three causes, all in 0.7.1 too: a refresh asks for the trace three times when the cursor is not on the first row (T-0049, T-0055); `r` waits for
the whole refresh inside the app's message queue, so every later key waits too, while the timer's refresh lets keys in between (T-0049); and entries that are hidden are still parsed and
walked, about 0.2 s. With `r` in a worker, one changed line as an experiment, no key of the same answer took over 1 s, on the same busy machine (`measure/refresh-key.txt`). That is T-0049's subject, with its cancelling and
its order of answers, so it is not done here; T-0049 gets this answer as a test. A lower limit would hide more and leave that wait in place.

For an automatic refresh the 1 s held in these 40 presses on a quiet M1, at both sizes; on a busy one it often does not. The least of the longest standstills was 0.43 on the busy machine, and 0.30 on the quiet one. A third of the sum is that a refresh asks for the trace
three times when the cursor is not on the first row, as in 0.7.1; T-0049 and T-0055 end that. In a terminal of 140×40 the slowest key took 0.49 s for this
answer, against 0.97 s in 0.7.1, and 0.50 s on the Permissions tab (stage 8). Five more runs of
that tab (`stage8/repeated.txt`) gave 0.41, 0.43, 0.43, 0.90 and 1.02 s: **the run of 1.02 s failed**, while other work began on the machine. 0.7.1 took 0.47 to 0.78 s there, so on that
tab this ticket makes nothing faster; it does for the answers that 0.7.1 is slow with. The promise "any answer of up to 1 MiB" also needs the size limit of T-0053.

**What a user can lose.** Classroom use, tens of Tools and runs of tens of steps, stays whole. Hidden are: Tools after about 100 whose descriptions all have
500 characters; steps
after about 617 when a line has 80 characters, as those of the harness's own runs do, and after about 413 with 120. `cantus serve` itself sends no more than 100
runs, so its Sessions are always whole. Cut are: a description over 500 characters (cantus takes the first paragraph of the
docstring, but MCP and LangChain adapters pass on what they get) and argument names past about 40. A run that is hidden cannot be selected, so its
steps cannot be seen. Nothing in the TUI shows the rest; the page says how to save the server's own answers to a file. When a pane both hides and cuts, its title tells the number only.

## Where this departs from the frozen spec

R2-4 is the user's exception to AC-12's "no other value is shortened" and to E9. The limits go further than that sentence, so the places are listed for
the user to approve, by the criteria and rows of the matrix; the spec's contract surface, items 6, 9 and 10, says the same things again:

| Spec | It says | Now |
|---|---|---|
| **AC-11, TR-44**, table of 2.3, user story 4 | the first min(n, 1000) items; N = n − 1000 | fewer when the rows have more than 50 characters on average; N counts every item not drawn. The spec's own `wide` data (1000 rows of 400) shows 120 Sessions |
| **TR-46** | the cursor stops at the 1000th session | at the last one drawn |
| **TR-36**, AC-09 | the cursor stays on its row while the row has the same id | not when longer text, of the rows before it or its own, puts it past the last one drawn: the cursor goes to the first row, although ids and order are the same |
| TR-37, TR-38 (AC-09, AC-10) | the selected run is given up when it is past the 1000th row | also when it is past the last one drawn |
| Title notice (section 1, AC-11) | `· N hidden` in five panes | also `· long text cut`; Permissions can have both, Health the second |
| Table of 2.3 | borders for Tools, Dataflow, Inspector | for Permissions too |
| TR-45 | the plain title within the row limit | also within 50,000 characters, and no value cut |
| TR-49, TR-50, table of 2.3 | the first 1000 lines, each in full | the first 1000 or 50,000 characters; each value at most 500 |
| **TR-78** | 1000 lines, less than 1.1 million characters | case one (a label of 900,000 and 999 edges to it): 550 lines, the node's own line cut at 500; case two (500 nodes with one id): 569 lines. Far below 1.1 million |
| TR-51 | 1001 lines, `1000000 more` | the same for its data; fewer lines with long labels |
| last sentence of 2.3, TR-52, E9, AC-12 | every other value in full, many argument names and many `gated_routes` too | a value at most 500; argument names up to 500 together; routes up to 50,000 together, the rest counted |
| TR-21, TR-31, TR-39, TR-41, TR-42, TR-76, AC-06, AC-09, AC-10 | the Inspector's header with the run's source and status | each cut at 80 |
| Out of Scope, "a length limit for a value that is drawn once" | none | 500, and 80 and 24 for the layout |
| AC-15 (TR-58, TR-59) | the page states 1000 rows per table, 1000 lines, and that Tools shows the first 1000 | it states 50,000 characters too |
| `requirement.md` D5, M7 | 1000 entries for each list | fewer when the text is long |
| AC-05, TR-19 | Health's texts with the server's version, mode and queue depth | each cut at 24 |

## The notice

`{title} · N hidden` when rows, lines or routes are left out; else `{title} · long text cut` when a value of this pane was cut (`…` shows where) or argument names were left out; else
`{title}`. `{title}` is the pane's class attribute `BORDER_TITLE`. Not reported as cut: the short run id, which is a prefix by design, and
a refusal's reason, which the client has cut at 120 since 0.7.1. Both notices fit the 26 columns of Sessions on 80×24.

| # | Kind | Test intent | Acceptance criterion | Boundary conditions |
|---|---|---|---|---|
| 1 | R | Sessions, Tools and Queue draw the first min(n, 1000) items in order while the text fits (row 18); the title says how many are hidden | AC-11; TR-44 | 999, 1000, 1001, 500,000 items |
| 2 | G | The cursor of Sessions stops at the 1000th row; the selected run is looked for among the drawn rows only | AC-11; TR-46 | last row; selected run at 1001 after a refresh. Mutation: keep the whole list as the rows |
| 3 | G | Items that are no objects count as items | AC-11; TR-47 | among the first 1000, and after. Mutation: count the objects only |
| 4 | G | Health's counts and the `active` mark use the whole list | AC-11; TR-48 | a running session at 1001. Mutation: count the drawn rows |
| 5 | R | The plain title comes back when the reason is gone | AC-11, AC-12; TR-45, C2-3 | within the limit, not a list, an update that raises, an empty graph, no selection; all seven panes |
| 6 | R | The notice is on the drawn screen without scrolling, and so is a pane's border in another app | AC-11, AC-12; TR-77, R2-8 | `· 1 hidden`, `· 499000 hidden`, `· long text cut`, on 140×40 and 80×24; all seven panes where they can have one |
| 7 | G | A failed refresh leaves the notices | AC-05 (half); TR-20 | Mutation: clear the titles on a failed refresh |
| 8 | R | `format_replay` gives at most 1000 lines and then `… N more not shown` | AC-12; TR-49 | 0, 1000, 1001 steps |
| 9 | R | `format_dataflow` counts node and edge lines together | AC-12; TR-50 | 1000, 1001, a node whose edges cross the limit |
| 10 | R | 1000 nodes with one id and 1000 edges: 1001 lines, `… 1000000 more not shown`, under 1 s | AC-12; TR-51 | speed row |
| 11 | R | Repeated values stay small: under 50,000 characters, and the notice counts the rest of the 1000 lines | AC-12; TR-78 | a label of 900,000 with 999 edges; 500 nodes sharing an id, one edge whose label and unknown target have 900,000 |
| 12 | R | The two values of an edge line are cut at 80 characters | AC-12; TR-79 | 79, 80, 81; an escape at the cut; a target without a label, one that is no node |
| 13 | R | Ids that collide do not slow it down | AC-12; TR-80, C2-2 | 32,000 nodes; 30,000 edges by `source`; 30,000 edges by `target`, with nodes of those ids; under 1 s; speed row |
| 14 | G | The ids `1` and `"1"` stay apart | AC-12; TR-80 | Mutation: key by the text alone |
| 15 | G | Nothing of a hidden entry is built | AC-12; TR-81 | entries after the last drawn one that raise when their text is read. Mutation: build all, then cut. And 500,000 zeros as steps, nodes, edges under 1 s |
| 16 | R | Every value is cut at 500 characters as shown | R2-4; TR-52 as read above | 500, 501; `x` followed by U+007F, so that the limit falls inside an escape; every column of the tables, numbers included; a step's fields; a node's label and kind; a route |
| 17 | R | Argument names are cut by whole names | R2-4 | names that fill 500 exactly, and one more |
| 18 | R | A pane stops at 50,000 characters; helper and title give the same N | R2-4 | lines that fill it exactly, and one more; a long line that does not fit followed by short ones, which are hidden too; the three tables, Dataflow, Inspector, routes |
| 19 | R | Long values in Health, Permissions and the Inspector's header push nothing out of view | R2-4 | each of 5,000 characters, the depth of 4,000 digits; with 100,000 runs on 80×24 the last line is drawn |
| 20 | R | One poll hands Textual a bounded amount of text | M4 | one body per pane of 1 MiB of U+007F: at most 50,000 characters in a pane, 600 more for the lines above them, and 501 in a cell, 504 with `, …`. Counts, so it does not depend on the machine |
| 21 | R | Both pages quote the two notices and state the limits | AC-15; TR-58, TR-59 | 1000 rows or lines, 50,000, 500, 80 and 24 characters, what `…` means, `p` to read a long list, Tools shows the first 1000 |
| 24 | G | A run that only the text limit hides is given up; a number goes before a cut; a cut in the Inspector's header is told; marks count to the limits of a value and of a pane, zero-width characters to that of a value | the outside check of pull request 102 | 200 runs whose texts grow; 600 marks on one letter. Mutations in `mutations.txt` |
| 22 | P | Prose of the pages, docstrings, contract list | AC-15 | the promise of "full, untruncated summaries" is gone everywhere |

**Speed rows** (10, 13, 15): the best of three runs in a separate interpreter, because the suite always measures coverage.

Existing assertions that change: `test_format_replay_renders_steps_in_order_untruncated` keeps its 108 characters under a new name; the text that
`test_clicking_a_pane_does_not_run_an_action_a_server_wrote` clicks on is three characters shorter, so that Health shows it whole.

## Design

- `_text.py` gets one helper that escapes and cuts in one pass and returns whether it cut. `escape` stays as it is.
- `BORDER_TITLE` and `DEFAULT_CSS` on the pane classes; `CantusTUI.CSS` keeps only sizes.
- The dataflow index is keyed by a string and whether the id was a string, never by the server's integer.
- N comes from lengths; what is hidden is not built.

## Stage 8

On the ticket build, with the harness of T-0051: `control`, `tiny`, `product`, `label`, `collide`, `wide`, `wide-inspector`, `wide-cell`, and four
new ones: `wide-cell-del` (one cell of 900 kB of U+007F), `wide-text` (every pane full, on the Inspector) and
`wide-permissions` (the same data on its slowest tab), and `many-cells`, the slowest answer known. A press over 1 s fails; one over 0.8 s is reported to the user as too little room.

## Not covered

Scrolling these panes by key (out of scope in the spec). Slower machines get no promise; the table above says how the
numbers scale. The limits count characters, not columns: in Health a version and
an `auth_mode` of 24 wide characters push the last value out of view; Permissions shows it. A refusal's reason can do the same, as in 0.7.1. A node's label can imitate the
line `… N more not shown`, but not the title. Terminals that draw stacked marks over the border.
Other versions of Rich, whose code sets the speed. Arrow keys held down in a table. Slower machines: one half as fast needs about 2 s for the slowest known answer, by calculation.
An edge whose source is no node is not drawn and not counted, as in 0.7.1.

## The first challenge: objections

| # | Objection | Answer |
|---|---|---|
| O-1 | 2,000 for `gated_routes` would hide routes an honest server has | Taken: whole routes up to 100,000, and the hidden ones are counted |
| O-2 | `auth_mode` and `gated_routes` not measured; scripts not kept | Taken: `auth_mode` measured; both are in rows 18 to 20; `measure/` |
| O-3 | 120 is a third number for the user | Taken: replaced by the spec's 80 and by 24, all numbers in the table and the pull request |
| O-4 | Tables have no limit for their sum | First only said openly; measurements proved the objection right, and tables have the limit now |
| O-5, O-6, O-7 | Combinations, distinct characters, other shapes | Measured; they lowered the limit to 100,000, though that worst case was not the worst |
| O-8 | Reasons against the other numbers | Rewritten from the measurements |
| O-9 | 120 does not keep Health's lines in view; the depth is unbounded | Taken: 24, the depth included; row 19 |
| O-10, O-11 | When "cut" shows; what `…` means | Taken: defined above; row 21 |
| O-12, O-13, O-16, O-17 | Rows for seven panes, killer boundaries, collisions by target, smaller data | Taken in rows 5, 6, 13, 16, 18 |
| O-14 | A 3 s guard passes on the baseline | Taken: row 20 counts characters |
| O-15 | Rows that are green on the baseline are G | Taken: 2, 3, 7, 14, 15 with their mutations |
| O-18 | Best of three without coverage for all speed rows; prose is P | Taken |
| O-19 | How TR-49, 50, 52 and 2.3 are read | Taken: its own section |
| O-20 | A stage-8 scenario for the text panes | Taken: `wide-text` |
| O-21 | Items for the contract list | Taken; the list is in the ticket's Comments |

## The second challenge: objections

On `014d1f4`, whose limits were 100,000 for a pane, 500, 80 (also `auth_mode` in Permissions), 24, and a rule that showed the marks after the fourth
on one letter as codes. Verdict: conditional.

| Objection | Answer |
|---|---|
| O-1 the "worst known" repeated one text, whose width the library remembers | **Right.** Measured with values that all differ, in as many panes as 1 MiB fills: up to 0.83, sum 1.56. The limit is 50,000 now, and stage 8 uses that data |
| O-2 only the longest standstill was shown, not the sum | Taken: both are in the table |
| O-3 AC-11, TR-44, TR-46 and the table of 2.3 changed without being named | Taken: the table of departures |
| O-4 "50,000 breaks TR-78" is no reason, as the other rows gave way too | Taken: TR-78 is a departure now |
| O-5 the rule for marks was not shown to be needed | **Right.** With 500 a value, a step sideways takes at most 0.29 s without it. The rule is gone, and with it a gap that the delta review found and the risk of spoiling honest text |
| O-6 80 for `auth_mode` in Permissions is not needed | **Right**, gone |
| O-7 500 has no reason in panes of lines | Kept, and said: one rule for every value |
| O-8 number of limits, sources of figures, versions | Taken |
| It suggested to let Textual shorten the lines of Health | Not taken: the title could not say that something was cut |

## The third challenge: the final limits, and the alternatives

Verdict: conditional; it recommends A. The user had approved A before the report came; nothing in it speaks against that choice.

| Alternative | Gains | Costs |
|---|---|---|
| **A: 50,000 for every pane** (built, approved) | measured and verified; a limit is easier to raise later than to lower | about 617 of 1000 steps with lines of 80 characters; TR-78 shows 550 and 569 lines |
| B: 100,000, and a promise weaker than 1 s | TR-78 whole; 1000 steps with lines up to 99 characters | the user would have to give up the 1 s of M4: over 1.5 s on an M1, about 3 s on a machine half as fast |
| C: 100,000 for Dataflow and the Inspector, 50,000 for tables | long traces whole | never measured; the trace is drawn three times when the cursor is not on the first row, until T-0049 and T-0055 |
| D: text that is not all ASCII counts for more | English traces of 1000 steps whole | one more rule to explain; never measured; a single such character, and `…` itself, makes a whole value slow |
| E: no drawing when nothing changed | the most for daily use on slow laptops | no help against an answer that changes every time, so no substitute for a limit |

| Objection | Answer |
|---|---|
| "with room" is too much for 0.92 s | taken: reworded |
| the slowest shape is neither in `measure.py` nor in stage 8 | taken: "many cells and words", and the scenario `many-cells` |
| the first five rows of the table do not compare 0.7.1 and 100,000 on one answer | said above the table |
| Rich 14.2 was not measured | measured: `measure/rich-14.2.txt`; no slower than 15.0.0 |
| departures from AC-15 and from D5 and M7 of the requirement | taken |
| the cost in steps is not concrete | taken; `cantus serve` records two steps for a run today, so only other servers reach the limit |
| the step sideways was measured by setting the position, not with keys held down | in "Not covered" |
