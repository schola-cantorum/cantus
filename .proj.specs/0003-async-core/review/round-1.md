# Review round 1

- Epic `0003-async-core`, 2026-12-31. Packet: commit `c52989a3426e22f474ca6f6f4de354191efc1403`, a clean checkout that nobody changed until the last reviewer had reported. The other inputs (rules, ADRs, source) are those of the same commit.
- Four fresh reviewers on `claude-opus-5-6`, one per axis, without the parent's conversation. Axes 1 to 3: `harness-reviewer` (Read, Grep, Glob). Axis 4: `general-purpose` with a shell and a clone of its own, under the limits of `claude-orchestration.md`; the checkout and the clone's tracked files were unchanged afterwards.
- Exposure (OQ-021): the host loaded `CLAUDE.md`, `AGENTS.md` and the memory index. Each reviewer says that no finding rests on it. Axis 4 saw lines of epic 0001's chain analysis in a search and uses them in finding 7 only.
- All four **complete**; required inputs read by all. Reports in full: `round-1-reports/`; paths of this computer in them were replaced by `<checkout>`.

| Axis | P0 | P1 | P2 |
|---|---|---|---|
| 1 Completeness | 0 | 18 | 13 |
| 2 Verifiability | 0 | 14 | 16 |
| 3 Contract conflict | 1 | 10 | 15 |
| 4 Red team | 0 | 13 | 10 |
| **Sum, duplicates included** | **1** | **55** | **54** |

**Result: a P0 remains, so the spec is revised and round 2 runs with four new reviewers.**

| Input | SHA-256 (start) |
|---|---|
| `.proj.specs/0003-async-core/review/prompt.md` | `db9a63a7125d7070…` |
| `.proj.specs/0003-async-core/spec.en.md` | `09dda142c53a38b9…` |
| `.proj.specs/0003-async-core/traceability.md` | `f6fd9a025057d4b9…` |
| `.proj.specs/0003-async-core/requirement.md` | `d16215afe10e5e6c…` |
| `.proj.specs/0003-async-core/reports/user-questions.md` | `84551286ecbb60fa…` |
| `.proj.specs/0003-async-core/reports/prototype-loop/README.md` | `6b197965b38792f7…` |
| `.proj.specs/0003-async-core/reports/prototype-loop/runner.py` | `ba3eb38212bd825f…` |
| `.proj.specs/0003-async-core/reports/prototype-loop/results-caller.txt` | `bbae05c7c1fead00…` |
| `.proj.specs/0003-async-core/reports/prototype-loop/results-kernel.txt` | `3c2c4bf5499339b5…` |
| `.proj.specs/0003-async-core/reports/prompt-trial/README.md` | `9fc7508b669ca7c4…` |
| `.proj.specs/0003-async-core/reports/windows-ctrl-c-probe/README.md` | `b1c13ea3554f5f3d…` |
| `docs/adr/0015-seams-with-mainstream-defaults.md` | `0fec421dfbe07db9…` |
| `docs/adr/0016-async-core-with-sync-run-wrapper.md` | `fc6a0cef15c41fe3…` |

## Dispositions

`1-n` to `4-n` are the axes' finding numbers. "Fixed" means in the spec, `traceability.md` or ADR-0016 for round 2; the names of rows and ACs say where. No finding is dropped.

| Findings | Subject | Disposition |
|---|---|---|
| **3-1 (P0)**, 4-13, 1-6 | `SystemExit` was swallowed against ADR-0002; `sys.exit()` under `arun()` | Fixed by another design, not by an exception to the ADR: the loop ends and is replaced (I13, I14, I21). *Run*: the guard of ADR-0002 finds nothing in `runner2.py` |
| 4-1, 2-1 (rule), part of 1-31 | the reading rule let quoted text become calls | Fixed: narrower rule (3.5a, P2 to P4). Shapes 6 and 7 stay and are named; the user decides |
| 4-2, 1-5, 1-4 | nested `arun()`, hang of `asyncio.run(arun())`, `run()` from `generate` | Fixed: R5, R11, R12, I19 |
| 4-3, 1-7 | second Ctrl-C | Fixed: I18 |
| 4-4 | steps after `run()` has ended | Fixed: I19 |
| 4-5, 1-20 | `StopIteration` | Fixed: I17, A3 |
| 4-6 | the rule told the model to stop after one result | Fixed in the wording; not yet tried with a model (AC-14 b) |
| 4-7 | descriptions of remote Tools in the `system` message | Named: trust boundaries, page on adapters |
| 4-8 | line breaks of errors could imitate a conversation | Fixed: section 4, rows 6 and 7 |
| 4-9 | Tools changed the recorded arguments | Fixed: V10 |
| 4-10, 1-25 | validating twice converts twice | Fixed: V4 validates what changed; V11 names the rest. Narrower than the requirement; for the user |
| 4-11 | forgotten `await` | Fixed: O8, T10, T5 |
| 4-12, 1-3, 1-4, 2-23, 1-27 | which object the lock belongs to, two deadlocks, `fork` | Fixed: terms, W5, W11, W12, R8 |
| 4-14 | `wait_for` under `run()` | Named: I15 |
| 4-15, 1-8, 3-8, 1-10, 3-16 | async Tools in workflows and adapters | Fixed: A7, T8 at the call |
| 4-16, 1-9 | `@validator`, `@analyzer`, `@debug` on `async def` | Fixed: A2, A4 |
| 4-17, 2-19 | own SIGINT handlers | Fixed: I4; B16 |
| 4-18, 2-18 | interrupt in the first ms | Fixed: I20 |
| 4-19 | threads and memory of a kept model thread | Fixed: W3, AC-09 |
| 4-20, 4-21 | no limit on threads; a Tool cut off at the end of the process | Named: W1, I10, pages |
| 4-22 | checks in an overridden `run` | Named: O6, guide |
| 4-23, 1-24 | how an override is recognised | Fixed: O2, O4, O7 |
| 1-1 | an overridden `_dispatch_tool` runs on the loop | Named: O1, T5, B5, with a way out (`def` `pre_hook`). `async def` was settled on 2026-12-05 |
| 1-2, 3-9 | where `validate_args` and `_parse_action` run | Fixed: terms, W1, AC-03 |
| 1-11 | callable objects | Fixed: A1 no longer promises them |
| 1-12 | objects bound to a loop | Named: A9, page |
| 1-13, 3-4 | mlx 0.32.0, seed | Fixed: K7; ADR-0016 |
| 1-14, 3-5, 2-28 | two `system` messages | Fixed: D4, D7 |
| 1-15, 1-22, 3-18 | `Agent` as a dataclass | Fixed: M1, M8, AC-12, B17 |
| 1-16, 3-17 | dataclasses, unions, defaults | Fixed: V1, V2, B2 |
| 3-11 | Tools with `**kwargs` | Fixed: V6 |
| 1-17 | `async def generate` | Fixed: W15, T11 |
| 1-18, 2-7, 2-9 | rows that no criterion held | Fixed: every AC holds its rows as written; W14 and the other permissions became page duties |
| 1-19, 2-26 | `step()`, where T1 is seen | Fixed: R6, R10 |
| 1-21, 2-25, 3-20 | values of `max_retries`; texts | Fixed: N4, N8, T5 to T11, B5, B9 |
| 1-23, 3-6, 3-7, 3-25 | public names, `in_process` | Fixed: section 2, AC-23, K5, B15 |
| 1-26 | other states of SIGINT | Fixed: I22 |
| 1-28, 2-14, 3-26 | pages | Fixed: list with contents, K6 |
| 1-29, 3-13, 3-19, 2-30, 2-12 | packaging | Fixed: K1 to K4, K8, B11, AC-19 |
| 1-30 | an async Tool that blocks | Fixed: W16 |
| 1-31 | small gaps | Fixed: M4, P8, P9, A7, V9 |
| 2-1, 2-2, 2-10 | the check with a real model | Fixed: AC-14 (b), AC-21 (e). It needs a download, which the user is asked for |
| 2-3 | fixed stream | Fixed: section 4 |
| 2-4 | T5 lacked `return` | Fixed |
| 2-5, 2-6, 2-13, 2-16, 2-17, 2-21, 2-22, 2-15 | controls, limits of time, vacuity | Fixed: head of the AC table, AC-04, AC-08, Budgets |
| 2-8 | cancel in Jupyter took 2.7 s | Named: I10 speaks of the task; page `core/agent.md` |
| 2-11 | protocols not tried on Linux and Windows | AC-21: tried on 0.7.3 before the ticket starts |
| 2-20, 2-24, 2-27, 2-29 | I6, T9, the cause, white space and P8 | Fixed: I6, W5, I11, 3.5a, P8 |
| 3-2, 3-24 | the Charter's Gemma line; status of the ADRs | Fixed: K9 |
| 3-3, 3-12, 3-14, 3-15, 3-21 | ADR texts that were overridden silently | Fixed: ADR-0016, spec |
| 3-10 | `cantus serve` as a real surface; which build | Fixed: AC-21 |
| 3-22 | the word "seam" | Fixed: Testing Decisions |
| 3-23 | `async def` in a subclass of the default | Fixed: example, M3 |
