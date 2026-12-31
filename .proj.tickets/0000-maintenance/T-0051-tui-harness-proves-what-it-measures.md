---
id: T-0051
title: The stage-8 harness for the TUI proves what it measures
epic: 0000-maintenance
status: done
blocked_by: []
lightweight_reason: Changes only the epic's measuring scripts and their record under .proj.specs/; no change to cantus/ runtime behaviour, public API, workflows, dependencies or guard scripts.
---

## Context

Epic `0005-tui-availability` judges AC-17 to AC-19 with the harness in its `reports/stage8-probe/`. Review
round 2 found readings under which a scenario passes, or cannot fail, without showing anything. Shared
rules, with the fixed pass values: `.proj.specs/0005-tui-availability/ticket-rules.md`, section 3.

## Deliverable

One command runs the scenarios on an installed build and prints, for each, whether its request landed,
its named text was on the screen and every press was in time, and keeps the screens that show it.

## Acceptance criteria

- Every scenario can name its expected text, and its absence is printed as a failure (V2-1). Texts that
  depend on a later ticket's decision are added by that ticket.
- `late-answer` fails when the Inspector never showed r1 and its trace, watches from the key press on, and
  keeps the log line that shows the late request (V2-2).
- Waiting times start at the request's time in the server's log, for the `startup` scenarios too (V2-4).
- The digit keys `1` to `5` are all pressed (V2-5).
- `q` in `refresh`, `highlight` and `select` is either measured with a request in flight or not reported as
  such (V2-6).
- `bad-token` and `real-server` say what makes them "not verified" (V2-7).
- `control` is judged by the fixed values (V2-8, V2-12); `label` cannot be run without it (V2-9).
- A positive control shows that the text search finds a notice and tells `/health` from `/introspection`
  (V2-10).
- The judged screens are the kept ones (V2-11), and the output holds what ADR-0018 asks for (K2-13).
- `chunks` sends 256 kB. The scenarios that later tickets add (a crash, `(loading…)`, escaped text) have a
  place to go.
- The baseline is run again on the build of `e4d6957` and saved as a new file. `run.txt`, whose hash is in
  the review record, is not changed.

## Stage 8

The harness itself, on the baseline build: `control` and `real-server` pass, the others fail for the reason
they name.

## 給使用者（zh-TW）

後面每張票都靠這套工具在真實終端機裡驗收，而第二輪 review 發現有些情境「沒測到也會通過」。這張票先把工具修好：
每個情境都要看到指定的文字、請求要真的送達、判定用的畫面要留下來，並用現有版本重跑一次當對照。只改 epic 資料夾裡的
測試腳本，不改 cantus 本身。測試計畫表仍會先給你核准。

## Comments

- 2026-12-22, stage 5 coverage report, on the final files after the stage-6 fixes. Test plan and its notes:
  `.proj.specs/0000-maintenance/reports/T-0051/test-plan.md`. Line coverage of `cantus/` does not apply, because no
  line of it changes.

  | Seam | Tests | Measured coverage | Acceptance criterion | Uncovered, and why |
  |---|---|---|---|---|
  | verdict, rows 1 to 7 | 51 tests in `test_harness.py`, red before their code | 14 mutations of `verdict.py`, each failing 1 to 4 tests; unmutated all pass | V2-1, V2-2, V2-6 to V2-9, V2-12 | - |
  | scenario table | 22 tests: every scenario names a text that a fast server does not already show | red: six scenarios without one, or with one that was there before | V2-1 | - |
  | captured screen | 1 test through a real tmux terminal | finds a title notice and tells `/health` from `/introspection` | V2-10 | the texts of later tickets do not exist yet |
  | server, rows 8 and 9 | 3 tests against `server.py` as a process | red: no start and end in the log, and 1,048,576 bytes for `chunks` | V2-4, V2-6, ticket-rules 3 | the other modes are seen through the baseline run only |
  | command, row 10 | the full run on the build of `e4d6957`, `run-T-0051.txt` | 24 of 24 verdicts as in the approved table. Mutation: a text for `control` that is never drawn voids the run, exit 1 | all | `run.py` has no unit tests: reading at 6.5 s, the digit keys and the request at `q` are seen in runs only. The keys that send a request again before `q` cannot be reached on the baseline; they were tried by hand against a fast server. `label` at full size |
  | command, row 11 | four refusals, run by hand and not committed | refused: an editable install, a wheel with one changed file, a commit whose `cantus/*.py` are not the installed ones, a commit that does not exist | V2-11, K2-13 | files other than `*.py` are not compared |
  | command, row 12 | `--list` | `label` lists `control` and `label`; with the rule removed only `label`; an unknown name is an error | V2-9 | - |
  | record, row 13 | SHA-256 of `run.txt` against `review/round-2.md` | equal; a copy with one more space is not | ticket | - |
  | README, row 14 | stage 6 | rewritten after both reviewers found it wrong | ticket | - |

- **How the spec's words read now.** The spec says that the harness prints `VACUOUS`; it prints
  `NOT VERIFIED: the server never got GET …`. Traceability 3.9 says that the README holds the baseline run and the
  controls: it holds their table, and the run is `run-T-0051.txt`.
- **Which scenarios pass on the baseline.** "Stage 8" above names `control` and `real-server` only; the approved table is
  the complete list, with five more.
- **Finding for T-0056.** `wide-cell` is at the edge on the baseline: each poll freezes the screen for about 0.8 s, and
  `q` took 0.33 s in the committed run but 1.01 s and 1.26 s in two runs before it. Also in the harness README, which
  T-0056 reads.
- The runs before the last one are not committed. The first showed two wrong expectations of the harness itself,
  corrected since: `wide-inspector` named a text that wraps, and a tab was read 0.3 s after its key.
- Stage 6: `reports/T-0051/stage6.md`. Stage 7 does not run: the change touches no workflow, dependency or guard
  script. Stage 8 is the baseline run above.
- `real-server`: the Tool call with a wrong argument answers 500 (OQ-019 in `.proj.specs/OPEN-QUESTIONS.md`); the scenario
  only needs two runs with different steps.
- **Merged on 2026-12-22** as `60371a8`, by squash, https://github.com/schola-cantorum/cantus/pull/99; same tree as its head `048a21b`. The user: 「merge #99」, as the session of this ticket noted it down then (a local note). Added at the epic's close-out, 2026-12-27, from GitHub and that note.
