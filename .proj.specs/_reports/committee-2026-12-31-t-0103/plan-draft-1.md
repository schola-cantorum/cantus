# T-0103 test plan, draft 1 (goes to `.proj.specs/0000-maintenance/reports/T-0103/test-plan.md` on its own branch)

Status: draft, not settled, the user has not read it. Sources read on 2026-12-31; nothing was run on GitHub.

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

1. `uses: docker://ghcr.io/pypa/gh-action-pypi-publish@sha256:411241df…` with all inputs written out. The same program as today, attestations stay. Not described by its authors, and **not tried**. Read, not run: the runner gives every container step the inputs and the two variables for the token (`actions/runner`, `ContainerActionHandler.cs`, lines 39, 234, 235). The defaults of the action's `action.yml` are lost, so all inputs stand in `with:`: `user: __token__`, `packages-dir`, `repository-url`, `verify-metadata`, `skip-existing`, `verbose`, `print-hash`, `attestations`. The upload script counts a missing `verbose` or `skip-existing` as "on". A run on TestPyPI has to show it. Recommended.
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
| 1 | R | `release.yml`, read by `test_guardrail_config.py` | in a job with `id-token: write` every `uses` is a full commit or an image digest, and no step installs or fetches anything | 1 | synthetic jobs: tag, branch, short commit, image tag, `pip install`, `curl`; permissions `write-all`, and none declared at the workflow |
| 1b | R | same | both upload steps write out all eight inputs with the values of today | 2 | one input left out |
| 2 | R | same | exactly the jobs version, build, publish; the order; only `publish` has the token and the environment | 2 | `if: always()`, `needs` left out |
| 3 | R | same, and the list of tools | `build` installs with `--require-hashes` from the list only, every entry has `==` and a hash; no isolation; the backend of `pyproject.toml` is in the list | 1 | an entry without a hash; a backend that is missing |
| 4 | R | the step that compares, run in a shell | the same files pass | 1 | changed file, extra file, missing file, empty output: each stops |
| 5 | G | T-0093's tests | the check of the version and the tag | 2 | the present mutations again |
| 6 | P | how to raise the versions | a reader can do it in one go | 4 | stage 6 |

Stage 8: on this computer, the steps of `build` with Python 3.12, twice: the same tools. On GitHub, the run for TestPyPI, only with the user's yes.

## The question to the user (through the coordinating session), when the branch is ready

The run uploads the wheel and the source package of the branch to test.pypi.org, a public test site. A version there cannot be uploaded twice. TestPyPI has only 0.4.2 of `cantus-agent` (read on 2026-12-31), so 0.7.3 is free. Not known: whether TestPyPI has this repository as a trusted publisher with the environment `testpypi`; only the user can see that. The job for `testpypi` asks for no approval on GitHub.
