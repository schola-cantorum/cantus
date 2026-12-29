# T-0034: stage 6

Two fresh `harness-reviewer` runs on `f97fd58`, without a shell. Standards: 1 high, 5 medium, 12 low. Spec: 1 high, 3 medium, 9 low.
Fixed in `a872cb5`; records in `8c0ad6c`.

| Finding | Disposition |
|---|---|
| both S1 (high): `test_pyproject_extras_conflicts.py` holds uvicorn's old bound and fails from Python 3.11 on; on 3.10 it is skipped, so the lowest environment did not show it | fixed |
| Standards S2, Spec S3: "green after" without a run | fixed: pending until the run has ended |
| Standards S3: row 7, `pytest-cov` and `google-genai>=0.7` are not settled | open: put to the coordinating session, for the committee |
| Standards S4: comment at the top of `test.yml` | fixed |
| Standards S5, Spec S12: docstring of `discord.py` | fixed |
| Standards S6, S8, Spec S13: CHANGELOG | fixed |
| Standards S7: `llms.txt` without `uv` and macOS | fixed |
| Standards S9: status 2 | fixed |
| Standards S10, Spec S5: a marker without an extra is passed over | fixed, with a mutation |
| Standards S11: `packaging` in place of the script's own parsing | dropped: `--core` has to run beside pydantic alone |
| Standards S12, Spec S2: `google-genai>=0.3` cannot be installed | fixed: `>=0.7` |
| Standards S13: `monkeypatch` can put the module back | fixed |
| Standards S14: special values in `mutate.py` | fixed |
| Standards S15, Spec S9: "today's newest" is not in the test | said in the coverage report |
| Standards S16: columns of the coverage report | dropped: the row numbers lead to seam and criterion |
| Standards S17: `[all]` holds `dev` | in the plan's costs, and named when the merge is asked for |
| Standards S18: "no change to runtime behaviour" | dropped: ADR-0012 lets dependency declarations take this path, with stage 7 |
| Spec S4: two bounds for one package | fixed, with a mutation |
| Spec S6: a lifted package may have any version | dropped: the version is in the log, and what lifts it decides |
| Spec S7: a mistyped extra | fixed |
| Spec S8: triggers of `test.yml` | fixed, with a mutation |
| Spec S10: the mutation of row 7 on the lowest versions | fixed |
| Spec S11: the 30 failures are not listed | fixed: by file, in `stage8.txt` |

## Review of the fixes (`f97fd58..8c0ad6c`)

One fresh reviewer, both axes: no defect in code, workflow or tests; 1 medium, 4 low, all in records: `google-genai` missing among what is not settled; the CHANGELOG without it; stage 8 did not name what the merge changed; no commits named here; the green run not yet named.
All taken. Texts only, so not reviewed again.

After it, in tests only: the wait in `test_no_secret.py` (0.3 s to 1 s) and the error class in `test_real_sdks.py`, both with their measurement in the test plan. Reviewed again:

**Second review of the fixes** (`8c0ad6c..50ef445`, one fresh context): neither test was weakened; 3 low, all in records, all fixed: this paragraph was missing, stage 8 did not name the second merge, one total was off by one. Texts only, not reviewed again.

## Reading of the pull request by the coordinating session, at `d7c681d`

| Finding | Disposition |
|---|---|
| medium: pydantic 2.0 to 2.0.2 with `[google]` or `[providers]` alone; the reason in LIFTED is not true | fixed: `pydantic>=2.0.3`, `--core providers` in the job, the reason |
| low: LIFTED is not held by a test; the job test lets a shell, a folder, `defaults`, `needs` and another commit pass; no test in which `run_a_tool` sees a wrong result | fixed, each with a mutation |
| low: the pull request does not name two changed tests as not seen by the committee | fixed there |
| the script's reading of unusual requirement forms | left as it is, by the coordinating session: none occurs |

**Review of these fixes** (`c0e80b3`, one fresh context, with security): 0 high, 1 medium, 2 low, all taken. Medium: `openai` and `groq` cannot make a client beside a new httpx, and the job stayed green. Low: the CHANGELOG named too few extras; the plan's costs lacked the bound of the core.

**Review of that** (`8717226`, one fresh context, with security): 0 high, 0 medium, 4 low. `respx>=0.21` beside a new httpx: not raised, named as not covered (it concerns developers' tests only). The other three are texts, fixed. Comments and records only, so not reviewed again. Rounds on this ticket's fixes: four.
