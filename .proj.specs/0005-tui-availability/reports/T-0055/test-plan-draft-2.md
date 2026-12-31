# T-0055 test plan (second draft, before any test and any product code)

Ticket: `.proj.tickets/0005-tui-availability/T-0055-inspector-says-loading.md`. Spec: AC-09, AC-10, part of AC-15 (TR-57). Base: `ec8de4c`.

**Who decides.** The user's delegation 「可以，之後也照表」 holds for this session and its coordinating session until epic 0005 is complete; asked on 2026-12-24 with two other questions, the user answered 「三項都照建議」. So the coordinating session settles this plan, with the challenger's report.
The user keeps design choices that users see, every departure from the spec, every merge and every release. **The user has not read this plan.**

The first draft, which the challenger read (`challenger.md`, as returned; only the path of the checkout is replaced), is `test-plan-draft-1.md`. Its objections and the answers are at the end.

Seams, all confirmed at `/to-spec`: `CantusTUI` and its panes through Textual's pilot with an injected client whose answers the test holds and counts (`tests/tui/held.py`); the TUI page; the installed command in a terminal (stage 8). No test calls a private method or reads a private attribute.

"(probe)" marks what the scripts in `probes/` showed on the code of the base, on Python 3.13. Nothing else in "Design" has been run: it comes from reading the code.

## Design

**What the Inspector stands for.** The Sessions pane counts **selections**: how often its cursor has moved to another row, other than by a rebuild. The app keeps a pair: that count and the run id, as they were when it last drew a run. It replaces `_traced_id`. **One comparison decides everything:** when count and id under the cursor equal the pair, it is
the same run, else another one. It is made in `_start_trace`, the only place where a request starts or is cancelled.

| Caller | Same run | Another run |
|---|---|---|
| highlight event | nothing: no request, no drawing, a request in flight goes on | the request in flight is cancelled; header and `(loading…)`; one request |
| Enter, or a click on the cell under the cursor | the content stays; the request in flight is cancelled and one is sent | as above |
| rebuild | the header follows the row, the lines below stay; a request in flight goes on, else one is sent | as above |

- **The count** is made in `SessionsPane.watch_cursor_coordinate`, which Textual calls in the step that moves the cursor. It counts Down, a click and `move_cursor`, once for each other row; not another column, not a rebuild that shifts the rows or drops the run; the same with plain and eager tasks (`probe-moves.txt`).
- So a rebuild that moves the run to another row changes nothing, also when a subclass calls `update_sessions` itself; a move that the app has not heard of yet always shows; and an event for a move that was already dealt with does nothing.
- **An answer is drawn only when count and id still equal the pair.** When they do not, an event is still to come, or a subclass changed the rows, and the next refresh asks. The look at the worker's own cancellation comes first, as today.
- A row without a usable id, and no row, are drawn at once as today, and set the id of the pair to None. So the same run counts as another one when it comes back after an empty list.
- **The app keeps the last answer for that run,** None while it waits. One method draws the run from the pair, the row and that answer: `show_run(id, session, data, problem)`, with `LOADING_TEXT` as `problem` while it waits. A refresh calls it for the same run only when `format_inspector_header` gives another text than what was drawn. Making the text again takes 0.007 s
  (`probe-redraw.txt`). No new method on the Inspector; a subclass that overrides `show_run` sees every drawing.
- **The order is: keep the pair, draw, start the worker.** With eager tasks the answer may be drawn before `run_worker` returns.
- **Where the cursor goes** (`update_sessions`): it stays on its index when the row there has the same id as before, or neither has a usable one; else it goes to the first shown row with the old id; else to the first row. "Shown" is what was drawn (T-0056).
- `LOADING_TEXT = "(loading…)"` in `widgets.py`, in `__all__`.
- From the first pane that a refresh draws to its trace request there is still no `await`. `_run`, `exit` and `on_unmount` are not touched. Nor is `cantus/serve/`.

Not chosen: comparing the row's index instead of the count (the first draft: it needs a rule to forget, drops an answer that is wanted when a subclass rebuilds, and has two departures from the spec); a new `update_header` on the Inspector (the first draft: contract surface, and it goes past a subclass's `show_run`); comparing `event.cursor_row` (an old event names a row of
the table before the rebuild).

## The conflict to expect: a header at once, and no key over 1 s

TR-76 wants the new header at each refresh before the answer, so a refresh can draw the Inspector twice. With the slowest trace known, one drawing takes about 0.17 s and two take 0.35 s (`probe-redraw.txt`, in the pilot, load 4.4: an indication, not a measurement of keys). T-0049's slowest key took 0.91 s on its last wheel and 0.93 s on two earlier ones. **By
that, 1 s is likely to be missed** at that server, whose `status` changes in every answer. At an ordinary `cantus serve` a run has a few steps and nothing changes.

Proposal: before the first slice, a **throwaway prototype** outside the repository and one run of `keys.py`, on a quiet machine. This session was told to write no product code before the answer, so it has not done that. If a key takes over 1 s, the ways out are:

| | What | Cost |
|---|---|---|
| a | the Inspector draws header and lines as two parts, so that a new header does not lay out the lines again | the pane is built differently; to be tried in the same prototype. **Proposed** |
| b | the header waits for the answer when the lines are many | departs from TR-76: the user decides |
| c | 1 s is given up for this server | departs from M4: the user decides |

## Rows

"Held": the client does not answer until told. "At once": after `pilot.pause()`, without the held answer. Texts are compared whole. Ticks by hand; the poll timer never fires. Rows marked E also run with eager tasks on Python 3.12 and later.

| # | Kind | Test intent | Criterion | Boundary conditions and expected result |
|---|---|---|---|---|
| 1 | R, E | The first rows arrive, trace held | AC-10; TR-41 | `run r0 · from-r0 · running`, a blank line, `(loading…)`; one request; the answer replaces it. First row without a usable id: header and `?`, no request (G) |
| 2 | R, E | Another row is selected, trace held | AC-10; TR-39 | r0's trace on the screen, `Down`: at once r1's header and `(loading…)`, nothing of r0's trace; with an answer that comes at once the trace is there in the end, not `(loading…)`; two rows with one id: the second one's `source` and `(loading…)` |
| 3 | R | The title while `(loading…)` stands in | C2-3 | r0 with 1001 steps, so `Inspector · 1 hidden`; then r1, held: `Inspector`. When r1's own header is cut: `Inspector · long text cut` |
| 4 | G | Enter, and a click on the cell under the cursor, keep the content | AC-09, AC-10; TR-32, TR-40 | none in flight; one in flight (cancelled); content a trace, `(loading…)`, `timed out`. One new request, the Inspector tab opens. Mutation: they draw `(loading…)` |
| 5 | G | A refresh that leaves the run under the cursor draws no `(loading…)` | AC-09; TR-33, TR-34, K2-7 | trace shown and held anew; row 0, row 3, a repeated id. The text is read before the answer. Mutation: every rebuild counts as another run |
| 5b | G | An answer to an earlier selection is never drawn, and changes nothing later | AC-09; TR-30, TR-31 | T-0049's tests hold the first half. New: after the late answer to r0 a refresh with r1's trace held leaves r1's trace on the screen. Mutation: the answer is kept before the look at the cancellation |
| 6 | R | The header follows its row at each refresh, before any answer | AC-09; TR-76 | `status`, `source`, both, one that goes missing; none in flight, and one in flight; the lines below are a trace, `(loading…)`, `timed out`, `(no recorded steps for this run)`. The answer is drawn under the newest values (G, in T-0049's tests) |
| 6b | R | The title at the same time | AC-09; TR-76, C2-3 | the trace's `· 1 hidden` stays; a header that becomes too long brings `· long text cut`, and takes it away again |
| 6c | G | Nothing is drawn again when the header is the same | M4 | the drawings are counted in a subclass's `show_run`: one for each refresh, that of the answer. Mutation: drawn at every refresh |
| 7 | R | Another column of the row under the cursor is no selection | AC-09; TR-75, K2-6 | a click, and `move_cursor(column=)`; none in flight, and one in flight, **which goes on**: nothing sent, nothing cancelled, same text, same tab. A click on the table's header: the same (G) |
| 7b | G | Another row is one selection | AC-09; TR-75, C2-13 | a click: the tab stays Dashboard; `move_cursor(row=2)`; `move_cursor(row=2, column=3)`: one request each, r2's header. Mutation: `move_cursor` is ignored |
| 8 | R | The cursor stays on its index | AC-09; TR-36 | the second of two rows with one id; an earlier row with that id appears; the third row without a usable id, before and after, with another such row above |
| 9 | G | The cursor follows the id, without `(loading…)` | AC-09; TR-37 | the row at the index has another id, no usable id, or is gone; the old id is there twice: the first of them. Mutations: stays, goes to the first row, the last one with the id |
| 9b | R | Its header has the values of the new row before any answer | AC-09; TR-37, TR-76 | the run is on another row and its `status` has changed |
| 9c | G | **A request in flight goes on when its run moves to another row, and its answer is drawn** | AC-09; TR-34, TR-37 | by a refresh; by a subclass that calls `update_sessions`; one request in all. Mutation: the row's index in place of the count. An everyday case: a full `cantus serve` drops its oldest run, and every row moves up |
| 10 | R | The run is gone: first row, its header, `(loading…)`, one request; the old one is cancelled | AC-10; TR-38, C2-9 | the id is gone; past the 1000th row; hidden by the text limit (T-0056); the old row had no usable id and the row at its index has one, or its index is gone. The cursor alone is green today in all of these (G). First row without a usable id: `?`, nothing sent |
| 11 | R | The header follows a row without a usable id | AC-09; C2-8 | its `status` changes; row 0 (G), the third row; `?` stays, nothing sent. Mutation: drawn only when the id changes |
| 12 | R | **A server that gives new ids in every refresh and never answers a trace** | AC-10; C1 of T-0049's security review | (a) no trace ever answered; (b) the first one answered. Five refreshes: after each one the header of the first new run and `(loading…)`, nothing of an earlier run, one request open, all others cancelled. Then a selection, and an answer to it is drawn |
| 13 | G | Nothing to ask for | AC-10; TR-42, TR-43, C2-10 | from `(loading…)` as well: list empty, no list, `update_sessions` raises: `(no session selected)`; a row without a usable id: header and `?`. Enter on the row of `?` of a failed pane, on a row that is no object, on one without a usable id: the tab opens, nothing sent, same text. Mutations: `(loading…)` there; Enter does not open the tab |
| 13b | R | The same run comes back | AC-10; TR-41, TR-43 | list empty, or no list, then r0 again, held: `(loading…)`, one request |
| 13c | R | An id that cannot be in a URL | AC-10; TR-42 | header and `(loading…)`, then `?` after the refusal; at the next refresh `?` stays until the answer |
| 14 | R, E | A rebuild between a cursor move and its event | C2-16; TR-38 | the run moved to stays; it is on another row; it is gone and the first row is another run than the one shown before; **it is gone and the first row is the one shown before;** the row moved to has the same id as the row before. Always header, `(loading…)`, the old request cancelled, **one request in all**, sent by the rebuild |
| 14b | R, E | Several moves before the app hears of the first | C2-16; TR-39 | away and back; two rows down: one request in all, for the run under the cursor, its header and `(loading…)`; then its answer. With r0's answer arriving in between: not drawn; never `(loading…)` for ever |
| 15 | G | A trace that a subclass cancelled | C2-4 | `(loading…)` stays until `r`, a tick or Enter, each of which asks; the answer is drawn; also cancelled before it began (E). Mutation: the slot is free only when finished |
| 16 | G | `/introspection` fails | AC-09; TR-35 | after a trace, and with one in flight; one trace request for the run under the cursor, or the same one goes on; header and lines stay. Mutation: `_fetch` returns when it failed |
| 17 | G | An Inspector whose update raises | AC-10 | `show_run` raises for the answer, and for `(loading…)` of another run: `?`; at the next refresh never a header of one run over lines of another; then a good answer is drawn. Mutation: the pair is kept only after the drawing |
| 17b | R | A subclass's Inspector that overrides `show_run` | contract | it gets every drawing: `(loading…)`, the answer, a new header with the same trace |
| 18 | R | `LOADING_TEXT` is exported | ticket, C2-13 | in `widgets.__all__`; it is the text of row 1 |
| 19 | R | The page and its mirror quote `(loading…)` | AC-15; TR-57 | the last line that the Inspector draws while a trace is held stands in both pages |
| 20 | P | The pages say what a reader sees | AC-15 | `(loading…)`: the steps have not come yet; with a server that is slow or has new runs all the time it can stay. The header follows the run. Where the cursor goes when a run is gone. These come with the release after 0.7.1. The sentence on `p` ("could jump back to the top") is read again. No new executable block |
| 21 | stage 8 | New scenario `loading`: the trace of r1 slow, `Down` from r0 | AC-10; ticket | r0's trace is on the screen before the key. Within 3 s of the request for r1: `run r1 ·` and `(loading…)`, **and no `trace-of-r0`**. The harness cannot look for a text that must be missing: a field for it, its verdict, and their tests in `test_harness.py`. On the wheel of `ec8de4c` it has to fail for both reasons, `(loading…)` is not there and `trace-of-r0` is. Python 3.13, and 3.10 (no eager tasks) |
| 22 | stage 8 | `control`, `late-answer`, `real-server`, then all other scenarios but `label` as guards | AC-09, AC-10 | one wheel, that of the last product commit |
| 23 | stage 8 | M4: no key over 1 s | M4 | `keys.py`, `poll` and `r`, 140x40 and 80x24, 20 pairs each: with the prototype before slice 1, if agreed; after row 6; on the last wheel. Status 1 is a finding: stop and report, never repeat; status 2 at most three times |

**Each R row is run on the code just before its slice and has to fail there by its own assertion,** not by a limit of time. One that is green there becomes G with a mutation; after slices 1 and 2 that is likely for 3, 10, 12, 13c and parts of 11 and 14, so each of them has a mutation below or in its row.

**Rows 14 and 14b show that the order was the one meant:** `/health` is held and let go in the step of the move, and a subclass that counts the events sees none before the rebuild has drawn.

**Order of the slices:** 18, 1, 2, 3, 13b, 13c; 6, 6b, 17b, then `keys.py`; 8, 9b, 10, 11, 12; 7, 14, 14b; 19; then the G rows and the mutations; 21.

**Mutations beside those named:** the worker started before `(loading…)` is drawn (E); the pair not reset by an empty list; only the count, or only the id, compared; a rebuild that counts as a selection; a column that counts as one; `mark_malformed` that counts; the header not redrawn; the header with the values of the trace's time; the lines below redrawn as
`(loading…)`; the title's notice lost, or kept from the run before (3); another run after a rebuild keeps the old lines (10, 12); `(loading…)` left out for an id that is refused (13c); an answer drawn between a move and its event; a request cancelled by a click in another column; the unusable rows not compared by index; the first row with the old id preferred to
the index. T-0049's mutations run again where their text still matches; those that no longer match are adapted here, not in its record.

## Existing tests that change

- `test_sessions_with_the_same_id_are_separate_rows` in `test_malformed_data.py`: the cursor stays on row 2 and on row 4 (now 1 and 3). The spec names these two.
- `test_an_answer_between_the_cursor_and_its_event_is_not_drawn` in `test_background.py`: its last line expects the text from before; now it is r1's header and `(loading…)`. **The spec says that no other existing assertion changes; it did not know this test, which T-0049 wrote.**
- By reading, no other one. If the implementation shows more, they are listed here and reported.

## Not covered

- A refresh puts the cursor in the first column (probe; today as well). So a second click on the same cell right after a refresh counts as another column and does not open the Inspector; Enter does. Seen here, not changed.
- An Enter that is still queued when a refresh drops its run opens the Inspector with the first run, after two requests; today as well (O17).
- With a fast server `(loading…)` can flash for a moment at each move. The spec decided it.
- The app keeps one parsed answer, of 1 MiB at most as sent; as Python objects that can be tens of megabytes (estimated).
- Terminals other than tmux, Windows.

## Readings and departures

**Departures from the spec, for the user: one, about a test only.** The spec says that beside the cursor assertions for repeated ids no existing assertion changes. The last line of `test_an_answer_between_the_cursor_and_its_event_is_not_drawn` does. It is younger than the spec, and it asserts what AC-10 forbids: that nothing changes while r1's trace is on its way.

**Approved by the user on 2026-12-24,** reported by the coordinating session. Question: 「要核准把 `test_an_answer_between_the_cursor_and_its_event_is_not_drawn` 的最後一行改成符合 AC-10 嗎？」 Answer: 「核准修改」. Shown with it: only that last line changes, to r1's header and `(loading…)`; the other assertions of the test stay. It covers nothing else.

A second one, from TR-76 or from M4, may follow from the measurement above. It would be put to the user before anything is built on it.

Readings, not departures:

1. C2-16: the queued event "asks for the run under the cursor at the time it is handled, once". When the rebuild before it has already asked, the event asks nothing: one request in all. The same for several moves that the app hears of together: today a second request replaces the first at once.
2. TR-36 and TR-38 with the text limit: as the ticket's first comment says; approved with T-0056.

## Questions for the coordinating session

1. May this session build the throwaway prototype in its scratch folder and run `keys.py` before slice 1, and when is the machine quiet?
2. If a key takes over 1 s: is way (a) agreed, before the user is asked about (b) or (c)?
3. The first column after a refresh ("Not covered"): leave it, as proposed, or a ticket?

## Contract list, for T-0057

- `LOADING_TEXT`; `SessionsPane.selections`, the count (additive).
- `InspectorPane.show_run` is called more often: with `LOADING_TEXT` as `problem` when another run comes under the cursor, and with the same trace when a refresh changes the header.
- A `RowHighlighted` that names no new selection sends no request any more: another column by click or `move_cursor(column=)`, or a cursor that is switched on again. It still reaches a subclass.
- Where the cursor goes after a refresh: it stays on its row when ids repeat, and on a row without a usable id.
- The header changes at the refresh, before the answer.

## The challenger's objections

`harness-challenger` (`claude-opus-5-6`, fresh context) on the first draft: **conditional**; it would block on O1, O2, O4, O5 and, as advice, O8. It ran nothing.

| Id | Objection | Accepted | Answer and reason |
|---|---|---|---|
| O1 | the kept row after a rebuild that moves the run is not specified, and no row tests it | yes | the index is no longer kept; row 9c with its mutation |
| O2 | after a direct `update_sessions` a wanted answer is dropped | yes | gone with the count (probe); row 9c. "As today" was wrong |
| O3 | a cancelled late answer could make the app forget | yes | nothing is forgotten any more; the order of the looks is in the design; row 5b |
| O4 | "no hook" is false; count the moves instead | yes | **right,** run on plain and eager tasks (`probe-moves.txt`). This is the design now |
| O5 | "formats 1 MiB again" is false | yes | **right,** 0.007 s. The app keeps the answer; `update_header` is gone |
| O6 | `update_header` can mix two runs | yes | gone with it; row 17 has another run whose `(loading…)` raises |
| O7 | a subclass's `show_run` is bypassed | yes | gone with it; row 17b, contract list |
| O8 | 1 s is likely to be missed; prototype first | yes, not done yet | a rough probe agrees: 0.17 s more. The prototype needs the coordinating session's word, question 1 |
| O9 | row 14 contradicts the design when the first row is the run shown before | yes | with the count the result is what TR-38 says; own case in row 14 |
| O10 | away and back, and a move to a row with the same id, are departures | yes | both are gone: they now count as selections; rows 14, 14b |
| O11 | TR-30 and TR-31 have no row | yes | row 5b |
| O12 | R and G are judged against two different states | yes | the rule stays, the likely changes are named, each has a mutation |
| O13 | row 9 mixes G and R | yes | split: 9, 9b, 9c |
| O14 | row 21 is ambiguous and has no positive control | yes | both reasons are asked for on the old wheel |
| O15 | rows 14, 14b do not prove their order | yes | said below the table |
| O16 | the contract list misses items | yes | added; the difference for `update_sessions` no longer exists |
| O17 | a queued Enter when its run is dropped | yes, as it proposed | "Not covered": today as well, and C2-16 is about highlight events |
| Alternative C | `layout=False` when the number of lines is the same | open | can be tried in the prototype beside way (a) |

None is set aside.
