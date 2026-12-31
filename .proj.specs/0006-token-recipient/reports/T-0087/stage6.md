# T-0087 stage 6

2026-12-29, `3ace1e6...4fe02e7`. Two fresh `harness-reviewer`, one axis each; both read files and ran nothing. **Spec** (F): no P0, 3 P1, 9 P2. **Standards** (S): no P0, no P1, 18 P2. Stage 7: `../../review/security-T-0087.md` (C).
"Fixed" means `18dde1f` (code, tests), `1a8dced` (pages) or the commit that has this file.

| ID | Finding | Disposition |
|---|---|---|
| F-01 (P1), S-15 | The row on `302` lost its advice for 0.7.2 or older when the server is behind a tunnel or a proxy; "this happens only with" could be read of the 302 itself | fixed: the old sentence is back, and one sentence with a subject of its own stands in every such place |
| F-02 (P1) | "The TUI asks nobody" for `http:/127.0.0.1:8765` has no version and no mode; the reviewer inferred that 0.7.2 sends the token to a proxy | fixed: "sends nothing". The inference was run on a wheel of 0.7.2 and is **not true**: the request ends in `LocalProtocolError` before a byte is sent. Without a token a connection to the proxy is opened and closed, in both versions |
| F-03 (P1), S-18 | The ticket had no contract list | fixed |
| F-04 | "Without it the TUI does not start" is not true for a mistake in the address of a proxy | fixed: taken out |
| F-05, S-17 | The advice for a server on one's own computer: no version, "one exception", IPv4 only, what to do | fixed, with the measurement of C-01 |
| F-06, S-14 | "To the wrong server" had no version | fixed, and in the test |
| F-07 | Two sentences on the flag had no version | fixed |
| F-08 | `tests/test_install_hints.py` changed and is not in the plan | listed below |
| F-09 | The one-slash command was watched from the start of the app only | fixed: from before the client is made |
| F-10, S-04 | Two mutations failed for another reason; an entry-point test hung | was mended in `4fe02e7`; the reviewers had the record of the commit before. All 45 now fail as expected |
| F-11 | "SCHEME before the URL" fails in the case next to the one that is meant | kept: SCHEME is known only once the URL was tried, so the two cannot change places. The mutation shows that the step has to come after |
| F-12 | "In every version … do not switch to a proxy that works" is wider than needed from 0.7.3 on | dropped: it errs on the safe side, and the sentence in brackets behind it has the versions |
| S-01 | The proxy case of row 2 would pass without the proxy | fixed: the request line, and no lookup |
| S-02, S-03 | Tests read the proxy settings of the machine | fixed in the new tests. Siblings: older tests with `server.invalid` and no proxy of their own do so too; not changed here |
| S-05 | A limit of 2 s where success is expected | fixed: 10 s |
| S-06 | 418 cases could be slow | measured: 5 s together; nothing changed |
| S-07 | Texts written twice | fixed: one place, `test_crash.py` |
| S-08 | The name of the certificate is known in two places | a comment; a wrong name fails at once |
| S-09 | The docstring of the new file promised more than every test does | fixed. The fixtures stay where they are, as planned |
| S-10 | A docstring and a row of the page said that every address without `http://` is refused | fixed: `http:/host` is accepted, and its requests fail |
| S-11 | `_refuse` beside `_refused` | fixed: `_raise_if`, `objections`. `_SCHEME`, `_LOGIN`, `_PLAIN` stay: they are the names in the matrix |
| S-12 | The two dashes go by how a text begins | kept as planned (item 4), with a comment at the texts |
| S-13 | The docstring of `CantusTUI.__init__` has no `Args` | dropped: none of its arguments has; it would be a change of its own |
| S-16 | The new section stood between a heading and the warnings on tokens | fixed: after them |

## The old tests

Changed as the plan lists them: `test_client.py` (3), `test_no_secret.py`, `test_crash.py`, `test_app.py` (1). The steps without a login beside `bearer` were changed first and passed on the old product (562 passed). Two departures:

- **`tests/test_install_hints.py::test_cantus_tui_runs_with_only_the_tui_extra` is not in the plan.** Its stand-in for `_run_to_the_end` names every argument and got the new one. The prototype had been tried on `tests/tui` only. Nothing else of the test changed.
- `test_the_report_does_not_depend_on_any_secret`: the plan has it assert `MemoryError at`; the exception of this test carries the secrets and is a `LookupError`, so it asserts `LookupError at` (and `OverflowError at` for the case without a point).

Every other test that makes a client with a token was looked at and stays: `test_token_kept.py`, `test_which_server.py`, `test_client_answers.py` and `test_client_deadline.py` ask `127.0.0.1` or `localhost`; `test_client_tls.py` has no token; the tests on a token that cannot be sent (`http://h`), on certificates, on a URL that cannot be used and on proxy settings (`https://server.invalid`) fail in a step before the new ones, or over `https`, and each asserts its text; `test_a_url_that_is_no_text…` and those without a mode have no token.

In the first red run of row 1 a client without the check tried to connect to the addresses of the row, `10.0.0.1` and `192.0.2.1` among them, with a random token of the test. From then on every connection of that test ends at a listener here.

## Reviews of the fixes

**First,** a fresh `harness-reviewer` on `4fe02e7..1a8dced`, Standards and Spec: no P0, no P1, 9 P2 (D). Security had its own (N, in `security-T-0087.md`).

| ID | Finding | Disposition |
|---|---|---|
| D-01, N-01 | "Start the server again with `--host 0.0.0.0`" had no condition | fixed: `--host 127.0.0.1` when only the own computer uses it. This goes further than the text in the plan (change 6), which speaks of other computers |
| D-02, D-03, D-05, D-09 | Wording in one language or the other; a comment | fixed, but for one: the row on `302` also tells somebody with `127.0.0.1` to replace the token, which is on the safe side |
| D-04 | "Sends nothing" is too wide for `https:/` with a proxy and without a token | fixed: "no server gets a request" |
| D-06 | One more new test read the settings of the machine | fixed |
| D-07 | The tests did not hold the advice of F-01 and F-05 | fixed |
| D-08, N-04 | The address in the command was not named as an example | fixed |

**Second,** a fresh one on the fixes of D and N, with the safety of the page text: no P0, 1 P1, 4 P2 (E).

| ID | Finding | Disposition |
|---|---|---|
| E-01 (P1) | Two more places say "write `127.0.0.1`" without "if the server listens on it": the point on names and the paragraph on `curl` | fixed. Every place on the page that gives this advice was looked at; the first command of the page is about a server that was started with the defaults |
| E-02 | The page did not say how to see where the server listens | fixed: the address that it prints |
| E-03 | It did not say that a token which went to another program has to be replaced | fixed |
| E-04 | "Make sure that no other program uses that port" cannot be done, and once is not enough | fixed: no `--host 0.0.0.0` with a token on a Mac that others use too |
| E-05 | `NO_PROXY` was not named | fixed, and in the test that sorts every mention of it |

**Third,** another on the page text after the fixes of E (`b7bf520`): no P0, no P1, 2 P2 (G): a server that prints `[::1]` need not be started again, and an awkward sentence on `NO_PROXY`. Both taken as proposed (`2d5c711`), and not reviewed again: the first says what the same page said already. The user is told the count: three reviews of the fixes, and the security pass.
