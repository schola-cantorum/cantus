---
id: T-0051
title: The stage-8 harness for the TUI proves what it measures
epic: 0000-maintenance
status: processing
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
