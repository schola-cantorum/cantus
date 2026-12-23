# T-0056 test plan

Ticket: `.proj.tickets/0005-tui-availability/T-0056-bounded-lists-and-text.md`.

**Adopted on 2026-12-23 by the session under the user's delegation** (「授權一路做到 v0.7.1 結束 中間所有都可以自己做」), after the
`harness-challenger` gate (`claude-opus-5-6`, verdict: conditional; its objections are answered at the end).
**The user has not read this plan.** The ticket sends the number of R2-4 to the user: the pull request puts the four
numbers below in front of them, and merging it is their decision.

Seams, all confirmed at `/to-spec`: the pane widgets and `CantusTUI` through Textual's pilot with an injected client; the
exported format helpers; the TUI page; the installed command in a terminal (stage 8). New tests are in
`tests/tui/test_bounds.py`.

## The numbers of R2-4

All count characters **as shown**, so after escaping. A cut never falls inside an escape, and `…` follows it.

| Limit | Applies to | Chosen for |
|---|---|---|
| **100,000** for one text pane | Dataflow, Inspector, and `gated_routes` in Permissions. Whole lines (or routes) in order while they fit; from the first that does not fit on, they are hidden and counted | speed, measured |
| **2,000** for one value | a table cell, a field of a step, a node's label and kind, one route; the argument names of a Tool, by whole names | readability; it also ends the cost of one very wide cell |
| **80** for a value in a fixed line | `source` and `status` in the Inspector's header, `auth_mode` in Permissions; the spec already has 80 for the two values of an edge line | the lines below stay in view |
| **32** for a value in Health | `cantus_version`, `auth_mode`, the queue depth | Health has five lines of 48 columns on a terminal of 80×24 |

What counts to the 100,000: the lines and the breaks between them; not the line `… N more not shown`, nor the
Inspector's header. 100,000 is also the least round number that keeps the spec's own worst case TR-78 whole (1000 lines,
about 91,000 characters).

**Measured** on the baseline, Apple M1, longest time the event loop stood still in one poll (`measure/baseline.txt`; the scripts are
beside it):

| What one poll drew | 140×40 | 80×24 |
|---|---|---|
| trace of 200,000 distinct Chinese characters; with both tables full of U+007F | 0.77 s; **1.06 s** | |
| trace of 100,000 distinct Chinese characters; with both tables full of U+007F | 0.45 s; 0.73 s | 0.73 s with tables |
| trace of 50,000 distinct Chinese characters, with both tables full of U+007F | 0.43 s | |
| trace of 100,000: `x`; U+007F; joined emoji | 0.08; 0.08; 0.21 s | 0.49 s emoji with tables |
| both tables full of U+007F, 4,000,000 characters as shown | 0.36 s | |
| a table with one cell of 200,000 characters: `x`; Chinese | 0.25 s; 0.53 s | |
| a text pane of 4,000,000 characters (U+007F) | 1.15 s; `auth_mode` 1.67 s | |

200,000, the first proposal, breaks the 1 s of M4 on this machine. 50,000 would leave more room, but would break TR-78.
Tables get no limit for their sum: 1 MiB cannot make them slower than the row above. This departs from the ticket's
words "for every pane … and for table cells", which are met here by the limit for each cell.

**What a user can lose.** The end of a description or a step's summary over 2,000 characters, argument names past about 150,
and the end of a trace whose lines average more than 100 characters over 1000 steps. The trace of the harness itself has lines of
about 80 characters.

## How the spec is read

R2-4 is the user's exception to AC-12's "no other value is shortened" and to E9. So: TR-49 "each in full", TR-50 "the first 1000 lines
of the 0.7.1 output", TR-52 and the last sentence of traceability 2.3 hold up to the limits above. The `N` in the pane's title and in
the line `… N more not shown` counts everything hidden, whichever limit hid it.

## The notice

`{title} · N hidden` when rows, lines or routes are left out; else `{title} · long text cut` when a value of this pane was cut (`…` shows where); else
`{title}`. `{title}` is the pane's class attribute `BORDER_TITLE`. Not reported as cut: the short run id, which is a prefix by design, and
a refusal's reason, which the client has cut at 120 since 0.7.1. Both notices fit the 26 columns of Sessions on 80×24.

| # | Kind | Test intent | Acceptance criterion | Boundary conditions |
|---|---|---|---|---|
| 1 | R | Sessions, Tools and Queue draw the first min(n, 1000) items in order; the title says how many are hidden | AC-11; TR-44 | 999, 1000, 1001, 500,000 items |
| 2 | G | The cursor of Sessions stops at the 1000th row; the selected run is looked for among the drawn rows only | AC-11; TR-46 | last row; selected run at 1001 after a refresh. Mutation: keep the whole list as the rows |
| 3 | G | Items that are no objects count as items | AC-11; TR-47 | among the first 1000, and after. Mutation: count the objects only |
| 4 | G | Health's counts and the `active` mark use the whole list | AC-11; TR-48 | a running session at 1001. Mutation: count the drawn rows |
| 5 | R | The plain title comes back when the reason is gone | AC-11, AC-12; TR-45, C2-3 | within the limit, not a list, an update that raises, an empty graph, no selection; all seven panes |
| 6 | R | The notice is on the drawn screen without scrolling, and so is a pane's border in another app | AC-11, AC-12; TR-77, R2-8 | `· 1 hidden`, `· 499000 hidden`, `· long text cut`, on 140×40 and 80×24; all seven panes where they can have one |
| 7 | G | A failed refresh leaves the notices | AC-05 (half); TR-20 | Mutation: clear the titles on a failed refresh |
| 8 | R | `format_replay` gives at most 1000 lines and then `… N more not shown` | AC-12; TR-49 | 0, 1000, 1001 steps |
| 9 | R | `format_dataflow` counts node and edge lines together | AC-12; TR-50 | 1000, 1001, a node whose edges cross the limit |
| 10 | R | 1000 nodes with one id and 1000 edges: 1001 lines, `… 1000000 more not shown`, under 1 s | AC-12; TR-51 | speed row |
| 11 | R | Repeated values stay small: 1000 lines, under 100,100 characters | AC-12; TR-78 | a label of 900,000 with 999 edges; 500 nodes sharing an id, one edge whose label and unknown target have 900,000 |
| 12 | R | The two values of an edge line are cut at 80 characters | AC-12; TR-79 | 79, 80, 81; an escape at the cut; a target without a label, one that is no node |
| 13 | R | Ids that collide do not slow it down | AC-12; TR-80, C2-2 | 32,000 nodes; 30,000 edges by `source`; 30,000 edges by `target`, with nodes of those ids; under 1 s; speed row |
| 14 | G | The ids `1` and `"1"` stay apart | AC-12; TR-80 | Mutation: key by the text alone |
| 15 | G | Nothing of a hidden entry is built | AC-12; TR-81 | entries after the last drawn one that raise when their text is read. Mutation: build all, then cut. And 500,000 zeros as steps, nodes, edges under 1 s |
| 16 | R | Every value is cut at 2,000 characters as shown | R2-4; TR-52 as read here | 2000, 2001; `x` followed by U+007F, so that the limit falls inside an escape; every column of the tables; a step's fields; a node's label and kind; a route |
| 17 | R | Argument names are cut by whole names | R2-4 | names that fill 2,000 exactly, and one more |
| 18 | R | A text pane stops at 100,000 characters; helper and title give the same N | R2-4 | lines that fill it exactly, and one more; a long line that does not fit followed by short ones, which are hidden too; routes |
| 19 | R | Long values in Health, Permissions and the Inspector's header push nothing out of view | R2-4 | each of 5,000 characters, the depth of 4,000 digits; on 80×24 the last line is drawn |
| 20 | R | One poll hands Textual a bounded amount of text | M4 | one body per pane of 1 MiB of U+007F: at most 100,200 characters in a text pane and 2,001 in a cell. Counts, so it does not depend on the machine |
| 21 | R | Both pages quote the two notices and state the limits | AC-15; TR-58, TR-59 | 1000 rows or lines, 2,000 and 100,000 characters, what `…` means, `p` to read a long list, Tools shows the first 1000 |
| 22 | P | Prose of the pages, docstrings, contract list | AC-15 | the promise of "full, untruncated summaries" is gone everywhere |

**Speed rows** (10, 13, 15): the best of three runs in a separate interpreter, because the suite always measures coverage.

Existing assertions that change: none; `test_format_replay_renders_steps_in_order_untruncated` keeps its 108 characters, and its name says
what it now shows.

## Design

- `_text.py` gets one helper that escapes and cuts in one pass and returns whether it cut. `escape` stays as it is.
- `BORDER_TITLE` and `DEFAULT_CSS` on the pane classes; `CantusTUI.CSS` keeps only sizes.
- The dataflow index is keyed by a string and whether the id was a string, never by the server's integer.
- N comes from lengths; what is hidden is not built.

## Stage 8

On the ticket build, with the harness of T-0051: `control`, `tiny`, `product`, `label`, `collide`, `wide`, `wide-inspector`, `wide-cell`, and two
new ones: `wide-cell-del` (one cell of 1 MB of U+007F) and `wide-text` (a trace of distinct Chinese characters together with both tables full of
U+007F, the worst combination above). A press over 1 s fails; one over 0.8 s is reported to the user as too little room.

## Not covered

Scrolling these panes by key (out of scope in the spec). Slower machines get no promise; the table above says how the
numbers scale. The two 32 and 80 limits count characters, not columns: in Health a version of 32 wide characters takes two lines.

## The challenger's objections

| # | Objection | Answer |
|---|---|---|
| O-1 | 2,000 for `gated_routes` would hide routes an honest server has | Taken: whole routes up to 100,000, and the hidden ones are counted |
| O-2 | `auth_mode` and `gated_routes` not measured; scripts not kept | Taken: `auth_mode` measured; both are in rows 18 to 20; `measure/` |
| O-3 | 120 is a third number for the user | Taken: replaced by the spec's 80 and by 32, all four in the table and the pull request |
| O-4 | Tables have no limit for their sum | Said openly above |
| O-5, O-6, O-7 | Combinations, distinct characters, other shapes | Measured; they lowered the limit to 100,000 |
| O-8 | Reasons against the other numbers | Rewritten; 2,000 is said to be a judgement |
| O-9 | 120 does not keep Health's lines in view; the depth is unbounded | Taken: 32, the depth included; row 19 |
| O-10, O-11 | When "cut" shows; what `…` means | Taken: defined above; row 21 |
| O-12, O-13, O-16, O-17 | Rows for seven panes, killer boundaries, collisions by target, smaller data | Taken in rows 5, 6, 13, 16, 18 |
| O-14 | A 3 s guard passes on the baseline | Taken: row 20 counts characters |
| O-15 | Rows that are green on the baseline are G | Taken: 2, 3, 7, 14, 15 with their mutations |
| O-18 | Best of three without coverage for all speed rows; prose is P | Taken |
| O-19 | How TR-49, 50, 52 and 2.3 are read | Taken: its own section |
| O-20 | A stage-8 scenario for the text panes | Taken: `wide-text` |
| O-21 | Items for the contract list | Taken; the list is in the ticket's Comments |
