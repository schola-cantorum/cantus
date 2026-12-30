# T-0088 stage 6

2026-12-30, `dc1d806...ab82052`. Two fresh `harness-reviewer`, one axis each; both read files and ran nothing. **Spec** (F): no P0, 1 P1, 12 P2. **Standards** (S): no P0, 2 P1, 16 P2. Stage 7: `../../review/security-T-0088.md` (C).
"Fixed" means `2aee8ea` or the commit that has this file.

| ID | Finding | Disposition |
|---|---|---|
| F-01 (P1), S-04 | No contract list, coverage table, `stage6.md`, records | fixed: all are here |
| S-01 (P1) | The three points from the check of #153 stand in no plan | fixed: rows 22 to 24 of the plan, with who asked for them |
| S-02 (P1), S-03 | Tests of time went by the clock on the wall, and named systems that nobody ran | fixed: seconds of the processor; the docstrings name what CI runs. The second that a user waits is judged in stage 8 |
| F-02 | The page promised the forms of Python and of a URL everywhere | fixed: only in the messages of libraries and in reports. The form that keeps `/` is masked as well now |
| F-03 | A `}` that is missing at the end had no line of CSS | fixed, with a test: the last line. The page says that a mistake in a group has no such lines |
| F-04, C-01 | A token with `;` in it, or any that a library shortens, leaves a part in a report | not masked; the page says so. Siblings looked at: Textual's markup and CSS errors, Python's `int()`. The app's own panes parse nothing. Named to the user |
| F-05, C-02 | Any number of empty notes was drawn | fixed: each costs one character at least. Siblings: messages, members of a group and exceptions are always one each; their number is the accepted limit |
| F-06 | The notes of the outermost exception were drawn again under each cause, and used up the limit of the report | fixed: once. **A visible change beside the plan:** 0.7.2 repeats them, which is Rich's doing. Named to the user |
| F-07 | Cases that the plan names and no test had | fixed: three more fixed texts, all seven panes, "every third distance". CSS stays at 200,000 characters for one of the two errors, because Textual itself reads long there |
| F-08 | Two mutations of the plan are not tried | "an exception that is its own cause counts as a circle" changes nothing that can be seen: the link is cut and put back, and the report is the same. "Textual's drawing" would bring back the function that went; the red run is that case |
| F-09 | A test changed that the plan does not list | below |
| F-10 | The log of `TEXTUAL_LOG` was not in the list | fixed |
| F-11 | The desktop quickstart still says that the TUI can show the token | moved to T-0089, which reads all pages of TR-71. It errs on the safe side |
| F-12, S-07 to S-09 | Wording | fixed |
| F-13 | The command prints the token | fixed: a warning in front of it |
| S-05 | The committed plan says that there are inputs which are not public, and of what kind | not changed here: approved and pushed before this session. Put to the coordinating session |
| S-06, S-10, S-11, S-14, S-15, S-16, S-17 | Line length, comments, a helper, `MASK` in two places, 10 s for a process | fixed |
| S-12 | An unfinished line in `probes/mask.txt` | fixed |
| S-13 | `_masked` had two meanings | fixed: the attribute of a pane is `_mask`. `Mask.start` stays |
| S-18 | Two columns of `red_green.py` are always the same | dropped: the script is the one of the tickets before |

## How it was done

- **Red before green:** `red-green.txt` is a run of the new tests on `dc1d806`. While the code was written the panes, `error`, the report's messages, CSS and circles each had their red run first, but **the tests of the report (rows 12 to 19) were written together and the product followed in three steps**, not one row at a time as the plan says.
- **Controls that find a secret,** run alone on `dc1d806` before any product change, 29 passed: in `test_no_secret.py` the three "without the replacement" and "every form"; in `test_crash.py` "Textual's own report" and "without the replacement"; in `test_crash_report.py` the reports by Textual, what a subclass says at the end, the methods of the console, what a program prints itself.
- **Old tests that changed.** As planned: `test_the_drawing_of_a_css_mistake_has_no_colour_code` went. **Not in the plan:** `test_crash.py::test_without_the_replacement_it_does` lets the client's exception out and looks for the token, which the report masks now. It runs without the mask, and once with it. All others of `tests/tui` are unchanged and pass.
- **New ground:** `httpx._urls.idna` is replaced in one test; the old `idna` 2.8 was run by hand (`red-green.txt`, end).

## Reviews of the fixes

**First,** a fresh `harness-reviewer` on `ab82052..2aee8ea`, Spec and Standards: no P0, no P1, 5 P2 (E). Security had its own (`security-T-0088.md`).

| ID | Finding | Disposition |
|---|---|---|
| E-01 | CSS that ends in an indented `"""` showed a blank line when a `}` is missing | fixed, `d7eb8d8` |
| E-02 | The line breaks of empty notes do not count for the 50,000 of a report, so each member of a group can have 10,000 of them | dropped: each exception has its limit, and the number of exceptions is the accepted one. Counting them would cut the fifth long message |
| E-03, E-05 | "A group of errors"; two sentences without an assertion | fixed |
| E-04 | A wait that costs no work of the processor passes the tests of time | right, and named here: that `q` ends within a second is judged by stage 8 only. The plan says 2 s "on Windows" too; no CI job runs these tests there |

The security pass proposed two sentences, on other signs in a token and in the docstring of `CantusTUI`: both taken.

**Second,** on `2aee8ea..d7eb8d8`: no P0, no P1, 3 P2 (G). G-01, other line separators, and G-03, an awkward sentence: fixed in `791b96a`. G-02, a mistake on a blank line in the middle would show the last line: dropped, no way to it through Textual was found.

**Third,** on `791b96a`: right; its new test case could not tell the old code, which had been seen by then (`c2b8dd1`; run on `d7eb8d8`, where it fails). A change of a test only, not reviewed again. The user is told the count: three reviews of the fixes, and the security pass.

**After the pull request was opened** the coordinating session measured the public shapes at up to 1.3 s on a crowded computer (limit 2 s). The tests of time now pass when one of three tries is in time. **Fourth review,** on that diff (tests only): right, no P0, no P1, 3 P2. The message names the slow place again, and a try of more than 10 s ends the test: both fixed. A product that is slow only the first time would pass: named here; nothing in `cantus/tui` keeps anything between two reports, and stage 8 judges a first report. **Fifth,** on those two lines: right; that the docstring does not name the 10 s was left, the code beside it does.
