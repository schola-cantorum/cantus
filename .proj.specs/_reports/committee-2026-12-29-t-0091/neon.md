### Q1. `expose_as_anthropic_memory_tool`：**選 A，排入 `0004-async-surfaces`**
- `cantus/adapters/anthropic_memory.py:99-104` 回傳含 `description` 與 `commands` 的 dict，與 Anthropic 現行 Memory tool 規格不符，實務上會遭 API 拒絕（推論，依 `PLANS/T-0091-questions.md:10-12`）。
- B 會忽略 `memory` 參數且與 cantus `Memory` 的 `Turn` 模型脫節；C 破壞回傳型別（dict 改 list）且名稱誤導；D 讓失效的公開 API 長期誤導學生。
- 建議發出 `DeprecationWarning` 並導向 `Agent(model, tools=AutoMemory(backend).tools)`。因涉及公開介面變更，須走完整 spec、CHANGELOG 與 migration guide，並由使用者核准，最適合併入 `0004-async-surfaces`；0.7.3 先由 T-0091 文件如實說明。

### Q2. `AutoMemory` 的 `delete`：**選 A，排入 0.7.3（B 留待後續 session epic 評估）**
- `cantus/protocols/memory_auto.py:99-103` 的描述宣稱「標記為已刪除」，但 `:105-106` 僅回傳 `len(recall(query))`，現行所有 backend 皆未刪除。教學情境下學生將 Agent 接上真實聊天平台時，模型可能誤向使用者保證個資已刪除，屬隱私風險（推論）。
- 選 A 僅將 description 改為如實說明「僅計算符合筆數，不會移除資料」，保留名稱與 4-tuple 解包相容性（避免破壞 `:153` 範例與既有程式碼），能在 0.7.3 立即止血。B 新增 `Memory` 公開介面，應留待後續 epic 走完整流程與使用者核准。

### Q3. Anthropic 缺少 `max_tokens`：**選 A，預設 `4096`**
- `cantus/model/providers/anthropic.py:49-88` 刻意不設 `max_tokens`（`:9-11`），導致 `ChatModelAsHandle.generate`（`cantus/model/bridge.py:40-46`）與 `Agent` 必定先報 `TypeError`。建議在 `AnthropicChatModel.chat` 與 `stream` 皆以 `setdefault("max_tokens", 4096)` 補預設值；呼叫端明示傳入時行為不變，且無須如 B 新增公開參數或修改 README。
- **為何是 4096**：Claude 3 全系列輸出上限為 4096 tokens，較新世代為 8192+（記憶），4096 是舊模型不會拒收的最大安全值；Anthropic 依實際輸出 token 計費而非上限預收（記憶），不會墊高短回覆費用，卻能容納繁中長回答（中文字 token 消耗較高，記憶）與大型 JSON action，避免 1024 容易腰斬。
- **截斷時讀者看到的結果**：直接用 Tier 2 `chat()` 時，`from_anthropic_response`（`cantus/model/providers/_translate.py:188-189,201-206`）會保留半截文字並設 `stop_reason="max_tokens"`；但透過 `ChatModelAsHandle.generate`（`cantus/model/bridge.py:45-46`）時 `stop_reason` 被丟棄，讀者只會看到無警告的半截文字（若斷在 JSON action 內則導致解析失敗，推論）。

### Q4. Google adapter：**0.7.3 修補，與 Q3 拆為兩張獨立 ticket**
- 0.7.3 是 Python 3.10/3.11 的最後一版，README 的 Anthropic 與 Google 範例皆不可留著 `TypeError` 收尾。建議分開成兩張 ticket：Q3 是反轉 docstring 策略的預設值設計，Q4 是 SDK 參數位置錯誤，分開較利於獨立審查與回退。
- `cantus/model/providers/google.py:64-67`（`chat`）與 `:84-87`（`stream`）皆將 `system_instruction` 與 `tools` 放於頂層；`google-genai` 要求兩者置於 `config`（記憶），修補時須同步處理使用者自行傳入 `config` 的合併邏輯並更新 `:9-11` docstring。
- **防假測試遮蔽的測試設計**：`tests/providers/test_google_adapter.py:37-45` 與 `test_anthropic_adapter.py:31-33,197` 的 `**kwargs` 假物件吞掉一切參數。應改用**真實 SDK Client**，僅在底層 HTTP transport 攔截（Anthropic 透過 `httpx.MockTransport` 注入 `http_client`，記憶；Google 透過 `httpx.MockTransport` 或攔截 `_api_client.request`/`request_stream`，依 0.3.x 支援度擇一，記憶/推論），端對端跑過 `Agent(ChatModelAsHandle(...))` 及 `chat()`/`stream()`（含 `system`、`tools`、無 `max_tokens`），讓真實 SDK 執行簽章與 Pydantic 驗證；CI 並對 `providers` extra 執行最低版（`--resolution=lowest-direct`）與最新版雙矩陣測試。
- **其他同類隱患**：
  1. `AnthropicChatModel.stream`（`anthropic.py:69-88`）與 `GoogleChatModel.stream`（`google.py:71-91`）具相同缺陷，且既有測試未涵蓋無 `max_tokens` 或含 `system`/`tools` 的串流。
  2. `GoogleChatModel` 若從 `**kwargs` 傳入 `temperature` 等頂層生成參數，同樣會因未進 `config` 而觸發 `TypeError`（推論）。
  3. `to_google_messages`（`_translate.py:242`）用 `role="function"` 且 `from_google_response`（`:213-219,304-305`）假設工具呼叫回傳 `finish_reason="TOOL_CALL"`，但實務上 Gemini 常回傳 `STOP` 並附 `function_call` part，且 Pydantic `model_dump()` 的 enum 型別比對值得在真實 SDK 測試中一併驗證（記憶/推論）。
  4. 其餘 providers（OpenAI 等）測試若同樣使用 `**kwargs` 假物件，也有簽章漂移盲區（推論）。

### Q5. 給使用者的建議：**建議核准免 spec，但完整保留審查與測試門檻（`yes`）**
- Q2、Q3、Q4 雖改動 `cantus/` 執行期行為、不符自動 lightweight path，但均屬修正明確缺陷與對齊已發布文件，未新增或破壞任何公開介面。考量 0.7.3 為 Python 3.10/3.11 收官版，建議使用者核准免除 stage 2/3（spec 與對抗審查），但嚴格保留測試計畫表核准、TDD、`/code-review`、`/security-review` 與真實 SDK 驗證；公開介面變更（Q1、Q2-B）則不納入免 spec。最終核准、合入與發布仍全權由使用者決定。

```json
{"Q1":{"option":"A","when":"0004-async-surfaces"},"Q2":{"option":"A","when":"0.7.3"},"Q3":{"option":"A","default":4096},"Q4":{"in_0_7_3":"yes","one_ticket_with_Q3":"no","test":"使用真實 SDK Client 搭配底層 HTTP/MockTransport 攔截取代 **kwargs 假物件，覆蓋 Agent+ChatModelAsHandle 與 chat/stream（含 system、tools、預設參數），並在 CI 以 providers extra 最低與最新版雙矩陣執行"},"Q5":"yes"}
```
