# T-0083 test plan

Ticket: `.proj.tickets/0000-maintenance/T-0083-interrupt-tests-without-luck.md` (lightweight path; stage 7 does not run).
Status: **proposed, not settled.** No test is written yet.

**Who settles it.** The committee of five models, through the coordinating session. Question to the user, 2026-12-29:
「要核准合入 PR 134（`ae76df9`），並且九題都照建議嗎？」, row 3: 「之後才開的票，測試計畫也由委員會審定，到 epic 0003 開始為止」.
Answer: 「核准合入，九題都照建議」. Relayed by the coordinating session. The user has not read this plan. The brief to its author named the
two repairs (free port, wait for an answer), that the test must still fail when the signal is handled wrongly, and the list of other tests.

## Measured before the plan (2026-12-29, `7246102`, macOS arm64, Python 3.13.14, uvicorn 0.58.0)

- Five starts of `cantus serve` at a load of 43 to 48 on 8 cores: 1.05, 1.06, 1.31, 1.77 and 1.91 s until uvicorn says it is running.
  Two of the five are over the test's 1.5 s.
- Today's test with a start that is 3 s slower (a `sitecustomize` that sleeps): fails. At the load above it also failed without that:
  status -2, `KeyboardInterrupt` in the middle of `import httpx`.
- A test run that was started with SIGINT ignored, as a shell does for a job in the background, hands that on to `cantus serve`. Then an early
  signal is lost and the server goes on (seen in a run of the suite: "did not exit within 10s"), and a `cantus serve` that lets `KeyboardInterrupt`
  out ends with status 0 instead of -2. **So a wrong handling can pass today, by the way the tests were started.**
- `cantus serve --port 0` works: uvicorn prints `Uvicorn running on http://127.0.0.1:<port>` on stderr, `GET /tools` on that port is 200, SIGINT ends it with
  status 0 in 0.2 to 0.4 s and prints `Application shutdown complete.`
- `tests/serve/test_config.py` and then `tests/cli/test_auth_mode_mapping.py`: 1 failed. The first reloads `cantus.config`, which makes a second
  `Settings` class; the other compares with the class it imported at the top.

## Rows

| # | Kind | Seam | Test intent | Criterion | Boundary conditions |
|---|---|---|---|---|---|
| 1 | R | the `cantus serve` command as a process | SIGINT after the first answer ends the server with status 0 | 1 | `--port 0`, so no other program can take the port; the port is read from uvicorn's line, then `GET /tools` must be 200 (no proxy). Limits: 60 s to answer, 30 s to end; at a limit the process is killed and the test fails with its stderr. Red today: slow start; port 18081 held by another program |
| 2 | R | the same test | The server starts with SIGINT as a terminal gives it, however the tests were started | 1, 2 | red today: with SIGINT ignored in the test run and a slow start the server does not end. The test puts its own setting back |
| 3 | G | the same test | The end is a clean shutdown, of a server that was alive | 2 | the process is still running right before the signal; stderr has `Application shutdown complete.` and no `Traceback` |
| 4 | R | `cantus.cli.main` with `--auth-mode bearer` | The settings are a `Settings` of the module as it is now | 3 | red today in the order `tests/serve`, `tests/cli`. The class is looked up in the test, not at import |

**Mutations for rows 1 to 3**, in `cantus/cli.py` around `uvicorn.run`, each with a control, and each with SIGINT default and ignored in the test run:
`KeyboardInterrupt` gets out; SIGINT ends with 130; SIGINT is ignored; `os._exit(0)` on
SIGINT; the server ends by itself after the first answer, with status 0; a traceback is printed and the status is 0. For row 4: `main` hands over a plain object instead of `Settings`.

**Stage 8.** The changed test is itself a run of the real process. Beyond the suite: 20 runs in a row, 10 of them with every core busy; CI on Linux.

## Other tests that start a process

| Test | Port | Wait | To do |
|---|---|---|---|
| `tests/test_internal_paths_silent.py:293` | free, picked and then released | until `GET /tools` answers, at most 30 s | nothing; another program could take the port in between, not seen so far |
| `tests/legacy/test_warning_visibility.py:354` | the same | until the expected lines are there, at most 30 s | the same |
| `tests/legacy/test_w06_w16_serve.py:195` | the same | until the process ends, at most 30 s | the same |
| `tests/tui/test_leaving.py` | held by the test's own listener | until the screen and a file show the start, at most 60 s | nothing (T-0080 works there) |
| `tests/tui/test_crash.py`, `test_background.py`, `test_bounds.py` | held by the test, or none | until the process ends, 30 to 120 s | nothing |

All others run a command to its end and use no port. `tests/cli/test_serve_allowed_hosts.py:122` names port 9123 but replaces `uvicorn.run`, so nothing is bound.

## Not covered

- **Windows.** The test is skipped there, and its reason says that Ctrl-C on Windows is tested separately. No such test exists; the reason will say so.
  A test for Windows needs a CI job, so a ticket of its own, if epic 0003 wants one.
- SIGTERM, a second Ctrl-C, and Ctrl-C while a tool runs or a channel is connected: behaviour that epic 0003 decides.
- Four test modules in `tests/serve` go on reloading `cantus.config` (`test_config.py`, `test_security.py`, `test_dashboard.py`, `test_introspection.py`). Row 4 repairs the one test that fails from it.
