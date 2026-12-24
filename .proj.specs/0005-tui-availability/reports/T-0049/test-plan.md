# T-0049 test plan (third draft, written before any test; what changed since is under "Changes since")

Ticket: `.proj.tickets/0005-tui-availability/T-0049-tui-stays-responsive.md`. Spec: AC-07, AC-08, AC-13, AC-17, parts of AC-09, AC-10 and AC-19.

**Who decides.** The user extended the delegation on 2026-12-24 (「可以，之後也照表」) until epic 0005 is complete: this session settles the test plans of T-0049, T-0054, T-0055 and T-0057, each reviewed first by the coordinating session with the
challenger's report; it pushes and opens pull requests. The user keeps design choices such as the environment's proxy or a promise that users see, every departure from the spec, every merge, and releases.
On the same day the user approved the merges of #100 and #102 by naming the merges, not the test plans. The user has read none of the test plans.

Seams, all confirmed at `/to-spec`: `CantusTUI` through Textual's pilot with an injected client whose answers the test holds and counts; the installed command in a terminal (stage 8). No test calls a private method.

Facts about Textual 8.2.8 below marked (probe) come from two scripts, `probe-workers.py` and `probe-rebuild.py`, kept with this plan and their output; run on Python 3.13, the first also on 3.10. Textual's own source is quoted by the challenger.

The coordinating session had the second draft reviewed by two agents (`claude-opus-5-6`), who each built it, on Python 3.13 and 3.10, with plain and with eager tasks. Their reports are local, in `.scratch/t0049/{design,rows}/` of the worktree `nifty-jones-d24def`; "(reviewer)" below marks what they ran.

## Design

- **Two slots.** The refresh and the Inspector request each run in a Textual worker, in the groups `cantus-refresh` and `cantus-trace`, so that a subclass's `run_worker(..., exclusive=True)` in the default group leaves them alone. Handlers and actions start one and return. A worker gets a
  coroutine function or a `partial` of one, neither a coroutine object nor a lambda.
- **A slot is free as soon as its worker was cancelled or has ended** (`is_cancelled or is_finished`), as TR says ("ends when it has drawn, failed or been cancelled"). `is_finished` alone would be wrong: a worker cancelled before it began stays `RUNNING` for ever (probe).
- **After every `await` of a client call the worker looks whether it was itself cancelled, and then neither draws nor sends.** This holds also when nothing replaced it: after `q`, and after `workers.cancel_all()`. No counters: a worker starts only when the one before it was cancelled or has
  ended, so this rule covers "only the newest draws". (The second draft had counters only; a client that answers after its cancellation then sent `/health` and a trace after `q` (reviewer).)
- Startup, `r` and the timer go through one private method; a second refresh is dropped, not queued. The timer starts with the app. `_tick` does not call `action_refresh`, so a subclass that overrides that action is not called by the timer, as today.
- **Inspector.** A selection (cursor move, Enter) cancels the request in flight and starts one. After a refresh one request is sent for the run under the cursor, unless one **for that id** is in flight and not cancelled. No usable id: `?` below the header, at once; no row: `(no session selected)`, at
  once; in both cases the request is cancelled and none is sent. With a usable id the previous trace stays on the screen until the answer (the ticket; T-0055 changes it).
- **An answer is drawn only when the run under the cursor still has the id that was asked for, and with the values that its row has at that moment.** The table moves its cursor some messages before the app hears of it, and a slow trace spans refreshes that change `status`.
- With eager tasks (a real terminal, Python 3.12 and later) `run_worker()` may return after the work has gone on, or has ended. So what a worker reads, such as the id asked for, is set before the call.
- **From the first pane that a refresh draws to its trace request there is no `await`.** So no key and no selection sees half a refresh. An invariant with a comment in the code.
- **A rebuild posts no highlight event:** `update_sessions` and `mark_malformed` of the Sessions pane work inside `prevent(DataTable.RowHighlighted)`, without an `await` in it. This also ends two of the three trace requests of a refresh.
- **Leaving.** With `q`, Textual cancels the workers first and unmounts the app then; when `run_test()` is left without `q` it is the other way round (probe). So `on_unmount` cancels a worker only when nobody has, waits until both have **ended**, 0.5 s at most, and then closes the client, once.
  The wait swallows the workers' own errors inside itself, and is not cancelled when the time is over: that would print a traceback, and on Python 3.10 cancel the client's call again (reviewer).
- **`action_refresh` stays a coroutine** that returns before the refresh is done (contract item 4 of the spec).
- **M4.** `keys.py` is also run on the first slice that works; every output is kept, and a press over 1 s there counts. Then the ticket stops and the promise goes back to the user; no other design is tried without them. Trials of the reviewer with a corrected prototype: 0 of 104 presses over 1 s, the slowest
  0.92 s, at loads from 2.0 to 4.6, without `poll` at 80x24; today's code 3 of 56. Promising, no proof.

**Contract list, beside the ticket's own items:**

- An exception of the client is no longer raised out of `await app.action_refresh()`; it ends the app.
- The calls of an injected client are cancelled, also when nothing replaces them. A call that goes on after that may be cancelled more than once, with `q` too, and `aclose` can be called while it still runs.
- **A client that swallows every cancellation still holds `app.run()`,** without a limit: `asyncio.run` waits for what is left. The app's own wait ends after 0.5 s. The shipped client raises at once.
- What happens when a call raises something else because it was cancelled: see "For the user".
- `app.workers.wait_for_complete()` in a subclass also waits for these two workers, and raises when one was cancelled. The names of the groups are not promised.

## For the user: one decision

**A client of one's own that raises another exception while it is being cancelled, when the user presses `q`.** AC-13 says that leaving gives return code 0; AC-14 says that an exception from the client ends the app with return code 1 and a traceback. Both cannot hold; today no call is cancelled, so the case is new. The
shipped client never does this. A departure from the spec either way.

- **A (proposed by the coordinating session and this session; one reviewer would go further and drop it after every cancellation, also after a cursor move):** what a call raises after the user has begun to leave is written to Textual's log and dropped: return code 0. Everywhere else AC-14 holds, also when a cursor move cancelled the call.
- **B:** every such exception counts: `q` gives return code 1 and a traceback.

**Answer: A.** Asked in this session on 2026-12-24: 「離開時，自製連線程式在取消中出錯，要照樣正常結束嗎？」 The user: 「照樣正常結束」. Row 16's last cases and their mutations follow it.

## Rows

"Held" means that the test's client does not answer until told. When a test ends or its limit passes, the client releases every call and holds no new one; otherwise a client that ignores its cancellation hangs the whole run (reviewer). The poll interval is 60 s unless a row says otherwise. "At once" means after
`pilot.pause()`, when the messages sent so far are handled, without the held answer. **Ticks by hand:** a subclass keeps the callback that the app gives to `set_interval`, a public method, and queues it with `call_later`; no clock, and no pause that would hide a queued tick.

**Each R row is also run on the code just before its slice, and has to fail there by its own assertion,** not because the app hangs: on today's code most rows only hit the outer limit of 20 s, which shows AC-07 and nothing else. A row that is green there becomes G with a mutation. Rows 7, 8, 13 and part of 14 may.

| # | Kind | Test intent | Criterion | Boundary conditions and expected result |
|---|---|---|---|---|
| 1 | R | While the first refresh is held, `1` to `5`, `p` and `q` take effect | AC-07; TR-22 | held `/introspection`; held `/health`. Health `(connecting…)`, the other panes as before the first answer. Here the hang is the failure |
| 2 | R | While a refresh from `r` is held, the same keys, and `Down` moves the cursor | AC-07; TR-23, K2-8 | held `/introspection`; held `/health` |
| 3 | R | While a trace is held, the same keys | AC-07; TR-24 | after a cursor move, where `Down` moves the cursor again; after Enter |
| 4 | G | When the first `/introspection` fails no trace is asked for, and the next refresh fills the panes | AC-07; TR-73 | Health names the failure; the Inspector shows `(no session selected)`. Mutation: a trace is asked for without a row |
| 5a | R | `r` or a tick during a held refresh is not made up for afterwards | AC-08; TR-25 | ticks by hand, not paused: two ticks and one `r` during a refresh started by startup, by `r`, by a tick; after the answer and two pauses the count is unchanged; one more tick asks once |
| 5b | G | Meanwhile the count of `/introspection` stays 1 | AC-08; TR-25 | from the first slice on. Mutation: no slot |
| 6a | G | After a refresh that succeeded or failed the next one sends | AC-08; TR-26 | Mutation: the slot is never free |
| 6b | R | The same after `workers.cancel_all()`, and the cancelled one does nothing more | AC-08; TR-26 | cancelled while held; `r` in the same handler as the cancelling; a client that answers 0.3 s after its cancellation, **with and without a later refresh**: nothing of it drawn, no `/health`, no trace. Cancelled before it began: only without eager tasks, where it has sent nothing |
| 7 | R | A subclass's exclusive worker disturbs neither | AC-08; TR-74 | refresh and trace held; both are drawn afterwards |
| 8 | R | A held trace does not stop the refreshes | AC-08; TR-27, V2-16 | the real timer, 0.1 s: waits for the 3rd refresh, 15 s at most, with `asyncio.sleep`, not `pilot.pause()`; one trace request in all |
| 8b | R | The timer runs from the start | AC-08; TR-26 | ticks by hand: the first refresh is cancelled, the next tick asks |
| 9 | R | Paused during a refresh: it still draws; ticks send nothing; `r` and a selection work | AC-08; TR-28, V2-16 | two ticks by hand; the count after two pauses, and after 0.5 s more |
| 10 | R | Never more than one refresh and one trace unanswered and not cancelled, and each that is due is sent | AC-08, AC-09; TR-29 | all held: `Down`, `r`, tick, `Down`, Enter, `r`, tick, `1` and the focus on Sessions, `Up`: one refresh; traces r1, r2, r2, r1. The step before `Up` is added to TR-29's sequence: after Enter the Inspector is in front and `Up` moves nothing |
| 11 | R | A selection cancels the trace in flight, and an answer to an earlier selection is never drawn | AC-09; TR-30, TR-31, the request count of TR-32 | a client that answers after its cancellation; two rows with one id; **`move_cursor` and the answer in one step** |
| 12 | R | One trace request after each refresh, for the run under the cursor, and no highlight event | AC-09; TR-33, C2-13 | cursor on row 0, on row 3, on a row with a repeated id; **a new run arrives above the selected one;** the Sessions pane raises; the events are counted in a subclass |
| 13 | R | A refresh that ends while that run's trace is in flight sends none, and the answer is drawn | AC-09; TR-34, TR-76 | three refreshes during one trace, **in which `status` changes: the header has the new one.** The selected run is gone while its trace is held: cancelled, one request for the run now under the cursor, the late answer not drawn |
| 14 | R | Nothing to ask for: the trace is cancelled, its answer is not drawn, and the screen says so at once | AC-10; TR-42, TR-43 without `(loading…)` | the list becomes empty, or is no list, or the Sessions pane raises: `(no session selected)`; a row without a usable id, by a refresh and by a selection: the header and `?`; also with a client that answers after its cancellation |
| 15 | R | A trace cancelled by a subclass frees its slot, and does nothing more | C2-4, R2-9 | the next refresh, `r`, Enter; cancelled while held; the late answer without a new request: not drawn. Before it began: as in 6b |
| 16 | R | Leaving with work in flight | AC-13; TR-53 | `q` and `ctrl+q`: return code 0; leaving `run_test()`: `None`. Refresh, trace, both held. **In this order: cancelled, ended, `aclose`, once,** also for a call that takes 0.3 s to end. A client that answers 0.1 s and 0.8 s after the key: no request after the key, watched for 1 s, with ticks. One that never ends: the app is over within 5 s, each call cancelled once by the app. Through `app.run(headless=True)` too: nothing on stderr. On 3.10 by hand as well. The exception while cancelled, as the user decided: return code 0, nothing printed, one line in Textual's log, also when it comes after the 0.5 s; after a cursor move it still ends the app, and one from before leaving is not hidden (both green before the change: G) |
| 17a | G | An exception in the client ends the app with return code 1, its traceback is printed, `aclose` is called once | AC-14; TR-55 | `MemoryError` and `RuntimeError`, in a refresh and in a trace; a trace that crashes while a refresh is held. Mutation: `exit_on_error=False` |
| 17b | R | `run_test()` raises `WorkerFailed` with the original in `error` | K2-3 | the same |
| 18 | R | `on_worker_state_changed` of a subclass sees the two workers | C2-13 | refresh, trace |
| 19 | P | The pages: `r` does nothing while a refresh runs; the prompt can wait for a name lookup after `q`; the sentence that only 0.7.1 may stop reacting becomes true with this ticket: read it again | AC-15; TR-58, TR-59 | both languages. Until then `main` still stops for up to 5 s for each request after `r` (4.82 s, measured by the coordinating session) |
| 20 | stage 8 | `startup`, `startup-health`, `refresh`, `highlight`, `select`, `late-answer`, `quit-poll`, `quit-startup`, `quit-refresh`, `quit-trace` (Python 3.13 and 3.10), `control`; all other scenarios as guards | AC-17, AC-19; TR-62, TR-65, TR-66, V2-2 | `late-answer` fails when the Inspector does not show r1 with its trace, and when it shows r0 after r1 |
| 21 | stage 8 | M4's 1 s with the slowest answer known | M4 | `measure/keys.py`: `poll` and `r`, at 140x40 and 80x24, 20 pairs each, with the wheel of the **last** commit. Status 1 is not repeated; status 2 three times at most for each of the four; an early run over 1 s counts |

Rows 5a, 6b, 10 and 16 run with eager tasks too on Python 3.12 and later; row 16 only for "both held".

**Existing tests.** With a prototype and no change to the tests 275 of 279 pass (reviewer): the stubs answer without suspending, and every `action_refresh()` already has a `pilot.pause()` behind it. So:
- the five calls of private methods, in four tests, become `r` and a tick by hand;
- these pass although the refresh they ask for never happens, and get an assertion that it did: `test_a_poll_keeps_the_cursor_on_the_selected_run`, `test_a_poll_raises_no_deprecation_warning`, `test_a_malformed_part_changes_only_what_shows_it` (two cases), `test_the_health_pane_names_what_failed[both-ok]`,
  `test_new_tabs_retain_last_good_data_on_outage`, and the two "a tick while paused sends nothing";
- no other test changes. Where a new test needs to wait for a refresh with a slow client: until the count of `/health` is above the count before the key and two pauses in a row show no new call and none owed, 5 s at most. The spec says that tests do not read `app.workers`; none does.

**Mutations**, beside those named: refresh, trace in the default group; the slot by `is_finished` alone; no look at the cancellation after `/introspection`, after `/health`, after a trace; a tick queued instead of dropped; the timer started after the first refresh; a rebuild that posts events, also in
`mark_malformed`; `prevent` around the whole refresh; the trace for the id at the old index; a rebuild that restarts the trace of the same id; none asked for when any trace is in flight; an answer drawn for another id, or with the row's old values; the client closed before the calls ended; `aclose` twice; no limit to the
wait; Enter that sends nothing when the row is the same; nothing drawn when the list is empty; and the one that belongs to the user's decision.

## Not covered

A name lookup that hangs after `q` (S8; on the page). Terminals other than tmux, Windows. That a single drawing step can take 0.3 to 0.45 s with the slowest answer stays (T-0056). A subclass that overrides private methods, or awaits `action_refresh()` in its own `on_mount`, which fails today too. Other versions of
Textual within `>=8,<9`. Whether the token shows in the traceback of a worker is T-0054's; the frames differ from today's.

## Departures from the spec

1. AC-14 has an exception, by the user's decision above: what a client raises after the user has begun to leave does not end the app with return code 1.
2. Row 10 adds two steps to TR-29's sequence of keys, without which its last key does nothing.

Not a departure, but the user gets one sentence about it with the pull request: TR-30, TR-31 and the request count of TR-32, which `ticket-rules.md` gives to T-0055, are met here, because the ticket's Deliverable and `late-answer` need them. Both tickets get a note; in T-0055 those become G rows.

## Changes since

- **The app cancels no worker when it is left.** The design above said that it does when nobody has. A mutation showed that Textual cancels them in both ways of leaving; the app only waits (`stage6.md`). Row 16's results are unchanged.
- Rows 9 and 16: the timer never fires in these tests, so watching the clock for longer shows nothing. Row 9 sends two ticks by hand while paused. Row 16 sends none: once the app has closed its queue Textual drops them. In the few milliseconds between the key and the cancelling a request can still go out, accepted as C6 of the security review.
- A `q` that is handled after a crash leaves return code 1 (F1 in `stage6.md`). A crash whose exception has no `repr` ends the app as any other (the outside check).
- **It waits for every worker of the two groups,** also for a request that another one has replaced (stage 6).
- The user's answer above, with its cases in row 16.
- Known and not solved here, from the security review (C5): a name lookup runs in a thread that nothing can cancel. When the resolver does not answer, moving the cursor again and again fills the threads for lookups, a limited number, and the shell prompt waits for them after `q`; the page says the latter. An address with an IP has neither.

## The challenger's objections

`harness-challenger` (`claude-opus-5-6`) on the first draft: conditional; it would block on O1 to O6. It ran nothing; O1 and O3 were run here afterwards.

| Id | Objection | Answer |
|---|---|---|
| O1 | a worker cancelled before it began never counts as finished, so refreshes stop for ever | **right,** run: state `RUNNING`, `is_finished` false, `is_cancelled` true, on 3.13 and 3.10. Slot rule changed; rows 6b, 15 |
| O2 | the spec frees the slot when the refresh is cancelled, not when it has ended | taken: the rule; the numbers of the second draft are gone again, see below |
| O3 | with `q` the workers are cancelled before the app is unmounted | **right,** run for both ways of leaving. The first draft had measured only the other one. Design and row 16 changed |
| O4 | the wait has no limit and can raise | taken: 0.5 s, and nothing it raises gets out; rows 16, 17a |
| O5 | the fallback for M4 breaks the ticket's rule | taken: removed |
| O6 | row 14 does not say what the screen shows | taken |
| O7 | rows marked R that are green today; hanging red tests | taken: rows 4, 5, 6, 17 split or marked; outer limits |
| O8 | the count of 22 is wrong, and the tests must not read workers | taken: counted again; the helper of the second draft is gone, see below |
| O9 | time limits that flicker on CI | taken: `pilot.pause()` decides |
| O10 | `mark_malformed` still posts an event | taken: row 12 |
| O11 | the contract list misses items, and one has no test | taken: list above, row 18 |
| O12 | eager tasks in a real run, none in the pilot | taken: four rows run with both |
| O13, O14, O15, O16 | a coroutine object; `Down` after Enter; "counts only when"; which method the three share | taken |
| O17 | less room for M4 than the draft says | taken: measured on the first slice. The known figures: 18 presses at 140x40, the slowest 0.86 s on a busy machine; none at 80x24 |

## The review of the second draft

| Finding | Answer |
|---|---|
| a cancelled call without a successor goes on, also after `q` (AC-13) | design changed: each worker looks at its own cancellation; the counters are gone; rows 6b, 15, 16 |
| an answer under the wrong run, or with old values | design changed; rows 11, 13 |
| "cannot hold `q`" is false under `app.run()`; the probe's way of waiting | contract list; design; row 16 through `app.run()` |
| an exception raised while cancelled | the user's decision |
| six wrong implementations survive | rows 5a, 8b, 12, 13, 16; mutations |
| rows that cannot be as written: 5a, 6b and 15 with eager tasks, 10, 16's return code | corrected |
| "red" that is only a hang | each R row on the code before its slice |
| the helper returns too early and is hardly needed; tests that pass without a refresh | helper reduced; seven tests get an assertion |
| times | row 8 three refreshes in 15 s, row 16 5 s |
