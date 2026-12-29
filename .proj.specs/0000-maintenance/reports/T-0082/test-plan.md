# T-0082 test plan

Ticket: `.proj.tickets/0000-maintenance/T-0082-version-tests-accept-dev.md` (lightweight path; stage 7 does not run).
Status: **settled on 2026-12-29 by the committee that the user named; the user has not read it.** One member approved the plan as it stood
(`3250e95`), four with changes; the changes are worked in and marked "settlement". Record:
`.proj.specs/_reports/committee-2026-12-29-t-0082-t-0083/`.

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
| 1 | R | one pattern, used by both tests. *Settlement:* in `tests/version_form.py`, because `tests/test_distribution_config.py` is skipped as a whole on Python 3.10 and would take the public API tests with it; `tests/test_public_api.py` must still run there | `0.8.0.dev0` and `0.8.0.dev12` are accepted | 1 | red with today's pattern; `0.7.2` and `0.10.0` stay accepted |
| 2 | G | the same | Everything else is refused | 2 | `0.8.0dev0`, `0.8.0-dev0`, `0.8.0.DEV0`, `0.8.0.dev`, `0.8.0.dev01`, `0.8.0a1`, `0.8.0rc1`, `0.8.0.post1`, `0.8.0.dev0+x`, `0.8`, `0.8.0.1`, `v0.8.0`, a line break at the end, the empty text. *Settlement:* every number is an ASCII `0` or has no leading zero: also `00.8.0`, `0.08.0`, `0.8.00`, `0.08.0.dev0`, full-width digits |
| 3 | G | the two tests and `test_dunder_version_aligned_with_pyproject` | The real versions go through the pattern and are equal | 1, 3 | – |

**Mutations.** Row 2: no end anchor; any suffix after `.dev`; letters ignored in case; `rc` added; *settlement:* `\d+` for the numbers. Row 3: `0.8.0rc1` in both files (both version
tests fail); `0.8.0.dev0` in one file only (the test of equality fails); `0.8.0.dev0` in both (all pass, whole suite).

**Stage 8.** The wheel of the copy with `0.8.0.dev0`, installed in a fresh environment: `cantus serve` answers `/health` with that version.

## Where a development version matters

| Place | With `0.8.0.dev0` | Proposal |
|---|---|---|
| `release.yml` | **Checks no version.** A published GitHub release, or a run by hand with target `pypi`, would build what the commit says and offer it for upload; only the user's click on the `pypi` environment is left. `twine check` accepts a development version. It does not compare the tag with the version either | T-0093 |
| ADR-0013, `DOCS_RELEASE_SIGNOFF.md` | Neither says that a release is a plain `X.Y.Z`. T-0079 adds a point, "Check the version markers", for the version to be released | T-0093 |
| `tests/docs/test_migration_guide.py`, `test_migration_guide_0_7_2.py` | 10 tests that run the blocks of the newer guide are skipped, as the one of the older guide is with 0.7.2 already: they compare the version on purpose | nothing; the same happens with any later release |
| README, `llms.txt`, `SECURITY.md`, the pages | They name the released version, and no test compares them with the package | nothing; right during development, checked at a release (T-0079, question 9) |
| `scripts/smoke_install.sh` | accepts the form; the module and the distribution report the same version | nothing |
| `cross-platform-install.yml` | its tag pattern `v*.*.*` also fits `v0.8.0.dev0`; it only tests | nothing |
| Install hints, `/health`, the dashboard, the API's version | they show the text and do not compare it | nothing |

## What stops a development version from being published

The committee chose a step in `release.yml`, 5 to 0: before the build, for `pypi`, the version is a plain `X.Y.Z`, and a release's tag is `v` and that version.
It is **T-0093**, with stage 7, after T-0072 and before the first merge of epic 0003. The other two were the same step in this ticket, and only a sentence in
`DOCS_RELEASE_SIGNOFF.md`. This ticket takes no protection of `release.yml` away, because there is none: a development version only made `main` red, which the
upload does not ask for.

# Coverage report

| Seam | Tests | Measured coverage | Criterion | Uncovered, and why |
|---|---|---|---|---|
| the form (1) | 4 | `mutations.txt`: without `.devN`, as before, both development versions are refused | 1 | – |
| the form (2) | 20 | five mutations of the pattern, each caught | 2 | – |
| the versions of the package (3) | 3 | `0.8.0rc1` in both files fails both version tests; `0.8.0.dev0` in one file fails the test of equality; in both files nothing fails | 1, 3 | – |

**Python 3.10** (macOS, `3a59593`, `dev` and `serve` installed): `tests/test_public_api.py` runs, 62 passed; `tests/test_distribution_config.py` is skipped as before.
CI on the pull request runs it on Linux, and with it the whole suite at `0.7.2`.

**Whole suite with `0.8.0.dev0`** (criterion 1), this ticket together with T-0083, macOS, Python 3.13.14: 5293 passed, 15 skipped, none failed; of these the 1673 of
`tests/tui` ran on the first version of the change. T-0083 is needed for that on a busy computer: the old interrupt test can fail by itself.

**Stage 8**, macOS arm64, Python 3.13.14: the wheel of `7246102` with `0.8.0.dev0`, installed with `serve` in a fresh environment outside the checkout.
`cantus` is imported from `site-packages`, distribution and module both say `0.8.0.dev0`, and a real `cantus serve --port 0` answers
`GET /health` with `{"status":"ok","cantus_version":"0.8.0.dev0"}` and ends with status 0 after SIGINT.
