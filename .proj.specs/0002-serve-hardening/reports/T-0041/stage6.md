# T-0041 — stage 6 findings and dispositions

Review of `84c1d13` against base `main` `3ac4c51` (seven commits, working tree clean; the packet
held the 2427-line diff). Two fresh `harness-reviewer` invocations, one per axis, on 2026-12-22;
neither had a shell. The branch did not change until the stage-6 and stage-7 reviewers had all
reported; fixes were prepared in a separate clone meanwhile and are in `60bfb05`.

Dispositions: **fixed**, **moved**, **dropped** (with the reason). They are the main session's
recommendations, which the user asked to be followed (standing instruction, 2026-12-15).

## Standards axis

| Id | Finding | Sev. | Disposition |
|---|---|---|---|
| S-1 | `mutations.txt` did not name the change, the selected tests or the failing test | med | fixed: each entry has the change, the check, the failing test with its line, and a control |
| S-2 | 50 malformed cases, not 49; the two whole-snapshot cases compare 6 panes, not 7 | low | fixed: the count is 62 now, and the report says which cases leave Health out |
| S-3 | "Measured coverage" held mutations only | low | fixed: line and branch coverage added |
| S-4 | The plan was approved under a standing instruction, and the revision did not go back to the challenger | med | recorded: true, and stated in the plan's header; the user's instruction of 2026-12-15 is explicit ("follow your recommendations for every later decision ... until the epic ends"). Named to the user with the PR |
| S-5 | The notes changed row 2's seam and added public methods and parameters after approval | med | recorded, as S-4: each is in the notes and in the ticket's contract list. Row 2 as approved could not fail on the base |
| S-6 | Contract list incomplete (`.body` text, `reachable`'s meaning, `INVALID_RUN_ID`, `short_id`) | med | fixed: all four listed; `INVALID_RUN_ID` is in `__all__` |
| S-7 | The ticket's zh-TW section was out of date | low | fixed |
| S-8 | The page quoted `/health unreachable`; the pane draws `— /health unreachable`, and the test compared an internal function | low | fixed: the test compares the page with what the pane draws |
| S-9 | D33's `display()` and the "existing `FakeClient`" differ from the code | low | fixed in the plan's notes |
| S-10 | Docstrings behind the behaviour | low | fixed |
| S-11 | `stage8/` did not exist yet | low | fixed: it does |
| S-12 | zh-tw heading without an English anchor | low | fixed |
| S-13 | New test modules without the deprecation guard | low | fixed |
| J-1 | Three functions branch on `(ok, status, error)`; one compares an error text | med | dropped: the text is the exported constant `INVALID_RUN_ID`; a result kind would be one more public field for three short functions |
| J-2 | The Health line is composed in two modules | low | dropped: S-8's test now covers the whole line |
| J-3 | Annotations say `dict` where anything is accepted | med | dropped: they say what a caller should pass; the module docstring says what happens otherwise |
| J-4, J-5, J-6, J-8, J-9, J-11 | Names, repeated `mark_malformed`, private Textual names in tests, test modules importing each other, long lines, a constant tied to the CSS | low | dropped: small, and each has precedent in the repository; J-11's comment is reworded |
| J-7, J-10, J-12 | Hard-to-read expression, needless import, page wording | low | fixed |

## Spec axis

| Id | Finding | Sev. | Disposition |
|---|---|---|---|
| F1 | A crafted step `index` showed `?`; TR-59 wants it literal, and the plan contradicted itself | med | fixed: text is shown; missing, null and other shapes show `?` |
| F2 | A slow answer can freeze the TUI (no overall deadline) | med | moved: older than this ticket; follow-up ticket (with F3, F16 and stage 7's C6, C7, C11) |
| F3 | No limit on the size of an answer | low–med | moved, as F2 |
| F4 | `nodes`/`edges` of `{}`, `""`, `0`, `false` counted as empty | low | fixed |
| F5 | A `null` workflow body read as "no recorded steps" | low | fixed |
| F6 | Node label and id fallback differed from D36 | low | fixed |
| F7 | `tools: null` was an empty table | low | fixed; the fallback to a v0.6 server's `skills` stays |
| F8 | An empty session id lost the cursor and requested the collection path | low | fixed: restored, and nothing is requested |
| F9 | U+00AD shown as `\xad` | low | fixed: `\u00ad` |
| F10 | Blank characters outside the escaped categories | low | dropped: see C2 in the stage-7 report; the page's sentence now claims only what is done |
| F11 | A detail could grow tenfold when escaped and push out the next line | low | fixed: 120 characters as shown |
| F12 | Contract list: rows have no server key; `short_id` of an integer | low | fixed: listed; an integer id is cut to eight digits again |
| F13 | TR-58's Sessions click has no test | low | dropped: no change to the code can make such a test fail (a table cell never ran an action); the drawn cells are checked for spans |
| F14 | Null `auth_mode`/`cantus_version` show `?`, not empty | low | recorded in the notes |
| F15 | The spec's note names rich `Text`; the code used `Content` | low | resolved: table cells are `Text`; text panes keep `Content`, which is not parsed either |
| F16 | The Inspector can briefly show the previous run (poll and selection overlap) | low | moved, as F2 |
| F17 | Page incomplete or loose in three places | low | fixed |
| F18 | Health's total counts malformed items | low | dropped: it equals the number of rows; stated in the notes |
| F19 | No nodes but edges: a blank pane | low | fixed: the "no components" text |

P row: with F17 and J-12 fixed, both pages read naturally and say what the TUI does.

## Found at stage 8

Table cells cut to their header's width (`stage8/README.md`): fixed in `60bfb05`.

## Delta review of `60bfb05`

One fresh reviewer, three axes, on `git diff 84c1d13 60bfb05`: no high finding, no security defect.
Finding 1 (medium), the detail test used a length that never falls inside an escape: fixed. Low:
3 (page and docstring said the failed endpoint's own pane keeps its data; Health does not),
4 (the Inspector's quoted line had no test), 7 (cells checked for spans, not for a base style),
8 (a float id was not cut), 11 (test name), 12 (empty id at app level): fixed. 2 (`null` nodes),
6 (`INVALID_RUN_ID` in the contract list): recorded in the plan's notes and the ticket. Dropped:
5, `rich` is not declared (Textual 8 requires it, and its `DataTable` takes rich objects as its
interface); 9, integers of more than 4300 digits (JSON parsing refuses them first); 10, the limit
counts characters, not columns (a wide-character detail wraps, as any long value).

All fixed in `93d9074`.

Second fix, `93d9074` (fresh reviewer, three axes): no high finding, no security defect. 1 (medium)
and 2 (low): the pages and `app.py` said that every pane but Health keeps its data, which is not
true of the Inspector: reworded, naming the panes. 4 (low), a comment in a test stub claimed more
than it does: reworded. 3 (low), a float session id is cut in the table and shows `run ?` in the
Inspector: dropped, a float is text to show and not an id to ask about (D36).

Third fix, `b900bc5` (wording only; fresh reviewer): two P2 notes, dropped. "The Inspector says why
a run has no trace" does not hold when the server is unreachable (it shows the placeholder; the
Health pane reports that), and "whether `/health` or `/introspection` failed" leaves out both at
once, which the table right below the sentence shows.

Full suite on `b900bc5`: 2894 passed, 3 skipped (Python 3.13); also run, all passing, in an unlocked
Python 3.10 environment like CI's.
