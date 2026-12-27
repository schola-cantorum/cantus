# Epic 0005 — retrospective

Close-out step 3 for epic 0005 (TUI availability), prepared on 2026-12-27 after T-0057, the last ticket at that time, landed (`main` at `2e2979f`); T-0069 and T-0070 came later. Agile principle 12: what to change about how the next epic runs.
**Status on 2026-12-27: the user took the recommendations of the two tables; T-0071 carries them out. Question: 「Epic 0005 的八項收尾決定都照建議嗎？」, below a table of the eight with a recommendation, a reason and what happens without a decision. Answer: 「都照建議」 (2026-12-27, in the close-out's session). The row named P-1, P-11 and P-17; the others stood in the tables below. The rows of P-2, P-6, P-11, Q-4 and of OQ-025's observations 11 and 16 were reworded after the answer; see T-0071. This file changes no rule. How the epic was closed is in `chain-analysis.md`, "The closing".**

Paths without a folder are under `.proj.specs/0005-tui-availability/`; "T-NNNN `stage6.md`" is `reports/T-NNNN/stage6.md`. *Local* marks evidence that is not committed. Counts were taken from the records by one agent;
the stage-3 totals, the mutation totals, the CI failures and the coverage-report count were checked again by the main session.

## The epic in numbers

| | |
|---|---|
| Scope | 19 acceptance criteria, 85 traceability rows; 7 planned tickets, the prefactor T-0051 and T-0068, added on 2026-12-26; specs PR #98, then #99, #100, #102, #110, #118, #119, #120, #121, #122; 2026-12-22 to 2026-12-27 |
| Stage 3 | round 1: 2 P0, 20 P1, 49 P2. Round 2: 0 P0, **10 P1** (8 subjects), 49 P2. The size signal ("more than five") was raised at the gate; the user kept one epic (`round-2.md:63`, `:89`) |
| Plans | 4 of the 8 product tickets went through three versions (T-0049, T-0054, T-0055 as drafts, T-0056 as limits). The user approved T-0068's plan and the limits and departures of T-0056; the plans of the other six were settled by a session under a delegation and say that the user has not read them |
| Stage 6 | 368 finding ids in the first reviews, duplicates included; 40 later reviews. Two of the first are graded high (T-0052 S-1, T-0056 F-01); the later ones and the outside checks of T-0053 added a high (D-1, `stage6.md:66`) and a P0 (`:177`), all fixed |
| Stage 7 | 65 candidates and 4 additions; 4 over the report threshold (T-0052 1, T-0053 1, T-0056 2), all fixed |
| Mutations | 473 in the final records; one survivor accepted by name (a page that says 50 seconds, T-0052) |
| CI failures before a merge | 3 runs, all on #110, all from the ticket's own tests: a time limit missed on Python 3.10 and 3.11 (runs 51262374282, 51262458993), a memory control that only works on macOS (51289617710) |
| Close-out | one chain that only shows across two tickets (J13), one that lets a caller of Tools slow the server by way of the dashboards (J16), three that are wider than on 0.7.1 (J1, J2, J3), K6 closed for what the TUI prints itself (`chain-analysis.md`) |

## Observations

### 1. A cost was accepted "per connection" when connections had just stopped being shared

T-0053 accepted 0.8 s without keys "for each connection, as in 0.7.1" (`reports/T-0053/test-plan.md:97`, `stage6.md:73`). T-0052, merged four hours before it, opens a connection for each request. Nobody multiplied the two until the close-out: with such a server the loop is held for about half of the time (48 % in the measurement, J13).
The sentence is right for a server that closes every connection, which 0.7.1 did not defend against either; neither ticket says so. The same change of rate widened J1, J2 and J3. T-0052's own stage 7 saw it for the proxy (C-2) and not for `[::1]`, which T-0057's found (F1).

### 2. "The worst case" was twice not the worst, and once measured on one Python only

- T-0056's limit went from 200,000 to 100,000 to 50,000 characters, "each on a worst case that was not the worst" (`reports/T-0056/test-plan.md:40`): first text of one kind only, ASCII, then a text that repeats itself, whose width the library remembers (`:218`).
- T-0053's limit for headers was measured on Python 3.13; on 3.10 it still let 300 MB stay (T-0053 `stage6.md:177`). An outside check found it, after stages 6 and 7 and eight later reviews.
- What helped: someone else trying to beat the number by running. T-0053's attack compared its check with h11 on over a million answers (`stage6.md:78`).

### 3. A ruling at stage 3 was wrong again, and each kind of input had been tried in one shape only

Round 1 settled that chunk framing and `1xx` answers are bounded by the deadline alone, and round 2 carried that (R2-10). Stage 7 of T-0053 found a line that holds the loop for half a minute, during which no deadline fires: "因此不成立" (`security-T-0053.md`, S7-1). It is epic 0002's
first observation (K1) a second time, and P-1 is still not adopted.

### 4. First fixes looked at the case that was reported, not at its siblings

T-0053's check took three versions: headers only; then chunk lines, but not behind a SOCKS proxy; then every request from the start (`security-T-0053.md`, "修法經過三版"). T-0055's clipboard fix emptied the clipboard, was removed, and came back (`stage6.md:72`, `:91`). T-0049's fix for `q` after a crash made the
app impossible to leave (`stage6.md:57`). Each was caught by the review of the fix.

### 5. The spec asked what a server can do, and never what the user can type

`--poll-interval=-1` hung the TUI so that not even `Ctrl+C` helped, on 0.7.1 and on `main`. The option appears in no line of the requirement, the spec, the traceability or the two review rounds. It was found by chance while T-0054 was checked, and became T-0068.

### 6. A contract item was missed by everyone who had read T-0052

`IntrospectionClient` no longer works under Trio. T-0052's contract list, its reviews and the outside checks did not name it; Codex did, reading the merged epic (T-0057's Comments). So did two smaller items that went into T-0068 (A6, A7). A reader with another model and no history paid for itself.

### 7. The coverage report came after stage 6 in five of eight product tickets

T-0052 (S-2), T-0056 (F9), T-0055 (S-1), T-0054 (S-5), T-0057 (B4), each time noted. Two of them give the reason: the last measurements are taken after the fixes of stage 6. A rule that is broken five times, and for that reason, is at the wrong place.
`status: review` "when stages 6–8 begin" was likewise set late or not at all in at least five.

### 8. Overseeing sub sessions ran the epic, under rules nobody can look up

The coordinating session settled plans under a delegation, passed on the user's words and checked PRs by running them (recorded for #100, #102, #110, #118, #120 and #122); Codex read the merged epic and T-0057. These checks found real defects: T-0053's two memory problems and T-0049's exception with a failing `repr`. The records had to invent the rest each time:
how a relayed answer is quoted, who may settle a plan, where a merge note goes. Merge notes of four tickets were missing until this close-out. A brief also asked for things that written rules exclude: five `challenger.md` files are committed although
`claude-orchestration.md:64` says that the report is not saved, and records of one ticket travelled on another's branch.

### 9. Evidence was older than the code it proves

Reviewers found it in five tickets (T-0053 P2-7, T-0056 D5-02 and F4, T-0049 F1/F4, T-0055 D2, T-0057 B2). None of it changed a result. P-6 asks whether a file is tracked, which would have caught none of these.

### 10. What worked and should be kept

- The harness prefactor (T-0051). It was used by every ticket and grew from 25 to 50 scenarios, `label` counted in both; it replaced a copy per ticket.
- Findings and contract items that travel by id (`ticket-rules.md`, section 5; `reports/T-0057/contract-items.md`).
- Prototypes of a plan before its first test (T-0049, T-0054, T-0055), and outside checks that run.
- The size signal raised with its count. Ten P1, one epic, everything delivered.
- At the close-out: throwing away readings (the first J13 used a cheap key exchange and showed nothing), and a reviewer that runs its own scripts. It proved two of the draft's claims wrong (and the coordinating session's check found the chain that the draft missed, J16): J7 "in no report" (the draft's server never put the token
  into the run id) and J13 "0.7.1 paid once" (its server was too polite). Both were "the shapes that were tried" again, Q-2.

### 11. Known and without an owner

Named in a ticket's Comments or plan and in no ticket of their own. Each needs the user's word before one is opened.

| Item | Where | Path |
|---|---|---|
| `tests/cli/test_auth_mode_mapping.py` fails when `tests/serve` runs before it | T-0054's Comments | lightweight, with W-3 |
| a comment in `tests/test_internal_paths_silent.py` (line 388) is out of date | the same | with it |
| 19 pull requests in the 0.5.0 and 0.6.0 sections of the CHANGELOG have no address | T-0057's Comments | lightweight |
| the memory limit of T-0053 can be measured on a Mac only, so CI would not notice a limit that is too high | `reports/T-0053/test-plan.md:137-138` | keep as a documented limit |
| Windows: a huge `--poll-interval` stops the timer, by calculation | `reports/T-0068/test-plan.md:110` | with epic 0003's Windows tests |
| the 1 s for a key (M4) was last measured on T-0055's wheel: 0.93 s, 0.07 s to spare, on a quiet M1. `cantus/tui/app.py` and `client.py` changed since. At this close-out: after a poll 0.76 s at most, 20 presses; after `r` no result, the machine was not quiet (`reports/close-out/keys-main.txt`) | T-0055's and T-0054's Comments | measure `r` again before 0.7.2 (`reports/T-0056/measure/keys.py`) |

## Proposals of this epic

Few on purpose. Each names the file it would change.

| Id | Proposal | File | From | Recommended |
|---|---|---|---|---|
| **Q-1** | An accepted cost names its unit and how often that unit happens in the shipped program ("0.8 s per connection, three connections per refresh"). A ticket that changes such a rate lists the accepted costs that use it | `docs/agents/review.md`, security review | 1 | adopt. It would have caught J13 at T-0053 |
| **Q-2** | A limit that rests on a measured worst case names the shapes that were tried, is measured on every supported Python, and is attacked by somebody else, by running, before it goes to the user | `docs/agents/workflow.md`, stage 5 | 2 | adopt |
| **Q-3** | The traceability of a command has rows for each of its options and environment variables: missing, malformed, at its limits | `docs/agents/workflow.md`, stage 2 | 5 | adopt |
| **Q-4** | The final coverage report is due before the pull request opens, not before stage 6. Stage 6 gets a provisional one, with seam, tests, criterion and what is uncovered, and the mutation record as it stands. `status: review` is set when stage 6 begins, as now | `docs/agents/workflow.md`, stage 5 gate; the two `implement/SKILL.md` | 7 | adopt: move the rule to where the work is done |
| **Q-5** | At the end of an epic, one reader of another model reads the merged diff for contract changes that no list names. Public content only | `docs/agents/workflow.md`, "Epic close-out", or before the CHANGELOG ticket | 6 | adopt as an option, where such a reader is at hand |

What to do with `challenger.md` belongs to P-11 below.

## The open proposals of epic 0002, OQ-016 and OQ-025

None of P-1 to P-17 has been adopted: since `76aec0f` the files they name changed only in #104 (role files) and #115 (one version line). "Useful" is judged by what epic 0005 showed.

| Proposal | Still useful after epic 0005? | Recommended | File it would change |
|---|---|---|---|
| **P-1** a ruling says what it lets through; a disposition names the siblings | yes, both halves happened again (observations 3 and 4) | **adopt first** | `docs/agents/review.md` (Adjudication); `docs/agents/workflow.md` (stages 3 and 6) |
| **P-2** "no path does this" is run, or marked "read only"; credential checks cover every auth mode | yes, for its second half: a check with `bearer` alone said nothing about `api-key` (T-0054's Comments) | adopt | `docs/agents/review.md` (Security review); `.claude/skills/security-review/SKILL.md` and `.agents/skills/security-review/SKILL.md` |
| **P-3** the trust boundaries name each secret and who may receive it | yes: the spec protects the token and does not say from whom; J1 to J3 grew in that gap | adopt | `docs/agents/workflow.md` (stage 2 gate) |
| **P-4** `round-2.md` records the size signal, the threshold and the answer | done here without a rule. Second epic with data: 22 P1 and 10 P1, both delivered whole | adopt; keep the threshold as a question to the user, not a limit | `docs/agents/workflow.md` (stage 3) |
| **P-5** stage 8 looks at what is drawn | partly: the harness judges screens for named texts and keeps some | adopt, one sentence | `docs/agents/workflow.md` (stage 8) |
| **P-6** evidence that is cited is tracked | too narrow (observation 9) | adopt, widened: an evidence file names the commit it ran on. If shipped code has changed since, the record names that difference and why the evidence still holds, or the run is repeated | `docs/agents/workflow.md` (stage 8) |
| **P-7** a mutation run is a write | not tested: the runs were made on copies or after the reviewers | adopt, cheap | `docs/agents/runtime.md` (concurrent work) |
| **P-8** which fix of a delta finding is reviewed again; ask after round three | yes: six of eight tickets went past three later reviews, and the third of T-0055 found a crash | adopt the first half; after three rounds the main session tells the user the count and goes on | `docs/agents/workflow.md` ("Fixes after stage 6 or 7") |
| **P-9** a ticket that can be checked only after its merge lands at `review` | no case in this epic | later, with the next ticket of that kind | `docs/agents/workflow.md`, `docs/agents/issue-tracker.md`, ADR-0014 |
| **P-10** compare merged PRs with ticket statuses at the close-out | yes: the nine tickets here are right, T-0043 is still `review`, and four merge notes were missing | adopt, and add the merge note to the list | `docs/agents/workflow.md` ("Epic close-out") |
| **P-11** write down the oversight of sub sessions | **the most needed, with P-1** (observation 8) | **adopt first.** Keep its four points: the brief lists every gate that applies; the overseer reruns and does not trust the report; no number before its run; a handoff before the context is full. Add: who may settle a plan under a delegation and how that is recorded; how a relayed answer is quoted (question, answer, date, who relayed it); that a brief cannot set a written rule aside; where a merge note goes; whether `challenger.md` is committed (recommended: yes, it was read again and again) | `docs/agents/claude-orchestration.md`; `CLAUDE.md` (which says that such a report stays in the conversation) |
| **P-12** run the changed tests on Python 3.10 before a push; `uv.lock` | half: the tickets did, and #110's three failures came all the same, from the whole suite on 3.10 and from Linux | adopt, reworded: a limit on time or memory in a test names its systems and Pythons (with Q-2). Leave `uv.lock` for the Python ticket that is planned | `docs/agents/workflow.md` ("Before every push") |
| **P-13** say why `.venv/bin/python` | no new evidence | adopt, one line | `AGENTS.md`, `docs/agents/workflow.md`, `docs/agents/runtime.md` |
| **P-14** a clause for exceptions of chains (OQ-024) | yes: the third close-out that needs one (`chain-analysis.md`, decisions 2 and 3) | adopt | `docs/agents/review.md` (chain analysis) |
| **P-15** P2 findings travel by id; the receiving ticket lists what was moved to it | done here (`ticket-rules.md`, section 5) and it worked | adopt | `docs/agents/workflow.md` (stage 4) |
| **P-16** T-0031's leftovers, ST-31, ST-32 and a link in hard rule 1 | no case in this epic | the link: adopt; ST-31 and ST-32: drop, two epics did without | `AGENTS.md` (hard rule 1); `docs/agents/workflow.md` |
| **P-17** type the quickstart's commands before a release | yes: when T-0061 did it for one page it found another, an install block on the TUI page that fails in a `uv` environment, corrected in T-0057 | adopt **before 0.7.2** | `docs/DOCS_RELEASE_SIGNOFF.md` |
| **OQ-016** | resolved on 2026-12-06. What it handed on is not finished: T-0032, T-0033 and T-0034 are `todo`; OQ-014's new condition is only on `specs/0003-async-core`, so `main` shows an old one | keep it resolved; correct OQ-014, OQ-019 and OQ-012 when epic 0003's branch is brought up to `main` | `.proj.specs/OPEN-QUESTIONS.md` |
| **OQ-025**, obs. 1 and 7: record of carried P2, disposition for every item | done in practice | close with P-15 | `docs/agents/workflow.md` (stage 4) |
| **OQ-025**, obs. 3: a committed stage-8 harness | done for the TUI (T-0051) and worth it | close; decide per epic at stage 4 | none |
| **OQ-025**, obs. 8: a "readings re-check" before stage 6 | yes, not done | close with P-6 as widened | `docs/agents/workflow.md` (stage 8) |
| **OQ-025**, obs. 11: challenger, fact checks, page-facts axis as the default | the challenger ran for all eight product tickets; the gate exists. Prototypes helped three times | close the challenger part; T-0071 puts the rest (fact checks, prototypes, page-facts axis, scaling by size) to the user as one line each | `docs/agents/claude-orchestration.md` |
| **OQ-025**, obs. 12: "what moved" note; merged tickets end `done` | merges of `main` were reviewed and recorded without it | drop the note; the status is P-10 | none |
| **OQ-025**, obs. 13: why the page runner failed on Python 3.10 to 3.12 | nothing new | close as not reproducible | none |
| **OQ-025**, obs. 14: a committed documentation harness | grew again: `tests/docs/test_migration_guide_0_7_2.py` | close | none |
| **OQ-025**, obs. 16: a disposition for "pre-existing" notes | done; J13 shows that "as in 0.7.1" needs its unit, and S7-6 that the user is not told of every one | close with Q-1, which then also says who is told | `docs/agents/review.md` |

The adopted lines are T-0071, a lightweight ticket as T-0031 was for epic 0001. They are about 20 short changes in eleven files.

**Epic 0002's work items (W-1 to W-14) that are still open:** W-2 (`docs_url` without a slash), W-3 (fixed port in the signal test), W-4 (Codespaces, Colab), W-5 (T-0043), W-6 (OQ-019, OQ-012), W-7 (worktrees; 37 entries now), W-9 (K9's log text), W-10 (webhook replay), W-11 (MCP transport), W-12 (contradictory sentences),
W-14 (one sentence of the serve page). W-8 and W-13 are done; W-1 is done but for OQ-027.

## 給使用者（zh-TW）

- **最重要的一課**：T-0053 接受了「每條連線停 0.8 秒，和 0.7.1 一樣」，但前一張票剛把連線改成每個請求一條。兩張票各自都有道理，合起來就會讓畫面大約一半的時間停住，直到收尾才有人把它們相乘（J13）。對應 Q-1。
- **第二課**：「最壞情況」兩次都不是最壞的，還有一次只在一個 Python 版本上量。真正有用的是讓別人實際動手去打破那個數字。對應 Q-2。
- **第三課**：spec 只問 server 會送什麼，沒有問使用者會打什麼，所以 `--poll-interval=-1` 會卡死沒有人想到。對應 Q-3。
- **你已經同意照建議處理（2026-12-27）**，由 T-0071 執行：先做 P-1（裁定要寫明放行了什麼）、P-11（監督子 session 的規則），P-17 在 0.7.2 之前。
