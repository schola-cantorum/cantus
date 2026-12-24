# T-0066: coverage report (stage 5, brought up to date after the review fixes)

macOS arm64, Python 3.13.11, 2026-12-24, code of `ccd0398`. New tests: `tests/serve/channels/test_realtime_reconnect.py` (109 cases) and `tests/docs/test_discord_page.py` (14). "Red" is the failing output in `red.txt`.
Mutations: `mutations.txt`, 48 of them; every test that is named for a mutation is asked by itself: 51 of 51 fail, and the unmutated control passes. `tests/serve/channels/test_realtime_gateway.py` and `test_exception_policy.py` pass unchanged.

| Rows | Seam | Tests | Measured coverage | AC | Uncovered, and why |
|---|---|---|---|---|---|
| 1, 2, 3b (R) | gw | `test_a_code_that_forbids_…`, `test_a_refused_token_…at_any_point`, `test_only_the_received_close_code_counts` | red: a second connection. 8 mutations | AC-1 | the crossed close is built as an exception; its timing cannot be forced |
| 3 (G) | gw | `test_every_other_end_reconnects` (13 ends) | 3 mutations, 4006 among them | AC-1, AC-2 | none |
| 4 (R) | gw | `test_a_stop_prints_one_line_…` | red: no such line. 2 mutations | AC-1 | none |
| 5 (R) | gw | `test_no_number_of_disconnects_…` | red: `OverflowError`. 3 mutations | AC-2 | none |
| 6 (R) | gw | `test_only_refusals_in_a_row_…` (2) | red: stopped at the tenth in all. 5 mutations | AC-3 | none |
| 7 (G) | gw | `test_other_ends_between_refusals_…` (5), `test_a_refusal_counts_when_…` (4) | green on `main`. 5 mutations | AC-3 | none |
| 8 (R; c and d are guards) | gw | `test_a_session_that_discord_ends_…`, `test_a_login_that_starts_over_…` (5), `test_an_end_with_a_warning_…`, `test_a_session_that_can_be_resumed_…`, `test_a_normal_stop_…` (2) | red: RESUME, and no line. 6 mutations | AC-3 | 1001 before READY; a first frame that is no HELLO |
| 9 (R) | gw | `test_a_code_that_asks_for_a_new_session_…` (4) | red: RESUME. 1 mutation | AC-3 | none |
| 10 (R), 10b (G) | gw | `test_logins_stay_below_…` (3), `test_no_gateway_brings_…` (6) | red: 1001 (the test ends there), 1001, 964. 5 mutations; 10b by itself catches the resets at READY and at RESUMED | AC-4 | waits of real length |
| 11a (R), 11b (G) | gw | `test_the_interval_runs_…`, `test_a_bot_that_was_online_…` (3) | red: 60 instead of 90. 4 mutations | AC-4 | none |
| 12 (G) | gw | `test_the_token_is_in_…` (34 cases) | 1 mutation | AC-5 | the hand-built closes of 3b; a gateway that sends the token back |
| 13 (G) | gw | `test_a_cancel_comes_out_…` (2), `test_a_stop_ends_…` (2) | 4 mutations | AC-6 | `stop()` during the opening handshake ("Left out") |
| 14 (R) | app | `test_a_refused_token_leaves_the_server_running` | red: `connect()` runs on. 1 mutation | AC-1, AC-6 | none |
| 15 (R) | docs | `tests/docs/test_discord_page.py` | red: 14 cases. 2 mutations | AC-7 | see the last delta review in `stage6.md` |
| 16, 17 (P) | docs | none | judged at stage 6: met after the fixes | AC-7 | not applicable |
| S8-1 | process | `stage8/` | `stage8/README.md` | AC-1 to AC-3, AC-5 | the real Discord (OQ-001) |

`_realtime.py`: 209 statements, 92% with branches. Every missed line is older than this ticket (`git blame`).
**websockets 17.4:** `tests/serve/channels`, the page test and `test_release_records.py`: 298 passed. CI installs 14.2.
**Whole repository**, 14.2, no failure: serve 1016, channels 278, docs 557, cli and legacy 525, top level 695 (2 skipped), and, on `12bbf12`, tui and providers 505 and the other directories 143 (1 skipped). After `12bbf12` only docstrings, pages and
the two new test files changed. The site builds, and both anchors of the changed sentence exist.

## Departures from the plan

- **Order of work.** Rows 1, 2 and 3b were written and seen red together, and so were 10 and 11a: one mechanism each. Row 8a was written before row 6's code was finished, because 6a needs the dropped id. Row 14 was written after the client was finished;
  its red comes from the unchanged code in a copy. Row 3b was first red for a wrong reason (the test built the exception wrongly); it was corrected and seen red again on the unchanged code. Stage 6 began before this report was written.
- **4014's remedy** reads "turn on every privileged intent that you ask for (by default MESSAGE CONTENT INTENT)": the approved text told a bot with intents of its own to turn on one that it does not need (C-5 of the security review).
- **Page text**, against the approved draft: 4014 speaks of the intent that the bot asks for; when no second program is found, the reader treats the token as leaked and presses Reset Token; the third point names the release for the two quoted lines too.
- **Tests:** row 7 has a mutation for each half, and rows 8c, 8d, 11b and 13 have mutations that the plan did not name. The cancel and stop test became four cases.
- **"A normal stop prints nothing"** holds for the new WARNING. A stop while the client still waits for HELLO prints the old "unexpected error" line, as before (`stage6.md`, L5).
- **The CHANGELOG** says "Changed" for the lost stop after ten sessions that Discord ends, not only "Fixed".
