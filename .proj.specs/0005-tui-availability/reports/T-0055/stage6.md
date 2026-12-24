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
| S6 | No output of T-0049's mutations | low | They were still running; `mutations-T-0049.txt` |
| S7 | "unforeseen green" in `red-green.txt` is red | low | True: the first repair was not enough, and the run after the second was not recorded by itself. The whole file is green in "after stage 6" |
| S8 | The page says that rules come with the next release which 0.7.1 has | low | Fixed on both pages, after a look at `v0.7.1` |
| S9 | Two sentences on the pages have exceptions | low | Fixed on both pages |
| S10 | A test replaces a private function | low | Fixed: the case is gone. The other case of that test stays, although no row of the plan asks for it |
| S11 | `style` and a new width with wrapped lines were not tested in row 6d | low | Fixed, with a mutation |

## Standards

| Id | Finding | Impact | Disposition |
|---|---|---|---|
| S-1, S-2 | No coverage report and no contract list in the ticket | medium | Written now; the report should have been there before stage 6 |
| S-3, S-4, S-6, S-9 | As S10, S8, S6, S7 | medium, low | As there |
| S-5 | The mutation "free only when finished" did something else than its name | medium | Fixed: it is called "never free". The one that was meant is among T-0049's, and is run |
| S-7 | The docstring of `show_run` does not know `(loading…)` | low | Fixed; it also says that `data` can come again |
| S-8 | A wrong annotation in a test | low | Fixed |
| S-10 | Several tests were written in one step, and rows marked R were green | low | True. The plan expected it for 3, 6b, 9b, 10, 12, 13c and parts of 11 and 14; 4b, 13b and 14b were green too. All of them are G rows with mutations now |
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
