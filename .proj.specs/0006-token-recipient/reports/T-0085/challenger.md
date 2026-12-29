# T-0085: the challenger's objections to draft 1 of the test plan

`harness-challenger`, 2026-12-29, on draft 1 (not committed). Verdict: conditional; its eight conditions are met in draft 2. It ran nothing; what is marked "run" was run by the author afterwards (`probes/`).

| Objection | Accepted | Answer in draft 2 |
|---|---|---|
| O1: TR-58 has no row | yes | row 20 |
| O2: "only the login of a proxy differs" is missing, and where | yes | row 10 |
| O3: the list for the oldest Textual misses rows | yes | rows 11 to 21 |
| O4: findings without a row (C2-6, C2-10) | yes | rows 7, 21, 22; ids in the table |
| O5: the row on the URL is one assertion; six tests that would wait 30 s each | yes | part of row 9; the six are removed |
| O6: the row on a failed worker is green on 0.7.2 | yes | row 15 is G |
| O7: the mutation of the nested answer proves nothing | yes | row 24: together with `_Kept`; an assertion that cannot fail goes |
| O8: the row on stderr could not fail | yes, run | row 21 is R: on 0.7.2 the error leaves `run()` |
| O9: Rich copes with a `str` that raises; bad notes fail when the report is drawn | yes | row 12; the report is turned into text when it is made |
| O10: row 10 is red for another reason than the token | yes, run | said in the row; its control is the proof |
| O11: rows that are red in part only | yes | marked in rows 2, 6, 13, 18, 21 |
| O12: some CSS mistakes have no drawing to compare with | yes | the table below the rows; one loss is named |
| O13: a test wants "1 of 2 errors shown" | yes | the note has these words |
| O14: two controls prescribe how the URL is tried | yes | said below the table of changed tests |
| O15: a report that comes through `panic()` is printed | yes, run: true | **named as a risk, not built.** Refusing it would refuse what a student prints on purpose |
| O16: the public `App.exit()` needs fewer private names | yes, run on both versions | point 2 of "What changes" |
| O17: `hooks.txt` did not come from `hooks.py` | yes | written anew, run again |
| O18: LEFT-OUT breaks at 80 columns | yes | point 3; row 11 |
| O19: nine smaller points | yes | rows 4, 5, 8, 9, 12, 19; docstrings; the bell; `aclose()` as a risk |
| O20: the exception that Textual hands over has the first one inside | in part | `sys.exc_info()` stays, because it needs no knowledge of `WorkerFailed`. `error_console` is on the contract list |
