# T-0070 test plan (approved, second draft)

Ticket: `.proj.tickets/0005-tui-availability/T-0070-steps-not-asked-again.md`. Base: `6a686bc`.

**Approved by the user on 2026-12-27,** at `03823b6`, before any test and any product code; in the coordinating session, which relayed it. Question: 「要核准 T-0070 的測試計畫（包含上面的畫面改變與代價），開始實作嗎？」 Answer: 「核准，開始實作」.
Shown above the question: decisions 1 to 4 as far as they can be seen, the sense of both texts, the extra `Enter`, what the first request still costs (30 dashboards included, by calculation), the old steps that another server's run can show, and that the corrections for T-0074 and the line on Colab and the manual are in this pull request. **They have not read the plan itself.** The merge stays with the user.
`challenger.md` holds the challenger's report on the first draft and the answer to each objection.

## Measured with a prototype

`probes/prototype.diff` (the second one) in an environment of its own, against a wheel of `6a686bc`; real `cantus serve` with `bearer`, real dashboards in tmux, Python 3.13.11, Textual 8.2.8, one Mac (M1, 8 GB), one reading each.

Another client asks for `/health` again and again (`probes/watched.py`, `watched.txt`). Share of the time that it waits, in windows of 10 s:

| Name, three dashboards | `main` | Prototype |
|---|---|---|
| 50 MB, under the cursor | 92, 94 %, up to 2.2 s | 20 %, then 0 % (0.01 s) |
| 200 MB, under the cursor | 96, 99, 100, 100, 100 %, up to 9.8 s | 96, 5 %, then 0 % (at most 0.02 s) |
| 200 MB, the dashboards open before the call | 94 %, then 100 % four times, up to 9.8 s | 93, 58 %, then 0 % (0.01 s) |
| `a`, under the cursor; 50 MB in the second row | 0 % | 0 % |

**What stays,** the waiting in all until it is over: 50 MB with 1, 3 and 10 dashboards 0.5, 2.0 and 5.9 s; 200 MB with 3 dashboards 10 s, and 15 s when they were open before the call. So about 0.6 s for each dashboard with 50 MB and 3 to 5 s with 200 MB, once.
By calculation, not run: with 30 dashboards about 20 s, and 100 to 150 s. (Too low for a busy machine: the ticket has the range of all readings since.) While that lasts, the steps of usual finished runs can be late too, and then need `Enter`.

On `main` all three dashboards said `up` with 200 MB here; the coordinating session saw none, and up to 54 s. How bad it is depends on the machine.

An honest Tool that holds the server (`probes/slow_tool.py`, `slow_tool.txt`; the builds ran at the same time):

| Tool | `main` | Prototype | Without decision 4 |
|---|---|---|---|
| 20 s, the steps of a finished run are on the screen | `timed out` after 16 s, the steps again after 20 s | the steps stay | `timed out` after 16 s, until `Enter` |
| 12 s, the user moves to another finished run meanwhile | `timed out` after 5.8 s, the steps by themselves after 12 s | `timed out; not asked again …` until `Enter`: **the price** | not run; the rule does not apply |
| 12 s, no move | the steps stay | the steps stay | not kept |

A refresh waits 5 s for each of its first two requests before it asks for steps, so decision 4 matters for a Tool of about 15 s and more.

Keys (`probes/focus.py`, `focus.txt`, `6a686bc`, headless): at the start `Enter` asks for nothing, because the tab bar has the focus. After `Tab`, `Enter` leads to the Inspector and nothing has the focus: `Enter` there, or `1` and `Enter`, ask for nothing.

The existing tests of the app, the background work, the Inspector, the failed answers and the page pass with the prototype (441, Python 3.13, run in seven parts; the output was not kept). Most of their rows say `running`, so they say little about ended runs.

## Decisions

1. **What stops the asking.** The answer was too large or late, and the run had ended **when the request was sent**. Read at the time of the answer instead, a run whose request was late just before it ended would never show its steps.
   "Ended" is the status `completed` or `error` in the row, the two that `cantus serve` has. Any other status counts as still going.
   **And without a new list nothing is asked.** The row can be old: a server that is held gives no list either, and the row says `running` for as long as that lasts. So after such an answer, for a run of any status, a refresh asks for the steps only when it brought a list. The first prototype lacked this and asked at each refresh (the challenger's O1).
   For a run that is still going this leaves out requests to a server that does not even give its list; the text on the screen is the same as today.
2. **What asks again.** `Enter`, or a new selection. `r` does not: it is a refresh, and the decision names `Enter` and a new selection.
3. **`Enter` also works in the Inspector.** Today it does something only while the Sessions table has the focus. The table has none at the start, and none after `Enter` has led to the Inspector: whoever reads the text there and presses `Enter`, or `1` and `Enter`, gets nothing (`probes/focus.txt`).
   So `Enter` in the Inspector tab asks again, but only while the asking has stopped; at any other time the key goes on to whoever used it before, a subclass's `key_enter()` included. This is a new key binding of `CantusTUI`, a contract item; its method is private. A subclass with a binding of its own for `enter` replaces it.
4. **Steps that are there stay when a later request is late.** They stay on the screen, and refreshes stop asking. Today `timed out` takes their place until the next refresh brings them back; if the asking stopped with that text, a Tool that holds the server for about 15 s or more would take the steps away until somebody presses `Enter`.
   The steps of an ended run do not change in `cantus serve`. **The screen does not say that the asking has stopped here, an exception to A3,** because nobody waits for anything. Price: a server that adds steps to a run it calls ended (another one, or code that hands its own stream to `SessionTracker.finish()`) shows the old ones until `Enter`, without a word when only the steps are late. The same after an `Enter` that is late again.
   An answer that is now too large replaces them with its text.
5. **Not proposed:** a pause that grows between two tries, or a number of tries. Each try costs the server as much as the first, and the user decided for `Enter`.

## Text

One line in place of the steps, in the Inspector:

- `timed out; not asked again. Press Enter to try again.`
- `response too large; cannot be shown, and is not asked for again.`

The second names no key: the steps of an ended run stay too large, so `Enter`, which works there too, can only fail, and makes the server build the answer once more for everybody. The pages say so.
While it asks again: `(loading…)`. For a run that is still going the line stays as it is today. `FetchResult.error` and its constants do not change; `problem` of `InspectorPane.show_run()` gets the new lines (contract item, P4 of the guide).

## Design

`cantus/tui/app.py` only, about 40 lines (`probes/prototype.diff`): three flags beside `_below` (the steps are final; the last answer was too large or late; the run had ended then), dropped by a new selection; the request carries whether the run had ended; a refresh that leaves the steps alone returns after it has drawn the header; the binding. The flags are set after the text is drawn, so a pane that fails to draw is asked again as today. `cantus serve`, the client and the panes do not change.

## Rows

New file `tests/tui/test_not_asked_again.py`, through `CantusTUI` with the held client of `tests/tui/held.py`, unless a row says otherwise. Rows 1 to 4 also with eager tasks.

| # | Kind | Test intent | AC | Boundary conditions, control or mutation |
|---|---|---|---|---|
| 1 | R | After the failure no refresh asks again | A1 | too large, late; `completed`, `error`; three ticks and `r`; the lists are still refreshed |
| 2 | R | `Enter` in the Inspector asks exactly once more, and a second failure stops it again | A2, A3 | after `5`, and after `Enter` on the row; both errors; `(loading…)` until the answer; steps that arrive are shown |
| 2b | G | `Enter` on the row in Sessions asks once more | A2 | also with refreshes paused. Mutation: a selection leaves the steps alone as a refresh does |
| 3 | R | The Inspector's last line is the text above | A3 | both errors |
| 4 | R | Steps on the screen stay when the next request is late, and are not asked for again | A4 | `Enter` asks, late again: they stay. Too large: its text takes their place |
| 4b | R | After an answer that was late or too large, a refresh without a list asks for nothing; the first one with a list asks once more, and then the asking stops | A1 | the row says `running`, the run has ended meanwhile; the list late, unreachable. After any other answer a refresh without a list asks, as today (exists: `test_inspector.py`) |
| 5 | G | A new selection asks | A2 | away and back; a list without the run in between. A refresh that only moves the run to another row does not. Mutations: every refresh clears the flags; a new selection counts as a refresh |
| 5b | G | Final steps of one run do not count for the next: A shows its steps, B is late: B has the text | A3, A4 | Mutation: a new selection does not clear the flag |
| 6 | G | A run that is still going is asked for at each refresh, and its line is `timed out` | A5 | each refresh brings a list; `running`, an unknown status, none, a list as status. Mutation: "ended" is always true |
| 7 | G | A request sent while the run was going, late, answered after it ended: asked for again, and the steps are shown | A5 | Mutation: "ended" is read when the answer comes |
| 8 | G | Every other failure of a finished run is asked for at each refresh, with the text of today | A5 | compressed, unreachable, no connection in time, `404`, `401`, `500`, invalid JSON, an id that is refused. Mutation: each error stops it |
| 9 | G | A usual finished run is asked for at each refresh, as today | A5 | Mutation: an answer stops it |
| 10 | G | `Enter` in the Inspector does nothing while the asking has not stopped, nor in another tab, and a subclass's `key_enter()` is still called; held down, it has one request on its way at most | A2, A5 | Mutations: without the test of the flag; without the test of the tab; the key is swallowed |
| 11 | G | Steps that came while the run was going do not count as final | A4 | late after it ended: the text is shown. Mutation: any steps count |
| 12 | G | The header follows the refreshes although nothing is asked | A5 | another source in the row. Mutation: the refresh returns before the header |
| 13 | R | Both TUI pages quote both lines | A7 | `tests/docs/test_tui_page.py`, en and zh-tw |
| 14 | P | the texts below | A7 | - |

## Texts (row 14)

- `CHANGELOG.md`, `[Unreleased]`: an entry for this change; the sentence on passwords in `--url` narrowed for J6 and J7; the known issue J3; one line that Colab is paused and pinned to 0.7.1, and that the interactive manual is off the site (T-0073).
- The guide: C5, A3 and A4 (the app may not ask at all), P4 (`problem`), the binding, the remaining risks for J3.
- Both TUI pages: the paragraph on the Inspector's texts, with its last sentence (press `r`); `Enter` and `r` in the table of keys; that `Enter` on steps that are too large only costs the server; the token warning for J3, and the crash report for J6 and J7.
- `reports/T-0074/test-plan.md` and `stage6.md` in `0000-maintenance`: all four rows were approved on 2026-12-27 (「核准並合入」).
- `chain-analysis.md`, the evidence report and OQ-028: J16 as it is after this ticket, and the line that epic 0005 is closed, once its conditions are checked: the ticket files of T-0069 and T-0070 on `main` with this pull request, B to D recorded.

## Stage 8

One wheel of the last commit with a shipped file, Python 3.13 and 3.10, tmux on one Mac; `main` at `6a686bc` as the control.

| What | Expected | Control |
|---|---|---|
| `probes/watched.py`, three dashboards, 50 MB | after the first requests: another client waits 0 %, all say `up`, the Inspector has the text | `main`: it waits most of the time |
| the same, 200 MB | the same, with `timed out` | `main`: the server answers hardly anybody |
| the same, a small run; the 50 MB run in another row | 0 % throughout, as on `main` | - |
| the same, 200 MB, the dashboards open before the call | the same after the first requests | `main`: as above |
| `probes/slow_tool.py`, a Tool of 20 s | the steps stay | `main`: `timed out` for a while |
| the same, 12 s, the user moves to another finished run | the text, and after `Enter` the steps | `main`: the steps come by themselves |
| `Enter` on the text in a real terminal | `(loading…)`, one more request, the text again | - |
| the default scenarios of the harness | as at T-0069 | - |

The size of the first request of a dashboard is named to the user when the merge is asked for.

## Changes since the approval

- **Fixes of the reviews** (`stage6.md`): only steps that were really drawn, and at least one, count as steps that stay; a header that failed to draw is drawn again at the next refresh. Tests for each, red first.
- After the asking has stopped, a row that says `running` again does not start it. `cantus serve` has no such row; the plan did not mention the case, and the simpler code has no exception for it.
- `Enter` in the Inspector does nothing while the asking pauses only for lack of a list (decision 3 could be read otherwise).
- Both pages say more than the plan's list: that very large steps can also be late, and that a login without `@` and the host sends the token to another computer (J6).
- The CHANGELOG lists the key and the new texts of `show_run()` as contract changes.
- Stage 8: the scenario `select` of the harness opens a run that is still going now, because the steps of a finished one stay (decision 4). The case with the dashboards open before the call ran on 3.13 only.
- After the pull request was opened: steps that come with a failed answer never stay, which only a client of one's own can hand over; a text that could not be drawn does not come back while the asking goes on; the private action has a name that no subclass meets by chance. Tests for these, and for cases that the checks of the pull request found without one.
- Row 9 is a case of the test of row 8. The tests of what fails to draw belong to no row.

## Not covered

- What the ticket lists under "What stays". Among it, an answer of such a run that a proxy on the way compressed, or cut off: that goes on at every refresh, because the decision keeps other errors as they are.
- Linux, Windows and other terminals at stage 8. The change has no part that depends on the system.
