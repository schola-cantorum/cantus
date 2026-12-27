# T-0074 stage 6

2026-12-27, one fresh `harness-reviewer` on both axes, on the uncommitted change over `19ae3c0`. No P0,
3 P1, 12 P2. The fixes were made before the first commit; no second review was run on them.

| ID | Finding | Disposition |
|---|---|---|
| P1-1 | The model API page sends a reader to cmd, but has no cmd line for the key | fixed, in the desktop quickstart's words |
| P1-2 | The ticket's title and zh-TW result promise more than was done: `mytools/app.py` | wording narrowed; the gap and the READMEs' `pip` go to the coordinating session for a ticket |
| P1-3 | The test plan was not approved before the tests | open: the approval is asked for in the PR |
| P2-1 | Row 1 has no mutation evidence | fixed: the coverage report names the mutations |
| P2-2 | The import test accepts the install of any package | fixed: it looks for `cantus-agent` |
| P2-3 | A new quickstart that writes its install in another form is not covered | dropped: the seven present pages are named in row 1 |
| P2-4 | The import test fails for a page without Python | fixed |
| P2-5 | The test's docstring says too much about ADR-0003's harness | fixed |
| P2-6 | Criterion 1 ignores the prose that names `uv pip install` | fixed |
| P2-7 | The results of criterion 4 are not recorded | fixed |
| P2-8 | `done` before stage 6 | the status and this record are in the ticket's one commit, after stage 6 |
| P2-9 | "No key for this page", but the agent page's last section needs one | fixed: steps 1 to 6 |
| P2-10 | A reader who comes from another quickstart is told to make a folder again | dropped: same words as the desktop page, smallest text |
| P2-11 | T-0072 has no file yet | dropped: the coordinating session holds that id |
| P2-12 | Criterion 3: the model API page had no Python version before | fixed: the criterion names the desktop page's recommendation |
