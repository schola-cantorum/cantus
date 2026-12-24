# T-0055, stage 6

Two `harness-reviewer` runs (`claude-opus-5-6`, fresh contexts, read-only) on `ec8de4c...74f11bf`, one for each axis. Neither ran anything. No finding of high impact. What was done about it is in the commit after `74f11bf`.

## Spec

| Id | Finding | Impact | Disposition |
|---|---|---|---|
| S1 | A key such as `Up` in an empty Sessions list puts Textual's cursor on row -1; the next refresh of a list that is still empty then drew a row of `?` | medium | **Fixed,** red first: `test_a_key_in_an_empty_list_leaves_it_empty`, with a mutation. This ticket had brought it |
| S2 | A subclass that moves the cursor after `super()` in `update_sessions`, and calls that itself, loses the answer on its way; the next refresh asks again | low | Not changed: the app cannot see such a call. In the contract list |
| S3 | Row 6 lacked "both", and `(loading…)` with no request on its way | low | Fixed |
| S4 | Row 15 lacked the text after a cancellation before the request began | low | Fixed |
| S5 | Row 14b was green before its slice and had no mutation; an answer after both moves was not tested | low | Fixed: the case and a mutation |
| S6 | No output of T-0049's mutations | low | They run again on the last code; `mutations-T-0049.txt` |
| S7 | "unforeseen green" in `red-green.txt` is red | low | True: the first repair was not enough, and the run after the second was not recorded by itself. The whole file is green in "after stage 6" |
| S8 | The page says that rules come with the next release which 0.7.1 has | low | Fixed on both pages, after a look at `v0.7.1` |
| S9 | Two sentences on the pages have exceptions | low | Fixed on both pages |
| S10 | A test replaces a private function | low | Fixed: the case is gone. The other case of that test stays, although no row of the plan asks for it |
| S11 | `style` and a new width with wrapped lines were not tested in row 6d | low | Fixed, with a mutation |

## Standards

| Id | Finding | Impact | Disposition |
|---|---|---|---|
| S-1, S-2 | No coverage report and no contract list in the ticket | medium | The contract list is written. The coverage report comes with the last measurements; it should have been there before stage 6 |
| S-3, S-4, S-6, S-9 | As S10, S8, S6, S7 | medium, low | As there |
| S-5 | The mutation "free only when finished" did something else than its name | medium | Fixed: it is called "never free". The one that was meant is among T-0049's, and is run |
| S-7 | The docstring of `show_run` does not know `(loading…)` | low | Fixed; it also says that `data` can come again |
| S-8 | A wrong annotation in a test | low | Fixed |
| S-10 | Several tests were written in one step, and rows marked R were green | low | True. The plan expected it for 3, 6b, 9b, 10, 12, 13c and parts of 11 and 14; 4b, 13b, 14b and 17b were green too. All of them count as G rows with mutations; the plan's table stays as it was settled |
| S-11 | No measurement of keys after row 6d | low | Left out: the coordinating session settled that only the last wheel counts. Stage 8 |
| S-12 | Google style in docstrings | low | Dropped: the package's own style, and mypy has the types |
| S-13 | The docstring of `update_sessions` is hard to follow | low | Fixed: a list |
| S-14, S-15 | Wording of the pages | low | Fixed |
| J-1 to J-3, J-5, J-6 | Names and comments of the new state in `app.py` | medium, low | Fixed: a named tuple, new names, a sentence on the private count |
| J-4 | One distinction is made twice in `_start_trace` | low | Dropped: the two halves stand before and after the cancelling, and joining them repeats that |
| J-7 | The header is made twice | low | Dropped: it is one line, and `show_run` keeps its signature |
| J-8 | A nested rebuild ends the outer one's flag | low | Fixed |
| J-9, J-10 | Comments and imports in `widgets.py` | low | Fixed |
| J-11 | Tests repeat helpers and three tests of T-0049 | low | The helpers are shared now. The tests stay: they ask for the text on the screen, the old ones for the requests |
| J-12, J-14 | Expected values that a test computes; names | low | Fixed, but for the comparison in `test_background.py`, where only that line may change and `before` would be left unused |
| J-13 | A fixed number of turns of the event loop before "is not drawn" | low | Kept: a mutation shows that it is enough, and the answer's own end is awaited or asserted first |

## The first delta review

One `harness-reviewer` (`claude-opus-5-6`, fresh context) on `74f11bf..8a731e4`, axis Spec. It ran nothing. No finding of high impact, none about behaviour that a user meets.

| Id | Finding | Impact | Disposition |
|---|---|---|---|
| F1 | The page's new sentence on repeated and missing ids leaves out when it does not hold | medium | Fixed on both pages |
| F2 | This file said "written", "is run" and "with a mutation" before the outputs were there | medium | True. Corrected above; the outputs are of the last code |
| F3 | The list of what comes with the next release was too short | low | Fixed: the section is about the next release, and says what 0.7.1 does |
| F4 | In row 6d a new size of the terminal no longer changed the pane | low | Fixed: the width goes back before the last steps |
| F5 | The test of the empty list did not reach row -1 with new rows | low | Fixed: a second case |
| F6 | The assertion on the cancelled request had got weaker | low | Fixed |
| F7 | Row 15 without eager tasks | low | Fixed |
| F8 | 17b was green too | low | Corrected above |
| F9 | The rebuild read a run id that it does not need | low | Fixed |
| F10 | `mark_malformed()` before the pane is mounted | low | Fixed: the two attributes have defaults in the class |
| F11 | Four comments or docstrings that are not exact | low | Fixed |
| F12 | The Chinese page has one word for two things | low | Fixed: the header is the first line there, as elsewhere on that page |
| F13 | A row without an id shows `?`, not `(loading…)` | low | Not added: the section on odd data explains `?` |

The security review (`review/security-T-0055.md`) brought two more changes of `widgets.py`: a selection whose text is gone, and the kept lines with a selection.

## The second delta review

One `harness-reviewer` (`claude-opus-5-6`, fresh context) on `8a731e4..a75ad0b`, security and availability first. It ran nothing. No finding of high impact.

| Id | Finding | Impact | Disposition |
|---|---|---|---|
| D1 | "Copies nothing" is not true: `Ctrl+C` then puts an empty text on the clipboard. The coordinating session had asked the same | medium | **Fixed,** red first (`copied: ('',)`). The pane now forgets a selection when its new text has nothing there, with Textual's public `Screen.selections`. The override of `get_selection` went, and came back with E1 |
| D2 | The outputs of mutations and of red and green are older than the code | medium | They are made again on the last code, and committed with it |
| D3 | A selection that is partly there still copies less than it marks | low | Not changed: Textual's own behaviour, as before |
| D4 | The security report says too much about the quick drawing: dragging still lays out every line | low | Corrected there |
| D5 | Kinds of selections, and its style, are not tested | low | Fixed: seven selections and another theme, with a mutation |
| D6 | Only the Inspector's selection is tested | low | Fixed: Health too |
| D7 | The new case of the empty list cannot fail without the bound | low | True: the result is the same there. It stays as a guard of the result; the other case has the mutation |
| D8 | The page's sentence on 0.7.1 covers too much | low | Fixed on both pages |
| D9 | The plan does not know the two changes | low | "Changes since" in the plan |
| D10 | `suppress` covers more than it needs | low | Kept, see E1: a pane of this package has no `render()` that raises it |
| D11 | `update_sessions` before the pane is mounted fails | low | Not changed: as before this ticket |
| D12 | The page's list of known crashes of 0.7.1 lacks the one of `Ctrl+C` | low | Noted for T-0057 in the ticket |

## The third delta review

One `harness-reviewer` (`claude-opus-5-6`, fresh context) on `a75ad0b..716ba25`. It ran nothing.

| Id | Finding | Impact | Disposition |
|---|---|---|---|
| E1 (F1) | The text gets shorter **while the mouse still selects**: the next move selects again from the old place, and `Ctrl+C` ends the app. `a75ad0b` had a guard against that | medium | **Fixed,** red first, with a real drag: `get_selection` has its guard again. `Ctrl+C` empties the clipboard then; see G1 and G2 |
| E2 (F2) | A selection that has only the end of a line left stays, and `Ctrl+C` empties the clipboard | low to medium | **Fixed,** red first |
| E3 (F3) | A double click on a row of a table selects "all" of it for Textual, and `Ctrl+C` then empties the clipboard | low | **Not so,** see G3: a double click selects nothing |
| E4 (F4) | No test uses the mouse any more | medium | Fixed: the test of E1 does |
| E5 (F5) | `is_attached` has no test | low | Dropped: a pane that is not in an app shows nothing |
| E6 (F6) | A pane can be drawn once more when a selection goes | low | Accepted: once, and only then |

## The fourth delta review

One `harness-reviewer` (`claude-opus-5-6`, fresh context) on `716ba25..46527aa`. It ran nothing; this session ran G1 to G3 with a mouse in the pilot. That `Ctrl+C` never raises holds for the text panes.

| Id | Finding | Impact | Disposition |
|---|---|---|---|
| G1 | A drag from a pane's border below its text raises too without the guard, though no text has changed | low | True, run. The docstring says so now, and a test does it |
| G2 | A drag over the empty space right of a line selects nothing, and `Ctrl+C` empties the clipboard | low | True, run. Textual's own behaviour, as before; the records name it now |
| G3 | A double click on a table does not do what the third review and the ticket said | low | True, run: it selects nothing. Corrected |
| G4 | The test of the drag does not say what is copied | low | Fixed |

After it only a docstring, two tests and these records changed.

## The last check, of that docstring and those tests

One `harness-reviewer` (`claude-opus-5-6`, fresh context) on `46527aa..85bf1ed`. It ran nothing. All of low impact; no shipped file changed after it.

| Id | Finding | Disposition |
|---|---|---|
| H1 | The icon in Textual's own header, once that has been made tall by a click, has the same crash (from reading) | Not of this ticket; the records speak of the text panes now |
| H2, H3 | The contract list and the security report were not exact on what is "as before", and on the border | Corrected |
| H4 | The test of the border does not assert that Health has three lines | Dropped: without the guard it fails, a mutation shows it |
| H5 | Two tests depend on how Textual 8.2.8 finds an offset and copies an empty text | Kept: if another version changes that, the guard has to be looked at again |
| H6 | The outputs of the mutations are not there yet | Committed with the last records |

