# T-0055 test plan (settled; the third draft)

Ticket: `.proj.tickets/0005-tui-availability/T-0055-inspector-says-loading.md`. Spec: AC-09, AC-10, part of AC-15 (TR-57). Base: `ec8de4c`.

**Who decides.** The user's delegation 「可以，之後也照表」 holds for this session and its coordinating session until epic 0005 is complete; asked on 2026-12-24 with two other questions, the user answered 「三項都照建議」. So the coordinating session settles this plan, with the challenger's report.
The user keeps design choices that users see, every departure from the spec, every merge and every release. **The user has not read this plan.**

**Settled on 2026-12-24 by the coordinating session,** before any test and any product code, under that delegation, after it had read this draft against every finding, the timings and the prototype. It also chose way (a), see below.

The first draft, which the challenger read (`challenger.md`, as returned; only the path of the checkout is replaced), is `test-plan-draft-1.md`. Three fresh reviewers read the second, `test-plan-draft-2.md`. The objections and findings with their answers are at the end.

Seams, all confirmed at `/to-spec`: `CantusTUI` and its panes through Textual's pilot with an injected client whose answers the test holds and counts (`tests/tui/held.py`); the TUI page; the installed command in a terminal (stage 8). No test calls a private method or reads a private attribute.

"(probe)" marks what the scripts in `probes/` showed on the code of the base, on Python 3.13. The design was also built as a throwaway prototype outside the repository: of the 489 cases in `tests/tui` without `test_client_deadline.py` and `test_client_answers.py`, the two named under "Existing tests that change" failed and the others passed. The prototype with the changes of the third draft ran 438 of them (without `test_client.py`), with the same result.

## Design

**What the Inspector stands for.** The Sessions pane counts selections, in the private `_selections`: how often its cursor has moved to another row, other than by a rebuild. The app keeps a pair: that count and the run id, as they were when it last drew a run. It replaces `_traced_id`. **One comparison decides everything:** when count and id under the cursor equal the pair, it is
the same run, else another one. It is made in `_start_trace`, the only place where a request starts or is cancelled.

| Caller | Same run | Another run |
|---|---|---|
| highlight event | nothing: no request, no drawing, a request in flight goes on | the request in flight is cancelled; header and `(loading…)`; one request |
| Enter, or a click on the cell under the cursor | the content stays; the request in flight is cancelled and one is sent | as above |
| rebuild | the header follows the row, the lines below stay; a request in flight goes on, else one is sent | as above |

- **The count** is made by a watcher that the pane sets on its own `cursor_coordinate` with Textual's public `watch()`, when it is mounted. It runs in the step that moves the cursor, also when a subclass has a `watch_cursor_coordinate` of its own without `super()` (tried in the prototype). It counts Down, a click and `move_cursor`, once for each other row; not another column, not a
  rebuild that shifts the rows or drops the run; the same with plain and eager tasks (`probe-moves.txt`). Counting works again however a rebuild ends (`finally`).
- **For the app a rebuild is its whole call of `update_sessions`, a subclass's override included.** Such an override may move the cursor after `super()`, silently, in every refresh. So when the pair's count was current before the call, the app takes over the count after it. When it was not, a move is still unheard of, and the pair stays as it is. In the prototype such a
  subclass has one request over four refreshes, and its answer is drawn.
- So a rebuild that moves the run to another row changes nothing, also when a subclass calls `update_sessions` itself; a move that the app has not heard of yet always shows; and an event for a move that was already dealt with does nothing.
- **An answer is drawn only when count and id still equal the pair.** When they do not, an event is still to come, or a subclass changed the rows, and the next refresh asks. The look at the worker's own cancellation comes first, as today.
- A row without a usable id, and no row, are drawn at once as today, and **both** set the id of the pair to None. So the same run counts as another one when it comes back after either.
- **The app keeps the last answer for that run.** It is cleared only when another run takes over, not when the same run is asked for again, by Enter or a refresh. One method draws the run from the pair, the row and that answer: `show_run(id, session, data, problem)`, with `LOADING_TEXT` as `problem` while there is none. A refresh calls it for the same run only when the header's text, or whether it was cut, differs from what was last given to `show_run`. Making the text again takes 0.007 s
  (`probe-redraw.txt`). No new method on the Inspector; a subclass that overrides `show_run` sees every drawing. When a drawing raised, the pane has `?` until the next answer or a new header.
- **The order is: keep the pair, draw, start the worker.** With eager tasks the answer may be drawn before `run_worker` returns.
- **Where the cursor goes** (`update_sessions`): it stays on its index when the row there has the same id as before, or neither has a usable one; else it goes to the first shown row with the old id; else to the first row. "Shown" is what was drawn (T-0056).
- `LOADING_TEXT = "(loading…)"` in `widgets.py`, in `__all__`.
- From the first pane that a refresh draws to its trace request there is still no `await`. `_run`, `exit` and `on_unmount` are not touched. Nor is `cantus/serve/`.

Not chosen: comparing the row's index instead of the count (the first draft: it needs a rule to forget, drops an answer that is wanted when a subclass rebuilds, and has two departures from the spec); a new `update_header` on the Inspector (the first draft: contract surface, and it goes past a subclass's `show_run`); comparing `event.cursor_row` (an old event names a row of
the table before the rebuild).

## A header at once, and no key over 1 s: the way it is drawn

TR-76 wants the new header at each refresh before the answer, so a refresh can draw the Inspector twice. Textual lays out the whole text again each time, 0.17 s for the slowest trace. Measured with `keys.py` on the prototypes, one series on a quiet Mac (M1), 40 presses a run, all runs in `measure/prototypes.txt`; "lines" is the same with a header whose number of lines
changes, where `layout=False` saves nothing:

| Prototype | Runs | Presses over 1 s | Slowest: `r` 140x40 | `r` 80x24 | `poll` 140x40 | `poll` 80x24 | lines, `r` 140x40 | lines, `r` 80x24 |
|---|---|---|---|---|---|---|---|---|
| base, `ec8de4c` | 2 | 0 of 80 | 0.81 | 0.87 | - | - | - | - |
| plain: drawn twice | 4 | **1 of 160** | **1.18** | 0.93 | 0.91 | 0.92 | - | - |
| layout: `layout=False` when the heights stay | 4 | 0 of 160 | 0.82 | 0.90 | - | - | 0.92 | 0.90 |
| **parts: way (a)** | 6 | 0 of 240 | 0.93 | 0.92 | 0.73 | 0.75 | 0.93 | 0.91 |
| both | 4 | 0 of 160 | 0.80 | 0.88 | - | - | 0.92 | 0.91 |

**Way (a), chosen by the coordinating session on 2026-12-24,** because it does not depend on the header keeping its number of lines. Its slowest key took 0.93 s: **a margin of 0.07 s on one Mac,** as on T-0049's wheels (0.91 to 0.93 s); no better than the others. The simpler `layout` held too, with 0.08 s, but when the header's lines change it does what `plain` does, which missed 1 s once in 160 presses; its `3` then takes 0.83 to 0.92 s against 0.66 to 0.75 s with (a). `both` is quicker on average
when the lines do not change, not in its slowest key, and needs a rule for the pane's width while its tab is hidden.

What way (a) is, and has to stay:

- `InspectorPane` stays a `_TextPane`, so a `Static`, with the same id, CSS and `show_run` signature.
- `body` is the whole text, and so is `visual.plain`; `visual` is a private subclass of Textual's `Content` whose `get_height` and `render_strips` keep the result for the lines below the header. The pane keeps that object as long as the text of the lines is the same. What `render_strips` made is kept together with all that it depends on: width, style, and the rules for alignment, wrapping, overflow and line padding.
- Every drawing goes through `show_run`. With text selected by the mouse it draws as Textual does.
- In the prototype 180 random cases gave the same strips and height as a plain `Content`: wide characters, tabs, three sizes, header lines that change, a selection.

If the implementation needs more than this, it is contract surface: stop and tell the coordinating session. None of the prototypes is the final code: M4 is judged on the last wheel only (row 23).

## Rows

"Held": the client does not answer until told. "At once": after `pilot.pause()`, without the held answer. Texts are compared whole. Ticks by hand; the poll timer never fires. Rows marked E also run with eager tasks on Python 3.12 and later.

| # | Kind | Test intent | Criterion | Boundary conditions and expected result |
|---|---|---|---|---|
| 1 | R, E | The first rows arrive, trace held | AC-10; TR-41 | `run r0 · from-r0 · running`, a blank line, `(loading…)`; one request; the answer replaces it. First row without a usable id: header and `?`, no request (G) |
| 2 | R, E | Another row is selected, trace held | AC-10; TR-39 | r0's trace on the screen, `Down`: at once r1's header and `(loading…)`, nothing of r0's trace; with an answer that comes at once the trace is there in the end, not `(loading…)`; two rows with one id: the second one's `source` and `(loading…)` |
| 3 | R | The title while `(loading…)` stands in | C2-3 | r0 with 1001 steps, so `Inspector · 1 hidden`; then r1, held: `Inspector`. When r1's own header is cut: `Inspector · long text cut` |
| 4 | G | Enter, and a click on the cell under the cursor, keep the content | AC-09, AC-10; TR-32, TR-40 | none in flight; one in flight (cancelled); content a trace, `(loading…)`, `timed out`. One new request, the Inspector tab opens. Mutation: they draw `(loading…)` |
| 4b | R | Enter with the trace held, then a refresh with a new `status` | AC-09; TR-40, TR-76 | the new header over the old trace. Mutation: Enter clears the kept answer |
| 5 | G | A refresh that leaves the run under the cursor draws no `(loading…)` | AC-09; TR-33, TR-34, K2-7 | trace shown and held anew; row 0, row 3, a repeated id. The text is read before the answer. Mutation: every rebuild counts as another run |
| 5b | G | An answer to an earlier selection is never drawn, and changes nothing later | AC-09; TR-30, TR-31 | T-0049's tests hold the first half. New: r0's late answer comes while r1's trace is shown, and while r1 shows `(loading…)`; then a refresh **changes r1's `status`**, trace held: r1's new header over r1's trace, and over `(loading…)`. Mutation: the answer is kept before the look at the cancellation |
| 6 | R | The header follows its row at each refresh, before any answer | AC-09; TR-76 | `status`, `source`, both, one that goes missing; none in flight, and one in flight; the lines below are a trace, `(loading…)`, `timed out`, `(no recorded steps for this run)`. The answer is drawn under the newest values (G, in T-0049's tests). `(loading…)` is reached in three ways: the first rows, `Down` from a drawn r0, and a rebuild that dropped the run. Mutation: the kept answer is not cleared for another run |
| 6b | R | The title at the same time | AC-09; TR-76, C2-3 | the trace's `· 1 hidden` stays; a header that becomes too long brings `· long text cut`, and takes it away again |
| 6c | G | Nothing is drawn again when the header is the same | M4 | the drawings are counted in a subclass's `show_run`: one for each refresh, that of the answer. A header with the same text of which one was cut is drawn again, for its title. Mutations: drawn at every refresh; only the text compared |
| 6d | G | The pane draws what a plain `Content` would | way (a) | `body` and `visual.plain` are the whole text; the screen after a new header, a new trace, another size, a selection by mouse is that of a pane drawn once. A CSS rule that changes at run time, for wrapping, overflow, alignment or line padding, reaches the lines below as well. Mutations: the kept lines used for another width; for another trace; after such a rule has changed |
| 7 | R | Another column of the row under the cursor is no selection | AC-09; TR-75, K2-6 | a click, and `move_cursor(column=)`; none in flight, and one in flight, **which goes on**: nothing sent, nothing cancelled, same text, same tab. A click on the table's header: the same (G). The event still reaches a subclass (G); `show_cursor` off and on sends nothing |
| 7b | G | Another row is one selection | AC-09; TR-75, C2-13 | a click: the tab stays Dashboard; `move_cursor(row=2)`; `move_cursor(row=2, column=3)`: one request each, r2's header. Mutation: `move_cursor` is ignored |
| 8 | R | The cursor stays on its index | AC-09; TR-36 | the second of two rows with one id; an earlier row with that id appears; the third row without a usable id, before and after, with another such row above |
| 9 | G | The cursor follows the id, without `(loading…)` | AC-09; TR-37 | the row at the index has another id, no usable id, or is gone; the old id is there twice: the first of them. Mutations: stays, goes to the first row, the last one with the id |
| 9b | R | Its header has the values of the new row before any answer | AC-09; TR-37, TR-76 | the run is on another row and its `status` has changed |
| 9c | G | **A request in flight goes on when its run moves to another row, and its answer is drawn** | AC-09; TR-34, TR-37 | by a refresh; by a subclass that calls `update_sessions`; one request in all. Mutation: the row's index in place of the count. An everyday case: a full `cantus serve` drops its oldest run, and every row moves up |
| 9d | G | The same subclass drops the run, then the old answer comes | AC-09; TR-30 | not drawn, whatever run is under the cursor. Mutation: only the count compared when an answer is drawn |
| 9e | G, E | **A subclass whose `update_sessions` moves the cursor after `super()`, under `prevent`, in every refresh** | AC-09; TR-33, TR-34 | clear, add rows, `move_cursor`; four refreshes with the trace held: one request, not cancelled, its answer is drawn; then none held: no `(loading…)`. With a move that the app has not heard of: as row 14. Mutations: the count not taken over; taken over always |
| 10 | R | The run is gone: first row, its header, `(loading…)`, one request; the old one is cancelled | AC-10; TR-38, C2-9 | the id is gone; past the 1000th row; hidden by the text limit (T-0056); the old row had no usable id and the row at its index has one, or its index is gone. The cursor alone is green today in all of these (G). First row without a usable id: `?`, nothing sent |
| 11 | R | The header follows a row without a usable id | AC-09; C2-8 | its `status` changes; row 0 (G), the third row; `?` stays, nothing sent. Mutation: drawn only when the id changes. `Down` from one such row to another: the second one's header, nothing sent |
| 12 | R | **A server that gives new ids in every refresh and never answers a trace** | AC-10; C1 of T-0049's security review | (a) no trace ever answered; (b) the first one answered. Five refreshes: after each one the header of the first new run and `(loading…)`, nothing of an earlier run, one request open, all others cancelled. Then a selection, and an answer to it is drawn |
| 13 | G | Nothing to ask for | AC-10; TR-42, TR-43, C2-10 | from `(loading…)` as well: list empty, no list, `update_sessions` raises: `(no session selected)`; a row without a usable id: header and `?`. Enter on the row of `?` of a failed pane, on a row that is no object, on one without a usable id: the tab opens, nothing sent, same text. Mutations: `(loading…)` there; Enter does not open the tab |
| 13b | R | The same run comes back | AC-10; TR-41, TR-43 | the list was empty, or no list; its place was a row without a usable id, or one that is no object; then r0 again, held: `(loading…)`, one request. Mutation: the id of the pair stays, one for each of the two branches |
| 13c | R | An id that cannot be in a URL | AC-10; TR-42 | header and `(loading…)`, then `?` after the refusal; at the next refresh `?` stays until the answer |
| 14 | R, E | A rebuild between a cursor move and its event | C2-16; TR-38 | the run moved to stays; it is on another row; it is gone and the first row is another run than the one shown before; **it is gone and the first row is the one shown before;** the row moved to has the same id as the row before. Always header, `(loading…)`, the old request cancelled, **one request in all**, sent by the rebuild |
| 14b | R, E | Several moves before the app hears of the first | C2-16; TR-39 | away and back; two rows down: one request in all, for the run under the cursor, its header and `(loading…)`; then its answer. With r0's answer arriving in between: not drawn; never `(loading…)` for ever |
| 15 | G | A trace that a subclass cancelled | C2-4 | `(loading…)` stays until `r`, a tick or Enter, each of which asks; the answer is drawn; also cancelled before it began (E). Mutation: the slot is free only when finished |
| 16 | G | `/introspection` fails | AC-09; TR-35 | after a trace, and with one in flight; one trace request for the run under the cursor, or the same one goes on; header and lines stay. Mutation: `_fetch` returns when it failed |
| 17 | G | An Inspector whose update raises | AC-10 | (a) `show_run` raises for `(loading…)` of another run: `?`; the answer that comes before the next refresh is drawn; in a second case a refresh comes first and sends no second request. (b) It raises for the answer: `?`, then the next answer is drawn; never a header of one run over lines of another. Mutation: the pair is set inside the update given to `_draw`, after `show_run`, so not when that raises |
| 17b | R | A subclass's Inspector that overrides `show_run` | contract | it gets every drawing: `(loading…)`, the answer, a new header with the same trace. Mutation: a new header is drawn past `show_run` |
| 18 | R | `LOADING_TEXT` is exported | ticket, C2-13 | in `widgets.__all__`; it is the text of row 1 |
| 19 | R | The page and its mirror quote `(loading…)` | AC-15; TR-57 | the last line that the Inspector draws while a trace is held stands in both pages |
| 20 | P | The pages say what a reader sees | AC-15 | `(loading…)`: the steps are on their way; after 5 seconds at most they come, or a text such as `timed out`. It stays only when each refresh brings new runs, or while you keep moving the cursor. The header can be newer than the steps below it. `Enter` keeps the old steps until the new ones come. Where the cursor goes when a run is gone. These come with the release after 0.7.1. The sentence on `p` ("could jump back to the top") is read again. No new executable block |
| 21 | stage 8 | New scenario `loading`: the trace of r1 slow, `Down` from r0 | AC-10; ticket | r0's trace is on the screen before the key; if not, the verdict is `NOT VERIFIED`. Within 3 s **of the key press**, as the ticket says, not of the request: `run r1 ·` and `(loading…)`, **and no `trace-of-r0`**. The harness cannot look for a text that must be missing: a field for it, its verdict, and their tests in `test_harness.py`, one of them for `NOT VERIFIED`. On the wheel of `ec8de4c` it has to fail for both reasons, `(loading…)` is not there and `trace-of-r0` is. Python 3.13, and 3.10 (no eager tasks) |
| 22 | stage 8 | `control`, `late-answer`, `real-server`, then all other scenarios but `label` as guards | AC-09, AC-10 | one wheel, that of the last product commit |
| 23 | stage 8 | M4: no key over 1 s | M4 | `keys.py`, `poll` and `r`, 140x40 and 80x24, 20 pairs each: after row 6d; on the last wheel, there also with a header that changes its number of lines. Status 1 is a finding: stop and report, never repeat; status 2 at most three times |

**Each R row is run on the code just before its slice and has to fail there by its own assertion,** not by a limit of time. One that is green there becomes G with a mutation; after slices 1 and 2 that is likely for 3, 6b, 9b, 10, 12, 13c and parts of 11 and 14, so each of them has a mutation below or in its row.

**Rows 14 and 14b show that the order was the one meant.** The moves are made in a handler of a subclass of the app, which goes on until the rebuild has drawn, or r0's call has ended (14b): the app handles no event before its handler returns. A counter of events is 0 at the end of the handler, and more afterwards.

**Order of the slices:** 18, 1, 2, 3, 13b, 13c; 6, 4b, 6b, 17b, 6d, then `keys.py`; 8, 9b, 10, 11, 12; 7, 14, 14b; 19; then the G rows and the mutations; 21.

**Mutations beside those named:** the worker started before `(loading…)` is drawn (E); only the count, or only the id, compared where a request starts; a rebuild that counts as a selection; a column that counts as one; the header not redrawn; the header with the values of the trace's time; the lines below redrawn as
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

None follows from the 1 s: way (a) keeps TR-76 and M4.

Readings, not departures:

1. C2-16: the queued event "asks for the run under the cursor at the time it is handled, once". When the rebuild before it has already asked, the event asks nothing: one request in all. The same for several moves that the app hears of together: today a second request replaces the first at once.
2. TR-36 and TR-38 with the text limit: as the ticket's first comment says; approved with T-0056.

## Settled by the coordinating session

The first column after a refresh stays as it is. Way (a), under the conditions above. If the expectation of a row, the existing tests that change, or the contract list has to change in substance, this session stops and asks first.

## Contract list, for T-0057

- `LOADING_TEXT` (additive).
- `InspectorPane.show_run` is called more often: with `LOADING_TEXT` as `problem` when another run comes under the cursor, and with the same trace when a refresh changes the header. The same `data` object can come more than once: an override must not change it in place.
- A `RowHighlighted` that names no new selection sends no request any more: another column by click or `move_cursor(column=)`, or a cursor that is switched on again. It still reaches a subclass.
- Where the cursor goes after a refresh: it stays on its row when ids repeat, and on a row without a usable id.
- The header changes at the refresh, before the answer.
- Several moves of the cursor that the app hears of together send one request.
- An answer is drawn only when the cursor has not moved since it was asked for. After a move under `prevent`, outside `update_sessions`, the Inspector follows at the next refresh, `r` or Enter.

## Changes since

- **A selection by mouse** (stage 7, agreed by the coordinating session): what the pane keeps of its lines depends on the selection too, so a refresh does not lay them out again while text is selected; row 6d tests it. And a pane of text forgets a selection when its new text has nothing there: `Ctrl+C` ended the app or emptied the clipboard. Tests and mutations are marked "stage 7".
- **An empty list and `Up`** (stage 6): Textual then has the cursor on row -1. `test_a_key_in_an_empty_list_changes_nothing`, with row 8.
- An answer that is no `FetchResult` shows `?`, as before this ticket: `test_an_answer_that_is_no_result_stays_in_the_inspector`.
- The first run of `keys.py`, after row 6d, was left out: the coordinating session settled that M4 is judged on the last wheel.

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
| O8 | 1 s is likely to be missed; prototype first | yes, done | **right:** 1.18 s when the pane is drawn twice; way (a) |
| O9 | row 14 contradicts the design when the first row is the run shown before | yes | with the count the result is what TR-38 says; own case in row 14 |
| O10 | away and back, and a move to a row with the same id, are departures | yes | both are gone: they now count as selections; rows 14, 14b |
| O11 | TR-30 and TR-31 have no row | yes | row 5b |
| O12 | R and G are judged against two different states | yes | the rule stays, the likely changes are named, each has a mutation |
| O13 | row 9 mixes G and R | yes | split: 9, 9b, 9c |
| O14 | row 21 is ambiguous and has no positive control | yes | both reasons are asked for on the old wheel |
| O15 | rows 14, 14b do not prove their order | yes | said below the table |
| O16 | the contract list misses items | yes | added; the difference for `update_sessions` no longer exists |
| O17 | a queued Enter when its run is dropped | yes, as it proposed | "Not covered": today as well, and C2-16 is about highlight events |
| Alternative C | `layout=False` when the number of lines is the same | tried, not chosen | see the figures |

None is set aside.

## The review of the second draft

Three `harness-reviewer` runs, each checked by another that tried to refute it; no P0. All of what the coordinating session passed on is taken:

| Finding | Where |
|---|---|
| con0: a subclass that moves the cursor in `update_sessions` starves the trace | design, the app's whole call; row 9e |
| int2, cov3: Enter must not clear the kept answer | design; row 4b |
| cov2: the pair is reset for a row without a usable id as well | design; row 13b |
| int5, cov4: counting works again however a rebuild ends | design |
| con4: a subclass's own watcher | the public `watch()`, nothing for the contract list |
| int4, cov5, con2: the count is private; one mutation cannot be seen | `_selections`; the mutation is gone |
| int0, cov0; cov1; int1; int3, cov6; cov13; cov12; cov9; cov7 | rows 5b; 6; 9d; 17; 11; 7; 14 and 14b; 17b and the list of likely G rows |
| cov11, con6: 3 s from the key, and "not verified" | row 21 |
| cov10, con1: what way (a) must keep | "What way (a) is" |
| con7, con8: the page's words | row 20 |
| int6, con3, con5, int7 | contract list |
| con10: the same header text, cut or not | compared together with the cut; row 6c |
