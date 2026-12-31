# T-0103 test plan

Ticket: `.proj.tickets/0000-maintenance/T-0103-pin-the-tools-of-the-publish-job.md`. Status: **settled on 2026-12-31 by the committee that the user named, with changes, worked in below. The user has not read it.** Record: `.proj.specs/_reports/committee-2026-12-31-t-0103/`.
Delegation: question 「要核准合入 PR 134（`ae76df9`），並且九題都照建議嗎？」, below a table with 「之後才開的票，測試計畫也由委員會審定，到 epic 0003 開始為止」; answer 「核准合入，九題都照建議」 (2026-12-29, T-0079). The brief to the author held: compare (a) and (b), recommend one, keep the version check and the approval before the upload.
Sources read on 2026-12-31; nothing was run on GitHub.

## The choice

| | (a) versions and hashes in the present job | (b) a job `build` without the token; `publish` only uploads |
|---|---|---|
| Runs beside the token | checkout, setup-python, pip, build, twine, setuptools, all they need, our own build, the upload | download, a comparison of hashes, the upload |
| A tool that is bad in the pinned version | can publish anything and use the token | can change the package, cannot reach the token |
| Size | a list with hashes, commits for the actions | the same, one job and two actions more |

**Recommended: (b).** PyPI's security page advises it: the publishing job should have two steps, fetch the files from a separate build job and publish them (docs.pypi.org/trusted-publishers/security-model, "Limit the scope of your publishing job"). The packaging guide and the action's README say the same.

## Found on the way

**Pinning the publishing action by commit does not fix what runs.** The action pulls an image `ghcr.io/pypa/gh-action-pypi-publish:<ref>` (`create-docker-action.py`, v1.14.3). A tag of an image can be moved without a commit here. The registry on 2026-12-31: tag `v1.14.3` is `sha256:a20ee5e9…`, the tag of its commit `7245906f…` is `sha256:411241df…`: two images for one version. (Run: a request to the registry.)

So the upload step has to name the image by digest. Two ways:

1. `uses: docker://ghcr.io/pypa/gh-action-pypi-publish@sha256:411241df…` with all inputs written out. The same program as today, attestations stay. Not described by its authors, and **not tried**. Read, not run: the runner gives every container step the inputs and the two variables for the token (`actions/runner`, `ContainerActionHandler.cs`, lines 39, 234, 235). The defaults of the action's `action.yml` are lost, so all inputs stand in `with:`: `user: __token__`, `password: ""`, `packages-dir`, `repository-url`, `verify-metadata`, `skip-existing`, `verbose`, `print-hash`, `attestations`. The empty password is needed: `twine-upload.sh` runs with `set -u` and reads `INPUT_PASSWORD` (read, v1.14.3, lines 8 and 77). The upload script counts a missing `verbose` or `skip-existing` as "on". A run on TestPyPI has to show it. Recommended.
2. `twine` by hash in `publish`. PyPI's page names it as a way. More packages beside the token, and the attestations that 0.7.x has would go or need one more tool.

Without the run on TestPyPI, way 1 is first tried by a real release. If it fails there, nothing is uploaded and the tag exists already.

## Design

- `version` as today. `build` needs `version`; `publish` needs both and keeps `environment` and `id-token: write`. The approval of `pypi` stands before `publish`, as today.
- `build` (`contents: read`): checkout, Python, `pip install --require-hashes --only-binary :all: -r .github/release-tools.txt` (build, twine, setuptools, wheel and all they need), `python -m build --no-isolation` so that the backend comes from the list too, `twine check --strict`, the hashes as an output of the job, upload of the artifact.
- `publish`: download, `sha256sum --check --strict` against that output and no other file in the folder, upload. No checkout, no Python, no `pip`.
- Every action in `release.yml` by commit, the version in a comment.
- How to raise the versions: one command at the top of `release-tools.in`, and a line in `docs/DOCS_RELEASE_SIGNOFF.md`, which every release reads (ADR-0013).

## Rows

| # | Kind | Seam | Test intent | Criterion | Boundary conditions |
|---|---|---|---|---|---|
| 1 | R | `release.yml`, read by `test_guardrail_config.py` | the job with the token has exactly, in this order: download, comparison, two uploads that exclude each other; its only `run` is the comparison; every `uses` in the file is a full commit or an image digest | 1 | each of these in a copy of the workflow has to fail: one step more, a tag, a branch, a short commit, an image tag, the action by commit, the token for another job or for the whole workflow |
| 1b | R | same | both uploads write out all nine inputs with the values of today | 2 | one input left out |
| 2 | R | same, with T-0093's tests | jobs version, build, publish; `publish` needs both and alone has token and environment | 2 | `if: always()`, `needs` left out, `ref` at the checkout of `build` |
| 3 | R | same, and `.github/release-tools.txt` | `build` installs from the list only, with `--require-hashes`; every entry has `==` and a hash; no isolation; what `pyproject.toml` needs to build is in the list | 1 | an entry without a hash; a backend that is missing |
| 4 | R | the comparison, run in a shell | the same files pass | 1 | changed, extra, missing file, empty list: each stops. The list comes through `env:`, never `${{ }}` in `run`; the step can neither go, nor move behind the upload, nor continue on error |
| 6 | P | how to raise the versions | a reader can do it in one go | 4 | stage 6 |

Stage 8: on this computer, the steps of `build` with Python 3.12, twice: the same tools. On GitHub, the run for TestPyPI, only with the user's yes.

## The question to the user (through the coordinating session), when the branch is ready

The run uploads the wheel and the source package of the branch to test.pypi.org, a public test site. A version there cannot be uploaded twice. TestPyPI has only 0.4.2 of `cantus-agent` (read on 2026-12-31), so 0.7.3 is free. Not known: whether TestPyPI has this repository as a trusted publisher with the environment `testpypi`; only the user can see that. The job for `testpypi` asks for no approval on GitHub.

## Coverage, commit 590e135980482d22294f94ac1b7bc30cdf6224d2

macOS 27.2.1, Python 3.13.11 (tests), 3.12.12 (build). Red: `red.txt`. Mutations: `mutations.txt`, 11 of 11 caught.

| Seam | Tests in `tests/test_guardrail_config.py` | Measured coverage | Criterion | Uncovered, and why |
|---|---|---|---|---|
| `release.yml`, rows 1, 1b, 2 | `..._runs_beside_the_token`, `test_the_token_check_rejects` (20), `test_nothing_else_answers_for_the_version_check`, T-0093's | red, then green; 20 changed copies rejected, each with the message meant; 6 mutations | 1, 2 | the way of a real release (the approval of `pypi`, the upload to PyPI). Whether a commit or digest is the right one: the reader of the diff |
| the list of tools, row 3 | `test_the_package_is_built_with_the_listed_tools_only` | red, then green; 3 mutations; `build.txt` | 1 | a listed version that is bad itself |
| the comparison, row 4 | `test_only_the_files_that_were_built_are_uploaded` (7) | red, then green; 2 mutations; `build.txt` | 1 | – |

Criterion 3: run on TestPyPI, `testpypi.txt`.
