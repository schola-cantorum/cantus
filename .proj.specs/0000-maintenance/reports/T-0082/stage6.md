# T-0082 stage 6

2026-12-29, on `7e0f8cc` against `7246102`: two fresh `harness-reviewer` contexts, Standards and Spec. No high finding. Fixes in `3a59593`;
their diff got a review of its own: no finding for this ticket.
The commits named in these records are local ones; a squash joins them.

| Finding | Disposition |
|---|---|
| Medium, both axes: the whole suite with `0.8.0.dev0` ran only before the change | run again after it, together with T-0083, whose old test fails by itself under load: see the coverage report |
| Medium: `mutations.txt` names no commit and no environment | fixed: the script prints them |
| The red of row 1 is only told | fixed: the case "no .devN, as before" |
| The ticket tells the user that a release is only `X.Y.Z`, and that nothing checks it | fixed: it should be, and nothing checks it |
| T-0093 is not in any ticket folder | open: the coordinating session gave the number and opens it with T-0072's session; named in the pull request |
| 11 skipped guide tests, but one of them is skipped with 0.7.2 already | plan corrected |
| A caller could use `match` instead of `fullmatch` | fixed: a function instead of the pattern |
| The names of the tests do not say which form | fixed |
| Two empty lines are left where `import re` was | fixed |
| The ticket's Comments are empty | filled before the pull request |
| Whether the committee may settle the plan, if the brief came from the coordinating session | for the user to see: the brief named the two tests, the form and the search; five members outside that session voted, and it had no vote. The user named the committee for these tickets |
