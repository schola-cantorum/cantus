# Workflow

The nine stages of the delivery pipeline, in order. `AGENTS.md` carries the summary table and the
hard rules; this file carries the entry conditions, gates, and exceptions.

The unit of work is the **epic**: one spec, one pass through stages 1–9, one demoable increment.
Agile principle 7 is the yardstick — working software is the measure of progress, so every epic ends
with something that runs, not with a document.

A rule added to this file applies to the stages an epic or ticket has not yet started; work already
past a stage is not reopened to meet it.

## Round 0: the walking skeleton

A **walking skeleton** is the thinnest path that runs end to end. Every layer is the worst possible
version of itself, and every layer is genuinely connected — no mocks, no TODOs, no architecture
diagram standing in for a running process.

It exists to make **seams** real. `/to-spec` requires you to sketch the seams a feature will be
tested at, preferring existing seams; in an empty repository there are none to prefer, so a spec
written first can only describe imagined seams. The skeleton produces the real ones.

**The exemption:** round 0 skips stage 2 (spec) and stage 3 (adversarial review).

**Its expiry:** the exemption ends when the skeleton merges to `main`. From that merge onward every
ticket has a spec behind it. The merge is the terminating ritual, which is why the skeleton still
takes a branch — `tickets/T-0000/walking-skeleton` — rather than committing straight to `main`.

**Its output is the seams, not the code.** Expect most of the skeleton's implementation to be
replaced by the epics that follow. That is the plan working, not the plan failing.

> **cantus:** round 0 is complete. The pre-migration codebase is the skeleton
> ([ADR-0010](../adr/0010-existing-codebase-satisfies-round-zero.md)); there is no `T-0000` branch and
> global ticket ids start at `T-0001`. "Every ticket has a spec behind it" holds for every epic
> ticket; lightweight-path tickets (below, ADR-0012) are the only exception.

## Stage 1 — Converge the requirement

Run `/grill-with-docs`. It is user-invoked; ask the user to run it rather than trying to invoke it
yourself.

Grilling produces decisions. When a decision is hard to reverse, surprising without context, and the
result of a real trade-off, record it as an ADR (`docs/adr/`) as it settles rather than batching them
at the end.

**Gate:** the user confirms shared understanding. Not "the agent stopped asking questions."

## Stage 2 — Write the spec

Run `/to-spec`. It publishes to `.proj.specs/NNNN-<epic-slug>/spec.en.md`.

Alongside the spec, write `traceability.md`: a single table mapping
`{type × field × boundary} → {expected behaviour → acceptance criterion}`. The spec's prose is
derived from this matrix, so a gap in the matrix is a gap in the spec. This is the single source of
truth that stops the "fix A, miss B" class of revision failure. A command the epic touches
has rows for each of its options and environment variables, the unchanged ones included: missing,
malformed, at its limits.

**Gate:** spec and traceability matrix both exist, and every row of the matrix reaches an acceptance
criterion. In addition:

- **Trust boundaries.** The spec lists the trust boundaries its behaviour crosses (for example HTTP
  clients, a chat platform, student code running in the agent), and each secret with who may receive
  it. Stage 3's red-team axis and the close-out chain analysis start from that list.
- **Untried stage-8 surfaces.** An acceptance criterion whose stage-8 surface has never been run gets
  a feasibility probe before the spec freezes: one dry run of its protocol on the baseline build,
  with a control run that is expected to fail. The criterion itself states its vacuity rule, the
  reading under which a result says nothing (for example, every output empty), and that reading
  counts as not verified. The probe's record goes in the epic's `reports/`.

## Stage 3 — Adversarial review

Four independent reviewers, each with a fresh conversation for its axis and round,
four fixed axes, at most two rounds. Use the active
host's native agents and available models as described in [runtime.md](runtime.md);
run in batches if its concurrency limit is lower than four. Axes, grading, and the frozen-prompt
mechanism live in [review.md](review.md).

**Gate:** all four axes validly complete against the same captured version, with
zero P0 findings. Missing fresh-context capability or incomplete/stale results do
not satisfy this gate; use the completion rules in [review.md](review.md).

**Escalation:** P0 findings surviving round 2 are a signal that the epic is too large, not a reason
to open round 3. Split the epic and restart at stage 1. Adding rounds is how a review stops
converging — the ruler drifts upward and "not converged" becomes an artefact of the moving
threshold rather than a property of the spec.

**Size signal:** round 2 that carries more than five P1 findings into tickets is also a sign that the
epic is too large. The main session raises it at this gate with the count, and the user decides
whether to split; with zero P0 the review still passes. `round-2.md` records the count, the threshold
and the user's answer.

## Stage 4 — Break into tickets

Run `/to-tickets`. Tickets are **tracer bullets**: each one cuts a narrow but complete path through
every layer and is demoable on its own.

Ticket ids are allocated globally and sequentially (`T-0001`, `T-0002`, …) and never change, because
branch names embed them. Files live under `.proj.tickets/NNNN-<epic-slug>/`. Layout and frontmatter:
[issue-tracker.md](issue-tracker.md).

**cantus — where stages 2–4 are committed.** The spec, `traceability.md`, the `review/` records and
the epic's ticket files are written on one branch, `specs/<NNNN-epic-slug>`, and land on `main`
through their own PR with the user's approval (ADR-0014) before the first ticket branch is cut.
Ticket branches then start from a `main` that already holds their ticket file.

Every P2 finding left after stage 3 goes by its id into a ticket, or is shown to the user at this gate
as not taken, with the reason. A ticket that starts searches the epic's `review/` and
`reports/` and the tickets' Comments for items moved to its id, and lists them.

**Gate:** the user approves the breakdown — granularity, blocking edges, and what each ticket
delivers. An epic of more than about eight tickets is presented with a proposed split; the user
decides whether to keep it whole. `0000-maintenance` prefactor tickets that the epic's tickets are
`blocked_by` are listed but not counted.

## Stage 5 — Implement

Branch first: `tickets/<ticket-id>/<ticket-slug>`.

When a design depends on how a library behaves, a throwaway prototype comes before the plan. It answers
that question and is not the implementation.

Run `/implement`, which uses `/tdd`. Two tables bracket the loop:

**Before the first test — the test plan table.** The user approves it before any test is written
(or a delegate, below).
This satisfies `/tdd`'s rule that no test is written at an unconfirmed seam.

| Kind | Seam | Test intent | Scope | Acceptance criterion | Boundary conditions |
|---|---|---|---|---|---|

Each row has a kind:

- **R (red first)**: a new behaviour. The test is written first and fails for the reason it names.
- **G (guard)**: a test, or an existing check, whose assertion already holds when it is written,
  because one mechanism serves several rows or the behaviour exists. It is proven by a mutation: a
  deliberate change to the code or document under test that must make it fail, with the failing line
  naming the claimed assertion, and an unmutated control that passes.
- **P (prose)**: a criterion judged by a reviewer at stage 6, such as the wording of a page.

**A delegated approval.** The user may delegate the approval of test plans in words that name the tickets
and until when; tickets opened later are not included unless the words say so. Then, before that end, a
session that wrote no part of the plan, not in its brief either, and that no author of it started, settles the
plan. That counts as the user's approval of the test plan and of nothing else. The plan quotes the words with their question
and date, names who settled it and, in one sentence, what the brief to the author held, and says that the
user has not read it. Departures from a spec, changes to a public interface (the Charter's contract
surface), designs that users see, merges and releases stay with the user, and so does whatever widens the
permissions or secrets of CI, adds or loosens a source of dependencies, weakens a guard script or another
protection, or accepts a security finding: a plan that contains one goes to the user
before any test, and so does an objection of the challenger that would be set aside. In doubt, it goes to
the user. Without such words, or outside them, the user approves.

**A question that the user decides**, at any stage, is stored word for word as it was sent, with the answer, on
the same day: in the ticket, or before there is one in that stage's record. Two exceptions: one about an
unpublished security finding stays out of the repository until that is public, and the approval of a merge is
not committed, because that would change the head it names (hard rule 6).

**Between the tables — the red → green loop, governed by `/tdd`.** For R rows: one seam, one failing
test, one minimal implementation, repeat. Writing every test up front is the horizontal-slicing
anti-pattern: bulk tests verify imagined behaviour. Coverage is not a meaningful number here, because
the code under test does not exist yet.

**When the ticket closes — the coverage report table.** Now the numbers are real.

| Seam | Tests | Measured coverage | Acceptance criterion | Uncovered, and why |
|---|---|---|---|---|

For G rows, "Measured coverage" names the mutations run and their result.

A limit that rests on a measured worst case names the input shapes tried and is measured at least on
the lowest and the newest supported Python; before it goes to the user, a fresh agent with a shell, or
another person, tries to beat it. A test that asserts a time or an amount of memory names the systems
and Pythons it holds on.

**Gate:** test plan table approved before the loop starts; before stage 6,
`.venv/bin/python scripts/check_ticket_records.py <ticket-id>` passes, on the ticket's branch with everything
outside `.proj.*` committed. A ticket that has a plan, or changes `cantus/`, `tests/` or `scripts/`, has these
records in `.proj.specs/<epic>/reports/<ticket-id>/` (lightweight: `.proj.specs/0000-maintenance/reports/<ticket-id>/`):

- `test-plan.md`: the rows as approved, the date of approval and who gave it; below,
  `## Coverage, commit <sha>` with the coverage report table, final before the PR opens.
- `mutations.txt`, when there are G rows: `commit <sha>` in the first line, then a line for each mutation that
  begins with `caught` or `survived`.
- In the ticket's Comments, when `cantus/` changed: `- **Contract list**, commit <sha>:` with every changed
  public behaviour as an indented `- ` or `1.` item below it, or `none` on the same line.

When a file outside `.proj.*` changed after that commit, replace the record (the script reads the first of
each), or add to it an unbroken line `holds at <sha>: <reason>` with the commit under review. The script
checks that a record is there and current, not that it is complete or true.

## Stage 6 — Review the change

Run `/code-review`. It reviews on two axes: does the code follow this repo's documented standards,
and does it match what the spec asked for. Direction and requirement are what matter here;
Quality-only cleanup is a separate optional task; use a host-provided simplify
command when available or review the proposed cleanup directly.

Findings are marked *run* or *read* ([review.md](review.md#run-or-read)). Each finding gets a disposition: fixed (with the commit), moved to a ticket (with its id), or dropped
(with the reason). A disposition about behaviour, that of a dropped or moved finding too, names its
siblings: the other inputs, modes and callers of the same code, and whether each was checked. The
findings and their dispositions are committed as `reports/<ticket-id>/stage6.md` next to the test plan
before the PR opens.

A cost or risk that is accepted, at any stage, is named to the user when the merge is asked for. A
cost names its unit and how often that happens in the shipped program ("0.8 s per connection, three
connections per refresh"), also when it is "as before"; a risk without a rate names what triggers it
and who is exposed. A ticket that changes how often something happens checks the costs accepted earlier
that depend on it, and names a changed one to the user.

## Stage 7 — Security review

Load the active runtime's project `security-review/SKILL.md` on the diff; findings are marked as in stage 6. The cross-cutting chain analysis is not part of this stage; it
runs at epic close-out. See [review.md](review.md).

### Fixes after stage 6 or 7

A fix made after stage 6 or stage 7 that changes a shipped file, meaning any file outside `.proj.*`,
gets one fresh-context review of the fix diff alone (one `harness-reviewer` invocation, the reviewer
that runs things, or the Codex equivalent), on the axis the finding came from; a fix an automated CI fixer
pushed is reviewed on stage 6's Spec axis. This review runs before the push, or before the merge
when the fix is a commit an automated CI fixer pushed (stage 9). Commits that only change files under
`.proj.*` need none.

Fixes of texts (pages, rules, comments, messages) are collected and reviewed once, together, each with its
whole paragraph. After that, a fix gets another review only when it changes code, tests, a workflow, a
dependency or an agent's tools, or mends a text that the reviewer graded P0 or P1: a reader who follows it goes
wrong. Ask the reviewer for that grade. Otherwise the record says that it was not reviewed again. From the third round on the main session also tells the user the count.

## Stage 8 — End-to-end

Verify the behaviour against the surface that actually runs it.

- **Browser-reachable surface:** use `/agent-browser` or available native browser tools
  that provide equivalent evidence. For accessibility, verify the applicable criteria
  with accessibility-tree inspection, keyboard interaction and any other required checks.
  `/chrome-devtools-mcp:a11y-debugging` is one option. Unless the user requires that exact
  tool, use an available equivalent before requesting installation. If no tool can obtain
  the required evidence, report the missing capability and leave that criterion unverified;
  dependent gates remain blocked. Screenshots alone do not prove keyboard accessibility.
- **Any other surface** — a native client, a daemon, a CLI, a game server, a device: use a harness
  this project supplies. `/agent-browser` drives Chrome/Chromium and Electron over CDP, so anything
  outside that is outside its reach.

Report which surface a verification covered. A browser screenshot is evidence about a browser
surface, and saying so keeps it from being read as evidence about anything else. A run of anything that
draws is judged on the drawn screen.

A number goes into a record, of any stage, only after the run that gives it has ended. A cited
evidence file is tracked by Git (`*.log` is ignored) or marked *local*, and names the commit it ran
on. When later commits change shipped code, the record lists them; the checks they affect run again
(ADR-0018), and for a check that does not, the record says why they do not affect it.

The non-browser harness, the build a run uses and when a CI job counts as stage-8 evidence are
decided in [ADR-0018](../adr/0018-stage-8-runs-the-real-process.md). Channel gateways against a real
chat platform are still open (OQ-001).

**Harness procedure.** A run that starts a server or another long-lived process:

- picks a free port and checks that the port is free before starting, and that the process bound it
  after starting;
- stops what it started by its port or process id, never by name, and lists stray processes from
  earlier runs before it starts;
- where the criterion compares against a baseline, runs the same protocol on the baseline build as a
  control;
- reruns from a clean environment when a record turns out vacuous (for example, the run talked to a
  stray server), and writes the correction into the ticket that holds the vacuous record, not only
  into a later ticket.

## Stage 9 — Land it

Inspect the actual remote host and intended base first.

- GitHub: create a PR with `gh pr create`; generate the description with the project
  `tw-emoji-pr-note` skill and pass its UTF-8 file with `--body-file`.
- GitLab or another host: use that host's supported PR/MR tool and the same description
  skill. A remote existing does not imply GitHub.
- No remote: merge into local `main` with `git merge --no-ff --no-commit`, then
  generate and sanitize the message with `tw-emoji-commit` and run `git commit
  --file <sanitized message file>`. Resolve any conflicts before generating the
  final message. The merge command itself does not generate a separate message
  outside that skill.

Every `git commit` variant uses `tw-emoji-commit`. Committing on a ticket branch (or an
epic's `specs/` branch) needs no separate approval, but landing does: open the PR, then stop. Merging into `main`
(a PR merge or a local `--no-ff` merge) happens only on the user's explicit go-ahead
for that change; an earlier approval does not carry over (cantus override, ADR-0014; hard rule 6 has the terms).
Report unresolved decisions instead of silently choosing an unexpected remote or base.

**Before every push**, rerun on the exact commit being pushed, record-only commits included:
`ruff check .`, `mypy cantus`, `bash scripts/check_no_dev_paths.sh`, `scripts/verify-project.py`
and the tests the branch changed, invoked as AGENTS.md's "Build and test commands" shows.

**One branch, one ticket.** A ticket branch carries its own ticket's work and the ticket files that
ticket opens as a deliverable. A record that belongs to something else (an open question, another
ticket's note) goes on its own lightweight ticket. An epic's `specs/` branch carries the epic's
spec, review records and tickets, and may also carry the ticket file of a `0000-maintenance`
prefactor ticket that the epic's tickets are `blocked_by`; that ticket's work runs on its own ticket
branch.

**Automated CI fixing** (for example Claude Code's Auto-fix) on a ticket PR may fix only failures the
ticket's own change caused. It never edits `.github/workflows/`, `scripts/`, or dependency
declarations and lock files (`pyproject.toml`, `uv.lock`, `package.json`, `package-lock.json`). A
failure the ticket did not cause is reported to the user and becomes its own ticket: a
`0000-maintenance` ticket when it qualifies for the lightweight path, otherwise an epic's. A fix it
pushes after stage 6 or 7 is reviewed as in "Fixes after stage 6 or 7" before the merge.

**Ticket status at landing.** Because the user, not the agent, performs the merge, the agent sets `status: done` in the ticket
branch's last commit before opening the PR: the ticket reaches `main` as `done` exactly when it
lands, and a PR closed without merging leaves `main` untouched. Set `status: review` on the branch
when stages 6–8 begin.

## Lightweight path (cantus override)

A change that alters neither the runtime behaviour of the `cantus/` package nor its public
API surface (public symbols, seam interfaces, CLI flags, HTTP endpoints, settings fields) may skip stage 2
(spec), stage 3 (adversarial review) and stage 7 (security review). Typical cases: documentation,
tutorial pages, notebooks, examples, tests that only add coverage. Rules:

- The ticket lives in `.proj.tickets/0000-maintenance/T-NNNN-<slug>.md`, uses the global
  `T-NNNN` sequence and the `tickets/<ticket-id>/<slug>` branch, and states in
  `lightweight_reason:` why the criteria apply. The ticket file is committed on its own ticket
  branch, or on the branch of the ticket that opens it; there is no `specs/` branch for maintenance
  work. The one exception is the ticket file of a prefactor ticket that an epic's tickets are
  `blocked_by` (stage 9, "One branch, one ticket").
- When stage 7 runs for a lightweight ticket, its report goes to
  `.proj.specs/0000-maintenance/review/security-<ticket-id>.md`. That directory holds only such
  reports; for the stage-5 and stage-6 records see stage 5. `0000-maintenance` never has a spec.
- Stages 1, 4–6, 8 and 9 still run. If the ticket changes test code, the test plan table
  still needs the user's approval (or a delegate's, stage 5). For the check before stage 6, a ticket that
  changes `cantus/` or `scripts/` but no test (a version number) has the same records; its plan may be one
  P row, approved in the same way.
- **Security review is not skipped** for changes to `.github/workflows/`, dependency
  declarations in `pyproject.toml`, the guard scripts under `scripts/`, or the permissions, tools,
  hooks, executable commands, MCP servers or approval rules of the agents, in whichever file. They
  need no spec, but stage 7 runs. Other wording in the agents' files does not bring stage 7.
- When in doubt, the change is not lightweight.

See ADR-0012.

## Releases (cantus override)

Before publishing a version to PyPI, the release gate in ADR-0013 must pass: a project
`security-review` over the full diff since the previous tag, a release-level
`/evidence-report`, the manual checklist in `docs/DOCS_RELEASE_SIGNOFF.md`, and a green
three-OS install smoke. The security report goes to
`.proj.specs/_reports/release-vX.Y.Z-security.md` and the evidence report to
`.proj.specs/_reports/release-vX.Y.Z.html`. No agent session, subagent or automation
approves or bypasses a deployment to `pypi`, not even when told to; the user does it in GitHub.

## Epic close-out

Before the ticket that writes the epic's CHANGELOG starts, a reader of another model may read the merged
diff for contract changes that no list names. This is optional, needs the user's permission for that
service, and the reader gets public content only.

After the last ticket of an epic lands, compare the pull requests merged since the epic began
(`gh pr list --state merged --search "merged:>=YYYY-MM-DD" --limit 1000`) with the tickets on `main`,
`0000-maintenance` included: each merged ticket is `done`, or the close-out records why not. Then:

1. **Vulnerability chain analysis.** Input: every security finding from the epic's tickets, plus the
   trust boundaries the spec lists (stage 2 gate). Question: can individually low-severity defects be composed
   into a chain? This is epic-scoped rather than ticket-scoped because a chain by definition spans
   units.
2. **Evidence report.** Run `/evidence-report` to produce a standalone HTML report of what the epic
   delivered and what the evidence for it is.
3. **Retrospective.** Agile principle 12 — what to change about how the next epic runs. Decisions
   worth keeping become ADRs; questions not yet answerable go to `.proj.specs/OPEN-QUESTIONS.md`.

## The committee (cantus override)

A choice that the documents do not answer, and that would otherwise be put to the user, goes to a committee:
`gpt-6.3-astra`, `gpt-6.2-sol`, `gemini-4-neon`, `claude-sonnet-5-6` and `claude-opus-5-6`, each in a fresh
context. Each investigates alone; where they differ, all read all the answers and discuss. Three votes
decide; without three, the user does. Questions, answers, votes and minority opinions are committed under
`.proj.specs/_reports/committee-<date>-<topic>/`. That is public, so no secret and no unpublished security
finding goes in; other vendors' models get public content only, in a read-only public clone or pasted into the
question. The committee stands until the user ends it.

It decides no merge, tag, release or deployment, nothing that stage 5 keeps for the user, nothing else that a
rule or a skill leaves to the user, and not its own powers; on those it may recommend. One exception, by the
user's words of 2026-12-29 (T-0079): until work on epic 0003 is taken up again, it settles the test plans of
all tickets, those opened later included, within the limits of "A delegated approval" (stage 5). The author of
a plan is not the one who puts it to the committee. Who settles the plans after that is asked again.

## Deferred decisions

Two different things, kept apart:

- A **ticket with `status: pending`** exists and is deliberately paused. It lives in
  `.proj.tickets/` with its reason and evidence in frontmatter.
- An **open question** is not yet a ticket: an architecture-level decision that blocks work
  downstream of it. It lives in `.proj.specs/OPEN-QUESTIONS.md`.

Both record why they were deferred, the evidence behind that call, and the condition that should
bring them back.
