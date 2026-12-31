# T-0031 — approved test plan and rule inventory

Approved by the user on 2026-12-06 at the stage-5 gate, together with the five scope decisions
recorded in the ticket (Deliverable 6). The `harness-challenger` gate ran before the plan went to the
user (an ADR decision, `docs/agents/claude-orchestration.md`); its report stayed in the conversation.

## Test plan table

The ticket changes no test code, so there are no R rows.

| Kind | Seam | Test intent | Scope | Acceptance criterion | Boundary conditions |
|---|---|---|---|---|---|
| G | ADR check in `tests/test_guardrail_config.py` | ADR-0017 and ADR-0018 pass as `accepted` | `docs/adr/0017`, `docs/adr/0018` | AC1 | Mutations, each must fail: heading `## Enforcement (amended)`; `enforcement: Manual`; the `enforcement` line removed (no citing control). Restored: passes. Control: unchanged ADR-0014 passes |
| G | `scripts/verify-project.py`, invocation parity of the two skill trees | skill edits keep parity and frontmatter | tdd, implement, handoff in both trees | AC1 | Mutation: `disable-model-invocation: true` added to `.claude/skills/tdd/SKILL.md` must fail; restored: passes |
| G | `scripts/check_no_dev_paths.sh` | new text carries no absolute developer path | every changed file | AC1 | Mutation: a line with an absolute home path (`/Users/` and a name) in `docs/agents/workflow.md` must fail; restored: passes |
| Check (not R/G/P) | full pytest, `ruff check .`, `mypy cantus`, `npm run docs:build` | no regression | whole repository | AC1 | CLI tests need `PATH=$PWD/.venv/bin` |
| P | rule inventory (below) | each rule has one normative statement; every earlier statement points at it | the inventory | AC2 | "Appears" means a normative statement (what must or does happen). Records (OQ entries, the retrospective, tickets) and pointers do not count. Stage 6 re-checks the inventory independently |
| P | OQ-016 resolution and the new open question | every item OQ-016 indexes has an outcome, or a deferral with a revisit condition in an open entry | `.proj.specs/OPEN-QUESTIONS.md` | AC3 | No deferral is left inside a resolved entry |

The fourth row is a regression check, not an R, G or P row; it is kept as approved and noted here
after stage 6 (finding ST-25 in `stage6.md`). In the third row the mutation's example path was
reworded after approval (it named an absolute home path, which `check_no_dev_paths.sh` rejects in a
committed file); the mutation run was the same.

## Rule inventory

Built before the documents were edited; updated after stage 6 where a fix moved a statement. "Owner" holds the one normative statement; "Points at it"
lists the documents that stated the old practice, or that a reader of the rule's area reads first.

| # | Rule (source) | Owner | Points at it |
|---|---|---|---|
| 1 | ADR-0018 is the general stage-8 rule; CI-job evidence under conditions (D1) | ADR-0018 Amendment | workflow.md stage 8 (replaces "until then it belongs in OPEN-QUESTIONS.md"); OQ-001 note; docs/agents/README.md index |
| 2 | Stage-8 harness hygiene: free port, bind check, stop by port, stray processes, baseline control run, correcting a vacuous record (D1 sub-choice, D10) | workflow.md stage 8 | ADR-0018 Amendment |
| 3 | ADR-0017 accepted; delivery order by name (D3) | ADR-0017 Amendment | docs/agents/README.md index |
| 4 | Approved test plan table and stage-6 dispositions committed under `reports/T-NNNN/` (D6c) | workflow.md stages 5 and 6 | issue-tracker.md layout and cantus additions; workflow.md lightweight path (0000-maintenance reports); AGENTS.md layout |
| 5 | Delta review of post-stage-6/7 fixes that touch shipped files (D7a), including automated fixes, before merge | workflow.md, after stage 7 | review.md stage 7; implement skill (both trees); claude-orchestration.md reviewer bullet |
| 6 | Automated CI fixing limited to failures the ticket caused; never `.github/workflows/`, `scripts/`, dependency declarations or lock files; other failures reported to the user and given their own ticket (D8a) | workflow.md stage 9 | AGENTS.md hard rule 6; runtime.md Claude Code section |
| 7 | Pre-push re-run of ruff, mypy, dev-paths, verify-project and changed tests on the pushed commit (obs 9 (1), standing rule in session prompts) | workflow.md stage 9 | — (no earlier committed statement) |
| 8 | Handoffs carry state only, never reference archived handoffs; facts re-derived by command (D10a) | runtime.md handoff section | handoff skill (both trees); docs/guide.md:52 |
| 9 | Shell and tool pitfalls (heredoc backticks, `cd` persistence, zsh word splitting, overwrite after scripted edit) (D10a); user-invoked skills are not carried out by hand | runtime.md "Shell pitfalls" under the shared contract; the user-invoked rule extends runtime.md's existing invocation-policy sentence | — |
| 10 | Reviewers have no shell: executed evidence saved to files (D10a, obs 13) | claude-orchestration.md reviewer bullet | — (review.md:39-41 already requires the parent to verify inputs; not restated) |
| 11 | Executor-brief rules (obs 5) | claude-orchestration.md executor bullet | — |
| 12 | Epic size: soft cap of about 8 epic tickets at stage 4, maintenance prefactor tickets not counted (D11a) | workflow.md stage 4 gate | AGENTS.md hard rule 3 (pointer) |
| 13 | Round 2 carrying more than five P1 is a split signal raised at the stage-3 gate (D11c) | workflow.md stage 3 escalation | review.md "Two rounds, then split" and the completion table row "Round 2 … zero P0"; AGENTS.md hard rule 3 |
| 14 | R/G/P row kinds; G rows proven by mutation with controls, re-run after review fixes (D12a) | workflow.md stage 5 | tdd skill "Red before green" / "One slice at a time" (both trees); implement skill; AGENTS.md hard rule 2; claude-orchestration.md executor bullet |
| 15 | Every spec lists its trust boundaries (obs 16) | workflow.md stage 2 gate | review.md chain-analysis input; workflow.md close-out item 1 |
| 16 | Feasibility probe and in-AC vacuity rule for an AC whose stage-8 surface never ran (stage 2/3 rule) | workflow.md stage 2 gate | review.md Verifiability axis; ADR-0018 Amendment |
| 17 | Unrelated records do not ride on another ticket's or epic's branch; a ticket may carry the ticket files it opens; a spec branch may carry the ticket file of a prefactor maintenance ticket its tickets are `blocked_by` | workflow.md stage 9 | workflow.md lightweight path |
| 18 | Rules apply to stages an epic has not yet started (transition; shown to the user at the stage-5 gate) | workflow.md intro | — |

Standing rules from `.proj.handoffs/2026-11-22-1249-next-session-prompt.md` and the 2026-12-05
handoff that are not moved, and why:

- Commit, push and open a PR as three separate commands, and push or open a PR only when the user
  says so: this narrows ADR-0014 (an agent opens the PR, then stops) and is the user's per-session
  instruction; changing landing authority needs its own decision.
- Use multi-agent workflows for checks; reports to the user reviewed by a context-free agent; a table
  of changed claims after each fix round; Traditional Chinese replies; large tables as files: these
  are the user's conversation preferences, already in the user's own instructions, not repository
  procedure.
- Loading the project copy of a commit skill: already AGENTS.md hard rule 5.
- Parent verifies HEAD, `git status --porcelain` and SHA-256 per review round: already review.md
  (round records and input verification).
- ludus copied to a temporary directory: already ADR-0018's harness table (rule 1 owner).
- Release, tag and GitHub Release are the user's: ADR-0013 and ADR-0014.
