# T-0080 stage 6

2026-12-29, `7246102...13741ba`. Two fresh `harness-reviewer`, one axis each; both read files and ran nothing. **Standards:** 2 high, 4 medium, 17 low, 6 smells. **Spec:** 1 high, 1 medium, 14 low. S is Standards, F is Spec, X is the security review (`../../review/security-T-0080.md`).
"Fixed" means `3b34958` for shipped files and tests, and a later commit for records. The reviews of the fixes are at the end.

| ID | Finding | Disposition |
|---|---|---|
| S1 | `mutations.txt` held an absolute path of the developer's computer; it was pushed to the branch in `750d78c` | fixed: the script removes such paths. The check had run before `git add`, so it did not see the new file; it runs after it now. The path (a user name and folders, no secret) stays in the branch's history, not in the squashed commit |
| S2, F1 | The test of the 0.1 s passed or failed with the uptime of the machine, by rounding | fixed: the clock starts at 0. It failed in CI on Linux and on Windows at the same time |
| S3 | No provisional coverage table before stage 6 | too late for this review; the table is in the ticket now. The mutations were there |
| S4 | No list of contract items | fixed, in the ticket |
| S5, F16 | `mutations.txt` does not name the commit | fixed: run again on a commit |
| S6, S7, S8, S11, F12, F13 | The sentence of both pages: a missing "if" in Chinese, no version, 「當機」, "that last part" of what, in the middle of a paragraph on keys, no `https://` proxy | fixed: a new sentence in a paragraph of its own. It differs from the one in the settled plan, see "Changes" there |
| S9, F2 | CHANGELOG: "only" a costly key exchange. A costly chain of certificates does it too | fixed: "usually", and "calculation" |
| S10, F16 | `[#TBD]` | filled in when the pull request has its number |
| S12, S13, S14, S15 | Line lengths; `main()` does not name the risk; the name `_command` has to stay; a sentence without its object | fixed |
| S16 | ADR-0002: the handler does not raise when it ends the process | a comment names the ADR: the signal is not swallowed, the process ends with it |
| S17 | Red for the zh-tw page was not shown | fixed: a case for each page, see `red-green.txt` |
| S18 | `red-green.txt` names cases that are one test now | said there |
| S19 | Two tests have no row | rows 14 to 17 in the plan, under "Changes" |
| S20, F16 | The workflow "leaving the TUI" does not run when only `cantus/__main__.py` changes | not done here: T-0072 owns the workflow files. Named to the coordinating session. That file is two lines, and the usual CI runs it on Linux |
| S21 | Module docstring of `test_exit_codes.py` | fixed |
| S22, S23 | The note in T-0069; the ticket file is new on this branch | both as in T-0066 to T-0070: A5 names the first; for the second the epic is closed and has no `specs/` branch any more |
| M1 | A helper that every caller replaced | fixed |
| M2, M3 | `HELD` is a long program in a string; the notes at the end exist four times | dropped: each runs in a process or an environment of its own, and a shared file would have to be importable there |
| M4 | The thread's name is in two files | dropped: a comment on each side, and every test with a held thread fails if they differ |
| M5, F3, X4 | `cantus -- tui` | fixed for that; a future option in front of `tui` would have to be thought of here |
| M6 | Handling for a thread that is not the main one | kept: asked for by the coordinating session, tested |
| F4, X6 | A stream or an `excepthook` that fails brings Python's end back | fixed: status 120, or the usual hook. Siblings: closed, `None`, detached, no methods, any exception: checked |
| F5 | No test for Ctrl+C on the way of an exception | fixed |
| F6, X5 | Microseconds between the return of `main()` and the moment at which SIGINT is ignored | dropped: as before this ticket; under "Not covered" in the plan |
| F7 | A thread that was registered and never started | fixed, also where threads that are no daemons are waited for |
| F8, X5 | `SystemExit` does not look at the threads | dropped: nothing in cantus raises it once the app runs; under "Not covered" |
| F9, X2 | Stuck output cannot be ended with Ctrl+C | fixed: SIGINT is ignored only for the 0.1 s. This changes decision 7 |
| F10 | A handler that Python did not set | a comment |
| F11 | "Output as before" is not exact: the note on a broken pipe and the outermost lines of a traceback are missing | the CHANGELOG says "what was printed" |
| F14, X8 | The two kinds of programs that can be ended were not named in a shipped text | fixed, in the CHANGELOG |
| F15 | The test with Ctrl+C on a slow machine | fixed: 3 s instead of 1 s, and the note comes after the signal |

## Reviews of the fixes

Each a fresh `harness-reviewer`, read only.

**First, `3b34958`** (and, for security, the false-positive pass). No P0, no P1, 8 P2. Fixed in `b127964`: the wait for other threads had no limit (now 5 s, asked for by the coordinating session too); a moment in which Python's handler was back; a test for a failing `excepthook`; the test of `cantus -- tui` could pass without a check; the CHANGELOG said "now and then" for what was seen once.
Dropped: an `excepthook` that raises `SystemExit`, seconds in a test that can only fail wrongly on a machine that stalls. Windows has no test for Ctrl+C with stuck output; said in the security report.

**Second, `b127964`.** No P0, no P1, 5 P2. Fixed in the next commit, tests and one sentence of the CHANGELOG: nothing held the 5 s, nor the order in which the handlers change; what happens after 5 s was not said. The records follow. `cantus/` did not change again.

**Third, `b258067`** (tests and one sentence). No P0, no P1, 4 P2: the order of that sentence and a docstring, changed in words only and not reviewed again; that Ctrl+C can cut a screenshot too, which stays in the ticket's contract items; `mutations.txt` was being written at that moment.

**Fourth,** two phrases after the second crash was reported (CHANGELOG, a docstring of `cantus/cli.py`). No P0, no P1, 5 P2: four in a comment and in records, fixed. Dropped: 0.7.2's texts say that a crash of the app ends with status 1, without this exception; the same guide names the risk in N5, and it ends with 0.7.3.
