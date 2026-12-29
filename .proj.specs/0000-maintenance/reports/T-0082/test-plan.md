# T-0082 test plan

Ticket: `.proj.tickets/0000-maintenance/T-0082-version-tests-accept-dev.md` (lightweight path; stage 7 does not run).
Status: **proposed, not settled.** No test is written yet.

**Who settles it.** The committee of five models, through the coordinating session. Question to the user, 2026-12-29:
「要核准合入 PR 134（`ae76df9`），並且九題都照建議嗎？」, row 3: 「之後才開的票，測試計畫也由委員會審定，到 epic 0003 開始為止」.
Answer: 「核准合入，九題都照建議」. Relayed by the coordinating session. The user has not read this plan. The brief to its author named the
two tests, the form to accept, and the search for other places and for the check of a release.

## Measured before the plan (2026-12-29, `7246102`, macOS arm64, Python 3.13.14)

A copy of the repository with `0.8.0.dev0` in both places, whole suite: 5194 passed, 15 skipped, 3 failed (in three parts).
Failed: the two version tests, and the interrupt test, which is T-0083 and does not depend on the version.
`ruff`, `mypy`, `check_no_dev_paths.sh` and `verify-project.py` pass. sdist and wheel build and are named `cantus_agent-0.8.0.dev0`.

## Rows

| # | Kind | Seam | Test intent | Criterion | Boundary conditions |
|---|---|---|---|---|---|
| 1 | R | one pattern in `tests/test_distribution_config.py`, used by both tests | `0.8.0.dev0` and `0.8.0.dev12` are accepted | 1 | red with today's pattern; `0.7.2` and `0.10.0` stay accepted |
| 2 | G | the same | Everything else is refused | 2 | `0.8.0dev0`, `0.8.0-dev0`, `0.8.0.DEV0`, `0.8.0.dev`, `0.8.0.dev01`, `0.8.0a1`, `0.8.0rc1`, `0.8.0.post1`, `0.8.0.dev0+x`, `0.8`, `0.8.0.1`, `v0.8.0`, a line break at the end, the empty text |
| 3 | G | the two tests and `test_dunder_version_aligned_with_pyproject` | The real versions go through the pattern and are equal | 1, 3 | – |

**Mutations.** Row 2: no end anchor; any suffix after `.dev`; letters ignored in case; `rc` added. Row 3: `0.8.0rc1` in both files (both version
tests fail); `0.8.0.dev0` in one file only (the test of equality fails); `0.8.0.dev0` in both (all pass, whole suite).

**Stage 8.** The wheel of the copy with `0.8.0.dev0`, installed in a fresh environment: `cantus serve` answers `/health` with that version.

## Where a development version matters

| Place | With `0.8.0.dev0` | Proposal |
|---|---|---|
| `release.yml` | **Checks no version.** A published GitHub release, or a run by hand with target `pypi`, would build what the commit says and offer it for upload; only the user's click on the `pypi` environment is left. `twine check` accepts a development version. It does not compare the tag with the version either | see the choice below |
| ADR-0013, `DOCS_RELEASE_SIGNOFF.md` | Neither says that a release is a plain `X.Y.Z`. T-0079 adds a point, "Check the version markers", for the version to be released | see the choice below |
| `tests/docs/test_migration_guide.py`, `test_migration_guide_0_7_2.py` | 11 tests that run the blocks of the two guides are skipped: they compare with 0.7.0 to 0.7.2 on purpose | nothing; the same happens with any later release |
| README, `llms.txt`, `SECURITY.md`, the pages | They name the released version, and no test compares them with the package | nothing; right during development, checked at a release (T-0079, question 9) |
| `scripts/smoke_install.sh` | accepts the form; the module and the distribution report the same version | nothing |
| `cross-platform-install.yml` | its tag pattern `v*.*.*` also fits `v0.8.0.dev0`; it only tests | nothing |
| Install hints, `/health`, the dashboard, the API's version | they show the text and do not compare it | nothing |

## A choice for the committee: what stops a development version from being published

- **A (recommended).** A step in `release.yml`, before the build: for `pypi` the version in `pyproject.toml` is a plain `X.Y.Z`, and a release's tag is
  `v` and that version. It changes a workflow, so it is a ticket of its own with stage 7, after T-0072, which works on that file, and before the first merge
  of epic 0003. The coordinating session gives the number.
- **B.** The same step in this ticket. It would wait for T-0072, and stage 7 would run here.
- **C.** Only a sentence in `DOCS_RELEASE_SIGNOFF.md`, after T-0079. No machine checks it.

Rows 1 to 3 are the same with each. This ticket takes no protection of `release.yml` away, because there is none; today a development version only makes
`main` red, which the upload does not ask for.
