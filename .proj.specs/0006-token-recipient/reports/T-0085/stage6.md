# T-0085 stage 6

2026-12-29, `68e8193...58725e3`. Two fresh `harness-reviewer`, one axis each; both read files and ran nothing. The session that had them made most of the fixes and ended; another one took over, compared every finding with the fixes, and finished them. **Standards:** no high, 5 medium (M), 20 low (L), 5 smells. **Spec:** 1 high, 5 medium, 13 low (S). Stage 7: `../../review/security-T-0085.md` (C).
"Fixed" means `d0d4278` (code, tests), `09a44f7` (pages) or the commit that has this file (records).

| ID | Finding | Disposition |
|---|---|---|
| S1, M1 | A student's text from `panic()` in a callback, a timer or a thread became LEFT-OUT, status 1 | fixed, red first: `panic()` looks for an exception, not for its caller. Siblings: `error_console.print` through `call_later` (fixed); the same as the function of a thread worker, found while checking (fixed, red first); an `on_…` method is code of the program itself (right already); the bare method as the callback of `push_screen()` or of a `Signal` still gives LEFT-OUT (dropped: nobody prints to stderr that way while a screen is drawn, and nothing leaks) |
| S2, L10 | The code refused what the committee had left as a named risk | fixed with S1: the risk is as named, and `exit(message=…)` stands beside it. T-0089 names it to the user |
| S3, M5 b | No contract list | fixed, in the ticket |
| S4 | The check for colours could not fail | fixed: a test with `FORCE_COLOR`, and a mutation |
| S5, L17 | Mutations of rows 5, 7, 19 are not the approved ones | fixed for 5 and 7; 19 cannot be made on Python 3.13, see the plan |
| S6 | A run with a closed stderr once did not end; not named as a risk | fixed: named in the plan and to the user. Run 60 more times: all ended |
| S7 | A later Textual that uses `exit(message=…)`, or `error_console.print_exception()` | the second fixed (C-01); the first named beside the thirteenth way |
| S8, L11 | A subclass with a `panic()` of its own let an exception draw itself | fixed, red first |
| S9, L12 | `panic()` without arguments allowed the whole queue | fixed, red first |
| S10 | `App.exit(self, message=…)` and `App.panic(self, …)` go past our methods: LEFT-OUT in place of the text | dropped: `super()` and `self` work, and nothing tells such a text from a report of Textual's. In the contract list |
| S11 | An app object that has crashed does not run again; in 0.7.2 it did | run on both builds: in 0.7.2 the second run draws a dashboard that never gets data. Kept, a test holds it, in the contract list and the docstring: make a new app. (`d0d4278` brought the second run back; taken out again.) |
| S12 | Row 9 covered fewer places than planned | fixed |
| S13, M3 | Row 14 did not look for line, column and sentence | fixed, and a mutation |
| S14 | The page lacks `TEXTUAL_LOG` | fixed |
| S15, L3 | The page says that LEFT-OUT comes only after the screen was drawn | fixed |
| S16 | "On the screen" was planned and not changed | kept: it speaks of 0.7.1 and is right. In the plan |
| S17 | `CantusTUI` does not say what happens when it cannot make its client | fixed |
| S18, L18 | Files of other tickets and of the epic on this branch | kept: they hold the user's answers of 2026-12-29, which every ticket of the epic rests on, and what this ticket hands to T-0088 and T-0089 |
| S19, M5 a, c, L15 | Missing: coverage table, a run of `test_leaving.py`, a full run, the commit of the mutations, the status | fixed; too late for the first review |
| M2 | Mutations without a named message or a control; the one of row 19 hung | fixed: each names the assertion that fails, and the same test runs without the change |
| M4 | The record of red runs gave no reasons | fixed: run again by `red_green.py`. Rows 12b, 14 and 15 are guards for the end, the place and the mistake; on the product before the slice they were red for the variables. In slice 4 the test of `panic()` without words fails for a name that did not exist; its proof is the mutation |
| L1, L2, L4 to L8, L20 | Docstrings, comments and page sentences that say too much or too little | fixed |
| L9 | "Only `_fatal_error` is needed" | fixed in the plan: three more private names, and what happens without each |
| L13 | Row 10 promised more than it did | fixed: login of the URL and of the proxy in one run, where a proxy is used; the modes are in the plan |
| L14 | An assertion that cannot fail; a docstring that contradicts the plan | fixed |
| L16 | A line in `probes/stderr.txt` is not from the script | fixed: marked |
| L19 | No `Args` in docstrings | dropped: the methods beside it have none either |
| Smells 1, 2, 5 | An unused parameter; names; leftovers in `mutations.py` | fixed, but the two test files keep a runner each |
| Smells 3, 4 | A class for one attribute; a program of 200 lines in a string | dropped: the class keeps the token out of every `repr` and has its own docstring; the program has to run in a process of its own |

## Reviews of the fixes

**First,** one fresh `harness-reviewer` on `58725e3..09a44f7`, Standards and Spec: no P0, no P1, 11 P2. Security had its own (D-01 to D-08 in the security report).

| ID | Finding | Disposition |
|---|---|---|
| F1 | "Can run again" is not true | fixed: taken out, see S11 |
| F2 | The page: `TEXTUAL_LOG` gets the message of every failed request | fixed |
| F3 | With a stderr that nobody reads the status of the process may be 120 | run: 120, on 0.7.2 too. Kept, the test's docstring says so |
| F4 | A fixed wait for a thread worker in a test | fixed |
| F5 | More callers in Textual (`watch()`, `Signal`) | dropped, as with S1: rare, and nothing leaks |
| F6 | `log()`: the offset of a caller is lost; an error of stderr leaves | fixed |
| F7 | `panic(error)` by a program that ends with a status of its own counts as a crash | fixed; one form is left, in the contract list |
| F8, F9 | `exit(message=…)` as a risk; S10 | named; in the contract list |
| F10 | More variables of the environment change colours | fixed |
| F11 | The test of `panic()` without words was never red for its reason | its mutation fails at that assertion |

**Second,** another on `09a44f7..acf3667`, all three axes: no P0, no P1, 8 P2. All fixed (`3cbf399`, records), but for two rare forms of `panic()`: one in the contract list, one handed to T-0088.

**Third,** another on `acf3667..3cbf399`: no P0, no P1, 5 P2, all fixed as proposed: three assertions that were weaker than they could be or depended on the width of the terminal, and the sentence on `TEXTUAL_LOG`, which left out background tasks of one's own. **Fourth,** another on `3cbf399..f456249`: nothing found. The user is told the count.

