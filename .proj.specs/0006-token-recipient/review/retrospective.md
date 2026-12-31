# Epic 0006 — retrospective

Close-out step 3 for epic 0006 (who receives the token of `cantus tui`), written on 2026-12-30 after T-0089, the last ticket, landed (`main` at `2b0fbbe`). Agile principle 12: what to change about how the next epic runs.
**Status: five proposals, none adopted.** The user decides on them; the coordinating session passes them on. The Chinese text is at the end.

Paths without a folder are under `.proj.specs/0006-token-recipient/`; "86/stage6" is `reports/T-0086/stage6.md`. The counts were taken from the records by a fresh agent that ran nothing; the numbers of GitHub by the main session. *Inferred* marks a reading of ours.

## The epic in numbers

| | |
|---|---|
| Scope | 17 acceptance criteria, 76 matrix rows, 5 tickets; pull requests #136 (spec), #148, #152, #153, #155, #156; from 2026-12-29 04:18 to 2026-12-30 07:17 UTC |
| Lines added in the five ticket pull requests | `cantus/` 706, `tests/` 4,350, everything else (records, pages, probes) about 10,300 |
| Stage 3 | round 1: 0 P0, 28 P1, 54 P2. Round 2: 0 P0, 8 P1 (6 subjects), 47 P2; the user kept one epic |
| Stage 6 | 205 finding ids in the first reviews, duplicates included; **21 reviews of fixes** with 98 graded findings, 7 of them P1 |
| Stage 7 | 62 candidates, none above LOW after filtering, 33 fixed |
| Mutations | 952 in the final records, no survivor; 728 of them on texts |
| CI | 38 runs on the ticket branches, 2 red: a guard of T-0093 that T-0086 met after `main` was merged in, and `mypy` with anyio 4.17 (T-0098), which was not the ticket's |
| The full run | every case in four environments on one build; the 0.7.2 control fails exactly what it has to (`reports/T-0089/stage8.txt`) |

## Observations

**1. A sentence that nobody had run travelled from record to record, and was false.** C-08 of `review/security-T-0086.md`, "a URL without a host sends its login to a proxy", had the confidence 0.85 and no mark that it was read only. The challenger of T-0089 asked for it, three members of the committee had it added to the user's question, the pages and the guide got it, and the user accepted it. The proxy gets not a byte (`reports/T-0089/login_without_host.txt`). It fell only when somebody ran it, after six documents and four reviews. The same kind: TR-06 "passes" on the old code on Windows (`ticket-rules.md`, section 3); 0.7.2 after `q` (89/stage6, S-3).

**2. Fixes made new mistakes, mostly in texts.** The records name three that a fix brought in (85/stage6, `security-T-0087.md` N-01, `security-T-0089.md` C-01); by our reading at least thirteen (*inferred*). T-0089 changed no line of the product and needed six reviews of its fixes, the most of all tickets. Typical is a new sentence that changes what "this" or "either" means in the next one.

**3. Records ran ahead of the facts, or behind them.** "Fixed" stood there before the record existed (89/stage6, F-1); mutation records were one commit old (87, 89) or from a checkout with changes (`reports/T-0087/mutations.txt`, first line); the contract list was missing at the first review of three tickets out of five (85, 87, 88/stage6).

**4. The harness was attacked last.** Stage 3 found seven faults in it in round 1 and more in round 2, one of them a P1. Its repair showed a trap for the product (a socket that was reset does not know its peer) and meant recording the baseline again (`reports/probe/README.md`).

**5. Tests of time went by the clock on the wall.** On a crowded computer they came near their limits after the pull request was open; two of T-0088's five reviews of fixes were about that only.

**6. What the system does was seen after the design.** Windows refuses when a listening server's queue is full (T-0086); on macOS a program can take `127.0.0.1` beside a server on `0.0.0.0`, after the committee had advised `0.0.0.0` (T-0087); `ssh -L` goes on when the port is taken (T-0089). Each was measured in minutes once somebody asked.

**7. The question to the user was corrected three times.** The committee sent the second draft back, 5 to 0; the user then saw a shortened form without the column "when to look again"; one point was too wide (observation 1). Twice our own words were written down as the user's (89/stage6, S-1 and H-1).

**8. What worked and should be kept.** A prototype that is run and attacked before the first test: T-0086's first one failed three orders of requests, and T-0088's first draft fell to a challenger with a shell. A fresh reader of the whole product diff who is not shown the author's list: eleven points that no record had. A control on the released version, which kept every run honest. No P0 at any stage.

## Known and without an owner

- `[b]`-like text is missing in the report of a mistake in CSS (accepted 2026-12-30).
- `reports/T-0087/mutations.txt` names a checkout with uncommitted changes; what they were is not recorded.
- The records of an epic have grown to about fifteen times its product code (*inferred* from the lines above). Proposal W-3 touches it; nothing else does.

## Proposals

At most five, those first that would have saved the most.

| Id | Proposal | File | From | Recommended |
|---|---|---|---|---|
| **W-1** | A statement about what the program or a system does is marked *run* (with its file) or *read*. A statement that is only *read* does not go into a page, a guide or a question to the user until somebody has run it | `docs/agents/review.md`; `docs/agents/workflow.md`, stages 6 and 7 | 1, 6 | adopt. It would have stopped C-08 on the first day |
| **W-2** | One of the reviewers of stage 6 or 7 has a shell and a copy of the checkout, and tries the claims that matter most. The others go on reading only | `docs/agents/claude-orchestration.md`, `docs/agents/review.md` | 1, 6, 8 | adopt. The committee's limits on what runs stay |
| **W-3** | Fixes of texts are collected and reviewed once, with their whole paragraph, before the push; after that only what a reviewer calls P0 or P1 gets another review. Fixes of code stay under today's rule | `docs/agents/workflow.md`, "Fixes after stage 6 or 7" | 2 | adopt. It would have saved about half of T-0089's six (*inferred*) |
| **W-4** | A small script stops stage 6 when a record is missing or not from the commit under review: mutation record, contract list, coverage table | `scripts/`, `docs/agents/workflow.md` | 3 | adopt, small. It is a new guard script, so stage 7 looks at it |
| **W-5** | A question to the user is stored word for word as it was sent, with the answer, in the ticket on the same day | `docs/agents/workflow.md`, stage 5; `docs/agents/review.md`, "Output" | 7 | adopt |

## 給使用者（zh-TW）

這個 epic 用五張票完成，每一關都沒有出現最嚴重等級的問題。花最多力氣的不是程式，而是反覆修正文字與紀錄。最值得記住的一件事：有一句話沒有人實際執行過，卻一路寫進頁面，也寫進你回答過的問題，最後才發現是錯的。

有五個流程上的提案，依照能省下多少力氣排列，都建議採用：

1. **沒有實際執行過的說法，不能寫進頁面，也不能拿來問你。** 每句說明程式行為的話，都標明是「執行過」還是「只讀過程式」。
2. **審查者裡至少有一位可以實際執行程式。** 現在的審查者大多只能讀檔案，所以抓不到第 1 項那種錯誤。
3. **文字的修正集中起來，只複查一次。** 這次光是文字就複查了六輪。程式的修正維持現在的規則。
4. **用一個小程式檢查紀錄有沒有齊全、是不是最新的。** 缺了就不能進入審查。
5. **問你的問題和你的回答，當天就一字不差地存下來。** 這次有兩處把我們寫的句子當成你說的話，後來才改正。
