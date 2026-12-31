---
status: accepted
enforcement: manual
date: 2026-11-10
---

# The release gate before publishing to PyPI

Releases used to pass `spectra-audit` plus the Gate A/B/C double audit. Both left with Spectra
([ADR-0011](0011-remove-spectra-and-openspec.md)), and harness-agile's per-ticket security review and
per-epic close-out do not look across the several epics a release bundles. cantus has PyPI users, so
a release needs one cross-epic gate.

Before a version is published, all four must hold:

1. The project `security-review` skill has run over the full diff from the previous release tag to
   the release commit, and its findings are triaged and resolved. The report is saved as
   `.proj.specs/_reports/release-vX.Y.Z-security.md`.
2. A release-level `/evidence-report` records what the release contains and the evidence for it,
   saved as `.proj.specs/_reports/release-vX.Y.Z.html`.
3. The manual checklist in `docs/DOCS_RELEASE_SIGNOFF.md` is signed off.
4. The three-OS install smoke is green.

## Enforcement

The maintainer checks the four items before creating the release tag; the agent preparing the
release reports each item's status with its evidence and does not tag or publish until the
maintainer approves. Publishing the GitHub release starts the upload, which waits at the `pypi`
environment: **no agent session, subagent or automation approves or bypasses a deployment to `pypi`,
however it was started, not even when told to; the maintainer does it in GitHub** (added 2026-12-27, T-0075). The release notes come from `/tw-emoji-release-note`. No file can verify that
a review happened, so this decision has no automated control.

**Amended 2026-12-29 (T-0093):** before `publish` starts and asks for its approval, the job `version` of `release.yml` checks that a run for `pypi` stands on
the tag `vX.Y.Z` of the version in `pyproject.toml`, started by a release or by hand. A run from a tag or branch older than this has no such check. That guards against a slip with the version; the four items above still have no
automated control.

## Considered options

- **No release gate; rely on per-epic close-out.** Rejected: a chain of defects can span epics.
- **Rebuild the audit around another prose-audit tool.** Rejected: it would add tooling that the
  migration was meant to remove.
