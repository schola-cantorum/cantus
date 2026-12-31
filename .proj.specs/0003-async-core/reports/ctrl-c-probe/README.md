# Ctrl-C on Linux and Windows, 2026-12-31

The trial that `docs/agents/workflow.md`, stage 2, asks for before the spec freezes. GitHub Actions run 52910291957 at commit `f84cf9e1`, from the temporary branch `probe/epic-0003-ctrl-c`, which held only this probe and was
deleted after the run. `ubuntu-latest` and `windows-latest`, Python 3.12 and 3.15; the same on macOS with 3.13 before. `design_caller.py` there is `../prototype-loop/runner2.py`, `design_to_thread.py` is `runner.py`; both without their first line. It tests the prototypes, not cantus, but for the rows 0.7.3.

| Case | What it is | Result on all four |
|---|---|---|
| no signal | a Tool; async code; 0.7.3 | still running after 4 s |
| `tool` (I1, I8) | the Tool runs in the main thread | `KeyboardInterrupt` within 0.1 s, no step after, process ended within 0.1 s |
| `async` (I2) | needs 1.5 s to clean up | cleaned up, `KeyboardInterrupt` after 1.5 s |
| `blocks` (I3) | async code that never awaits | after 2.0 s; the next `run()` works |
| `twice` (I18) | a second Ctrl-C 0.5 s after the first | at once; **on Windows with 3.12 only 1.56 s after the second** |
| `inner` (I5) | an agent inside a Tool | no step after |
| `under_asyncio_run` (I4) | `run()` inside `asyncio.run` | after the running Tool |
| 0.7.3, `tool` | the baseline | as `tool` |
| `to_thread` | the rejected design | the Tool goes on for 90 steps and holds the process for 9 s |

The odd one: `runner2.py` waits for the clean-up in one piece (`stopped.wait(2)`), and on Windows such a wait does not notice a signal on 3.12. The wait has to come in pieces of 0.1 s, as the other one does; `../prototype-loop/round-2/runner4.py` does so since. That has not been tried on Windows.
