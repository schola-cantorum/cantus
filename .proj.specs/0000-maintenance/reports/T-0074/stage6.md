# T-0074 stage 6

2026-12-27, one fresh `harness-reviewer` on both axes, on the uncommitted change over `19ae3c0`. No P0,
3 P1, 12 P2. The fixes were made before the first commit and pushed in `d424248`
without a second review; the review of the second diff, below, read them afterwards.

| ID | Finding | Disposition |
|---|---|---|
| P1-1 | The model API page sends a reader to cmd, but has no cmd line for the key | fixed, in the desktop quickstart's words |
| P1-2 | The ticket's title and zh-TW result promise more than was done: `mytools/app.py` | wording narrowed first; then fixed in the second diff: the desktop pages show the file, and the title stands again; the READMEs' `pip` is reported |
| P1-3 | The test plan was not approved before the tests | approved by the user afterwards, on 2026-12-27, for rows 1 to 3 first, and for all four, row 4 included, before the merge (「核准並合入」; corrected with T-0070) |
| P2-1 | Row 1 has no mutation evidence | fixed: the coverage report names the mutations |
| P2-2 | The import test accepts the install of any package | fixed: it looks for `cantus-agent` |
| P2-3 | A new quickstart that writes its install in another form is not covered | dropped: the seven present pages are named in row 1 |
| P2-4 | The import test fails for a page without Python | fixed |
| P2-5 | The test's docstring says too much about ADR-0003's harness | fixed |
| P2-6 | Criterion 1 ignores the prose that names `uv pip install` | fixed |
| P2-7 | The results of the checks' criterion (now 5) are not recorded | fixed |
| P2-8 | `done` before stage 6 | the status and this record were committed together, after stage 6 |
| P2-9 | "No key for this page", but the agent page's last section needs one | fixed: steps 1 to 6 |
| P2-10 | A reader who comes from another quickstart is told to make a folder again | dropped: same words as the desktop page, smallest text |
| P2-11 | T-0072 has no file yet | dropped: the coordinating session holds that id |
| P2-12 | The Python criterion (now 4): the model API page had no Python version before | fixed: the criterion names the desktop page's recommendation |

**Second diff** (the desktop step, over `d424248`): another fresh `harness-reviewer`, which also read the
first round's fixes on the pages and found them right. No P0, 1 P1, 8 P2. The fixes below are wording,
records and two lines of the test; they were checked by the tests, not by a third review.

| ID | Finding | Disposition |
|---|---|---|
| P1-A | This record no longer told the order of fixes and reviews | fixed |
| P2-A | It named criteria by their old numbers | fixed |
| P2-B | Row 4 had no mutation for a late file or another name | fixed: both are caught |
| P2-C | Row 4's test: an empty Python block raises, a misleading message | fixed |
| P2-D | The channel pages do not say that `mytools/app.py` may exist | dropped: replacing it or adding to it both work |
| P2-E | The Google Chat page starts the server without `PYTHONPATH=.` | outside this ticket; listed in it |
| P2-F | zh-TW page: an English docstring, and two words for tool | fixed |
| P2-G | "such a Mac" is unclear in the ticket | fixed |
| P2-H | The zh-TW result names no platform | fixed |
