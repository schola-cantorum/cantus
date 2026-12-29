**Q1｜A。** 0.7.3 先由 T-0091 說明現況。到 `0004-async-surfaces` 走 spec，加上棄用警告，指向 `Agent(model, tools=AutoMemory(backend).tools)`，並在後續移除舊別名的版本一併移除。函式目前回傳含 `commands` 的 dict，操作的是對話紀錄。題目引述的 Anthropic 工具操作檔案。B 會讓傳入的 backend 失去作用，C 會把回傳型別改成 list。API 是否拒收目前的 dict 仍是推論。`cantus/adapters/anthropic_memory.py:69–104`、`PLANS/T-0091-questions.md:8–25`

**Q2｜A，放進 0.7.3。** 讓模型看到「只計算符合條件的已儲存對話筆數，沒有刪除任何資料」，維持工具名稱、整數結果及四個工具的順序。協調場次已重現回傳 `1` 後仍可查到原文。是否真的刪除、各 backend 如何履行刪除，留給 session epic 評估 B。`cantus/protocols/memory_auto.py:98–106,126–153`

**Q3｜A，0.7.3，預設 2048。** `chat()`、`stream()` 都在呼叫端省略 `max_tokens` 時補值，明確指定的值優先。2048 是工程折衷，給 JSON 外層、工具引數和較長的繁中答案比 1024 多一些空間，也限制單次請求可生成的量。上限提高代表可能生成更多、費用更高，舊模型可接受的上限仍待驗證。`cantus/model/providers/anthropic.py:49–88`、`cantus/core/agent.py:330–336`

截斷時，直接呼叫 `chat()` 會收到部分文字及 `stop_reason="max_tokens"`，`stream()` 只會停止輸出。bridge 只交回文字。若 JSON 被截斷，`Agent` 會記下 `action_parse`／`json_syntax` 並繼續嘗試。一直未成功時，README 的寫法會列印 `MaxIterationsObservation`，沒有專門的 token 上限提示。`cantus/model/providers/_translate.py:168–206`、`cantus/model/bridge.py:40–46`、`cantus/core/agent.py:262–308,358–369`、`README.md:121–125`

**Q4｜0.7.3 修，與 Q3 分票。** 兩家可共用測試方式，各自驗收及回退。Google 的 `chat()` 和 `stream()` 都應將 `system_instruction`、`tools` 放入 `config`，合併呼叫端已有的設定。`tools` 的位置及原生工具結果的 `role="function"` 都要透過實際 SDK 驗證。協調場次只重現了 `chat()` 的 system 錯誤。此外，Anthropic 的 `stream()` 也缺相同的預設值。MLX 的真實 smoke 有明填 `max_tokens`，尚未涵蓋題目的預設 bridge 路徑。`cantus/model/providers/google.py:55–90`、`cantus/model/providers/_translate.py:222–252`、`cantus/model/providers/anthropic.py:75–86`、`tests/integration/test_mlx_smoke.py:22–29`

測試保留真 SDK，只攔 HTTP transport，用假金鑰及固定 JSON／串流回應，檢查序列化後的請求和解析結果。跑 README 的 `load_chat_model → bridge → Agent.run`，另直接測 `chat`／`stream` 的有無 system、原生工具及工具結果，驗證 Anthropic 預設與覆寫、Google 設定合併。每家在隔離環境跑 extra 最低及最新可解析版，涵蓋 Python 3.10、3.11，並確認舊程式會紅。現行 fake 接受任意關鍵字，Google 測試甚至把錯誤位置當成預期。`pyproject.toml:65–70`、`tests/providers/test_anthropic_adapter.py:26–33`、`tests/providers/test_google_adapter.py:31–44,127–141`

**Q5｜建議使用者逐票核准免 spec。** 三票都改變執行行為，須明確核准例外。票內寫清驗收條件，供獨立審查，保留核准測試計畫、程式碼與安全審查、實際入口驗證及發行關卡。若須改公開介面或 SDK 支援範圍，另請使用者裁決。`docs/agents/workflow.md:172–200,299–321`、`docs/adr/0013-release-gate.md:14–22`

```json
{"Q1":{"option":"A","when":"0004-async-surfaces 棄用，後續隨舊別名移除"},"Q2":{"option":"A","when":"0.7.3"},"Q3":{"option":"A","default":2048},"Q4":{"in_0_7_3":"yes","one_ticket_with_Q3":"no","test":"真 SDK，只攔 HTTP transport。最低與最新可解析版跑 README 入口及 chat、stream，檢查請求與回應。"},"Q5":"yes"}
```