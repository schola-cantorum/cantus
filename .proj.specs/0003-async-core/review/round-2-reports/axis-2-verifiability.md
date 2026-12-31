# Stage 3 對抗式審查：epic 0003 async core，axis 2（Verifiability），round 2

- Packet commit：dispatch 指定 `ad1fe33e9bf77afcdc6ef2dd2c87474929c78a36`。我沒有 shell，不能跑 `git status`。我只讀到 worktree 的 HEAD 指向 `refs/heads/specs/0003-async-core`，reflog 最後一筆含 `ad1fe33e`（*read*）。工作樹是否乾淨，請 parent 另外確認。
- 本報告沒有執行任何程式。所有「程式會怎樣」的陳述都是 *read*；引用 packet 內既有輸出檔時，寫成「*read* 某次 *run* 的紀錄」。
- 沒有開啟 `review/round-*.md` 與 `review/round-1-reports/`，只在 Glob 的檔名清單看到它們存在。
- Host 自動載入了使用者的 memory 索引與全域規則。沒有任何 finding 依據它們。

以下縮寫：spec = `.proj.specs/0003-async-core/spec.en.md`，trace = `.proj.specs/0003-async-core/traceability.md`。

## 1. Inputs read

| # | 項目 | 狀態 |
|---|---|---|
| 1 | `spec.en.md` | read |
| 2 | `traceability.md` | read |
| 3 | ADR-0016、ADR-0015（含 amendments） | read |
| 4 | `requirement.md` | read |
| 5 | `reports/user-questions.md` | read |
| 6 | `reports/prototype-loop/` 的 `README.md`、`runner.py`、`results-caller.txt`、`results-kernel.txt` | read |
| 7 | `reports/prompt-trial/README.md` | read |
| 8 | `reports/windows-ctrl-c-probe/README.md` | read |
| 9 | `AGENTS.md`（host 載入的全文）、`CONTEXT.md` | read |
| 10 | ADR-0013、0017、0018、0019 | read |
| 11 | `docs/agents/review.md`、`workflow.md` | read |
| 12 | OQ-010、011、013、015、019、022 | read（OQ-015 讀到第 718 行，後面幾行未讀） |
| 13 | `core/agent.py`、`observation.py`、`registry.py`、`protocols/tool.py`、`debug.py`、`_common.py` | read |
| 14 | `model/bridge.py`、`chat.py`、`loader.py`、`providers/mlx.py` | read |
| 15 | `serve/app.py`、`serve/introspection.py`、`cantus/adapters/` 全部 11 檔 | read |
| 16 | `tests/test_agent_tools.py`、`tests/legacy/test_dispatch_override_guard.py`、`tests/test_tool.py` | read |
| 17 | `core/agent.md`、`protocols/identity.md`、`protocols/analyzer.md`、`pyproject.toml`、`test.yml` | read |

額外讀的檔：
- prototype-loop：`runner2.py`、`child2.py`、`child3.py`、`values.py`、`locks.py`、`kernel.py`、`agentp.py`、`results-script.txt`、`results-repairs.txt`、`results-other.txt`
- prompt-trial：`loop.py`、`trial.py`、`results-loop.txt`
- reading-rule：`README.md`、`compare.py`、`results.txt`
- windows-ctrl-c-probe：`results.txt`、`ctrl_c_child.py`、`ctrl_c_parent.py`
- `cantus/grammar/tool_call.py`、`cantus/core/event_stream.py`、`tests/agent_helpers.py`、`tests/docs/pages.py`（前 75 行）、`docs/agents/runtime.md`
- 以 Grep 查 `cantus/workflows/`、`cantus/__init__.py`、`tests/adapters/test_mcp_server.py`、`docs/site/`、workflows

## 2. Completion status

`complete`（限 axis 2）。

## 3. Findings

沒有 P0。沒有找到「appropriately」「reasonably」「as needed」「where possible」這類字眼。共 12 件 P1、15 件 P2。

### P1

**F1. AC-04 的時限從哪一刻起算，兩處寫法互斥**
- 位置：spec:114 對 spec:121（AC-04）。
- 違反：不需詮釋即可判定。
- 證據（*read*）：
  - spec:114：「A test measures from the moment the child has printed that the code in question began」。
  - spec:121：中斷在「1 s after the code began」送出，I1、I5、I18 的 `KeyboardInterrupt` 要在「within 1 s」離開 `run()`。
  - 照 114 起算，期限在送出訊號的同一刻就到，正確的實作也不會過。probe 的紀錄正是從 READY 起算 1.01 至 1.08 s（`windows-ctrl-c-probe/results.txt`）。
  - I2、I3 的 3 s 同理：1 s 加 2 s 的 grace 已經用完，I3 還要加 poll。
  - 照「從送出訊號起算」才合理，但 spec 沒有這樣寫。另外「these limits are not stretched」又禁止放寬。
- 影響：同一個結果，兩個測試作者可以判出相反的結論。
- 信心：high。要求等級：P1。嚴格照字面讀接近 P0，但改一句話即可解決。

**F2. AC-04 的全稱句「之後清單最多增加一」與它自己列的 rows 相反，而且沒有觀察時間**
- 位置：spec:121；trace:111（I6）、112（I7）、127（I22）。
- 證據（*read*）：
  - AC-04 寫「After it, a list that each step writes to grows by at most one」，適用 I1 至 I8、I15、I18 至 I20、I22。
  - I6 期望「nothing happens to that run」，I7 期望「the run goes on」，I22 在 SIGINT 被忽略時「as in 0.7.3」（run 繼續）。這三列的清單必須繼續增加。
  - 觀察多久沒有寫。`child3.py` 用 1 s 與 0.1 s 的 step。若一個 step 比觀察時間長，run 沒停也會通過，也就是 vacuous。
- 影響：I6、I7、I22 無法同時滿足 row 與 criterion。I19 的判定取決於 spec 沒有固定的值。
- 信心：high。要求等級：P1。

**F3. I20（`run()` 的最初幾 ms 被中斷）沒有可用的 protocol**
- 位置：trace:125；spec:121。
- 證據（*read*）：
  - AC-04 對所有 rows 規定訊號在程式碼開始後 1 s 送出，I20 卻要求最初幾 ms。
  - 這是競態，單次嘗試說明不了什麼。prototype 每版 Python 試了 648 至 657 次（`results-repairs.txt`），但 spec 沒有固定次數。
  - 沒有 vacuity rule：要有多少次中斷真的落在 `run()` 裡才算數？prototype 也只印總次數，沒有印其中幾次真的得到 `KeyboardInterrupt`。`child3.py` 有 `got` 變數，但不輸出。
- 影響：訊號全部落在 `run()` 之前或之後時，測試照樣是綠的。
- 信心：high。要求等級：P1。

**F4. AC-14 (b) 的及格線是 spec 沒有固定的值，也沒有下限**
- 位置：spec:131。
- 證據（*read*）：
  - 及格條件是「at least as many end as wanted as the last trial before the tickets recorded, minus two」。那次 trial 還沒做：`prompt-trial/README.md:28` 說「The rule of the spec has not been measured in whole runs」，trace:235 說規則的最後一行與 row 6 的 `repr`「not yet tried」。
  - 沒有下限。若 trial 是 16 題中 4 題，及格線就是 2。0.7.3 的 control 要「more than two」才作廢，所以產品與 control 同為 2 題時，AC-14 會通過，User Story 1（spec:24）卻沒有達成。
  - 兩次的 protocol 也沒有保證相同：`loop.py` 每題最多 5 turns（第 49 行），AC-14 用 `Agent.run` 的預設值，也就是 8。
- 影響：epic 的主要成果可以在沒有改善的情況下判為通過。
- 信心：high。要求等級：P1。

**F5. AC-14 (b) 有四題不存在，它們的「as wanted」也沒有定義**
- 位置：spec:131。
- 證據（*read*）：
  - 「four that need two Tools one after the other」的題目、所需 Tool、期望事實，spec、trace 與 `reports/` 都沒有。
  - 「"As wanted" is that script's test」。該腳本只比對一個 Tool 與一個事實：`want[0] in used and want[1].lower() in o.answer.lower()`（`loop.py:54`）。它沒有「兩個 Tool 都用過、依序」的概念，`DATA` 裡也沒有這種題目的資料。
- 影響：16 題中 4 題的對錯由事後寫題目的人決定。
- 信心：high。要求等級：P1。

**F6. 幾個 stage 8 protocol 還沒有在 baseline 或 prototype 上跑過，spec 把它延到 freeze 之後，卻沒有說這偏離了 workflow**
- 位置：spec:138（AC-21 a、b）、spec:131（AC-14 b）；規則在 `workflow.md:65-69`（「gets a feasibility probe before the spec freezes … with a control run」）。
- 證據（*read*）：
  - Linux：`prototype-loop/README.md:4-5`「Not run: Windows, Linux」。AC-21 (a) 卻要在 Linux 驗 R1、R4、W7、I1 至 I5、I8、I13、I18。
  - Windows：probe 只試了一個 `run()` 形狀的 child，版本是 3.10 與 3.13；README:12「it does not test cantus itself」。AC-21 (b) 要 3.12 與 3.13，且含 I2（非同步清理）與 I8（Tool 還在跑時行程結束），這兩列從未在 Windows 跑過。
  - AC-14 (b)：新的 reading rule 從未跑過 whole run。
  - spec 改成「Before the ticket … starts」才跑，沒有標明這是例外。
  - 相對地，(c) kernel 已在 macOS 用 prototype 跑過（`results-kernel.txt`）。
- 影響：若 I2 或 I8 在 Windows runner 上無法這樣驗，要到 ticket 階段才發現。
- 信心：high。要求等級：P1。

**F7. AC-21 的 (c)、(d)、(e) 沒有 control 也沒有 vacuity rule**
- 位置：spec:138。
- 證據（*read*）：
  - 只有 (b) 寫「with their control」，(a) 與 (b) 有 0.7.3 的預跑。
  - (c) kernel 的 I1 沒有說要跑沒有中斷的 control。AC-04 的 vacuity 又以「the parent has no record of having sent the signal」為準，沒有說 `jupyter_client` 的 `interrupt_kernel` 算不算。
  - (d) A6 沒有說 0.7.3 該失敗。0.7.3 的 endpoint 直接回傳 `tool_instance.run(**body)`（`app.py:415`、`433`），正好可以當 control。
  - (e)「one question with a Tool: the answer holds the Tool's fact」沒有指定哪一題、事實是什麼、失敗能否重跑，也沒有說模型未下載時算什麼。1.7B 的模型在 12 題中本來就會漏一題（`results-loop.txt`）。
- 影響：(e) 一次的成敗是偶然，(c) 可能空過。違反 `workflow.md:67-69`。
- 信心：high。要求等級：P1。

**F8. `threading.get_ident()` 不能證明「每次呼叫是新執行緒」**
- 位置：spec:120（AC-03）、spec:125（AC-08「each reports a thread that did not exist before」）、trace:87（W1「a new daemon thread for each call」）。
- 證據：
  - *read* 某次 *run* 的紀錄：`results-kernel.txt:45-46`（daemon 模式，也就是每次呼叫一條新執行緒）中，兩個不同 cell 的呼叫回報同一個 thread id `6331478016`。
  - `runner.py:61-69` 顯示該模式每次都 `threading.Thread(...).start()`。
  - Python 官方文件也說 thread identifier 在執行緒結束後可能被重用（一般知識，packet 沒有這份文件）。
- 影響：連續兩次呼叫 id 相同，正確的實作看起來像共用執行緒，會誤判失敗。反過來，id 相同也無法抓出真的用了 pool 的實作。W3「one daemon thread per model object」同樣會受模型輪替影響。
- 可行方向：比 `threading.current_thread()` 物件本身並保留參照，或用 thread-local 標記。
- 信心：high。要求等級：P1。

**F9. O7 的「a `def` `_dispatch_tool` ends in T10」沒有可判定的期望**
- 位置：trace:201（O7）、202（O8）、59（T10）；spec:100。
- 證據（*read*）：T10 的文字是「must return an Observation, got <type name>. Did you forget "await" …」。事後掛上的 `def` override 有兩種常見形式，都對不上：
  1. 直接回傳 Observation，例如現有測試的 `Gatekeeper`（`tests/test_agent_tools.py:421-424`）。T10 會變成「must return an Observation, got ToolErrorObservation」，自相矛盾。
  2. `return super()._dispatch_tool(action)`，回傳 coroutine。loop 只要照常 `await` 就得到合法的 Observation，沒有理由出現 T10。spec:100 則說「returns a coroutine or `None` raises T10」。它若要在這裡成立，實作得先檢查函式是不是 coroutine function，而這條規則沒有寫。
- 影響：測試作者無法知道哪個輸入該得到 T10、`<type name>` 是什麼。它守的是學生的權限檢查。
- 信心：high（文字矛盾），medium（實作者會怎麼選）。要求等級：P1。

**F10. R10 是沒有邊界的全稱句**
- 位置：trace:79；spec:134（AC-17，criterion 空白）。
- 證據（*read*）：「Everything said of `run()` about threads, interrupts, models and T6 holds」。沒有列出 `step()` 要通過哪些 rows。spec:113 的前言只說 rows 適用於 `run()` 與 `arun()`，沒有 `step()`。
- 影響：只測一個 `step()` 的 happy path 和重跑約 40 列，都能自稱通過 AC-17。`step` 是公開方法，trace:32 又說 loop 不呼叫它，所以別的 AC 不會順便涵蓋。
- 信心：high。要求等級：P1。

**F11. K6 與 AC-20 的「its code runs in CI」對多個列出的頁面現在不成立，而且沒有例外規則**
- 位置：trace:228（K6）、spec:137（AC-20）、spec:170-181。
- 證據（*read*）：
  - CI 的頁面清單 `tests/docs/pages.py:28-44`（`IN_SCOPE_PAGES`）沒有 `protocols/debug.md`、`protocols/identity.md`、`protocols/adapters.md`、`overview.md`、`quickstart.md`、`model-providers.md`、`tui.md`，也沒有新的 prompt assembler 頁。該檔自稱讀「One English page」，不含 `zh-tw/` 鏡像。
  - `adapters.md` 用到 LangChain、dspy、MCP，而 `test.yml:77` 只裝 `dev,serve,providers,tui,huggingface`。
  - 有 `vv:skip` 的區塊（例如 `workflows.md` 5 處、`quickstart-desktop.md` 3 處）算過還是不過，沒有寫。
- 影響：AC-20 照字面不會通過；放寬到哪裡由 reviewer 自己決定。
- 信心：high（清單），medium（作者是否打算擴充）。要求等級：P1。

**F12. AC-20 要 reviewer 確認「the sentence that the list below asks for」，但清單多半只有主題，沒有句子**
- 位置：spec:137、168-183。
- 證據（*read*）：
  - 「what is counted」、「thinking models」、「instances」、「`max_retries`, `pre_hook` and dicts where they are named」只是主題，沒有說要主張什麼。
  - spec:183 的 `README.md`、`docs/quickstart-desktop.md`、`AGENTS.md`、`docs/api/` 完全沒有說要寫什麼。
  - 「Every page that names Colab as a place to run cantus」沒有列舉。Grep 在 `docs/site/` 命中 23 檔，含設定檔與鏡像，哪些算是「a place to run」要詮釋。
- 影響：同一頁兩個 reviewer 可以判出不同結果。
- 信心：medium。要求等級：P1。

### P2

**F13. I10「in the same turn of the loop」照字面不成立，也無從量測**
- 位置：trace:115；AC-08（spec:125）沒有補上判準。
- 證據：asyncio 的 `Task.cancel()` 是安排在事件迴圈的下一輪拋出 `CancelledError`（一般知識，未 *run*）。
- 影響：嚴格的測試會判正確的實作失敗。可改成「不等 Tool 結束，X s 內」。
- 信心：medium。P2。

**F14. 兩個 budget 沒有被它們指名的 AC 檢查**
- 位置：spec:196-198。
- 證據（*read*）：
  - 「2 ms per call … checked by the 500 calls of AC-01」，但 AC-01（spec:118）只有執行緒數，沒有時間。「over the work itself」要減掉什麼也沒有定義。
  - 「looks for a signal at least every 0.1 s … AC-04」：AC-04 的上限是 1 s，poll 設 0.8 s 也會過。
  - 引用也對不上。「0.1 ms on 3.13」寫著來自 `results-script.txt`，該檔 caller 模式的 3.13 是 0.30 ms；0.09 ms 在 `results-repairs.txt`。
- 信心：high。P2。

**F15. AC-08 前半段對錯誤實作幾乎沒有鑑別力，CI 放寬是否適用也不清楚**
- 位置：spec:125、114。
- 證據（*read*）：N = 執行緒池上限加 1，所以 `asyncio.to_thread` 只需兩輪，約 2.0 s，剛好落在「within 2 s」的邊緣。spec:114 說有 control 的不放寬，但 AC-08 的 control 只針對後半。若前半在 CI 放寬成 4 s，`to_thread` 會通過。
- 信心：high。P2。

**F16. AC-08 的 control 與 Testing Decisions 相衝**
- 位置：spec:125 對 spec:187。
- 證據（*read*）：control 要「with `asyncio.to_thread` instead」，必須換掉 runner 內部；187 說「no test reaches into the runner」。沒有說 control 是 mutation、獨立腳本，還是引用 prototype 的紀錄。
- 信心：medium。P2。

**F17. T9「once per wait」用寫出的時限驗不出來**
- 位置：trace:90、spec:126。
- 證據（*read*）：只說「between 5 and 6 s」。每 5 s 警告一次的錯誤實作，要等超過 10 s 才會現形，spec 沒有規定等多久。
- 信心：high。P2。

**F18. 模型執行緒的結束沒有期限**
- 位置：trace:88（「ends when the model object is gone」）、spec:126（「leave no thread behind」）。
- 證據（*read*）：沒有說丟棄後多久內。這條生命週期也沒有 prototype，因為 `locks.py` 走 `R.blocking`，每次都開新執行緒。
- 信心：high。P2。

**F19. 多個 rows 要量時間卻沒有數值**
- 位置：trace:97（W12「the wait ends」）、100（W16「waits as long」）、120（I15 等多久才算「waits」）、109（I4 沒有上限）、73（R4「wait for each other only for …」）；對應的 criterion 空白或沒有提。
- 證據（*read*）：prototype 印的是 0.00 s、0.9 s of its 1 s，spec 沒有把容許值固定下來。
- 信心：medium。P2。

**F20. I18 的第二個訊號沒有時點，「within 1 s」從哪個訊號算也沒寫**
- 位置：trace:123、spec:121。
- 證據（*read*）：`child3.py` 用 0.5 s 的間隔，spec 沒有。
- 信心：high。P2。

**F21. I4 照字面要求 uvicorn，「Not verified」又說沒有驗證**
- 位置：trace:109 對 spec:206（「uvicorn's handler with `run()` inside a request」）。
- 證據（*read*）：spec:113 說 AC 指名的每一列「holds as written」，I4 括號內列了 uvicorn。
- 影響：AC-04 無法完整判為通過。
- 信心：medium。P2。

**F22. AC-01 的「Equal streams」沒有定義比較方式**
- 位置：spec:118。
- 證據（*read*）：
  - 0.7.3 與 0.8.0 不能在同一個 process，只能比序列化結果；序列化後 `isinstance` 無法套用。
  - 事件是 dataclass（`observation.py:36-47`），預設的 `==` 要求同一個類別，所以新的子類不等於 `ToolErrorObservation`。
  - `last_action_summary` 是 `repr`（`agent.py:306`），`partial_state` 也含事件，失敗驗證若是最後一個事件，差異會傳進去。例外條款沒有涵蓋這一點。
- 信心：medium。P2。

**F23. 幾個 texts 沒有固定，沒辦法逐字比對**
- 位置：trace 2.1 與相關 rows。
- 證據（*read*）：
  - T8 的「<framework or class>」對四個 adapter、五個 workflow 類別各填什麼沒有寫。
  - V5「args validation failed after pre_hook: ...」的省略號，缺引數時的內容不明。
  - trace:62 的 `_dispatch_skill` 訊息「keeps its text of 0.7.3 but for the form of the method, which is T5's」。現行測試是逐字比對（`test_dispatch_override_guard.py:83-93`），新字串卻要自行拼。
- 信心：high。P2。

**F24. P8 對「no `str`」的期望值不明**
- 位置：trace:177。
- 證據（*read*）：
  - `detail` 要填「<error type>」。`None` 可推為 `TypeError`，但 `bytes` 在 `json.loads` 不會出錯（一般知識），於是沒有 error type 可填。
  - `raw_output_preview` 對非字串要放什麼也沒寫；現行 `raw[:500]`（`agent.py:470`）對 `None` 會拋例外。
- 信心：medium。P2。

**F25. A7 對 `export_as_mcp_server` 的部分沒有說在哪個表面判定**
- 位置：trace:139、spec:128（AC-11 空白）。
- 證據（*read*）：
  - `cantus/adapters/__init__.py:9-10` 與 ADR-0016:72 說 `run()` 對 SDK 1.x 是壞的，修復屬 epic 0004。
  - 包裝函式是 `_start_server` 內的私有閉包（`mcp.py:61-64`）。`tests/adapters/test_mcp_server.py` 沒有呼叫 Tool 的測試。
- 影響：只能用假 SDK 驗，spec 應該明說，免得被讀成在真的 MCP server 上驗過。
- 信心：medium。P2。

**F26. AC-19 對 K1 的「a search over the files that K1 names」沒有搜尋式，也沒有期望結果**
- 位置：spec:136、trace:223。
- 證據（*read*）：
  - `AGENTS.md:193` 的「Python 3.11 or later」是 `verify-project.py` 的需求，留著或改掉都說得通。
  - 「the install pages of `docs/site/`」沒有列舉。`quickstart-agent.md:9` 也寫「3.10 or newer works」，但 spec:181 要改成 3.12 的頁面清單沒有它，它只在 179 為別的主題出現。
- 信心：high。P2。

**F27. 其餘較小的判定缺口**
- a. **AC-23**（spec:140）要比對「base classes, frozen … as in section 2」，但 trace:40 的 `MaxRetriesObservation(...)` 括號是欄位，沒有寫 base class，frozen 也只有 `PromptContext` 有寫。信心 high。
- b. **M9、A9、V11** 是行為主張（「no lock」「not caught or translated」「not noticed」），卻只由 AC-20 的頁面句子驗收。`review.md:9-11` 要求沒有 *run* 過的東西不寫進頁面。信心 high。
- c. **A3**（trace:135）要 `async def` 拋 `StopIteration` 時與 0.7.3 的 `def` 得到相同 observation，也就是 `StopIteration: …`。I17 自己說 Python 會把它變成 `RuntimeError`，cantus 必須還原。`runner2.py:80-82` 沒有還原，prototype 也只試了同步版，row 沒有標明這點。信心 medium。
- d. **I21** 列在 AC-06，判準是「the second `run()`」，但該列只講 `arun()` 並說它結束整個程式，沒有第二個 `run()`。信心 medium。
- e. **R8** 沒有說 fork 發生在什麼時刻。要測到「locks of the child」，fork 時 parent 必須正有一個 generation 持鎖；prototype 只試了閒置的 loop，trace 也自承「*P* for the loop」。Windows 沒有 fork，AC-02 沒有寫適用系統。信心 high。
- f. **K9** 的「accepted when the last ticket lands」在最後一張票合入之前無法判定，AC-20 又由票來關。信心 medium。
- g. 頁面要寫「2.7 s for a Tool of 2.5 s」（spec:172），數字來自 prototype。AC-21 (c) 沒有在成品上重測 `await arun()` 的中斷。信心 high。

## 給 parent 的摘要

- 最值得先處理的是 AC-04（F1 至 F3）與 AC-14 (b)（F4、F5）。兩者各缺一組固定值：起算點、觀察時間、嘗試次數；題目、期望事實、最低及格數。都是改字或補表就能解決，不需要改設計。
- F6 需要的是決定：在 freeze 前補跑 probe，或在 spec 明說這是對 `workflow.md` stage 2 的例外。
