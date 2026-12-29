# T-0076: stage 6 and what became of each finding

Two fresh reviewers on `c59936f`, base `4f7b95c`. Standards: 2 high, 8 medium, 11 low, 8 smells. Spec: S1 to S16, none P0. "Fixed" means the commit after `c59936f`.

## Standards

| # | Finding | Disposition |
|---|---|---|
| H1, S1 | The Telegram pages say that INFO shows the token | Fixed, limited to 0.7.2 and earlier. Siblings: LINE and Discord pages say nothing of the kind |
| H2 | One test could reach Discord if the library changed | Fixed: `wss://gateway.invalid/`. Siblings: every other new test has a loopback or `.invalid` address, or names a platform and is led to loopback by a transport of the test |
| M1 | A test waits a fixed time for gRPC | Fixed: it waits until the connection has failed |
| M2 | No red record for rows 2, 3 and the certificate | Fixed: run on `main` |
| M3 | Coverage from a run with two failures | The whole folder is run again, see the ticket |
| M4, S9 | The emulator's branch has no test | Fixed: a case and a mutation; a limit in the plan and the CHANGELOG |
| M5, S12 | Conditions of rows left out | base64 and `no_proxy` added; the rest under "Departures". Row 12c compares what this library version is given; mTLS and another universe domain are not covered |
| M6 | Contract changes stand under "Changed" | Fixed: "Breaking Changes", as in 0.7.2 |
| M7, S2 | The Discord page does not explain the `ValueError` | Fixed |
| M8, S13 | No version in the new text | Fixed: "after version 0.7.2" |
| L1, L2, S5, S8, S10, S11 | Sentences that are not exact | Fixed |
| L3 | CHANGELOG wider than the behaviour | Fixed: names `last_error` and the emulator |
| L4 | Skips not listed; certificate test skipped on httpx 0.27 | Fixed: an empty file fails on every version |
| L5, L6 | Records | The brief is described in the plan's first lines; contract items and stage 8 are in the plan and the ticket points there |
| L7, L8, L9 | Docstrings and readability of tests, a missing limit | Fixed |
| L10 | No type annotations | Dropped: the neighbours are mixed, `test_channels_exemption.py` has none |
| L11 | Two gRPC cases never leaked | Fixed: replaced by two that do (stage 7, C1) |
| Smells | fixture in three files | Fixed: `tests/serve/conftest.py`. `_numbers_of` renamed |
| Smells | `_platform()` and `_proxy()` alike; `http_client()` built and thrown away; "The gateway's address is fixed" | Dropped, dropped, dropped: two short helpers in two files; the comment in `cli.py` says why, now also that it is only a look; the parameter is internal and used by tests |
| Smells | hosts repeated in the filter, `InvalidProxy` by name, `check_token` also in the TUI | Dropped: the filter's test uses the real channels; the class does not exist before `websockets` 15; the TUI is another extra |

## Spec

| # | Finding | Disposition |
|---|---|---|
| S3, S4 | Advice on the proxy for Discord | Fixed: kinds of proxy, `@host`, `%2F`, both spellings of `NO_PROXY` |
| S6 | A proxy with a wrong host or port is now passed over | Kept, as settled. Named in the CHANGELOG and to the user at the merge. The docstring is corrected |
| S7 | `TransportError` not named as a change | Fixed: CHANGELOG and contract items |
| S14 | Stale sentence in the plan | Fixed |
| S15 | A password of digits | Listed under "Where the promise ends" |
| S16 | OQ-028, J6 | Looked at: J6 speaks of `--url` of `cantus tui`; nothing in the TUI changes, so it does not reopen |

## The fix commit `165fccb`, reviewed once more

One fresh reviewer, Security and Spec together: no leak reopened, F1 to F10. All fixed in the next commit: a typo (F1); the CHANGELOG names a proxy address with `?` or `#`, which some gRPC took before (F2); the Google Chat page says what a right address looks like (F3); webhook addresses without a version (F4); docstring and CHANGELOG on `ValueError` (F5); "can log" (F6); a line break in the token beside `4004` (F7); the gRPC test says why it fails (F8); `PUBSUB_EMULATOR_HOST` in the fixture (F9); records (F10). F9's second half is on purpose: the whole output is compared, warnings included, because design 2 promises one line.

## The commit `39bb127`, reviewed a third time

One fresh reviewer: seven low findings, all fixed in the next commit. The Google Chat page forbade a `/` after the port, which works; the Discord page says what to do about a line break in the token; "always" is gone from the CHANGELOG; a test and a mutation for `discordapp.com`; the stage 8 record keeps the second run and says what its lines are; two texts of ours. The new sentences on the two pages were read by one more reviewer.

## The check of the pull request, on `1209fd7`

The coordinating session had two readers try 63 forms of an address with real senders. No secret in any output. Five low points, taken in:

| # | Point | Disposition |
|---|---|---|
| 1 | An address with a space or a line break at its end worked with gRPC and was passed over | Fixed: the port is read as gRPC reads it, measured with a proxy on loopback. Siblings measured: white space before the port, `+`, leading zeros (used by gRPC, accepted now); white space before the host or before the colon, letters after the port (gRPC does not get through, as before) |
| 2 | A password of digits with a raw `/` was read as a host and a port | Fixed: an `@` behind the first `/` tells it. Without a host behind the password it cannot be told; in the plan |
| 3 | The serve page promises too much where the registry module builds a client | Fixed, both languages and the CHANGELOG |
| 4 | The filter turned every address of a record into text | Fixed: only one with a token |
| 5 | No test for the 10 s of the shared client | Added |

The fix, `c2af444`, was reviewed by one more fresh reader (the fifth review of this ticket's changes): ten low points, nothing that prints a secret. Taken in after measuring: white space or a `%` in the host and text in brackets are no address, a port has at most five digits again, an empty port is one gRPC takes (F1, F2, F4 to F6); order and words of the new sentences (F7 to F10). F3, that gRPC does not use an address with an `@` in the password, is wrong: measured, it does (`probes/grpc-uses-it.txt`).

That fix, `10dc957`, got a sixth review: five low points, no gap. Words only were changed after it: the CHANGELOG says "the way it is written" (the reviewer's own wording), the comment beside the pattern names each rule, the plan names `http://student:/x` as a limit, and the forms without a port have a measurement that can tell them apart. Not taken: a test for `\v` and `\f` around a port, which gRPC was measured to take (`\v`) and nobody types.
