You are one of five members of a decision committee (five different AI models) for the open-source project cantus (PyPI `cantus-agent`), a teaching framework for LLM agents for senior-high-school students. You work ALONE. Your answer is recorded word for word.

The working directory is a public clone at the ticket's branch. READ ONLY: no edits, installs, network, or `python` commands. Read `.proj.specs/0000-maintenance/reports/T-0102/test-plan.md` and `prototype/` beside it, the ticket `.proj.tickets/0000-maintenance/T-0102-five-process-proposals-of-epic-0006.md`, `.proj.specs/0006-token-recipient/review/retrospective.md`, `docs/agents/claude-orchestration.md`, `docs/agents/review.md`, `.claude/agents/harness-reviewer.md`, and what you need of `docs/agents/workflow.md`, `docs/agents/runtime.md`, ADR-0008 and `tests/test_collaboration_workflow.py`.

The user adopted the five proposals W-1 to W-5; do not decide that again. This is process work of a project with one maintainer; the retrospective complains that records have grown to fifteen times the product code. Ask for a change only when, without it, a wrong result would pass, harm is done, or the work is needlessly large: at most three, each exact.

Decide:
1. W-4, the script that checks the records (rows 1 to 6): `approve`, `approve with changes`, `reject`.
2. W-2, how one reviewer gets to run things. Choose:
   - `A`: the plan: a new role with a tool of our own, a small server that runs each command in the macOS sandbox (rows 7 to 11).
   - `B`: no new code: a written rule. The main session gives an ordinary subagent a clone of its own and fixed limits in its brief (no push, no comments, loopback only, made-up tokens, writes only in the clone, no `rm`). So the coordinating session has worked since epic 0005, in some dozens of checks, which found most of the errors that reading had missed. It rests on trust. Known slips: one checker reached a local program on another port with a made-up token; one created two untracked items in a neighbouring clone.
   - `C`: the rule of B, and the subagent runs its commands through a small wrapper script around `sandbox-exec` (about the 29 lines of `prototype/confine.py`), without a server and a role; what does not go through the wrapper is not held.
   - `other`, in one sentence.
   Say what your choice does not protect against, and whether that matters here.
3. If A (or C) wins: loopback open, with the risk named (point 1 of the plan): `yes` or `no`.
4. Everything else in the plan (points 2 to 5, criterion 2 on its own branch, row 12): `fine` or `change`.

Each vote with its strongest reason and the strongest reason against. Traditional Chinese as used in Taiwan, at most about 1000 characters. End with one JSON code block and nothing after it:
{"1":{"verdict":"","changes":[]},"2":{"choice":"","sentence":""},"3":"","4":{"verdict":"","changes":[]}}
