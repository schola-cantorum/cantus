# T-0090: stage 6 and what became of each finding

Two fresh reviewers on `1f4a75f`, base `a219c68`. Spec: no P0, no P1. Fixes: `3ca7e4d`, reviewed once more by a fresh reviewer (security axis, "nothing blocks it"), and the commit after it, which changes docstrings, tests and records.

| # | Finding | Disposition |
|---|---|---|
| Standards S1 | `ruff check .` fails on the scripts | Fixed |
| S2, S3, Spec 9 | `fuzz.py` cannot show the old fault any more; outputs name no commit | Fixed: the old rule is frozen in the script, versions and seed are printed, exit status 1 on a hole |
| S4, Spec 10 | No coverage report, no run on four versions | Fixed: `coverage-report.md` |
| S5 | Columns missing in the table of the plan | Dropped: the settled table is kept; the coverage report has seam and criterion for each row |
| S6, Spec 3 | The listing is read to its end for every method | Fixed. Siblings: WebSockets and every other method, untouched again |
| S7, S8, Spec 5, 6 | The every-method test returns early; WebSocket | Fixed: it asserts that it compared; the rest is said in the plan |
| S9 | A limit not told before | Said in the plan as new or old; goes to the user at the merge |
| S10 to S16, S19 to S21, Spec 7, 8 | Records, names and dead parts | Fixed or said in the plan |
| S17, S18, Spec 12 | CHANGELOG heading and tense | Fixed |
| S22 | No migration note | The CHANGELOG names the statuses; the guide belongs to the release ticket |
| Spec 1 | A route of another class; not named | Fixed (stage 7, C2); what is left is in the plan and the docstring |
| Spec 2 | Nothing holds the 405 of a shipped channel | Fixed: a test and a mutation |
| Spec 4 | A changed status not named | Said in the plan |
| Spec 11 | Docstring | Fixed |
| Spec 13 | serve page: a relayed `HEAD` without a credential gets 400, not 401 | Older than this ticket (T-0084's F2). Not changed: it refuses. For the coordinating session |
| Smells | `_look`, version check repeated, two agreement tests alike, the random test's weights | `_look` is gone; the others dropped, small |
