# T-0102 test plan

Ticket: `.proj.tickets/0000-maintenance/T-0102-five-process-proposals-of-epic-0006.md`. Status: **settled on 2026-12-31 by the committee that the user named, with changes. The user has not read it.**
Record: `.proj.specs/_reports/committee-2026-12-31-t-0102/`. W-4 4:1, W-2 as drafted 3:2 after a run-off, loopback 3:2, the rest 5:0.
Delegation: question 「要核准合入 PR 134（`ae76df9`），並且九題都照建議嗎？」, below a table with 「之後才開的票，測試計畫也由委員會審定，到 epic 0003 開始為止」; answer 「核准合入，九題都照建議」 (2026-12-29, T-0079).
The brief to the author held: the ticket, "small, standard library only" for W-4, and for W-2 "must not give a reviewer the network, a push, or writes outside its copy".

## Design

**W-4, `scripts/check_ticket_records.py T-NNNN`**, run before stage 6. It compares the branch with `--base` (default `origin/main`).
(As drafted; "Changes by the committee" below changes when it asks and what counts as empty.)
If neither `cantus/` nor `tests/` changed, no record is needed. Otherwise it asks for:

| Record | Where | When |
|---|---|---|
| test plan | `test-plan.md` in the ticket's reports folder | always |
| coverage table | the same file, heading `## Coverage, commit <sha>` | always |
| mutation record | `mutations.txt` there, `commit <sha>` in its first line | the plan has a G row |
| contract list | the ticket, `**Contract list**, commit <sha>` ("none" is an answer) | `cantus/` changed |

A record is *from the commit under review* when its commit is an ancestor of `HEAD` and no file outside `.proj.*` differs between the two. It checks no content.

**W-2** is a rule in `docs/agents/claude-orchestration.md` ("Reviewer that runs things") and brings no test; see "W-2 changed" below.

## Rows

| # | Kind | Seam | Test intent | Criterion | Boundary conditions |
|---|---|---|---|---|---|
| 1 | R | the W-4 script as a process, in a Git repository made by the test | all records there and current: status 0 | 2 | a later commit that changes only `.proj.*` keeps them current |
| 2 | R | same | each record missing: status 1, one line that names it; all missing ones in one run | 2 | plan without a coverage heading; `mutations.txt` missing with a G row |
| 3 | R | same | a stale record: status 1 | 2 | code changed after it; no commit named; unknown commit; `-dirty`; a commit that an amend replaced |
| 4 | R | same | no record is asked for without need | 2 | texts only; no G row; `tests/` only: no contract list |
| 5 | R | same | shipped files not committed, untracked ones too: status 1 | 2 | uncommitted `.proj.*` is allowed |
| 6 | R | same | it cannot tell: status 1, never 0 | 2 | unknown ticket; base missing |
| 11 | G | `_reviewer_role_problems` in `test_collaboration_workflow.py` | `harness-reviewer` stays at Read, Glob, Grep; the Codex role at `read-only` | 3 | mutations: Bash into the one, `workspace-write` into the other |
| 12 | P | texts | W-1 to W-5 each in one place, no contradiction, sentences removed where they are superfluous | 1, 3 | stage 6 |

Criterion 2 also asks that the script passes on "the last ticket that follows the rule". That is T-0102 itself: run on its own branch before stage 6, output kept here. It cannot be a test in the suite: the squash removes the commits that the records name.

## Changes by the committee

- Rows 2 and 4: `scripts/` or an existing plan bring the check too. A plan without a readable R, G or P row, and a record without content, count as missing.
- Row 3: a line `holds at <sha>: <reason>` keeps a record; without a reason it fails.
- ADR-0008 gets a sentence on the reviewer that runs things; Codex gets one in `runtime.md`.

## W-2 changed on 2026-12-31, after stage 7

As settled first, W-2 was a second role whose one tool ran commands in a macOS sandbox (rows 7 to 10, built and green). Stage 7 tried to break out:

| Finding | Closed by |
|---|---|
| F1, medium: a command could stop programs outside | a line of the profile |
| F2, medium: a process that outlived its call could reach the next copy | a new folder for each copy (not tried) |
| F3, medium: a command could mount over folders outside | a line of the profile |
| F4, medium: a server inside that listened on every address could be reached at this computer's address in the local network | nothing we tried |

F4 met the condition for giving the role up that the rule itself named. The committee voted again and chose the written rule, 3:2 (its README, last section). The server, its tests and its prototype were removed; rows 7 to 10 fell away.

## Coverage, commit 38807961c5570dfd0bde612908677c5308e71899

macOS 27.2.1, Python 3.13.11. Red: `red.txt`. Mutations: `mutations.txt`. Criterion 2 on this branch: `check.txt`.

| Seam | Tests | Measured coverage | Criterion | Uncovered, and why |
|---|---|---|---|---|
| the script as a process, rows 1 to 6 | 59 in `tests/test_check_ticket_records.py` | red, then green; four cases held when written, shown by 4 mutations | 2 | whether a record is true: the script does not judge that; changes hidden from git (F12) |
| the reviewer roles, row 11 | `test_reviewer_roles_are_read_only_per_adr_0008` | held before; 2 mutations | 3 | a second file with the same role name (F13) |
| texts, row 12 | – | stage 6 | 1, 3 | – |
