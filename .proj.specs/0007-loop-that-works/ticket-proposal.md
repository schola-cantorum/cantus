# Epic 0007: proposal for its tickets

A proposal for stage 4, not an approval. Ids are given when the user approves the cut. Rows and criteria: `traceability.md`, `spec.en.md`. Each ticket brings its pages, its lines of the guide and the CHANGELOG, and its own stage 8.

| | Ticket | Shows | Rows | Criteria | After |
|---|---|---|---|---|---|
| A | Python 3.12, `outlines` apart, `0.8.0.dev0` | `pip` on 3.12 installs the wheel, on 3.11 it takes 0.7.3 | K1 to K5 | 11 | |
| B | The default prompt states the format, and a reply may think first | **a local model uses a Tool and answers, for the first time** | P1 to P12; M1, M9 to M13; D1 to D3, D6, D8; section 4 | 04, the default half of 05, 06; first run of 13 | A |
| C | The prompt assembler for students; the limit and the end of `MLXChatModel` | a pirate; a cut-off answer that says so | M2 to M8, K10; D4, D5, D7, D9; L1 to L7 | the rest of 05, 06; 09 | B |
| D | Objects for Tools; `async def` refused; `max_retries` | a Tool that reads `book.title`; a run that ends after four mistakes | V1 to V14, A1 to A3, E1, N1 to N8 | 07, 08 | B |
| E | `allow_tool` | a student is asked before a file is deleted, also when a page's JSON came back as a call | C1 to C24, P4 | 01 to 03, 14 | D |
| F | The guide as a whole, records, the last runs | the epic's last check | K6 to K9; S1 to S7 | 10, 12, 13 | C, E |

- **Order:** A, B, then C beside D, then E, then F. D and E change the same method, `_dispatch_tool`, so not at the same time. C touches other files than D but for `cantus/core/agent.py`, where it changes the constructor.
- **Why B is second:** it is the first ticket that helps a student. A comes first because every later test runs on the Pythons that it sets, and because it alone is small. B takes the removal of `_build_prompt` with its errors, so that no override is skipped on `main` for a while.
- **Before the first merge:** the branch `release/0.7.x`, if the user wants a repair of 0.7.3 to stay possible (U8).
- **Size:** B has 23 rows, of which 12 are one function that reads a reply; D 27, of which 9 are `max_retries`; E 24, of which 12 only show what the check does not cover; C 17. None is small. If B or D grows, the parts named here are where it is cut.
- P2 findings: `review/round-1.md`, `review/round-2.md` and `review/attack.md` name for each the row that took it; what was not taken is listed there and is shown to the user.

## 給使用者（zh-TW）

建議拆成六張票：A 換到 Python 3.12；B 讓本機模型第一次能用工具並回答；C 讓學生換掉組 prompt 的方式，並在回答被截斷時提醒；D 讓工具收到物件，並讓 `max_retries` 真的生效；E 是執行工具前先問學生的 `allow_tool`；F 是升版指南與最後的驗證。順序是 A、B，接著 C 和 D 可以同時做，再來 E，最後 F。
