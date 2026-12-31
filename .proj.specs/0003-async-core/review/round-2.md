# Review round 2

- Epic `0003-async-core`, 2026-12-31. Packet: commit `ad1fe33e9bf77afcdc6ef2dd2c87474929c78a36`, a clean checkout that nobody changed until the last reviewer had reported. Prompt: byte for byte that of round 1.
- Four new reviewers on `claude-opus-5-6`, launched as in round 1; axis 4 with a shell and the clone at this commit. The transcripts show no access to `review/round-*`. Exposure as in round 1 (OQ-021); each reviewer says that no finding rests on it. Axis 4 did not read `adapters/mcp.py` and `adapters/openhands.py`, two files of item 15; it says so.
- All four **complete**. Reports in full: `round-2-reports/`; paths of this computer were replaced by `<checkout>`.

| Axis | P0 | P1 | P2 |
|---|---|---|---|
| 1 Completeness | 0 | 7 | 15 |
| 2 Verifiability | 0 | 12 | 15 |
| 3 Contract conflict | 0 | 4 | 10 |
| 4 Red team | 0 | 6 | 10 |
| **Sum** | **0** | **29 (27 subjects)** | **50** |

**Result: zero P0, so stage 3 passes.** There is no third round. The spec and `traceability.md` are frozen at this commit; where `ticket-rules.md`, section 2, differs from them, `ticket-rules.md` holds.

**Size signal** (workflow.md, stage 3): 29 P1 against a threshold of 5. It goes to the user with the count. The advice is to split (`ticket-rules.md`, section 4). Answer of 2026-12-31: 「拆」 (`reports/user-questions.md`).

| Input | SHA-256 (start) |
|---|---|
| `.proj.specs/0003-async-core/review/prompt.md` | `db9a63a7125d7070…` |
| `.proj.specs/0003-async-core/spec.en.md` | `a991e1c5cb6164e2…` |
| `.proj.specs/0003-async-core/traceability.md` | `f7f841e0ded7a0e5…` |
| `.proj.specs/0003-async-core/requirement.md` | `d16215afe10e5e6c…` |
| `.proj.specs/0003-async-core/reports/user-questions.md` | `84551286ecbb60fa…` |
| `.proj.specs/0003-async-core/reports/prototype-loop/README.md` | `1fa539e7c1fa4937…` |
| `.proj.specs/0003-async-core/reports/prototype-loop/runner.py` | `ba3eb38212bd825f…` |
| `.proj.specs/0003-async-core/reports/prototype-loop/runner2.py` | `5dcaee17000d176a…` |
| `.proj.specs/0003-async-core/reports/prompt-trial/README.md` | `36be0506c5c50262…` |
| `.proj.specs/0003-async-core/reports/reading-rule/README.md` | `047b6da621d11153…` |
| `docs/adr/0015-seams-with-mainstream-defaults.md` | `0fec421dfbe07db9…` |
| `docs/adr/0016-async-core-with-sync-run-wrapper.md` | `fd0235ee17addeb4…` |

## Where each finding went

"Rule n" is `ticket-rules.md`, section 2. *Run* means that `reports/prototype-loop/round-2/` shows the repair on Python 3.12, 3.13 and 3.14 (macOS). None of the rules has been read by a reviewer.

| P1 | Subject | Went to |
|---|---|---|
| 4-1 | an agent asked later by work that a Tool started was silently dropped | Rule 1, *run* |
| 4-2 | context variables did not pass from hook to Tool | Rule 2, *run*; B12 falls away |
| 1-F1, 1-F2 | a SIGINT handler that raises; other exceptions while `run()` waits | Rule 3, *run* |
| 1-F3 | a student's own `arun` that calls `run` | Rule 4, *run* |
| 3-F4, 4-3, 1-F5 | which thread and which lock an in-process model has | Rule 5, *run* but for the kept thread |
| 1-F6 | Ctrl-C and the stop button under `arun()` | Rule 6, *run* |
| 1-F4 | an overridden `validate_args` after a `pre_hook` | Rule 7 |
| 4-5 | the advice to use `pre_hook` for a check in `_dispatch_tool` | Rule 8; the user decides |
| 2-F9 | T10 for a method that was set later | Rule 9 |
| 3-F2, 4-6 | objects whose `repr` has several lines | Rule 10, *run* |
| 4-4 | more shapes of quoted text become calls than the spec says | Rule 11; the user decides |
| 1-F7 | where MLX replies are cut | Rule 12 |
| 3-F1 | changes missing in the table of breaking changes | Rule 13 |
| 2-F1, 2-F2, 2-F3, 2-F8, 2-F10 | clock, list, first ms, thread numbers, `step()` | Rule 14 |
| 2-F4, 2-F5 | the check with a real model | Rule 15 |
| 2-F6, 3-F3 | the trial on Linux and Windows | done on 2026-12-31: `reports/ctrl-c-probe/`; the last part of rule 14 |
| 2-F7 | controls of the real surfaces | Rule 16 |
| 2-F11, 2-F12 | what a page has to say, which code runs | Rule 17 |

| P2 | Went to |
|---|---|
| 4-7 (R12 in a notebook), 4-8 (queued Tool of a cancelled run, *run*), 4-10, 1-F14, 1-F21, 1-F22, 4-15 | Rules 1, 3 and 6; the rest in the test plan of ticket B |
| 4-9 (*run*), 4-11, 4-12, 4-13, 4-14 (*run*) | Rule 5 |
| 1-F8, 1-F9, 1-F13 | Rule 7 |
| 1-F10, 1-F11, 3-F13, 1-F15, 1-F16, 1-F17 | Rule 18 |
| 1-F12, 3-F8, 4-16 | Rule 13 |
| 1-F18, 1-F19, 1-F20, 3-F10, 3-F11, 3-F12 | Rule 17 |
| 2-F13 to 2-F27 | Rule 14, and rule 16 for F21, F25, F26 |
| 3-F5 (ADR-0017 names a Gemma epic), 3-F6 (way to change the Charter), 3-F7 (two meanings of "loop"), 3-F9, 3-F14 | Rule 19 |
