# T-0102 test plan

Ticket: `.proj.tickets/0000-maintenance/T-0102-five-process-proposals-of-epic-0006.md`. Status: **settled on 2026-12-31 by the committee that the user named, with changes. The user has not read it.**
Record: `.proj.specs/_reports/committee-2026-12-31-t-0102/`. W-4 4:1, W-2 as drafted 3:2 after a run-off, loopback 3:2, the rest 5:0.
Delegation: question 「要核准合入 PR 134（`ae76df9`），並且九題都照建議嗎？」, below a table with 「之後才開的票，測試計畫也由委員會審定，到 epic 0003 開始為止」; answer 「核准合入，九題都照建議」 (2026-12-29, T-0079).
The brief to the author held: the ticket, "small, standard library only" for W-4, and for W-2 "must not give a reviewer the network, a push, or writes outside its copy".

## Design

**W-4, `scripts/check_ticket_records.py T-NNNN`**, run before stage 6. It compares the branch with `--base` (default `origin/main`).
If neither `cantus/` nor `tests/` changed, no record is needed. Otherwise it asks for:

| Record | Where | When |
|---|---|---|
| test plan | `test-plan.md` in the ticket's reports folder | always |
| coverage table | the same file, heading `## Coverage, commit <sha>` | always |
| mutation record | `mutations.txt` there, `commit <sha>` in its first line | the plan has a G row |
| contract list | the ticket, `**Contract list**, commit <sha>` ("none" is an answer) | `cantus/` changed |

A record is *from the commit under review* when its commit is an ancestor of `HEAD` and no file outside `.proj.*` differs between the two. It checks no content.

**W-2, a role `harness-reviewer-shell`**; `harness-reviewer` stays as it is. The new role has no Bash. It has Read, Glob, Grep and one tool, `run`, of a small server (`scripts/reviewer_shell.py`, standard library) that its role file starts.
`run` executes a command in `.scratch/review-copy/`, inside the sandbox of macOS: writes only in the copy, network only on loopback, no request to other programs, a bare environment, a time limit. The main session makes the copy (`git clone --no-hardlinks`) and deletes it.

Prototype, run on 2026-12-31: `prototype/tries.txt` (the sandbox), `prototype/roles.txt` (the role). What it showed:

- Bash with a hook in the role file: in a folder that is not trusted, Claude Code drops the hook and the command **runs without limits**. With the server, there is no tool then: it fails closed.
- `(allow network* (local ip "localhost:*"))` let UDP out. The rules now name bind, inbound and outbound.
- In the control run without the sandbox, TCP to 1.1.1.1 and the ssh agent fail too, so those two lines prove nothing.

## Rows

| # | Kind | Seam | Test intent | Criterion | Boundary conditions |
|---|---|---|---|---|---|
| 1 | R | the W-4 script as a process, in a Git repository made by the test | all records there and current: status 0 | 2 | a later commit that changes only `.proj.*` keeps them current |
| 2 | R | same | each record missing: status 1, one line that names it; all missing ones in one run | 2 | plan without a coverage heading; `mutations.txt` missing with a G row |
| 3 | R | same | a stale record: status 1 | 2 | code changed after it; no commit named; unknown commit; `-dirty`; a commit that an amend replaced |
| 4 | R | same | no record is asked for without need | 2 | texts only; no G row; `tests/` only: no contract list |
| 5 | R | same | shipped files not committed, untracked ones too: status 1 | 2 | uncommitted `.proj.*` is allowed |
| 6 | R | same | it cannot tell: status 1, never 0 | 2 | unknown ticket; base missing |
| 7 | R | `reviewer_shell.py` as a process, JSON lines | initialize, list, call; output and status come back | 1 | unknown method: an error, and it goes on; a command over the limit is ended with its children |
| 8 | R | same | runs nothing without the sandbox or the copy | 1 | no copy; the copy is a symbolic link; another system than macOS |
| 9 | R | same, **macOS only** | from inside: no write beside the copy, by path or symbolic link; no hard link to a file outside; no UDP out; no push to the clone's origin; loopback works; no variable of the parent | 1 | each beside a control that succeeds without the sandbox. CI runs the suite on Linux, so there this row is skipped; run by hand and recorded |
| 10 | R | `_reviewer_role_problems` in `test_collaboration_workflow.py` | the new role has exactly the four tools and starts exactly this server; no hook, no other server | 1, 3 | synthetic roles: Bash added, another command, tools missing |
| 11 | G | same | `harness-reviewer` stays at Read, Glob, Grep; the Codex role at `read-only` | 3 | mutations: Bash into the one, `workspace-write` into the other |
| 12 | P | texts | W-1 to W-5 each in one place, no contradiction, sentences removed where they are superfluous | 1, 3 | stage 6 |

Criterion 2 also asks that the script passes on "the last ticket that follows the rule". That is T-0102 itself: run on its own branch before stage 6, output kept here. It cannot be a test in the suite: the squash removes the commits that the records name.

Stage 8: after the merge, once the main checkout is updated, one real call of the role in a fresh session. Before that, the role by `--agents` in a throwaway repository. Until the first of the two is done, no stage uses the role.

## Changes by the committee

- Rows 2 and 4: `scripts/` or an existing plan bring the check too. A plan without a readable R, G or P row, and a record without content, count as missing.
- Row 3: a line `holds at <sha>: <reason>` keeps a record; without a reason it fails.
- W-2: the rule names the environment made before, the copy without `origin`, the stop when the tool is missing, no stranger's code, what the sandbox does not stop, when row 9 runs by hand, and when to give it up.

## Points as put to the committee

1. **Loopback.** `cantus serve` and the false claim C-08 can only be tried with it. It also reaches whatever already listens on this computer, such as a local proxy or a browser's debugging port. Recommended: allow, and name the risk to the user.
2. **Reading.** The role can read what the user can, as `harness-reviewer` can today; its report goes to the main session only. Recommended: leave.
3. **Systems.** macOS only; elsewhere the tool refuses. Recommended: leave until somebody needs Linux.
4. **Codex.** No new role: its reviewer already runs commands in a read-only sandbox, so it can try what writes nothing (read, not run). One sentence in `runtime.md`. Recommended.
5. **ADR-0008** names the control on the reviewer's tools; it gets one sentence on the second role.

## Coverage, commit 7a966be222c8603a37448c6b2ef4d2bc8ee3e146

macOS 27.2.1, Python 3.13.11. Red: `red.txt`. Mutations: `mutations.txt`, 11 of 11 caught. The role in use: `role.txt`.

| Rows | Tests | Measured coverage | Uncovered, and why |
|---|---|---|---|
| 1 to 6 | 36 in `tests/test_check_ticket_records.py` | red, then green | whether what a record says is true: the script does not judge that |
| 7, 8 | 6 in `tests/test_reviewer_shell.py` | red, then green; 3 mutations | a child that starts a session of its own outlives the limit |
| 9 | 7 there, macOS only | red, then green; 5 mutations; `prototype/tries.txt` | TCP out has no control that succeeds (UDP has); skipped in CI |
| 10 | 8 cases in `tests/test_collaboration_workflow.py` | red, then green; 1 mutation | – |
| 11 | `test_reviewer_roles_are_read_only_per_adr_0008` | held before; 2 mutations | – |
| 12 | – | stage 6 | – |

Not run: the role from its file in a trusted folder (after the merge).
