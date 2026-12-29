# T-0093 stage 6

2026-12-29, on `6c8a095` against `816ff15`: one fresh `harness-reviewer` context, Standards and Spec in separate sections. No P0, no P1, 13 P2. Fixes in the commit after it.

| Finding | Disposition |
|---|---|
| "However the run was started" does not say that an old tag or branch brings an old workflow without the check | said in the comment and in the ticket |
| A test's name claims that the checked commit is built; it shows only that no other `ref` is named; a harmless input of the checkout got a wrong message | renamed; only `ref` and `repository` are refused. That a moved tag stops the checkout was looked up in the source of `actions/checkout` v6 |
| The workflow's form and `tests/version_form.py` can drift apart | the cases that must not reach PyPI (`dev`, `rc`, `a`, `b`, `post` among them) are held against it: when it takes one of them, a test asks |
| The test of hostile tags passes on any failure | it looks at status 1 and the message |
| A third job, or a build inside `version`, would go unnoticed | two jobs and no more; `version` runs its one step and two named actions |
| "Ref missing" was tested as empty only | both |
| The message does not name the version; the two lines of the log can change places | fixed |
| The command to repeat a release works only while nothing of it is on PyPI | said |
| ADR-0013 and the sign-off list do not know the check | an amendment; the list asks for a plain version and the right tag **before** the tag is made. `workflow.md` names the gate only: unchanged |
| Status and `lightweight_reason` of the ticket | fixed |
| Strict comparisons without a hint | hints added |
| The module's docstring leaves the version check out; the expression for the target stands four times in the workflow | docstring fixed; the expression kept, a test holds all four together |

**Review of these fixes** (`9803b04`; one fresh context): no P0, no P1, 4 P2, all fixed: ADR-0013 and the sign-off list did not name the limit with old tags and the run by hand; the comparison with
`version_form.py` promised more than its list; the order of the steps was no longer held.

**Second review of the fixes** (`e88096b`): no P0, no P1, 1 P2, dropped: no test holds the Python version of the job `version`. With one below 3.11 the import of `tomllib` fails and the release stops; nothing passes.
