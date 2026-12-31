# T-0080: the challenger's objections to the first draft, and the answers

`harness-challenger` (fresh context), 2026-12-29, on the first draft of `test-plan.md` (`33a441d`). It read files and ran nothing. Its verdict: conditional. The objections are given here in substance; the coordinating session has the report as returned. **No objection is set aside.** Two are answered by a question instead of a change (O4, O18).

| Objection | Accepted | What came of it |
|---|---|---|
| **O1** On Python 3.10 a SIGINT leaves `main()` as an exception with the TLS thread at work, so the old way stays open | yes, reproduced | on 3.10 a traceback, status -2, `atexit` with the thread alive, with the prototype too. Decision 6, row 4, a run in stage 8 |
| **O2** Ctrl+C during the wait undoes the protection | yes | decision 7, row 5; both changed again by the committee |
| **O3** `cantus serve` could be ended hard when its registry module uses the client | yes | decision 2, row 11b |
| **O4** No test ends Python any more while OpenSSL is at work; the risk of Python programs is not watched | yes, as a question | accepted by the committee, 5 to 0; named under "Not covered" |
| **O5** Three numbers of "Measured" are not in the cited file | yes | they came from a first run that was not saved. Now they are those of `calls.txt` |
| **O6** The length of a call was measured, not what is left of it when `main()` returns | yes, measured | `left_over.py` on three systems; the sentence on slow computers is gone |
| **O7** A wait of 0.2 s takes away most of the time in which the test can meet OpenSSL at work | yes, measured | 0.1 s; at least 0.46 s were left on Linux with 3.10 |
| **O8** No row holds the number that is shipped | yes | row 8 |
| **O9** Rows 1 and 2 would be skipped today, not red | yes | three outcomes; `atexit` with a thread alive fails at once |
| **O10** The guard of T-0069 against a thread that is no daemon would be lost | yes | row 10, with that mutation |
| **O11** Row 7 held an R case, and its status went against A1; row 8 did not show `run_tui()` nor the client | yes | the status is 120 as Python's, so the row is a G row and A1 holds as written; row 10 has the client and two mutations |
| **O12** Rows 3, 4 and 6: missing mutations, a clock that decides | yes | rows 3, 6 and 8 |
| **O13** "On every system" was not true, CI would run the new file on Linux only | yes | the rows go into `test_leaving.py`, which runs on three systems with 3.10 and 3.13 |
| **O14** On Windows `os._exit` still lets the libraries end | yes | decision 5; the texts say "Python's end" |
| **O15** "4 %" mixed two conditions | yes | 45 % for the 76 exits that are like those of CI |
| **O16** Texts: no version, "avoids" too strong, docstrings missing, no list of contract items | yes | "Texts" |
| **O17** Stage 8 could not be run as written | yes | a new runner, a mark that `sitecustomize` was loaded, and what it replaces |
| **O18** The entry point in `pyproject.toml`: not on the Charter's list, but for the user to say | yes, as a question | put to the user; the committee's advice is in the plan |
| **O19** Whether the one who settles the plan may do so (`workflow.md`, "A delegated approval") | recorded | the coordinating session wrote the brief, so it does not settle the plan itself; the user named the committee. The record of the approval says so |

It also asked why the crash took 2.7 s: the system wrote the core file (`left_over.txt`).
