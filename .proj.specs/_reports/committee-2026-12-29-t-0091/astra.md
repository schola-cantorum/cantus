**Q1．A，0004 開始棄用，與其他舊別名一起移除。**

目前回傳的四個命令操作對話紀錄（`cantus/adapters/anthropic_memory.py:80-104`），與題目查得的 Anthropic 六個檔案命令語意不同。B 讓傳入的 Memory 失去作用，C 改變回傳型別又保留容易誤解的名稱。API 是否拒收仍屬推論。

0.7.3 先修正文件，0004 經使用者核准後加入棄用警告，指向 `Agent(model, tools=AutoMemory(backend).tools)`，至少保留一個版本的遷移期。

**Q2．A，0.7.3；真正刪除留給 session epic 評估。**

建議給模型的描述更精確一些：

> Return the number of turns returned by recall(query). Nothing is marked or deleted. Never report that information was erased.

`delete` 只計算 `recall` 回傳筆數（`cantus/protocols/memory_auto.py:98-106`），甚至 `ShortTermMemory` 完全忽略查詢（`cantus/protocols/memory.py:90-92`）。因此連「符合條件的筆數」都不能保證。

保留四個工具與整數回傳值，測試模型實際收到的描述及操作前後紀錄相同。另須指出 `str_replace` 也保留原文（`cantus/protocols/memory_auto.py:72-87`）。A 降低誤導風險，仍無法保證模型不會謊稱已刪除。

**Q3．A，0.7.3，預設 2048 tokens。**

`chat`、`stream` 共用預設值，僅在呼叫者未提供時補入，保留明確指定的值（`cantus/model/providers/anthropic.py:57-86`）。同步修正第 9–10 行的契約說明。B 留待日後有跨供應商生成參數需求時設計。

2048 是工程取捨，未經實測。比 1024 多留一倍空間給 JSON、工具參數及較長的繁體中文答案，又比 4096 限制更多單次費用風險。依記憶，通常按實際生成量計費，舊模型的輸出上限各異。

截斷時，直接呼叫 `chat()` 可讀到 `stop_reason="max_tokens"`（`cantus/model/providers/_translate.py:188-206`），但 bridge 只取文字（`cantus/model/bridge.py:45-46`）。若 JSON 不完整，Agent 記錄 `action_parse/json_syntax` 並繼續嘗試，預設最多八輪。若一直失敗，README 印出 `MaxIterationsObservation`，讀者看不到明確的 token 上限原因（`cantus/core/agent.py:262-308,359-369`、`README.md:123-125`）。應補文件及截斷測試。

**Q4．兩者同一張 ticket，納入 0.7.3。**

兩者都使公開範例在送出請求前失敗，共用同一套驗收方式。這也是 Python 3.10、3.11 使用者最後一次取得修正的機會。

Google 的 `chat` 和 `stream` 都要修（`cantus/model/providers/google.py:59-88`）。依題目實測及 SDK 介面記憶，將 `system_instruction`、`tools` 合併進 `config`，保留既有設定；`tools` 位置仍須實證。現有測試甚至明確要求錯誤的位置（`tests/providers/test_google_adapter.py:140,173`）。

驗收建議：

- 分別安裝真正 SDK 的最低版與當時可解析的最新 `<1` 版，涵蓋 Anthropic 0.40、Google 0.3 起的範圍（`pyproject.toml:65-70`）。記錄實際版本，不能只測 lockfile。
- 使用假金鑰、封鎖外網，**只在 HTTP 傳輸層攔截**，讓真正 SDK 執行參數檢查和序列化。檢查送出的 JSON，回傳固定 HTTP／串流內容。
- 跑 README 的完整 Agent 路徑，有無 system 都測；另直接測 `chat`、完整消費 `stream`、有無 tools、預設及覆寫值。舊版必須重現失敗，修正版須取得正確答案。
- OpenAI、Groq 也有相同的寬鬆假物件（`tests/providers/test_openai_adapter.py:25`、`tests/providers/test_groq_adapter.py:29`），MLX 亦然（`tests/providers/test_mlx_adapter.py:53-63`）。這是測試盲點，尚無證據證明它們同樣故障。

**Q5．不建議免 spec。**

三項都改變執行行為，尤其 Q3 推翻明文規則，Q4 涉及既有 config 的合併語意。建議一份短 spec、兩張 ticket、保留各階段審查。ADR-0012 明定適用範圍，現有檢查也要求一般 ticket 具備 spec 和追溯矩陣（`docs/adr/0012-lightweight-path.md:12-17`、`tests/test_collaboration_workflow.py:129-136`）。若使用者決定特准，應明記例外，避免誤列為輕量變更。

```json
{"Q1":{"option":"A","when":"0004 開始棄用，至少一個版本後隨舊別名移除"},"Q2":{"option":"A","when":"0.7.3，session epic 再評估 B"},"Q3":{"option":"A","default":2048},"Q4":{"in_0_7_3":"yes","one_ticket_with_Q3":"yes","test":"真正 SDK 最低版與最新允許版，只攔截 HTTP 傳輸，驗證 Agent、chat、stream、system、tools、預設值及覆寫值"},"Q5":"no"}
```