# T-0067: coverage report (stage 5, brought up to date after the review fixes)

macOS arm64, Python 3.13.11, 2026-12-24, code of `a1fa2c1`. New tests: 12 cases in `tests/serve/channels/test_realtime_reconnect.py`, 4 in `tests/docs/test_discord_page.py`. "Red" is in `red.txt`.
Mutations: `mutations.txt`. With websockets 14.2 all 82 of T-0066 and T-0067: 89 of 89 pairs of mutation and test are caught, every named test asked by itself. With 17.4 the 22 of T-0067: 26 of 26. The unmutated control passes in both.
Added later: rows 1 to 3 check that the connection is compressed when the case says so. One more mutation, `compression=None`, is caught by all three rows with both versions; the control passes (156). The other mutations ran before that check was added.
The commits named in these records, except the base `ec8de4c` and T-0066's `9e476b2`, were local and were combined into one before the push. For the mutations and stage 8, the sha256 of the files identifies the tested code.

| Rows | Seam | Tests | Measured coverage | AC | Uncovered, and why |
|---|---|---|---|---|---|
| 1 (R) | gw | `test_an_event_of_up_to_16_mib_arrives` (4) | red: the event is missing. 4 mutations | AC-1 | an event that comes too slowly (test plan, "Beyond") |
| 2 (G) | gw | `test_a_larger_event_is_refused_…` (2) | green on the unchanged client. 7 mutations | AC-2 | waits of real length: stage 8 |
| 3 (R) | gw | `test_a_larger_event_is_named_as_the_cause` (2) | red: the old line. 9 mutations | AC-3, AC-4 | the edges of the library that the plan lists |
| 4 (G) | gw | `test_another_end_is_not_…` (2), `test_a_missed_heartbeat_is_not_…` | 3 mutations | AC-3 | the close with 1011 is built as an exception |
| 5 (G) | gw | `test_a_ready_that_is_too_large_…` | exactly 726. 4 mutations | AC-2 | none |
| 6 (G) | gw | T-0066's tests and mutations | all pass; 63 of 63 | AC-2 | none |
| 7 (R) | docs | `test_the_page_quotes_…` (2 more), `test_the_page_explains_a_large_event` (2) | red: no such point. 1 mutation | AC-5 | none |
| 8, 9 (P) | docs | none | judged at stage 6 | AC-5 | not applicable |

**websockets 17.4:** `tests/serve/channels`, the page test and `test_release_records.py`: 331 passed. CI installs 14.2.
**Whole repository**, 14.2, no failure: serve 1323, docs 568, cli and legacy 525, top level 695 (2 skipped), tui and providers 842 (1 skipped), the others 143 (1 skipped). That run was on the code of `4eccc64`. Since then only comments, a docstring, texts and these two test files changed;
`tests/serve/channels` (307, and 331 with the page tests on 17.4) ran again on `2361fb7`, `tests/docs` (568), the mutations and the build of the site on `a1fa2c1`. The outputs of these counts are not archived.

**After the merge with `main`** (`e4c8982`, 2026-12-27), no failure: `tests/serve/channels` 307, the rest of `tests/serve` 1016, `tests/docs` 709, with 3.13 and websockets 14.2. The two gateway test files and the page test, 170 each: 3.13 with 17.4, and 3.10.19 with 16.1.1.
The mutations and the other directories were not run again: `_realtime.py` and its tests are the same as before the merge; the full suite runs in CI.

## Accepted costs

- **A large event** costs memory and a pause of the server once per such event received (test plan, "Beyond the two decisions", point 2). How often Discord sends one is not known. Exposed: a server with a Discord channel.
- **An event above the limit** costs one connection per try: after 1, 2, 4 … 32 s, then one a minute for as long as it comes again; at most 726 of them a day are logins. As before the change, only at a higher limit.
- **A slow connection**: point 3 there. The user was told with the approval of the plan.

## Departures from the plan

None in what a row expects. In detail:

- Row 2 was written and seen green before any code changed; rows 4 and 5 after the code of row 3.
- The texts name version 0.7.2 instead of "the release after 0.7.1", since the version was decided; row 7's test follows.
- Rows 1 to 3 got the check of the compression and its mutation after the verification of the ticket; `Outcome` has a third new field for it.
- Row 5 got two mutations more than the plan names, because the named ones do not reach its number.
- The page and CHANGELOG texts differ from the approved drafts after stage 6: the CHANGELOG heading promised too much, and "a smaller event" was unclear. `stage6.md` has the reasons.
- Row 7 also checks that the new point stands after the one about old versions, for the reason that the plan gives.
- `mutations.py` takes a start of the names to run, and passes PYTHONPATH on.
