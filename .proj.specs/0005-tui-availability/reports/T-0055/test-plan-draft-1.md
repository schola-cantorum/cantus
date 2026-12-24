# T-0055 test plan (first draft, before any test and any product code)

Ticket: `.proj.tickets/0005-tui-availability/T-0055-inspector-says-loading.md`. Spec: AC-09, AC-10, part of AC-15 (TR-57). Base: `ec8de4c`.

**Who decides.** The user's delegation 「可以，之後也照表」 holds for this session and its coordinating session until epic 0005 is complete; asked on 2026-12-24 with two other questions, the user answered 「三項都照建議」. So the coordinating session settles this plan, with the challenger's report.
The user keeps design choices that users see, every departure from the spec, every merge and every release. **The user has not read this plan.**

Seams, all confirmed at `/to-spec`: `CantusTUI` and its panes through Textual's pilot with an injected client whose answers the test holds and counts (`tests/tui/held.py`); the TUI page; the installed command in a terminal (stage 8). No test calls a private method or reads a private attribute.

"(probe)" marks what `probes/probe-cursor.py` showed on the code of the base, on Python 3.13 with plain and with eager tasks. Nothing else in "Design" has been run: it comes from reading the code.

## Design

**What the Inspector stands for.** The app keeps one value: the row and the run id that the Inspector shows. It replaces `_traced_id`. Everything is decided by comparing it with the row under the cursor, in `_start_trace`, the only place where a request starts or is cancelled.

| Caller | Same run when | Then |
|---|---|---|
| highlight event | same row **and** same id | nothing at all: no request, no drawing, and a request in flight goes on |
| Enter, or a click on the cell under the cursor | same row and same id | the content stays; the request in flight is cancelled and one is sent |
| rebuild | same id, whatever the row | the header is drawn with the new values, the lines below stay; a request in flight goes on, else one is sent |
| any of them, another run | - | the request in flight is cancelled; header and `(loading…)` are drawn; then one request is sent |

- A row without a usable id, and no row, are drawn at once as today, and reset the kept id. So when the same run comes back after an empty list it counts as another run, and shows `(loading…)`.
- **The order is: keep the new value, draw, start the worker.** With eager tasks the answer may be drawn before `run_worker` returns.
- A highlight event is only a hint that the cursor may have moved. That settles three cases with one comparison: another column (the probe shows that Textual posts the event for it, and that a request is sent today), an event queued before a rebuild (two requests today), and a move away and back.
- **An answer that arrives after the cursor has moved and before the app has heard of it** is not drawn, also when both rows have one id. The kept value is then forgotten, so that the event that is still to come always asks, also when the cursor has gone back. Without that the Inspector could stay at `(loading…)`.
- **Where the cursor goes** (`SessionsPane.update_sessions`): it stays on its index when the row there has the same id as before, or neither has a usable one; else it goes to the first shown row with the old id; else to the first row. "Shown" is what was drawn (T-0056).
- **`InspectorPane` keeps the text below its header** and what that text says about the title (`N hidden`, `long text cut`). A new public method, `update_header(session)`, draws a new header over it, and does not touch the screen when the text is the same. `show_run` keeps its signature; `(loading…)` is its `problem`.
  `mark_malformed` also replaces the kept text, so that no older trace comes back under a new header.
- `LOADING_TEXT = "(loading…)"` in `widgets.py`, in `__all__`.
- From the first pane that a refresh draws to its trace request there is still no `await`. `_run`, `exit` and `on_unmount` are not touched. Nor is `cantus/serve/`.

Not chosen: comparing `event.cursor_row` (an old event names a row of the table before the rebuild); a flag "highlight pending" (Textual gives no hook for it); the app keeping the last answer and calling `show_run` again (formats up to 1 MiB again in each refresh); two widgets, header and lines (changes what `body` and the pane's text are).

## Rows

"Held": the client does not answer until told. "At once": after `pilot.pause()`, without the held answer. Texts are compared whole. Ticks by hand; the poll timer never fires. Rows marked E also run with eager tasks on Python 3.12 and later.

| # | Kind | Test intent | Criterion | Boundary conditions and expected result |
|---|---|---|---|---|
| 1 | R, E | The first rows arrive, trace held | AC-10; TR-41 | `run r0 · from-r0 · running`, a blank line, `(loading…)`; one request; the answer replaces it. First row without a usable id: header and `?`, no request (G) |
| 2 | R, E | Another row is selected, trace held | AC-10; TR-39 | r0's trace on the screen, `Down`: at once r1's header and `(loading…)`, nothing of r0's trace; with an answer that comes at once the trace is there in the end, not `(loading…)`; two rows with one id: the second one's `source` and `(loading…)` |
| 3 | R | The title while `(loading…)` stands in | C2-3 | r0 with 1001 steps, so `Inspector · 1 hidden`; then r1, held: `Inspector`. When r1's own header is cut: `Inspector · long text cut` |
| 4 | G | Enter, and a click on the cell under the cursor, keep the content | AC-09, AC-10; TR-32, TR-40 | none in flight; one in flight (cancelled); content a trace, `(loading…)`, `timed out`. One new request, the Inspector tab opens. Mutation: they draw `(loading…)` |
| 5 | G | A refresh that leaves the run under the cursor draws no `(loading…)` | AC-09; TR-33, TR-34, K2-7 | trace shown and held anew; row 0, row 3, a repeated id. The text is read before the answer. Mutation: every rebuild counts as another run |
| 6 | R | The header follows its row at each refresh, before any answer | AC-09; TR-76 | `status`, `source`, both, one that goes missing; none in flight, and one in flight; the lines below are a trace, `(loading…)`, `timed out`, `(no recorded steps for this run)`. The answer is drawn under the newest values (G, in T-0049's tests) |
| 6b | R | The title at the same time | AC-09; TR-76, C2-3 | the trace's `· 1 hidden` stays; a header that becomes too long brings `· long text cut`, and takes it away again |
| 7 | R | Another column of the row under the cursor is no selection | AC-09; TR-75, K2-6 | a click, and `move_cursor(column=)`; none in flight, and one in flight, **which goes on**: nothing sent, nothing cancelled, same text, same tab. A click on the table's header: the same (G) |
| 7b | G | Another row is one selection | AC-09; TR-75, C2-13 | a click: the tab stays Dashboard; `move_cursor(row=2)`; `move_cursor(row=2, column=3)`: one request each, r2's header. Mutation: `move_cursor` is ignored |
| 8 | R | The cursor stays on its index | AC-09; TR-36 | the second of two rows with one id; an earlier row with that id appears; the third row without a usable id, before and after, with another such row above |
| 9 | G | The cursor follows the id, without `(loading…)` | AC-09; TR-37, C2-9 | the row at the index has another id, no usable id, or is gone; the old id is there twice: the first of them. The header has the values of the new row. Mutations: stays, goes to the first row, the last one with the id |
| 10 | R | The run is gone: first row, its header, `(loading…)`, one request; the old one is cancelled | AC-10; TR-38, C2-9 | the id is gone; past the 1000th row; hidden by the text limit (T-0056); the old row had no usable id and the row at its index has one, or its index is gone. The cursor alone is green today in all of these (G). First row without a usable id: `?`, nothing sent |
| 11 | R | The header follows a row without a usable id | AC-09; C2-8 | its `status` changes; row 0 (G), the third row; `?` stays, nothing sent |
| 12 | R | **A server that gives new ids in every refresh and never answers a trace** | AC-10; C1 of T-0049's security review | (a) no trace ever answered; (b) the first one answered. Five refreshes: after each one the header of the first new run and `(loading…)`, nothing of an earlier run, one request open, all others cancelled. Then a selection, and an answer to it is drawn |
| 13 | G | Nothing to ask for | AC-10; TR-42, TR-43, C2-10 | from `(loading…)` as well: list empty, no list, `update_sessions` raises: `(no session selected)`; a row without a usable id: header and `?`. Enter on the row of `?` of a failed pane, on a row that is no object, on one without a usable id: the tab opens, nothing sent, same text. Mutations: `(loading…)` there; Enter does not open the tab |
| 13b | R | The same run comes back | AC-10; TR-41, TR-43 | list empty, or no list, then r0 again, held: `(loading…)`, one request |
| 13c | R | An id that cannot be in a URL | AC-10; TR-42 | header and `(loading…)`, then `?` after the refusal; at the next refresh `?` stays until the answer |
| 14 | R, E | A rebuild between a cursor move and its event | C2-16 | the run moved to stays; it moves to another row; it is gone. **One request in all,** for the run under the cursor, its header and `(loading…)`; the old request cancelled |
| 14b | R, E | The cursor goes away and back before the app hears of it | C2-16; TR-39 | nothing sent, the request in flight goes on, same text. And with r0's answer arriving in between: it is not drawn, r0 is asked for once more, and that answer is drawn: never `(loading…)` for ever |
| 15 | G | A trace that a subclass cancelled | C2-4 | `(loading…)` stays until `r`, a tick or Enter, each of which asks; the answer is drawn; also cancelled before it began (E). Mutation: the slot is free only when finished |
| 16 | G | `/introspection` fails | AC-09; TR-35 | after a trace, and with one in flight; one trace request for the run under the cursor, or the same one goes on; header and lines stay. Mutation: `_fetch` returns when it failed |
| 17 | R | An Inspector whose update raises | AC-10 | the answer's drawing raises: `?`; at the next refresh the header and `?`, not the trace before it; then a good answer is drawn |
| 18 | R | `LOADING_TEXT` is exported | ticket, C2-13 | in `widgets.__all__`; it is the text of row 1 |
| 19 | R | The page and its mirror quote `(loading…)` | AC-15; TR-57 | the last line that the Inspector draws while a trace is held stands in both pages |
| 20 | P | The pages say what a reader sees | AC-15 | `(loading…)`: the steps have not come yet; with a server that is slow or has new runs all the time it can stay. The header follows the run. Where the cursor goes when a run is gone. These come with the release after 0.7.1. The sentence on `p` ("could jump back to the top") is read again. No new executable block |
| 21 | stage 8 | New scenario `loading`: the trace of r1 slow, `Down` from r0 | AC-10; ticket | within 3 s of the request `run r1 ·` and `(loading…)`, **and no `trace-of-r0`** on that screen. The harness cannot look for a text that must be missing: a field for it, its verdict, and their tests in `test_harness.py`. It has to fail on the wheel of `ec8de4c`, by the missing text. Python 3.13, and 3.10 (no eager tasks) |
| 22 | stage 8 | `control`, `late-answer`, `real-server`, then all other scenarios but `label` as guards | AC-09, AC-10 | one wheel, that of the last product commit |
| 23 | stage 8 | M4: no key over 1 s | M4 | `keys.py`, `poll` and `r`, 140x40 and 80x24, 20 pairs each. **First right after row 6,** then on the last wheel. Status 1 is a finding: stop and report, never repeat; status 2 at most three times |

**Row 23 is the largest risk of this ticket.** The slowest key took 0.91 s on the last wheel of T-0049. A refresh now can draw the Inspector twice: the header, then the answer. `keys.py` has the worst case already: its `source` and `status` differ in every answer, and the Inspector is in front. If a key takes over 1 s the ticket stops; no other design is tried without the coordinating session.

**Each R row is run on the code just before its slice and has to fail there by its own assertion,** not by a limit of time. One that is green there becomes G with a mutation.

**Order of the slices:** 18, 1, 2, 3, 13b, 13c; 6, 6b, 17, then the first measurement of row 23; 8, 10, 11, 12; 7, 14, 14b; 19; then the G rows and the mutations; 21.

**Mutations beside those named:** the worker started before `(loading…)` is drawn (E); the kept value not reset by an empty list; only the id, or only the row, compared for a selection; the row compared for a rebuild; the header not redrawn; the header redrawn with the values of the trace's time; the lines below redrawn as `(loading…)`; the title's notice lost, or kept
from the run before; `mark_malformed` that keeps the trace; the kept value not forgotten after an answer that was dropped; an answer drawn between a move and its event; the request in flight cancelled by a click in another column; the unusable rows not compared by index; the first row with the old id preferred to the index. T-0049's mutations run again where their text still matches; those that no longer match are adapted here, not in its record.

## Existing tests that change

- `test_sessions_with_the_same_id_are_separate_rows` in `test_malformed_data.py`: the cursor stays on row 2 and on row 4 (now 1 and 3). The spec names these two.
- `test_an_answer_between_the_cursor_and_its_event_is_not_drawn` in `test_background.py`: its last line expects the text from before; now it is r1's header and `(loading…)`. **The spec says that no other existing assertion changes; it did not know this test, which T-0049 wrote.**
- By reading, no other one. If the implementation shows more, they are listed here and reported.

## Not covered

- A refresh puts the cursor in the first column (probe; today as well). So a second click on the same cell right after a refresh counts as another column and does not open the Inspector; Enter does. Seen here, not changed.
- When a rebuild comes between a move to another row **with the same id** and its event, the trace on the screen stays, under the new row's header: a rebuild compares ids. It is that id's trace.
- With a fast server `(loading…)` can flash for a moment at each move. The spec decided it.
- A subclass that calls `update_sessions` itself: the Inspector follows at the next selection or refresh, as today. Terminals other than tmux, Windows.

## Readings and departures

Departures from the spec, for the user:

1. **None that a user sees.**
2. **A move away and back, both handled before the app hears of the first, sends nothing** (row 14b). By the letter of the traceability ("Selection: the cursor moving to another row for any reason except a rebuild") these are two selections. The Inspector shows the right run and its request goes on.

Readings, not departures:

3. C2-16 says that the queued event "asks for the run under the cursor at the time it is handled, once". Here the rebuild before it has already asked, so the event asks nothing: one request in all.
4. TR-36 and TR-38 with the text limit: as the ticket's first comment says; approved with T-0056.

## Questions for the coordinating session

1. Is number 2 above a departure for the user, or a reading? The other way costs a request that is cancelled at once, and a flash of `(loading…)`.
2. `InspectorPane.update_header` is a new public method (additive, contract list). Agreed?
3. The first column after a refresh ("Not covered"): leave it, as proposed, or a ticket?

## Contract list, for T-0057

`LOADING_TEXT`; `InspectorPane.update_header`; `show_run` is called with `LOADING_TEXT` as its `problem` before each request for another run; a click in another column of the same row, or `move_cursor(column=)`, no longer sends a request, although the `RowHighlighted` still reaches a subclass; where the cursor goes after a refresh; the header changes before the answer.
