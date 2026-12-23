# Epic 0002 — retrospective

Close-out step 3 for epic 0002 (serve hardening), prepared on 2026-12-23 after the last ticket landed (`main` at
`76aec0f`). Agile principle 12: what to change about how the next epic runs. This file records what happened and what is
<<<<<<< HEAD
proposed; it changes no rule. **Status: every proposal below is open; the user decides. The user agreed on
2026-12-23 to close the epic, and it is closed (`chain-analysis.md`, "What the epic needed"); the proposals, the OQ-025 table and the work items below stay undecided.** Corrected on the same day after the coordinating session's check of
=======
proposed; it changes no rule. **Status: every proposal below is open; the user decides. The epic is
not closed: `chain-analysis.md`, "What the epic still needs", lists what is left.** Corrected on the same day after the coordinating session's check of
>>>>>>> origin/main
PR #106. Epic 0001's retrospective
became ticket T-0031, and the accepted proposals here can take the same route.

Evidence marked *local* (handoffs in `.proj.handoffs/`, session transcripts, `.scratch/`) is not committed, so it cannot
be checked from the repository. Counts were taken from the records by one agent; the round totals, the P1 count, the
mutation total and the statuses were checked again by the main session.

## The epic in numbers

| | |
|---|---|
| Scope | 17 acceptance criteria, 75 traceability rows, 7 tickets and 1 prefactor (T-0035), 9 PRs (#86 to #88, #90 to #93, #96, #101) after the specs PR (#85), 2026-12-05 to 2026-12-23 |
| Stage 3 | round 1: 0 P0, 25 P1, 57 P2. Round 2: 0 P0, **22 P1**, 58 P2 (with duplicates across axes; nine groups). The size signal is "more than five P1" |
| Stage 4 | 7 tickets against a signal of "more than about eight" |
| Stage 6 | 345 finding ids in the 319 rows of the first reviews, cross-references included: 1 high, 47 medium, 10 low to medium, 286 low, 1 info; then 25 delta reviews (1 to 9 per ticket) |
| Stage 7 | 83 candidates, 14 more from the filters, none at the report threshold; **one "false positive" was wrong** (T-0041 C8) |
| Mutations | 228 recorded, none surviving in the final records |
| CI failures before a merge | #88 once and #93 three times; one of the four was the ticket's own |
| Acceptance | 7 criteria verified, 9 with a stated limit, 1 partly unverified: AC-15, whose second LAN machine was not run, by the user's decision |
| Close-out | 43 chain proposals merged into 21 candidates; one new P1 (K1) in the code this epic delivered. The coordinating session's check added two chains (K22, K23) and more shapes of K1 |

By-products of the epic's own tickets: T-0045, T-0046, T-0047, T-0048, and T-0049, which grew into epic 0005.

## Observations

### 1. A question asked at stage 3 was closed by a ruling, and nobody ran what the ruling allows

- Stage 3 asked it. Round 1's V-F12 (P2) names "`/channels/` prefix vs matched route" (`review/round-1.md:76`). It was closed as "path-based guard"
  (`:193`), and the traceability rows were written from that ruling. Its consequence, that a parameterised route is reached unguarded, was neither
  stated to the user nor tried. That is K1. The first version of this file said that no one had asked; that was wrong.
- T-0040's stage 6 found that a documentation URL with a path parameter answers under `/channels/` and escapes the guard
  (`reports/T-0040/stage6.md:54`), and refused such URLs. That was the ruling's
  consequence in plain sight, and it was fixed for documentation URLs only. K1 was found at the close-out.
- Stage 7 had it too: T-0037 C-5 graded the prefix exemption low because "core has no such route". The premise was
  about core; the tickets' own documentation speaks of routes students add.
- The same shape: the credential leak was tested with `bearer` and not with `api-key` (observation 2).

### 2. "No path does this" was accepted from reading alone, and it was wrong

- T-0041 C8 (no path found that puts the credential into a traceback) was closed as a false positive at 0.85 from reading code. T-0042 then
  measured several ways to do it, also in 0.7.0 (`security-T-0042.md`, C1 and N1).
- The coordinating session's own check of PR #100 reported the credential "0 times", tested with `bearer` only (*local*).
  The `api-key` case was found by T-0042's fourth delta review, a reviewer reading code (`reports/T-0042/stage6.md:199`), and
  then measured. So reading and running each found what the other missed.

### 3. Nobody owned the credential as an asset

The spec lists four trust boundaries, all about who can reach the server or the TUI. Five of the close-out's crossing chains (K2 to K4, K6, K7)
are about who receives the credential, a boundary the spec does not name, so no stage-3 axis asked.
T-0041's stage 7 did name the token as an asset (`security-T-0041.md:5`), but looked only at what a server's values can do, not at where the client
sends the token: a proxy, another listener on `localhost`, whoever holds the port next.

### 4. The size signal fired at more than four times its threshold and left no trace

Round 2 carried 22 P1 against "more than five". The adjudication (`review/round-2.md`) does not mention it, and
`ticket-rules.md` cites the rule but reports only the ticket count. The text landed in `workflow.md` one day after this stage 3, but the user had
already adopted it for this epic at its stage 1 (`ticket-rules.md:14-17`), so the count was owed at the gate. In effect: every P1 had an owner ticket, all criteria were met, and T-0037 alone carried 39 finding ids.

### 5. Stage 8 found one defect, by looking at what was drawn

T-0041's stage 8 found every table cell cut to its header's width; the in-process tests read the cells, not the drawn lines,
and passed (`reports/T-0041/stage8/README.md:20-23`). ADR-0018 asks for the captured screen as evidence but no
document says to judge the drawing. For the other tickets stage 8 found no product defect; two runs were vacuous, were
recognised and were rerun (T-0037, T-0038).

### 6. The checkout changed under its reviewers once

T-0040 ran about a minute of mutations while two reviewers read (`reports/T-0040/stage6.md:77-81`). The general rule
exists, contrary to what the epic's handoffs assume: `docs/agents/runtime.md:174-176` and
`.claude/skills/code-review/SKILL.md:45` ask for a stable checkout. Neither says that a mutation run is a write, nor that
the writer waits until every reviewer has reported. Later sessions had that sentence in their brief and it did not recur.

### 7. Committed records cited files that were never committed

T-0037's records say its mutation log is "now committed" and cite four stage-8 logs. `.gitignore` excludes `*.log`, so none
was. T-0038 noticed and used `.txt`, but nobody corrected T-0037; for thirteen days the only copy was in one merged worktree. This close-out adds
them, unchanged, as `reports/T-0037/mutations.txt` and `stage8/*.txt`.

### 8. CI installs without a lock, and local environments do not show what CI will

`uv.lock` is ignored (`.gitignore:106`) and CI resolves afresh. A Python 3.10 failure (run 49592029331) and a mypy failure
(run 50942074131) appeared only in #93's CI, and T-0044 had met the same kind before. Only the first was the ticket's own.
`workflow.md` lists `uv.lock` among the files an automated fixer must not edit, although it is not tracked.

### 9. A ticket that changes role files cannot follow the status rule

T-0050 needed four stage-8 runs: a desktop worktree session loads roles from the main checkout, so the change can be checked
only after it is merged and the main checkout is updated. T-0058 (#104, merged on 2026-12-23) documents the cause.
`workflow.md` "Ticket status at landing" and `issue-tracker.md` still want `done` in the last commit before the PR; #97 merged at
`review` and needed #103.

### 10. A main session overseeing sub sessions works, and is not written down

- It found, by rerunning: 14 surviving mutants and unsupported claims in the records of PR #100 (*local*). For T-0042 it found three P1 in the
  guide and the CHANGELOG (`reports/T-0042/stage6.md:107`), which the ticket's own reviewers had found as well.
- It also failed: its brief for T-0058 left out the stage-4 challenger gate, which lightweight tickets do not skip (T-0058's Comments, on `main` since #104). Run
  late, the challenger found the official page that limits the approved text.
- A session wrote a test count into a record before the run (never committed), and one stopped at "Prompt is too long" for
  hours before it was compacted and wrote its handoff (both *local*).
- A draft of the missing section exists from T-0050 (*local*, shared notes).
- The coordinating session's independent check, which was still running when the user had the close-out PR merged, found four P1 corrections in these documents, one of them the first
  observation above. The close-out's own reviewer had not flagged that sentence.

### 11. Whether the fix of a delta finding needs another delta review is read both ways

`workflow.md` asks for one review of a fix made after stage 6 or 7. Four of the seven tickets merged shipped text edited after
their last review, each saying so; T-0042 went on for nine rounds until one found nothing. Rounds two to nine of T-0042 found 23 items, K-1 among them.

### 12. Smaller things

- T-0043 (merged with #81 on 2026-12-05) is still `status: review` on `main`, and its stage 8 is not recorded, although T-0050's
  fourth run shows the challenger at `xhigh`. Nothing checks this.
- `python` and `python3` are shell aliases for `uv run python` on the maintainer's machine; two sessions and one
  verification agent created stray environments (*local*). No committed document mentions it.
- `tests/cli/test_signal_handling.py:53-54` and `:63` use a fixed port and a fixed 1.5 s wait; the test failed under load on `main`'s own
  code (`reports/T-0042/coverage-report.md:23-26`).
- As of 2026-12-23, eleven worktrees sat on ticket branches whose PR is merged (T-0036, T-0037, T-0038, T-0039, T-0041, T-0042, T-0046, T-0047,
  T-0048, T-0050, T-0058). Two hold local evidence: `happy-roentgen-2db353` (T-0037's logs, now also here) and `recursing-ellis-ddeba6`
  (`.scratch/t0042`, cited by T-0042's stage 6). `nifty-jones-d24def`, on no ticket, holds the verification reports.

- T-0058's stage 6 lists the sentences in the process documents that its new text contradicts or repeats, for the user
  (`.proj.specs/0000-maintenance/reports/T-0058/stage6.md:96-131`): contradicted or no longer accurate, `workflow.md:245-248` with `issue-tracker.md:104` (P-9),
  `runtime.md:97`, `CLAUDE.md:9`, `review.md:11-12`, `claude-orchestration.md:9-15`, `:98` and `:147`; repeating replaced advice, `runtime.md:68`, `:208-209` and
  `claude-orchestration.md:150-151`; in tension, `runtime.md:174-175`, `workflow.md:111` and `review.md:36-37`. Line numbers as listed there. It also names `docs/guide.md:19`, `:50` and `scripts/verify-project.py:127`, outside the
  files it was asked about. None has a ticket (W-12).

### 13. No test does what a page tells a reader to type

The desktop quickstart failed in two places for someone who followed it from an empty folder with 0.7.0: it never creates a virtual environment, so the first
`uv pip install` stops with "No virtual environment found"; and the first install brings no provider SDK, so step 5 stops with
`ModuleNotFoundError: No module named 'openai'`. The page is in the page runner's scope (`tests/docs/pages.py:29`) and passed, because the runner executes the
Python blocks in the test environment, where the extras are already installed, and no shell command. The first was found by a reviewer of T-0048 (its stage 6, S-4), both were measured by
T-0061, which types the page's commands literally (`qs.sh`, `qs5.py`, in `reports/T-0061/` of `0000-maintenance`; on its branch when this was written). Proposal P-17.

### 14. What worked and should be kept

- The challenger before each test plan: it changed designs before code (T-0040's build check, T-0042 twice).
- Guard rows proven by a mutation with a control; delta reviews in a fresh context.
- The relay probe before the contract: Colab marks its requests only with `Via`, so four headers became seven.
- Stage 8 on an installed build with a baseline; findings that carry their id from stage 3 into tickets.
- CI failures that a ticket did not cause became their own tickets.
- At the close-out: separate proposal and false-positive passes, and running the chains. The filters caught a vacuous experiment of the main
  session, and proposed the WebSocket form of K1, its strongest.

## OQ-025: epic 0001's leftover proposals, one by one

| Obs. | What epic 0002 shows | Suggested |
|---|---|---|
| 1. record carried P2 at stage 4 | done: `ticket-rules.md` section 3 assigns all 80 round-2 findings; T-0042 worked from it | make it the rule (P-15) |
| 3. a committed stage-8 harness | each ticket committed its own scripts, partly copies of each other; epic 0005 made one its prefactor (T-0051) | drop as a general rule; decide per epic at stage 4 |
| 7. every unchanged item gets a disposition | mostly done; T-0039 left four questions to the user for eleven days; two moved items were lost until a review found them | extend the stage-6 rule to stage 7 and to moved items: the receiving ticket lists them (P-15) |
| 8. a "readings re-check" before stage 6 | not done; records that no longer match the evidence were found at stage 6 in at least five tickets, and one (observation 7) was not | replace it by the check in P-6 |
| 11. challenger, fact checks and page-facts axis as default | the challenger ran for all seven plans; fact checks are recorded for T-0042 only | the gate exists; drop the rest |
| 12. "what moved" note; merged tickets end `done` | `main` moved during T-0036 and T-0042; no note, no harm recorded. T-0043 shows the status half | drop the note; add the status check (P-10) |
| 13. why the page runner failed on Python 3.10 to 3.12 | **not explained.** T-0042's preamble table was said to explain it, but its first row does not reproduce it: the unmodified suite passes on 3.10 to 3.12 (`reports/T-0042/test-plan.md:39-46`). `ssl` can now be imported inside a page, so the named mechanism should be gone (inferred) | close as "not reproducible"; reopen if it returns |
| 14. a committed documentation harness | partly built by T-0042 (`tests/docs/guide.py`, `test_migration_guide.py`) | close; extend when a page needs it |
| 16. a disposition for each "pre-existing" note | done in form; one wrong false positive | covered by P-2 |

## Proposals for the user

Each names the document it would change. "Suggested" is this session's recommendation.

| Id | Proposal | Document | From | Suggested |
|---|---|---|---|---|
| **P-1** | (a) Stage 3: a finding closed by a ruling records what the ruling lets through, in a sentence the user can judge, and one traceability row tries it. (b) Stage 6: a disposition names the siblings, which other inputs, modes or callers reach the same code, and whether each was checked | `docs/agents/review.md`, adjudication, and `docs/agents/workflow.md`, stage 3, for (a); `workflow.md`, stage 6, for (b) | 1 | adopt both; (a) is the one that would have caught K1 |
| **P-2** | A "false positive" that rests on "no path does this" is run, or is recorded as "read only" and goes to the chain analysis as open. A check on credentials covers every auth mode | `docs/agents/review.md`, security review (and the project `security-review` skill) | 2 | adopt |
| **P-3** | The spec's trust boundaries also name each secret and who may receive it | `docs/agents/workflow.md`, stage 2 gate | 3 | adopt |
| **P-4** | The rule to raise the count exists; add that `round-2.md` records it with the threshold and the user's answer | `docs/agents/workflow.md`, stage 3 | 4 | adopt; keep the threshold until a second epic has data |
| **P-5** | Stage 8 of anything that draws (TUI, page) looks at the drawn result and says so | ADR-0018, or `workflow.md` stage 8 | 5 | adopt in `workflow.md` |
| **P-6** | Before a push, every evidence file a record cites is tracked (`git ls-files`), or is marked *local* where it is cited; evidence is not named `*.log` | `docs/agents/workflow.md`, stage 8 | 7 | adopt |
| **P-7** | A mutation run is a write: it waits until every reviewer of the checkout has reported, or runs in a clone | `docs/agents/runtime.md`, concurrent work | 6 | adopt |
| **P-8** | The fix of a delta finding needs another delta review only if it changes code or a statement about behaviour; otherwise the record says it was not reviewed again. After the third round the main session asks the user whether to go on. This loosens today's rule for text, which covers any file outside `.proj.*` | `docs/agents/workflow.md`, "Fixes after stage 6 or 7" | 11 | adopt. Three is a judgement: five of the seven tickets needed at most three rounds |
| **P-9** | A ticket whose change can be checked only after its merge lands at `review`; a record-only PR of its own, approved like any other, sets `done` | `workflow.md` "Ticket status at landing", `issue-tracker.md:104`, and ADR-0014, which states the same rule ("the agent sets a ticket's `status: done` in the ticket branch's last commit") and would need an amendment | 9 | adopt |
| **P-10** | At an epic's close-out, list the merged PRs' branches (`gh pr list --state merged`) and compare the ticket ids in them with the statuses on `main`. It cannot go into `scripts/verify-project.py`, as first proposed: that script is static and offline, and a squash merge leaves no trace of the branch in a checkout | `docs/agents/workflow.md`, "Epic close-out" | 12 | adopt as a manual step |
| **P-11** | Not trusting a report is written for the executor role only (`claude-orchestration.md:85-87`). Write down overseeing a sub session: the brief lists every gate that applies, the overseer reruns and does not trust the report, no number before its run, a handoff before the context is full | `docs/agents/runtime.md` or `claude-orchestration.md`, from T-0050's draft | 10 | adopt |
| **P-12** | Before a push that changes `cantus/`, run the changed tests on Python 3.10 with freshly resolved dependencies; drop `uv.lock` from the automated-fixer list or track it | `docs/agents/workflow.md`, "Before every push" | 8 | adopt the run; tracking the lock is a separate decision |
| **P-13** | The rule to call `.venv/bin/python` exists; add the reason (`python` and `python3` may be aliases), and write the `verify-project.py` command as "the absolute path of a Python 3.11 or later", since `.venv` may hold 3.10 | `AGENTS.md:187`, `workflow.md:228`, `runtime.md:70` and `:205` | 12 | adopt |
| **P-14** | An exception clause for chains: the user approves it, the record states what holds, where it is disclosed and what brings it back | `docs/agents/review.md` (OQ-024) | chain analysis, decision 4 | adopt: this epic is the second case |
| **P-15** | P2 findings travel by id into a ticket, and a ticket that receives a moved item lists it | `docs/agents/workflow.md`, stage 4 | OQ-025, 1 and 7 | adopt |
| **P-16** | T-0031's leftovers. ST-31 and ST-32 were written once and **reverted**, because each went beyond what the user had approved (`.proj.specs/0000-maintenance/reports/T-0031/stage6.md:46-47`), so they need that approval now. ST-31, new obligation: "A lightweight ticket whose stage-8 surface has never been run does the feasibility probe before its stage-5 table goes to the user." ST-32, wider scope: "A rule added to `AGENTS.md`, `CLAUDE.md` or any file in `docs/agents/` applies to the stages an epic or ticket has not yet started." Hard rule 1: add "what else a ticket branch may carry: `workflow.md`, stage 9, 'One branch, one ticket'" | `workflow.md:63-67` and `:10-11`; `AGENTS.md`, hard rule 1 | T-0031 stage 6 | the link: adopt. ST-31 and ST-32: the user's choice; both are cheap |
| **P-17** | Before a release, the commands of each quickstart are typed as written, from an empty folder and a clean shell, against the wheel to be released, in the order of the page. What is not run is named | `docs/DOCS_RELEASE_SIGNOFF.md` (the manual checklist of ADR-0013), or a script later | 13 | adopt as a manual item; a script only when it has been done twice |

Work without a ticket, each needing the user's word before one is opened:

| Id | Work | Path |
|---|---|---|
<<<<<<< HEAD
| **W-1** | K1 and the other items of `chain-analysis.md`, "Decisions for the user" | decided on 2026-12-23: T-0060 landed (#109); OQ-026, OQ-027 and T-0054 hold the rest |
=======
| **W-1** | K1 and the other items of `chain-analysis.md`, "Decisions for the user" | decided on 2026-12-23: T-0060 landed (#109); OQ-026, OQ-027 and T-0054 hold the rest, except S3; see "What the epic still needs" there |
>>>>>>> origin/main
| **W-2** | `docs_url` without a leading slash ends `cantus serve` in a traceback (measured); `openapi_url` and `redoc_url` are stated to do the same, not run. The fix is a new refusal at startup | an epic, contract surface |
| **W-3** | the signal test's fixed port and wait | lightweight |
| **W-4** | Colab's proxy was measured with an echo server, Codespaces never; no run of either against `cantus serve` | needs the user's account; keep as a documented limit until then |
| **W-5** | T-0043's status and its missing stage-8 record | lightweight |
| **W-6** | OQ-019 is still open on `main` though a local branch of epic 0003 resolves it; OQ-012 does not say that its install-hint half is delivered | with epic 0003's specs PR, or lightweight |
| **W-7** | removing merged worktrees: only the user decides, and `.scratch` in the two named above is read first | none |
| **W-8** | T-0048 (quoted install commands) | done: #105 |
| **W-9** | K9: the refusal record suggests `allowed_hosts` without mentioning auth. Its wording is the user's decision D8 of T-0038 | a changed log text; the user's word, then an epic |
| **W-10** | K19: webhook replay, Discord's timestamp, whole bodies read before the signature check | an open question for the channel work, next to OQ-011 |
| **W-11** | K21: the MCP HTTP transport has no auth, `Host` or `Origin` check. The epic that repairs the adapter must carry them | an input of epic 0003's or its successor's stage 1, recorded in `OPEN-QUESTIONS.md` |
| **W-12** | the contradictory sentences T-0058 lists (observation 12) | lightweight, with the accepted proposals |
| **W-13** | D-8 and D-10 to D-13 of the text appendix | D-10 to D-13 done in T-0061 (#108); D-8 in the release commit of 0.7.1 |

OQ-023: T-0013 has the pointer, and the user confirmed it on 2026-12-23 (`OPEN-QUESTIONS.md`). OQ-024 stays open until P-14 is decided, OQ-025 until its table above is.

## 給使用者（zh-TW）

- **最重要的一課**：K1 的問題在 spec 審查第一輪就有人問過，當時用一句裁定結案，沒有人說明那個裁定會放行什麼，也沒有人試。後來 T-0040 碰到同一件事，
  又只修了文件網址。對應 P-1；憑證外洩只測 bearer 對應 P-2。
- **第二課**：spec 只問「誰連得到伺服器」，沒有問「誰會收到 token」。對應 P-3。
- **流程面**：P-4 到 P-16 多半是一兩句話的規則，建議一次核准，用一張像 T-0031 那樣的票處理。
- **K1 你已經決定**（T-0060，發版前修）。流程提案都不急，可以和下一個 epic 的 stage 1 一起看。
