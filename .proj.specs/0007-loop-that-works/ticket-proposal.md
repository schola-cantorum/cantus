# Epic 0007: proposal for its tickets

A proposal for stage 4, not an approval; ids are given when the user approves the cut. Rows and criteria: `traceability.md`, `spec.en.md`. Each ticket brings its pages, its lines of the guide and the CHANGELOG, and its own stage 8. A first cut into five tickets was challenged on 2026-12-31 and changed; the objections and answers are at the end.

| | Ticket | Shows | Rows | Criteria | After |
|---|---|---|---|---|---|
| A | Python 3.12, `outlines` apart, `0.8.0.dev0` | `pip` on 3.12 installs the wheel, on 3.11 it takes 0.7.3 | K1 to K5 | 11 | |
| B | What a model says is understood | a reply with thinking or a fence is read; a cut-off one says so; a model that refuses `system` still answers | P1 to P12; L1 to L7; D7, D10 | 04, 09 | A |
| C | The prompt states the format, and a student can replace it | **a local model uses a Tool and answers, for the first time**; a pirate | M1 to M13; D1 to D6, D8, D9; K10; section 4 | 05, 06; 13 | B |
| D | `max_retries`; `async def` refused | a run that ends after four mistakes; a Tool that says why it cannot run | N1 to N8; A1 to A3; E1; V1, V2 | 08, half of 07 | A |
| E | `allow_tool` | a student is asked before a file is deleted, also when a page's JSON came back as a call | C1 to C23; V3, V4 | 01 to 03, half of 07, 14 | C, D |
| F | The guide as a whole, records, the last runs | the epic's last check | S1 to S7; K6 to K9 | 10, 12, 13 once more | E |

- **Order:** A; then B beside D; C after B; E; F. B and D touch different files but for the guide and the CHANGELOG. C and D meet in `cantus/core/agent.py` (constructor and `step` against `run` and dispatch); whoever lands second runs its checks again.
- **The first ticket that lets a local model use a Tool** is C, two after A. B alone does not: without the format in the prompt no model answers in it. Both in one ticket would be 43 rows.
- **AC-13** runs in C as a whole, because B has brought the limit and the end of `MLXChatModel`. The run in F counts for the release. A run below the mark goes to the user in both.
- **`allow_tool` is alone** because each review and each attack found something new there. Until E lands no page names it.
- **Size:** 5, 21, 22, 15, 25 and 11 rows. Of the 21, 12 are one function that reads a reply; of the 25, 11 only show what the check does not cover.
- **Repairs of 0.7.3:** A writes down the last commit of `main` before it. The branch is made only when it is needed.
- **F waits for the user once:** the Charter's two sentences (K8) change through `/grill-with-docs`, which only the user starts. F also changes a docstring, a comment and a test in `cantus/`, so it has a test plan.

## Pages

| Page | Ticket |
|---|---|
| install pages, READMEs, `llms.txt`, notebooks (K1); "0.8.0 was not verified on Colab" on the five pages that the spec names | A |
| `model-providers.md` (limit, end, `system`), what a reply may hold in `core/agent.md`, `core/event-stream.md`, `cookbook/errors.md` | B |
| the new page on the assembler, `protocols/identity.md`, "an agent asks only for `generate(prompt)`" on the pages that say so, the numbers of the trial, Traditional Chinese names | C |
| `max_retries` and the new observations in `core/agent.md`, `core/event-stream.md`, `cookbook/errors.md`, `overview.md`, both quickstarts; `protocols/validator.md`, `protocols/debug.md`; E1 in `protocols/serve.md` | D |
| the check in `core/agent.md`; `protocols/tool.md` with the line of V3 and V4; `protocols/analyzer.md`, `memory.md`, `adapters.md`, `workflows.md`, `serve.md`; the text for `_dispatch_skill` | E |
| what the search of AC-12 still finds; `max_iterations=12`; the guide read from end to end | F |

## Questions of the user, and the tickets that wait for them

| Question | Ticket |
|---|---|
| Split the epic again? Who settles the test plans? | all |
| U9, U10 (reading rule) | B |
| U5 (1,024 tokens) | B |
| U2 (`step`), U6 (two Tools) | C |
| U3, U4 (`async def`) | D |
| U1, U7 (`allow_tool`) | E |
| U8 (0.7.4), the holiday, what is left out first | none; before the release |

If time is short, the proposal is to leave out nothing of A to E and to move the page work of F that is not about 0.8.0 to a maintenance ticket.

## P2 findings not taken

By their ids, with the reason in `review/round-1.md`, `round-2.md`, `attack.md` and `attack-2.md`: round 1, 4-F11 (the check wraps a mixin's method in place), 1-11 (a positional-only parameter beside `**kwargs`; now named in C23), 4-F17 (a parameter `self` of an imported Tool: the Tool does not run); attack 2, P2-5 (`_debug_thought`). To a ticket as a test: 1-20 (`PromptContext` is frozen) to C, 1-17 (c) of round 2 (a string annotation) to D, the rest of finding 8 of the first attack to D. All others have a row.

## The challenge of the first cut

By `harness-challenger`, 2026-12-31, on five tickets; verdict: *with conditions*. The user gets the report in full from the coordinating session.

| # | Objection | Taken? |
|---|---|---|
| O1 | the default prompt makes a model whose template refuses `system` raise; our MLX pages name one | **yes**, shown by a run with a template of that kind; D10 |
| O2 | Chinese questions did much worse: 2 of 5 against 8 of 8 | **yes**, counted again by script; "Not verified", the page, the list for the user |
| O3 | the mark of AC-13 counts four questions that need no Tool | **yes**: Tool questions, Chinese ones and 17 to 24 are recorded beside it. The mark stays, because it was fixed before the first run |
| O4 | Ollama, our recommended way on every system, is not tried | named under "Not verified"; a run needs an installation and a download, so the user decides |
| O5 | open questions that the user does not see | **yes**: U10 and "Still to be answered" in `requirement.md` |
| O6 | the reasons against a split were partly untrue | **yes**, corrected in `round-2.md` |
| O7, O8 | the seam between the old B and C; AC-13 without the MLX rows | **yes**: the assembler stands whole in C, the MLX rows before it |
| O9 | the claim on where tickets meet | **yes** |
| O10 | the old D was too large | **yes**: `allow_tool` has its own ticket |
| O11 | A first is weakly founded | kept: K5 wants the `dev` version from the first merge on, and every later test then runs once on the right Pythons. It costs students nothing, since all wait for the holiday |
| O12 | the branch for 0.7.x is not needed beforehand | **yes** |
| O13 | the spec called things done that were not | **yes** |
| O14 | P2 findings by id | **yes**, above |
| O15 | the withheld finding has no place here | on purpose: it stays out of the repository. The coordinating session tells the user, with a proposal |
| O16, O17 | pages by ticket; F is more than a close-out | **yes**, above |
| O18 | nothing in Chinese for the user | **yes**: `spec.zh-TW.md`, the section below |
| Alternative: a fresh reader reads the whole final text | | not taken: `docs/agents/review.md` forbids to review a third version under another name. Each ticket's test plan is challenged instead |
| Alternative: run `trial7.py` with the real model before the approval | | not now: the coordinating session keeps model runs for changes of the prompt or the rule. It is the first thing that C does |

## 給使用者（zh-TW）

建議拆成六張票。每張票做完時，你會看到：

| 票 | 做完之後 |
|---|---|
| A 換到 Python 3.12 | 3.12 可以安裝新版；3.11 的人用 `pip` 會自動裝到 0.7.3 |
| B 讀懂模型的回答 | 會先思考的模型，回答能被接受；回答被截斷時會提醒；不接受 `system` 角色的模型也能用 |
| C 新的預設 prompt | **本機模型第一次能用工具並回答**；學生可以換掉組 prompt 的方式 |
| D `max_retries` 生效 | 模型連續犯同樣的錯，執行會結束並說明；`async def` 的工具會說明為什麼不能用 |
| E `allow_tool` | 每次執行工具前先問學生；網頁上的 JSON 被當成呼叫時也會問 |
| F 收尾 | 完整的升版指南、最後一次真模型與 Jupyter 測試；其中 Charter 的兩句話要由你啟動 `/grill-with-docs` 修改 |

順序：先做 A；B 和 D 可以同時做；B 之後做 C；再做 E；最後做 F。

沒有採用的小問題有四個，都不會讓工具在沒問過的情況下執行，編號與理由列在上面「P2 findings not taken」。
