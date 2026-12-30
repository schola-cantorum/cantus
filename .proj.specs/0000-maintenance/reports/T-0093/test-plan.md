# T-0093 test plan

Ticket: `.proj.tickets/0000-maintenance/T-0093-release-checks-its-version.md` (lightweight path; stage 7 runs).
Status: **settled on 2026-12-29 by the committee that the user named; the user has not read it.** Four members approved `622457b` with changes, one as it stood; choice A: **A2**, 5 to 0. The
four changes, all in row 1, are worked in and marked "settlement". Record: `.proj.specs/_reports/committee-2026-12-29-t-0093-t-0034/`.

**Who settles it.** The committee of five models, by the user's words of 2026-12-29: question 「要啟動這四個 session，並讓委員會審定 epic 0003 之前各票（包括 T-0084 和 T-0072）
的測試計畫嗎？」, answer 「啟動，由委員會審定」; since T-0079 for all tickets until work on epic 0003 is taken up again (`docs/agents/workflow.md`, "The committee"). The brief to
the author held the three rules of the committee, that the tag is read through an environment variable, and that stage 7 runs. The user has not read this plan.

## Looked up before the plan (2026-12-29, `816ff15`)

| Fact | Evidence |
|---|---|
| All nine releases on PyPI were started by a GitHub release. By hand the workflow ran once, on 2026-05-20, for TestPyPI, from `main`. For `pypi` never | `gh run list -w release.yml`, PyPI, TestPyPI (holds 0.4.2 only) |
| The environment `pypi` has a required reviewer and no rule on branches or tags; `testpypi` has no rule | GitHub API |
| The approval is asked for before the job starts, so before any step in it could look at the version | how environments work; run 52129372292 waited for it |
| A release run stands on the tag: the checkout of v0.7.2 fetched `refs/tags/v0.7.2`. `GITHUB_REF_TYPE` and `GITHUB_REF_NAME` are in the environment of every step, for both ways to start | log of that run; GitHub's table for `release`: `GITHUB_REF` is the tag |
| `tests/version_form.py` (T-0082) takes `X.Y.Z` and `X.Y.Z.devN`. For `pypi` only the first form is allowed, and a workflow step cannot import from `tests/` without the checkout on its path | read |

## Design

1. **A job of its own, `version`, before `publish`** (`needs: version`). It has `contents: read`, no environment and no `id-token`. A wrong version ends the run before the
   user is asked to approve, before anything is built, and without a token that could publish. A step inside `publish` would come after the approval.
2. The job checks out, sets up Python 3.12 and runs one step of Python: `tomllib` reads the version; `TARGET` (`pypi` or `testpypi`) comes in through `env`, the ref from
   `GITHUB_REF_TYPE` and `GITHUB_REF_NAME`. Nothing from the event is written into the shell. The form is written out in the step (`X.Y.Z`, no leading zeros), and a test holds it
   against `tests/version_form.py`, so the two cannot drift apart.
3. `TARGET` is one expression, used by the environment, the job's name and the check; the test holds that they are the same.
4. For `testpypi` the step prints the version and ends well.
5. From T-0072's review: the test of the `leaving` job in `cross-platform-install.yml` also looks at `runs-on`, `if` and `continue-on-error`.

## The choice (settled: A2)

**A. A run for `pypi` that is started by hand.** The committee's words ask for the tag only when a release started the run.

| | Option | For | Against |
|---|---|---|---|
| A1 | the form only | the words as they are | from any branch, `main` with unreleased work included, `0.7.3` could be built before the tag exists; only the approval stands between |
| A2 | the tag too: the run has to stand on the tag `v` and the version (`gh workflow run release.yml --ref v0.7.3 -f target=pypi`) | one rule for both ways; the way to repeat a release run that failed stays open; the code is shorter, for it need not ask how the run was started | goes one step beyond the words |
| A3 | take `pypi` out of the choices by hand | it was never used | a failed release run can still be repeated in GitHub ("Re-run"), but only with the workflow as it was |

Recommendation: **A2.** A version on PyPI cannot be replaced, and a tag is what the rest of the project points to.

## Rows

All in `tests/test_guardrail_config.py`. Rows 2 to 4 run the step itself with bash on a `pyproject.toml` made for the case, as T-0072's tests do.

| # | Kind | Seam | Test intent | Criterion | Boundary conditions |
|---|---|---|---|---|---|
| 1 | R | `release.yml` | `publish` needs `version`. `version` has no environment, only `contents: read`, no `if` and no `continue-on-error`; it holds the check; nothing is built or uploaded in it | before anything is built | the target is the same expression in name, environment and check; no `${{` inside the script; mutations: `needs` taken out; `if: false`; `continue-on-error`; the environment put on `version`; the target fixed to `testpypi`. *Settlement:* `publish` has no `if` and no `continue-on-error` either (mutation: `if: always()`); nor has the step that checks (one mutation each); both jobs check out the commit that started the run, so neither names a `ref` or a `repository` (mutation: `main`); the `if` of both upload steps word for word, so that only the target `pypi` uploads to PyPI (mutation: it is true for `testpypi`) |
| 2 | R | the step | For `pypi` a version that is not `X.Y.Z` stops the run, and the message names the version and the form | a development version stops every run for `pypi` | `0.8.0.dev0`, `0.8.0rc1`, `0.8`, `0.8.0.1`, `v0.8.0`, `00.8.0`, `0.8.0 `, an empty one, none; right: `0.8.0`, `10.20.30`. `tests/version_form.py` calls every version that passes here a release |
| 3 | R | the step | For `pypi` the ref has to be the tag `v` and the version, and the message names both | a wrong tag, or one without `v`, stops the run | tags `v0.7.2`, `0.8.0`, `V0.8.0`, `v0.8.0-1`; a **branch** named `v0.8.0`; ref missing |
| 4 | R | the step | For `testpypi` no version and no ref stops the run | TestPyPI stays free | `0.8.0.dev0` on the branch `main`; an unknown or empty target stops the run instead of being taken for a test |
| 5 | G | the step | What stands in the tag or the version is data: it is not run | the tag is not written into the shell | a tag such as `v0.8.0;touch x`, `$(touch x)`: no file appears, status 1; mutation: the ref written into the script by an expression |
| 6 | R | `leaving` job | It runs on the system of the matrix, without `if` and `continue-on-error` | from T-0072 | mutations: `runs-on` fixed to Ubuntu; `if: false` |

## Stage 8

- The step on this checkout: `pypi` with the tag `v0.7.2` passes, on the branch `main` it stops; `testpypi` passes on both.
- **On GitHub, only after a word of the user, passed on by the coordinating session:** one run by hand of this branch's workflow with the target `pypi`. Under A2 the branch is no
  tag, so the job `version` fails, `publish` is skipped, no approval is asked and nothing is built. If the check were broken, the run would stop at the environment's approval, which only the
  user gives. Without that run, the first proof on GitHub is the release of 0.7.3.
- A run for TestPyPI is not made: it uploads.

## Costs and risks to name when the merge is asked for

- Each release run takes one more job, less than a minute.
- The first release after this one is the first real run of the good path. If the check itself were wrong, that release would stop before the build, and the tag would already exist: the repair is
  a new commit and, under A2, a new version or a moved tag.
- Whoever can change `release.yml` can take the check out. It guards against slips, not against an attacker.
- Not part of this ticket: `id-token: write` for the whole job `publish` and build tools without fixed versions (known since 0.7.1).

# Coverage report

| Row | Tests | Measured coverage | Uncovered, and why |
|---|---|---|---|
| 1 | 3 | red on `622457b` (no job `version`), green after it; 16 mutations | how GitHub treats `needs`, environments and approvals: only a run on GitHub shows it |
| 2 | 16 | red, then green; 2 mutations | – |
| 3 | 8, and the 2 good cases | red, then green; 2 mutations | – |
| 4 | 1 | red, then green; 2 mutations | – |
| 5 | 4 | red, then green; mutation: the ref written into the script. Row 1's test and those of row 3 catch it as well | – |
| 6 | 1 | held before (guard); 2 mutations | – |

All mutations are caught and the control passes: `mutations.txt`.

**Stage 8 so far** (2026-12-29, macOS, the step of the workflow run with bash on this checkout, version 0.7.2):

```text
TARGET=pypi, tag v0.7.2:
  target 'pypi', version '0.7.2', on the tag 'v0.7.2'
  status 0
TARGET=pypi, branch main:
  target 'pypi', version '0.7.2', on the branch 'main'
  For PyPI the run has to stand on the tag v0.7.2, not on the branch 'main'.
  status 1
TARGET=pypi, tag v0.7.1:
  target 'pypi', version '0.7.2', on the tag 'v0.7.1'
  For PyPI the run has to stand on the tag v0.7.2, not on the tag 'v0.7.1'.
  status 1
TARGET=testpypi, branch main:
  target 'testpypi', version '0.7.2', on the branch 'main'
  status 0
TARGET=testpypi, tag v0.7.2:
  target 'testpypi', version '0.7.2', on the tag 'v0.7.2'
  status 0
```

Run on GitHub on 2026-12-29, with the user's approval: run 52480328540 on `9ec04de`, a branch, target `pypi`. `version` failed as it should, and `publish` was skipped. Not shown on GitHub: a run on a tag that goes through. [Corrected on 2026-12-30 by T-0099; the old sentence said that no run had shown the job.]
