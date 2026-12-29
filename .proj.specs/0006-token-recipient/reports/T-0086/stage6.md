# T-0086 stage 6

2026-12-29, `578874f...c5263e5`. Two fresh `harness-reviewer`, one axis each; both read files and ran nothing. **Standards** (S): no P0, 2 P1, 28 P2. **Spec** (F): no P0, 1 P1, 15 P2. Stage 7: `../../review/security-T-0086.md` (C).
"Fixed" means `e8233d1` (code, tests, workflow), `59dd9e1` (pages), `3776a5c` (mutations) or the commit that has this file.

| ID | Finding | Disposition |
|---|---|---|
| F-01, S-23, C3 (P1) | The pages gave the advice on `NO_PROXY` and `localhost` for "0.7.2" and left out older versions | fixed on every page: "0.7.2 or older"; the test looks at each sentence |
| S-01 (P1) | `http://[::1]:8765` was advised, and no page said that `NO_PROXY` needs `::1` for 0.7.2 and for `curl` | fixed, in both places |
| S-02 (P1), F-13 | The tests of rows 7, 8 and 13 took any exception and any failure for the right one | fixed: the beginning of each error is compared. That showed a fault of the test: "silent" closed the connection |
| F-02, C6 | A refusal that the caller is handling counted as the one of this request | fixed, red first. httpcore cuts the cause off when an error leaves its pool, so it is judged once, in the event |
| F-03, S-14, C9 | "another request has reached 127.0.0.1" is not always true | fixed, also in the contract list |
| F-04, S-15 | `Raises` did not say "for a server on another computer" | fixed, `run_tui` too |
| F-05 | A connection to `[::1]` can still be made after the flag was set, though nothing is sent on it | kept: TR-16 speaks of what is sent |
| F-06, F-07, R15 | The `curl` paragraph pointed to one on `cantus tui`, and did not say `127.0.0.1` | fixed: the commands of each shell stand there |
| F-08, S-24 | "Your own computer" without its address in the network | fixed: the three hosts are named, and what counts as another computer |
| F-09 | Reading 1, and the 2 s for a server on `[::1]` only, were not said | fixed |
| F-10, S-27, S-28 | Small wording in both languages | fixed |
| F-11, S-08 | Row 21 lacked its other half | fixed: no token and no host, `ws://`, no scheme; two mutations |
| F-12 | `head_sent` had no effect that a test could show | fixed: taken out. A GET sends nothing after its head but what TLS itself sends |
| F-14, S-10 | The page test looked at lines, not at sentences | fixed; a mutation with one sentence too many |
| F-15, S-09 | "Refused" is not made as planned | kept and noted in the plan: on macOS a port that is bound and does not listen gives no answer at all |
| F-16 | Ports 80 and 443 at `[::1]`; two hosts of TR-18; another request that fails | fixed |
| S-03 to S-06 | Fixed waits and short limits | fixed: events in place of waits; limits of 2 s and more, but for one test that needs a short one |
| S-07 | A test read a private attribute | fixed |
| S-11 | One moved test did not say that the proxy was reached | fixed |
| S-12 | `limited` did not say where a test stood | fixed |
| S-13 | `Asked`; `Place` beside `loopback.serve` | the first fixed. `Place` stays: it listens at an address that is given, stops and comes back |
| S-16 to S-19, S-22 | Docstrings and comments | fixed |
| S-20, S-21 | Two attempts written twice; three conditions in a line | fixed: one loop; the decision in a name of its own |
| S-25 | How to find one's version | fixed on the TUI page |
| S-26 | "To another program" is too much for one paragraph | fixed: five points |
| S-29 | The new step of the workflow does not run when the one before fails | the comment fixed. `if: ${{ !cancelled() }}` was added and taken out again: a guard that came to `main` with T-0093 (`tests/test_guardrail_config.py`) allows no `if` on a step of this job, and the job is red anyway when the first step fails. The workflow is again as the first reviews saw it, but for the comment, so it was not reviewed again |
| S-30 | Row 13 is no guard | fixed in `red-green.txt` |

Tests of 0.7.2 with a proxy: every `setenv` of one in `tests/tui` was looked at. Beside those of the plan, `test_what_a_socks_proxy_says_first…`, `test_a_port_that_no_proxy_can_have…`, the routes "proxy" of `test_client_tls.py`, `test_the_proxy_settings_are_read_at_every_request` and the crash cases name another computer already, and stay.

## Reviews of the fixes

**First,** one fresh `harness-reviewer` on `c5263e5..3776a5c`, Standards and Spec: no P0, no P1, 9 P2 (D). Security had its own.

| ID | Finding | Disposition |
|---|---|---|
| D1 | The points on Windows and on `[::1]` lost their version; "nothing of this happens" is not true for `127.0.0.1` | fixed: about 8 s against about 4 s |
| D2, N2 | A deadline and a cancellation at the same moment had no test | fixed, with a mutation |
| D3 | The page test did not look at the line on proxy settings any more | fixed, with a mutation |
| D4, N3, N4 | The contract list and the plan had the old message and the old end of the check | fixed |
| D5 | `http://[::1]:8765` was advised without `::1` in the same point | fixed: the whole value stands there |
| D6 | Two lines of the table did not name the hosts | fixed |
| D7 | `Raises` was too narrow for other schemes | fixed |
| D8, D9 | One exception object for all tests; a clock that started too early | fixed |

**Second,** another on `3776a5c..1f09d4f`: no P0, no P1, 4 P2, all fixed as proposed: a sentence without its version, a Chinese sentence that could be read too widely, the place of a sentence in a docstring, and a limit of 1 s in a test. **Third,** another on `3618921`: 2 P2 on wording, both taken; not reviewed again, because nothing about behaviour changed. The user is told the count.
