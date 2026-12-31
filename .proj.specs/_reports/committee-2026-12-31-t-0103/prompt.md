You are one of five members of a decision committee (five different AI models) for the open-source project cantus (PyPI `cantus-agent`), a teaching framework for LLM agents for senior-high-school students, with one maintainer. You work ALONE. Your answer is recorded word for word.

The working directory is a public clone at `main`. READ ONLY: no edits, installs, network, or `python` commands. Read `PLANS/T-0103-test-plan.md`, the ticket `.proj.tickets/0000-maintenance/T-0103-pin-the-tools-of-the-publish-job.md`, `.github/workflows/release.yml`, `.proj.specs/0000-maintenance/review/security-T-0093.md` (C4), and what you need of `tests/test_guardrail_config.py`, `docs/DOCS_RELEASE_SIGNOFF.md` and ADR-0013.

The user wants what runs beside the PyPI token to be fixed, before the next release. Ask for a change only when, without it, a wrong result would pass, a release could fail or be taken over, or the work is needlessly large: at most three, each exact.

Decide:
1. The split into `build` without the token and `publish` that only uploads: `approve`, `approve with changes`, `reject`.
2. The upload step. Choose:
   - `image`: `uses: docker://…@sha256:…` with all eight inputs written out (way 1 of the plan). Fixes everything that runs; its authors do not describe this use, and it has not been tried.
   - `commit`: the action by its full commit, as most projects do. Described by its authors; but it pulls an image by a tag that its owners, or whoever takes over their registry, can move.
   - `twine`: `twine` by hash in `publish` (way 2); more packages beside the token, attestations go or need another tool.
   Say how much the difference between `image` and `commit` is worth here, and what happens on the day the choice breaks.
3. A run against TestPyPI before the merge (it needs the user's yes, and perhaps a trusted publisher set up there by the user): `needed`, `useful`, or `not needed`. If it cannot be had: which choice in 2 then?
4. The test rows: `approve`, `approve with changes`. Is there a row too many?

Each vote with its strongest reason and the strongest reason against. Traditional Chinese as used in Taiwan, at most about 1000 characters. End with one JSON code block and nothing after it:
{"1":{"verdict":"","changes":[]},"2":{"choice":"","without_testpypi":""},"3":"","4":{"verdict":"","changes":[]}}
