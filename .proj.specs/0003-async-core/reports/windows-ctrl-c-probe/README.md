# Windows Ctrl-C feasibility probe (stage 1, finding A6)

Run on 2026-12-05 as GitHub Actions run 47506953655 (`windows-latest`, Python 3.10.11 and 3.13.17)
from the temporary branch `probe/windows-ctrl-c` at the commit in `commit.txt`; the branch was
deleted after the run. The files here are the probe as it ran; `results.txt` is the JSON each job
printed, taken from the run log (3.10 first, then 3.13).

Reading: in both jobs the control child (no signal) was still waiting at its 3 s timeout, and both
delivery methods (Ctrl-C to process group 0 on the shared console; a new process group with Ctrl-C
re-enabled) made the `run()`-shaped child print `INTERRUPTED` after about 1 s. `GetConsoleWindow()`
returns 0 on the runner, yet console control events are delivered. This shows a CI job can exercise
interrupts on Windows non-vacuously; it does not test cantus itself.
