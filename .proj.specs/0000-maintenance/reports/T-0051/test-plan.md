# T-0051 test plan

Ticket: `.proj.tickets/0000-maintenance/T-0051-tui-harness-proves-what-it-measures.md` (lightweight path).
Approved by the user in conversation on 2026-12-22 (「核准計畫」), with the rows below unchanged.

Three seams, all under `.proj.specs/0005-tui-availability/reports/stage8-probe/`:

- **verdict**: the function that turns what a scenario measured into `PASS`, `FAIL: <reasons>` or
  `NOT VERIFIED: <reasons>`, and the one that does it for a whole run. New module `verdict.py`, no I/O.
- **server**: `server.py` as a process on a loopback port, seen through HTTP and its log.
- **command**: `run.py` against an installed build in tmux.

The tests of the first two are in `test_harness.py` in the same folder. They are run by name; CI collects
only `tests/`, and `tests/` is not touched.

| # | Kind | Seam | Test intent | Scope | Acceptance criterion | Boundary conditions |
|---|---|---|---|---|---|---|
| 1 | R | verdict | A named text that is not on its tab's screen fails the scenario and is quoted | text rule | V2-1 | all present; one of two missing; the text only on the other tab; `/health timed out` where `/introspection timed out` is named; `· 499000 hidden` inside a border line |
| 2 | R | verdict | A scenario whose request never reached the server is not verified, whatever else was measured | request rule | V2-1, V2-7 | request missing and text missing; request there and text missing (row 1) |
| 3 | R | verdict | A press over 1 s, or never handled, fails | press rule | ticket-rules 3 | 1.00 s passes, 1.01 s fails, not handled fails; 19 presses are not verified, 20 are enough; a digit key never pressed is not verified |
| 4 | R | verdict | `q` over 1 s, a status other than the expected one, or a traceback fails | quitting rule | ticket-rules 3, V2-6 | a scenario that says "with a request in flight" and had none is not verified |
| 5 | R | verdict | The run is void when `control` is missing or did not pass, and then nothing passes | run rule | V2-8, V2-9, V2-12 | a control press of 0.30 s passes, 0.31 s voids; control's status 1; a failure elsewhere does not void the run |
| 6 | R | verdict | `late-answer` passes only when the Inspector showed r1 with its trace and never r0 afterwards | sequence of Inspector screens | V2-2 | r1 never shown; r1's header without its trace; r0 before r1 is fine; r0 after r1; r0 and r1 as rows of the Dashboard do not count; the late request not logged before the key: not verified |
| 7 | R | verdict | `bad-token` and `real-server` have their own conditions for "not verified" | two scenarios | V2-7 | the command could not be started; one of the two Tool calls did not reach the server; both traces equal |
| 8 | R | server | The log gives each request's start and end, so that waiting starts at the request and "in flight" can be read | log | V2-4, V2-6 | an answered request; one still being sent; one whose client went away |
| 9 | R | server | `chunks` sends 256 kB of valid JSON in one-byte chunks | body | ticket-rules 3 | size after decoding 262,144 bytes; every chunk one byte |
| 10 | G | command | On the baseline every scenario gets the verdict of the table below, for the reason named there | all scenarios but `label` | all | mutation: name a text for `control` that the TUI never shows; the run must become void, quoting the text. Control: the unmutated run |
| 11 | G | command | The output names commit, wheel SHA-256, `cantus.__file__`, Python, operating system, machine, and per scenario the command line, auth mode, keys pressed and the files of the judged screens | record | K2-13, V2-11 | a build imported from a checkout is refused. Mutation: point the harness at an environment with an editable install; it must refuse |
| 12 | G | command | Asking for `label` alone also runs `control`; asking for an unknown scenario is an error | arguments | V2-9 | not run with `label` on the baseline (about 900 MB); shown with a list-only option. Mutation: remove the rule |
| 13 | G | record | `run.txt` keeps the SHA-256 recorded in `review/round-2.md` (`22abee81…`) | file | ticket | mutation: add a space in a copy |
| 14 | P | README, docstrings | They describe what the harness does now, and how a later ticket adds a scenario or a text | `README.md`, `run.py`, `server.py` | ticket | judged at stage 6 |

Digit keys: from tab 1 the harness presses `2`, `3`, `4`, `5` in turn, each followed by `1` (V2-5).
`refresh`, `highlight` and `select` press their key again before `q`, so that a request is in flight (V2-6).

## Expected verdicts on the baseline (row 10)

| Verdict | Scenarios |
|---|---|
| PASS | `control`, `real-server`, `quit-poll`, `chunks`, `wide`, `wide-inspector`, `wide-cell` |
| FAIL, keys not handled | `startup`, `startup-health`, `refresh`, `highlight`, `select`, `quit-startup`, `quit-refresh`, `quit-trace`, `tiny`, `product`, `collide` |
| FAIL, slowest press over 1 s | `label-small` |
| FAIL, text missing | `gzip`, `toolarge`, `informational` |
| FAIL, r0 after r1 | `late-answer` |
| FAIL, token printed, traceback, status 0 | `bad-token` |

A verdict that differs is a finding, not something to adjust the table to.

The new baseline goes to `run-T-0051.txt` with its judged screens in `screens-T-0051/`.

## Not covered

Other terminals and operating systems; `label` at full size on the baseline; the scenarios later tickets add.

## Notes added after approval (2026-12-22; the rows above are unchanged)

- Row 7: two equal traces fail `real-server` instead of making it "not verified". The two Tool calls differ, so
  equal steps on the screen are the defect the scenario looks for. "Not verified" is kept for a harness that
  expects the same steps of both. The user agreed to this change on 2026-12-22.
- Row 11 goes further than approved: the harness also compares the installed files with the wheel and with the
  commit. In the first try a commit that does not exist was accepted; that run was stopped and not used.
- Of the digit keys the record keeps every time and the slowest screen (`*.presses.txt`), not every screen; the other
  screens are those whose texts, ending or sequence were judged.
- Digit keys: not `2`, `3`, `4`, `5` in turn, but the scenario's own tab twice and then one of the others, each
  followed by `1`, so that the tab that draws most is looked at most. All five are pressed.
- Rows 1 to 6 got stricter cases at stage 6 (see `stage6.md`); none of the approved ones was removed, except that a
  Dashboard screen after r1 now fails `late-answer`, whose last screen has to be r1 with its trace.
- `wide-cell` failed twice and passed once; see the ticket's Comments.
