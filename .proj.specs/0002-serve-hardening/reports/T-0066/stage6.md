# T-0066: stage 6 findings and dispositions

Two fresh `harness-reviewer` invocations on 2026-12-24, one per axis, on the same packet: base `8ac8e1a`, head `327e622`, nothing pending, sha256 of the shipped diff `beee9ecf…`. Neither had a shell or, as it reported, a web tool.
The checkout did not change while they read. **No high finding; no defect in the logic.** Fixes are in `12bbf12` unless said otherwise. "Record" means the commit that adds this file.

## Spec axis

| Id | Finding | Sev. | Disposition |
|---|---|---|---|
| M1 | CHANGELOG: "a warning at every new login" is too wide (4007, 4009 and 4000 print the old line) | med | fixed: promised for op 9 only |
| M2 | Class docstring states the login interval as a maximum | med | fixed |
| M3 | `mutations.txt` does not show that row 10b can fail | med | fixed: the runner now asks every named test by itself; 10b catches both of its mutations |
| L1, L2 | Older docstrings in the file are false (`_ResumableError`, `start()`, `_seq`) | low | fixed |
| L3 | "Ended session" claimed more widely than done | low | fixed: op 9, 4007 and 4009 are named |
| L4 | Login limit: a second channel with the same token | low | fixed in the CHANGELOG |
| L5 | `stop()` while the client waits for HELLO prints the old WARNING | low | dropped: exists on `main`, outside the four changes. The plan's "a normal stop prints nothing" is true of the new WARNING only |
| L6 | A close that is processed before a buffered op 9 is read can hide that op 9 | low | dropped: costs one uncounted refusal or one wasted RESUME; the login limit holds. Read, not run |
| L7 | The new WARNING also comes when the first frame is no HELLO | low | dropped: follows from the rule; only a broken gateway does it |
| L8 | READY without a sequence number | low | dropped: only a broken gateway does it, and the limit holds |
| L9 | Row 12 misses some ends | low | fixed: all ends of rows 1 to 9 except the hand-built crossed closes of 3b |
| L10 | Row 15 is weaker than written | low | fixed |
| L11 | The first two points of the page do not name their version | low | fixed in the third point |
| L12 | Evidence not in the packet | low | in `coverage-report.md` |
| L13 | Wrong skip condition | low | fixed |

Row 16 failed for the docstrings and row 17 for one sentence; both are met after the fixes (delta review below).

## Standards axis

| Id | Finding | Sev. | Disposition |
|---|---|---|---|
| S1, S2 | Guards without a mutation that reaches them (10b; parts of 7, 8, 11b, 13) | med | fixed: seven mutations added, every named test asked by itself |
| S3 | Row 14's red was taken after the code existed | med | cannot be undone; listed as a departure in `coverage-report.md` |
| S4 | Rows 1, 2 and 3b, and 10 and 11a, written together | low | the same |
| S5 | Coverage report not written before stage 6 | med | the same; written now |
| S6 | The coordinating session's confirmation is not recorded | med | fixed in the record |
| S7 | Plan says that no code exists; "not run by me" is out of date | low | fixed in the record |
| S8 | Records name no commit or version; deletions shown as empty | low | fixed |
| S9 | As L9 | low | fixed |
| S10, S11, S12 | Page test: an assertion that cannot fail, a partial check, the skip | low | fixed |
| S13, S14 | As M2 and L1 | low | fixed |
| S15 | `googlechat.py:65` says that its backoff matches Discord's "exactly" | low | **open**: outside `_realtime.py`, which the approved scope names; for the ticket that carries the left-out list |
| S16, S17 | Line length; no `Args` in `start()` | low | dropped: no tool or neighbour in this module asks for it |
| S18 | CHANGELOG section order | low | fixed |
| S19 | No PR reference | low | added once the pull request exists |
| S20 | As M1 and L4 | low | fixed |
| S21, S22 | The ticket's part for the user and its comments are out of date | low | fixed in the record |
| S23 | The ticket was opened on its own branch | low | dropped: the coordinating session's brief asked for a ticket branch, as for T-0060 |
| S24 | The left-out work has no owner | low | **open**: a ticket id comes from the coordinating session |
| S25 | "bot" for the gateway | low | dropped: approved wording; the reader knows the word from Discord |
| S26 | 「連線階段」 | low | fixed: "session" |
| J1 to J3, J5, J9 | Smells: message table, tuples, repeated branches, session script, a derived number in a comment | low | dropped: each would add a type or a layer to a small file |
| J4, J6, J8 | Smells in tests and the runner | low | fixed (J6 for the cancel and stop test) |
| J7 | The page test imports its network guard from another test module | low | dropped: `tests/docs/test_tui_page.py` does the same |

## Delta reviews of the fixes

Each by a new `harness-reviewer`, on both axes, before the push.

**`327e622..12bbf12`.** The logic of `_realtime.py` is unchanged; twelve low findings.

| Id | Finding | Disposition |
|---|---|---|
| F1, F2 | The two exception docstrings were still not exact | fixed in `ccd0398` |
| F3, F5 | CHANGELOG: "logs in directly", and the interval read as a maximum | fixed in `ccd0398` |
| F4 | "Stopped at 10" was true of op 9 `false` only | dropped: too fine for a changelog |
| F6, F7, F8 | zh-tw differs in meaning; the advice stops at the button; 4014 on the page | fixed in `ccd0398` |
| F9 | Token test: more ends | three added in `ccd0398`; the crossed closes are named in `coverage-report.md` |
| F10, F11 | Assertions that cannot fail, small style points | fixed in `ccd0398`, except the cancelled task of a failing test |
| F12 | `mutations.txt` older than the tests | regenerated |

**`12bbf12..ccd0398`.** "Nothing here should block the pull request"; seven low findings.

| Id | Finding | Disposition |
|---|---|---|
| F1 | "a frame that is no JSON object" does not say that invalid JSON is not meant | dropped: the next sentence covers it |
| F2 | A normal close that meets the client while it sends arrives as `ConnectionClosedOK` | dropped: a rare race, only the log line differs. Read, not run |
| F3, F4, F5 | The page test does not pin the heading's version, half of the sentence on the release, or the two corrected statements | dropped: prose, judged at stage 6 (row 16) |
| F6 | CHANGELOG: 4014 in the narrow wording | fixed together with the pull request's number |
| F7 | `coverage-report.md` is missing | written |

**The CHANGELOG commit after the pull request was opened** (`[#117]` and the wording of 4014). Nothing blocks. One optional point, dropped: 「預設是 MESSAGE CONTENT INTENT」 could be read as the only intent asked for by default; the reader does the same either way.

**The tests and texts after the verification of the pull request.** Nothing blocks; eight low findings. Fixed in the records: a mutation that an older test already caught (its warning now comes in the first two sessions only), "as before" for the endless RESUME, the token limit, the list of late texts, two cells of the coverage
report, and the additions to the approved plan are marked as such. Left: the name of the test for a long-running client, and 4003 among the codes that keep the session; both are explained in `coverage-report.md`.
