# T-0046 — stage 6 findings and dispositions

Review of the uncommitted change on `tickets/T-0046/mypy-as-dict` (HEAD = `origin/main` `3ac4c51`) on
2026-12-22: `cantus/model/providers/_translate.py` and the ticket. Two fresh `harness-reviewer`
invocations, one per axis, read the same packet; neither had a shell. Both found the code correct,
its behaviour unchanged and the lightweight path justified. The fixes below change records only and
are in the commit that adds this file.

## Standards axis (S)

| Id | Finding | Sev. | Disposition |
|---|---|---|---|
| S-1 | The G row for mypy 2.4.1 had no mutation | med | fixed: mutation run, `mypy-runs.txt` |
| S-2 | The row kind `check` is not defined | low | fixed: explained in the row, as T-0045 did |
| S-3 | The test plan is in the ticket, not in `test-plan.md` | low | dropped: no test code changes, so there is no approved plan to commit; T-0045 did the same |
| S-4 | The cause was stated as a fact without evidence | low | fixed: the sentence is removed |
| S-5 | The saved mypy output did not say which run was 2.5.0 and had no "before" run | low | fixed: `mypy-runs.txt` |
| S-6 | The evidence for AC 2 and AC 3 was not kept; input count did not match | low | fixed in part: the inputs are listed. The script and the suite's log stay uncommitted; CI reruns the suite |
| S-7 | The local environment differs from CI (Python 3.13, own resolution) | low | fixed: stated in the coverage report; AC 4 covers it |
| S-8 | `uv.lock` already holds mypy 2.5.0, which the Context does not say | low | dropped: `uv.lock` is untracked here and is this worktree's own resolution |
| S-9 | The zh-TW section said "that one line"; two lines change | low | fixed |
| Smell | Two names (`dumped`, `converted`) for one concept | low | dropped: one shared variable is the shape 2.5.0 rejects; the reviewer advised against widening the change |

## Spec axis (P)

| Id | Finding | Sev. | Disposition |
|---|---|---|---|
| P-1 | = S-5 | med | fixed |
| P-2 | = S-7 | low | fixed |
| P-3 | = S-1 | low | fixed |
| P-4 | = S-2 | low | fixed |
| P-5 | = S-6 | low | fixed in part |
| P-6 | = S-3; `stage6.md` not there yet | low | this file |
| P-7 | = S-4 | low | fixed |
| P-8 | Three skipped tests are unverified locally; one timeout under load | low | no action: both are in the ticket, and the change does not touch them |
