# T-0083 stage 6

2026-12-29, on `1913898` against `7246102`: two fresh `harness-reviewer` contexts, Standards and Spec. No high finding. Fixes in `3e3f04b`;
their diff got a review of its own, and so had the two that followed (`3e1c242`, `7fb7cee`): three rounds, no high finding.
The commits named in these records are local ones; a squash joins them.

| Finding | Disposition |
|---|---|
| Medium: the api-key test compares with `==`, so the text `api-key` passes. Sibling of row 4 | fixed: both tests use one check for the class and the member; both fail with both mutations. The plan names the bearer test only |
| Medium: what failed before, and that `KeyboardInterrupt` passes without row 2, is only told | fixed: `starts.py` runs the old and the new test; the last case of `mutations.py` takes row 2 out |
| Medium: the evidence names no commit and no environment | fixed: each script prints them |
| Medium: `pytest` in the checkout is recorded as stage 8 | fixed: the record keeps the repeated runs apart from the run of the wheel |
| Criterion 3 says `tests/serve`, the record only `test_config.py` | fixed: `starts.py` runs the whole folder first |
| A setting in small letters, or `WEB_CONCURRENCY`, still reaches the server | fixed. Siblings: the other settings of uvicorn come from arguments, which `cantus serve` does not pass on |
| A traceback on stdout is not seen | fixed: both outputs are read together |
| The mutation script does not say which assertion has to fail | fixed: each case names it. For a server that ends by itself two are right: it can be gone before the first answer is read |
| `_answers` hides the reason; output can be missing when the server has just ended; the pipe stays open | fixed |
| A failure between the start and `try` would leave the process | fixed but for the two lines that make a list and a thread object. A handler that was not set from Python: dropped, pytest sets none |
| The docstring says "never after a fixed time" | fixed |
| A server that ends by itself more than 1 s after an answer passes, also one that ignores SIGINT and ends within 30 s | dropped, named as a limit in the coverage report: a longer look costs every run, and no such behaviour is known |
| 60 s are for each step, not for all together | the comment and the plan's note say so; the worst case is a few minutes and it ends |
| Two at a time, not 20 in a row | named in the record |
| The mutation scripts change `cantus/cli.py` in place | they say that they want a clone of their own, and ran in one |
| The committee's record comes with T-0082, so the link is dead if this one lands first | dropped: the plan says so, and both are asked for together |
| Three tests start a server with much the same code | dropped: the plan lists them and leaves them; one more helper would change tests that have no fault |
| The local import hides the name at the top of the module | fixed: no import at the top any more |
| Whether the committee may settle the plan, if the brief came from the coordinating session | for the user to see: the brief named the two repairs and the list; five members outside that session voted, and it had no vote. The user named the committee for these tickets |
| Round 1 of the fixes: closing the pipe can wait for ever when a process left behind holds it | fixed; the test now fails and says so |
| Round 1: `cantus.config` is read from the package, not as `cantus serve` does | fixed |
| Rounds 1 and 2: `starts.py` does not show why the old test fails, has no undisturbed run, lets the new test try again | fixed: every row names the text of the failure. That showed that the script itself began with SIGINT ignored when it ran in the background |
| Round 3, medium: nothing shows that the check for a process left behind works | shown by hand, see the coverage report; not in the script, because it takes two minutes |
| Round 3: a comment speaks of an import that is gone | fixed; a comment only, so not reviewed again |
| Round 3: the order row compares the name of the test, not the reason; "1 failed" also fits "11 failed" | dropped: the output beside it says 1 failed, 1327 passed, and the plan has the reason |
