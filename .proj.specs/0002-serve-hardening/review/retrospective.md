# Epic 0002 — retrospective

Close-out step 3 for epic 0002 (serve hardening), prepared on 2026-12-23 after the last ticket landed (`main` at
`76aec0f`). Agile principle 12: what to change about how the next epic runs. This file records what happened and what is
proposed; it changes no rule. **Status: every proposal below is open; the user decides.** Epic 0001's retrospective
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
| Stage 6 | 345 rows in first reviews, cross-references included: 1 high, 47 medium, 10 low to medium, 286 low, 1 info; then 25 delta reviews (1 to 9 per ticket) |
| Stage 7 | 83 candidates, 14 more from the filters, none at the report threshold; **one "false positive" was wrong** (T-0041 C8) |
| Mutations | 228 recorded, none surviving in the final records |
| CI failures before a merge | #88 once and #93 three times; one of the four was the ticket's own |
| Acceptance | 7 criteria verified, 9 with a stated limit, 1 partly unverified: AC-15, whose second LAN machine was not run, by the user's decision |
| Close-out | 43 chain proposals merged into 21 candidates; one new P1 (K1) in the code this epic delivered |

By-products of the epic's own tickets: T-0045, T-0046, T-0047, T-0048, and T-0049, which grew into epic 0005.

## Observations

### 1. A defect was fixed where it was found, and its siblings were not looked for

- T-0040's stage 6 found that a documentation URL with a path parameter answers under `/channels/` and escapes the guard
  (`reports/T-0040/stage6.md:54`), and refused such URLs. No one asked whether any other route can do the same. Routes a student
  adds can: that is K1, found only at the close-out, three tickets later.
- The input was on record: T-0037 C-5 graded the prefix exemption low because "core has no such route". The premise was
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
- Nine worktrees sit on ticket branches whose PR is merged (T-0036, T-0037, T-0038, T-0039, T-0041, T-0042, T-0046, T-0047,
  T-0050). Two hold local evidence: `happy-roentgen-2db353` (T-0037's logs, now also here) and `recursing-ellis-ddeba6`
  (`.scratch/t0042`, cited by T-0042's stage 6). `nifty-jones-d24def`, on no ticket, holds the verification reports.

### 13. What worked and should be kept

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
| **P-1** | A finding's disposition names its siblings: which other inputs, modes or callers reach the same code, and whether each was checked | `docs/agents/workflow.md`, stage 6 | 1 | adopt |
| **P-2** | A "false positive" that rests on "no path does this" is run, or is recorded as "read only" and goes to the chain analysis as open. A check on credentials covers every auth mode | `docs/agents/review.md`, security review (and the project `security-review` skill) | 2 | adopt |
| **P-3** | The spec's trust boundaries also name each secret and who may receive it | `docs/agents/workflow.md`, stage 2 gate | 3 | adopt |
| **P-4** | The rule to raise the count exists; add that `round-2.md` records it with the threshold and the user's answer | `docs/agents/workflow.md`, stage 3 | 4 | adopt; keep the threshold until a second epic has data |
| **P-5** | Stage 8 of anything that draws (TUI, page) looks at the drawn result and says so | ADR-0018, or `workflow.md` stage 8 | 5 | adopt in `workflow.md` |
| **P-6** | Before a push, every evidence file a record cites is tracked (`git ls-files`); evidence is not named `*.log` | `docs/agents/workflow.md`, stage 8 | 7 | adopt |
| **P-7** | A mutation run is a write: it waits until every reviewer of the checkout has reported, or runs in a clone | `docs/agents/runtime.md`, concurrent work | 6 | adopt |
| **P-8** | The fix of a delta finding needs another delta review only if it changes code or a statement about behaviour; state the ceiling | `docs/agents/workflow.md`, "Fixes after stage 6 or 7" | 11 | adopt |
| **P-9** | A ticket whose change can be checked only after its merge lands at `review`; a record-only commit sets `done` | `workflow.md` "Ticket status at landing", `issue-tracker.md` | 9 | adopt |
| **P-10** | A check that no ticket named in a merged branch stays below `done`, unless P-9 applies | `scripts/verify-project.py` (a guard script, so stage 7 runs) | 12 | adopt, small |
| **P-11** | Not trusting a report is written for the executor role only (`claude-orchestration.md:85-87`). Write down overseeing a sub session: the brief lists every gate that applies, the overseer reruns and does not trust the report, no number before its run, a handoff before the context is full | `docs/agents/runtime.md` or `claude-orchestration.md`, from T-0050's draft | 10 | adopt |
| **P-12** | Before a push that changes `cantus/`, run the changed tests on Python 3.10 with freshly resolved dependencies; drop `uv.lock` from the automated-fixer list or track it | `docs/agents/workflow.md`, "Before every push" | 8 | adopt the run; tracking the lock is a separate decision |
| **P-13** | The rule to call `.venv/bin/python` exists; add the reason (`python` and `python3` may be aliases) and correct the `python3 scripts/verify-project.py` line | `AGENTS.md`, build commands (one sentence) | 12 | adopt |
| **P-14** | An exception clause for chains: the user approves it, the record states what holds, where it is disclosed and what brings it back | `docs/agents/review.md` (OQ-024) | chain analysis, decision 4 | adopt: this epic is the second case |
| **P-15** | P2 findings travel by id into a ticket, and a ticket that receives a moved item lists it | `docs/agents/workflow.md`, stage 4 | OQ-025, 1 and 7 | adopt |
| **P-16** | T-0031's leftovers. ST-31: a lightweight ticket with an untried stage-8 surface runs its probe before stage 5. ST-32: the transition rule covers every process document. Hard rule 1 links to `workflow.md` stage 9, "One branch, one ticket" | `workflow.md`; `AGENTS.md` | T-0031 stage 6; still not done | adopt all three |

Work without a ticket, each needing the user's word before one is opened:

| Id | Work | Path |
|---|---|---|
| **W-1** | K1 and the other items of `chain-analysis.md`, "Decisions for the user" | see there; K1 is T-0060, before 0.7.1; the text list is that file's appendix |
| **W-2** | `docs_url` without a leading slash ends `cantus serve` in a traceback (measured); `openapi_url` and `redoc_url` are stated to do the same, not run. The fix is a new refusal at startup | an epic, contract surface |
| **W-3** | the signal test's fixed port and wait | lightweight |
| **W-4** | Colab's proxy was measured with an echo server, Codespaces never; no run of either against `cantus serve` | needs the user's account; keep as a documented limit until then |
| **W-5** | T-0043's status and its missing stage-8 record | lightweight |
| **W-6** | OQ-019 is still open on `main` though a local branch of epic 0003 resolves it; OQ-012 does not say that its install-hint half is delivered | with epic 0003's specs PR, or lightweight |
| **W-7** | removing merged worktrees: only the user decides, and `.scratch` in the two named above is read first | none |
| **W-8** | T-0048 (quoted install commands): the id is in use, its ticket file is not on `main` yet | in progress in its own session |

OQ-023 is done here: T-0013 has the pointer. OQ-024 and OQ-025 stay open until P-14 and the table above are decided.

## 給使用者（zh-TW）

- **最重要的一課**：找到缺陷時只修了發現它的那個地方，沒有問「還有誰會走到同一段程式」。K1 就是這樣漏掉的，憑證外洩只測 bearer 也是。
  對應 P-1、P-2。
- **第二課**：spec 只問「誰連得到伺服器」，沒有問「誰會收到 token」。對應 P-3。
- **流程面**：P-4 到 P-16 多半是一兩句話的規則，建議一次核准，用一張像 T-0031 那樣的票處理。
- **K1 你已經決定**（T-0060，發版前修）。流程提案都不急，可以和下一個 epic 的 stage 1 一起看。
