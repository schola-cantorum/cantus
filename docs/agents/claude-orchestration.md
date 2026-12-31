# Claude model orchestration

This project assigns Claude models by role, in three layers. The main session
plans, reasons and talks with the user; a metacognition role examines that
thinking; an executor applies approved changes. Reviewers and a researcher sit
beside the three layers. Codex has its own
settings in [codex.md](codex.md); nothing here applies to it.

| Role | Where | Model | Used for |
|---|---|---|---|
| Main session | the conversation | the session's current model (the user's selection; no model ID is fixed here) | planning, cognition, discussion: understanding, decisions, synthesis, user communication; loads the project skills |
| `harness-reviewer` | `.claude/agents/` | `claude-opus-5-6`, effort `high` | red teaming: spec-review axes (stage 3), code-review axes (stage 6), security candidate and false-positive passes (stage 7) |
| `harness-reviewer-shell` | `.claude/agents/` | `claude-opus-5-6`, effort `high` | one of the reviewers of stage 6 or 7: tries claims in a copy |
| `harness-challenger` | `.claude/agents/` | `claude-opus-5-6`, effort `xhigh` | metacognition: examines the main session's plans, decisions and findings and the reasoning behind them; does none of the work |
| `harness-executor` | `.claude/agents/` | `claude-sonnet-5-6`, effort `medium` | applying an approved, fully specified change and running the named checks |
| `harness-researcher` | `.claude/agents/` | inherit | primary-source research that feeds the main session |

This split is the user's choice for this project, and so are the models (the newest
Opus and Sonnet, chosen 2026-12-22) and the efforts. The sources in this paragraph
were read on that date. The Opus 5.6 prompting page says nothing about code review,
and the gains over Opus 5 that the Opus 5.5 page reports are not evidence for Opus 5.6.
The [launch post](https://www.anthropic.com/claude-opus-5-6-and-sonnet-5-6) gives no
code-review result for Opus 5.6 either. It does report better vulnerability finding
than Opus 5.5 (Anthropic's internal CVE Rediscovery evaluation, 91.2% against 81.2%),
measured with cyber and bio safeguards off. Claude Code runs with them on: a flagged security request in a
subagent [re-runs on another model or fails](https://code.claude.com/docs/en/model-config#subagents-switch-or-fail-without-asking),
so a pass, most likely at stage 7, may not run on the model in the table. The
[effort page](https://platform.claude.com/docs/en/build-with-claude/effort) says to
start both models at `medium`, their default, and to retest, because the levels are
calibrated differently from 5.5. The efforts here were chosen for 5.5 and kept: the
reviewer at `high`, the challenger at `xhigh`, a step above the reviewer, because its
job is to examine reasoning, and the executor at `medium`. When the session runs
Opus 5.6, the main session, the reviewer and the challenger are the same model; the
two roles then differ from it by fresh context, role and pinned effort, not by model.
None of this has been measured here; revisit it with evidence from real runs.

## Delegating

- **Reviewer.** Use `harness-reviewer` where a stage prescribes independent review.
  It reviews artefacts (a spec, a diff); the challenger reviews the main session's
  thinking. Keep them separate. It also runs the delta review of a fix made after
  stage 6 or 7 ([workflow.md](workflow.md#fixes-after-stage-6-or-7)), in a new
  invocation. It has no shell: when executed output is evidence (test runs, a
  stage-8 log, a mutation result), save it to a file and pass the path.
- **Reviewer with a shell.** When a change can be run, one of the ticket's reviewers at
  stage 6 or 7 is `harness-reviewer-shell`: it tries the claims that matter most, the
  others only read. Its one tool
  (`scripts/reviewer_shell.py`) runs commands in `.scratch/review-copy/`, in the sandbox of
  macOS: no write outside, no network but loopback.
  - Before the call, commit, then `git clone --no-hardlinks . .scratch/review-copy`,
    `git -C .scratch/review-copy remote remove origin`, and in the copy the `uv sync` of
    AGENTS.md. Afterwards delete the copy and run nothing in it.
  - When the tool or the sandbox is missing (another system, a folder that Claude Code does
    not trust), it stops. Then `harness-reviewer` takes the axis, and the record says that
    nothing was run. Nobody gives the role Bash instead.
  - It is for our own changes, not for a stranger's code (an outside pull request, an
    unknown package): a command can read what the user can read, and reach every program
    that listens on this computer.
  - Run `tests/test_reviewer_shell.py` on macOS when the script changes, and record it: CI
    skips the cases of the sandbox.
  - Give the role up when macOS drops `sandbox-exec` or a way out is found that a line of the
    profile does not close; ask the user when two epics have hardly used it.
- **Metacognition gates.** Run `harness-challenger` only at these points, and
  resolve everything else in the main session:
  - stage 1, after the requirement converges and before the user confirms it;
  - stage 4, before the ticket breakdown goes to the user;
  - stage 5, before the test plan table goes to the user, or to the session that settles it;
  - before a decision that is expensive to reverse (an ADR, contract surface);
  - when the main session has failed twice on the same problem;
  - whenever the user asks.

  A lightweight-path ticket skips the stage 1 and stage 5 gates; the other four
  apply to it unchanged.
- **Position packet.** Hand the challenger the goal, the plan or decision, paths
  to the evidence, the alternatives already rejected and the known assumptions.
  Start a new invocation each time and do not forward the conversation, so it is
  not led by the reasoning it is checking. The host may still load project
  instructions and memory into it; the role file tells it to rely on the packet.
- **Metacognition reaches the user in full.** Show the user the challenger's
  report as returned, followed by a table of each objection, whether the main
  session accepts it, and why. An objection the main session would set aside is
  listed too; the user decides. Do not deduplicate or rank the report itself;
  the challenger gives confidence, not severity. The report stays in the
  conversation and is not saved as a review record. At stage 5 the objections and
  the answers are committed in English with the ticket's test plan. A delegated approval (workflow.md,
  stage 5) does not cover an objection set aside.
- **Stage 3 stays four axes.** The challenger is not a fifth reviewer and does not
  arbitrate: do not hand it reviewer findings from stage 3, 6 or 7 to rule on.
  Review disagreements go to the user with both positions and their
  evidence, as [review.md](review.md) requires.
- **Findings reach the user unfiltered.** Reviewers report every finding with
  confidence and severity. The main session may deduplicate, rank and annotate
  them, but it shows the user any finding it proposes to drop, so no P0 can
  disappear before the gate.
- **Executor.** Hand over a change once its scope is decided and large enough that
  a separate context pays for itself; the main session may apply small edits
  directly. The executor cannot load skills: when the work falls under a skill
  (for example the `/tdd` loop required by hard rule 2), put that skill's steps
  and gates into the handoff, including each row's kind (R, G or P, workflow.md
  stage 5). Commits stay with the main session and the commit skill.
- **Executor brief and its check.** The brief (the handoff to the executor named
  above, not a session handoff in `.proj.handoffs/`) names each slice in order and the
  files it may touch; asks for the failing output of each R slice before its
  implementation; labels G rows "no red expected" and names their mutations; and
  forbids `git stash`, `git commit`, `cd`, and search-and-replace across files
  unless the brief lists that replacement. The main session does not take the
  report on trust: it greps each reported test id, reruns the named checks and
  reads the diff before accepting the work.
- **Nesting.** The reviewer, the challenger and the executor do not start subagents.

## Overseeing another session

A session that gives work to another session (one with its own conversation, not a subagent):

- lists in its brief to that session the gates that apply and what stays with the user, and asks there
  for a written handover before the context is full. A brief cannot set aside a rule of `AGENTS.md` or
  `docs/agents/`; a session that sees a conflict names it, and the user decides;
- reruns the checks its decision rests on and reads the diff, before it relies on the report;
- quotes an answer of the user that it passes on with the question, the date and who relayed it. The
  answer covers what the question named, nothing more. For a merge, hard rule 6 asks for more.

## Writing for the reader

The roles here have no Skill tool and no preloaded skills, so skill text reaches
them only when the main session copies it into a handoff. Tune `.claude/skills/`
for the main session's model (recorded as `runtime_trees.claude_tuned_for` in
`skill-sources.json`), and run `/tune-skills` when that model changes; adopters
of this template should do the same for their own model. Keep
model names out of skill text; model-specific guidance belongs in this file.
The critic and executor models read their role files in `.claude/agents/`, the
documents those files tell them to read, and the handoff; write a handoff for
its reader, for example stating scope explicitly when it goes to the executor.
Official prompting pages:

- Claude Opus 5.6: <https://platform.claude.com/docs/en/build-with-claude/prompt-engineering/prompting-claude-opus-5-6>
- Claude Opus 5.5: <https://platform.claude.com/docs/en/build-with-claude/prompt-engineering/prompting-claude-opus-5-5>
- Claude Opus 5: <https://platform.claude.com/docs/en/build-with-claude/prompt-engineering/prompting-claude-opus-5>
- Claude Opus 4.8: <https://platform.claude.com/docs/en/build-with-claude/prompt-engineering/prompting-claude-opus-4-8>
- Claude Sonnet 5.6: <https://platform.claude.com/docs/en/build-with-claude/prompt-engineering/prompting-claude-sonnet-5-6>
- Claude Sonnet 5.5: <https://platform.claude.com/docs/en/build-with-claude/prompt-engineering/prompting-claude-sonnet-5-5>
- Claude Sonnet 5: <https://platform.claude.com/docs/en/build-with-claude/prompt-engineering/prompting-claude-sonnet-5>
- All current models: <https://platform.claude.com/docs/en/build-with-claude/prompt-engineering/claude-prompting-best-practices>

The differences that most often change the text:

- **Findings stages:** ask for every finding with confidence and severity, and
  say the stage is about coverage. Opus 5, Opus 4.8 and Sonnet 5 apply "only
  report high-severity" or "be conservative" literally and report less.
- **Literal readers** (Opus 4.8, Sonnet 5): state scope explicitly ("every
  section, not just the first"); they do not generalize an instruction.
- **Verification:** Opus 5 verifies its own work unprompted, so skip
  "double-check" steps in text it reads. The Opus 5.5 page treats Opus 5
  patterns as a starting point, so test the same removal there. The Opus 5.6
  page (read 2026-12-22) does not mention self-verification; it says to keep Opus 5.5
  prompts and change them only where a behaviour it describes shows up, so treat
  Opus 5.6 like Opus 5.5 here.
- **Reviewer and challenger handoffs** (Opus 5.6, read 2026-12-22): its page,
  written for direct API use, says it writes more concisely than Opus 5.5, in rare
  cases too tersely for detailed work, and on some tasks with search or document
  tools can read more than the task needs. If earlier reports came back thin, ask
  for each finding's full evidence in the handoff; at stage 3, decide that before the
  prompt is frozen.
- **Frontend direction:** for Opus 5.5, name the default styles to avoid. For
  Opus 4.8 and Sonnet 5, give a concrete alternative spec or ask for several
  directions for the user to choose from.
- **Executor handoffs** (Sonnet 5.6, read 2026-12-22): its page says it sometimes
  makes changes nobody asked for, can stop to ask more often than wanted, and
  sometimes leaves important details out of its report. The role file addresses the
  first two in its own words. For its sample texts the page reports limits: the one
  against stopping to ask made guesses and unrequested edits more likely, and adding
  the one against unrequested changes helped less on coding tasks. List every
  file a handoff expects, and ask the report to name what failed, what was assumed
  and what was not read or tested.
- **Delegation** matters only for a model that can delegate. The main session
  on Opus 5 delegates readily and needs damping; on Opus 4.8 it delegates rarely.

## Changing the assignment

Model IDs live in each role's `model:` frontmatter; Claude Code accepts an alias,
a full model ID or `inherit`. A model can require a minimum Claude Code version;
below it the API refuses the request with "Claude Code … does not support this
model" ([error reference](https://code.claude.com/docs/en/errors)), so update Claude
Code and start a new session, or fall back to `inherit`. For Opus 5.6
and Sonnet 5.6, Claude Code's [model page](https://code.claude.com/docs/en/model-config)
asks for v2.1.354 or later (both read 2026-12-22). After adding, renaming or editing
a role, start a new Claude Code process, delegate once without a `model` argument,
and read `model` and `effort` in that subagent's transcript. This confirms those two
fields only, not a changed prompt or tool list. For desktop worktree sessions, merge
the change and update the main checkout first (see the next paragraph). Until the
check is done, pass `model` when delegating: the session may still use the old
definition. If an account lacks a pinned model, or the model is retired, set that
role to `inherit` or a current model and update the table above. A role's `effort:`
frontmatter overrides the session effort; roles without it inherit the session's.

Keep the main checkout on an up-to-date `main`. In a worktree session started from
the desktop app, Claude Code reads agents, skills, hooks and settings from the main
checkout's root, not from the worktree ([worktrees
page](https://code.claude.com/docs/en/worktrees#what-worktrees-share-with-the-main-checkout),
read 2026-12-23), so a main checkout left on an old branch keeps the old models in
use. T-0050's stage 8 runs agree with this. By the same page, any other worktree
session loads the worktree's own copy when it has one; this has not been tested here.
