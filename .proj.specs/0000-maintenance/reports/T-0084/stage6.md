# T-0084 stage 6

2026-12-29, on `c2552ec` against `2580608`: two fresh `harness-reviewer` contexts, Standards and Spec. Fixes in `3f2a176`; their
diff got a review of its own (no P0, no P1, six P2), and what followed from that is in the next commit.
The commits named in these records are local ones, joined into one before the first push.

| Finding | Disposition |
|---|---|
| No provisional coverage report; the mutation record not committed | written and committed |
| `raw-head-probe.py` does not show that its own server holds the port, looks at one of two headers, judges nothing, computes a length nobody reads | fixed: it waits for its own process to name the port, checks both headers and every status, exits with 1; run again |
| The guide's point is not true for FastAPI's own pages, which answered `HEAD` before, nor for unknown tools; line 1041 names `HEAD` as 405 without a condition | fixed. Siblings read: the notes on hosts that call `register_dashboard_routes`, and on middleware, stay true |
| A relayed request without the right credential gets 400 for `HEAD` and 401 for `GET`, so "the status of `GET`" is not true for it | guide and criterion 2 narrowed. The same with 0.162.5, 0.169.1 and 0.170.1; both answers refuse |
| The new name of an old test is not true where `HEAD` is served | renamed |
| Routes are compared with five names only; the module writes its expectations out | fixed: the whole list |
| `GET`'s own status with the right credential is not asserted | fixed: 200, or 404 for a run that does not exist |
| "Logs once" is shown with one `HEAD` | fixed: two. The 401 and the other templates: not added, the log is written at one place for every method and status (`_aliases.py`), which the tests with `GET` and `POST` cover |
| The credential list is written three times | fixed for the two new ones |
| The routes with their `requires_auth` flag off have no `HEAD` case | dropped: the same dependency list serves `GET`, which has the case |
| A `Mount` among the routes would break the helper | dropped: there is none, and it would fail loudly |
| The plan's table has no column for the seam | dropped: the line above the table names it |
| The committee's record also holds the settlement of T-0072 | kept: one record of one settlement; the coordinating session asked for it here |
| Two lines longer than 100 characters | one shortened with the fix; no rule forbids them |
| Second review: the guide's point holds only for requests that the checks let through | fixed |
| Second review: the probe's output hides the headers, waits after an early end, needs an absolute path | fixed |
| Second review: the probe asks five of the 12 `GET` routes | kept as planned; the coverage report says so, and the tests ask all |
| Third review, of the second fix: the guide's condition leaves out the check of remote requests, and hosts that build no guard | fixed in the reviewer's words: "a request that reaches the route"; read once more, no finding |
| Third review: line 1042 does not say that answers of the request guard carry no headers and log nothing either | dropped: older text; the guard came with 0.7.1 and this guide is about 0.7.0 |
