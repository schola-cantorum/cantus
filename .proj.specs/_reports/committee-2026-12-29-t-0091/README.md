# 委員會：Anthropic 與 Gemini 的 adapter、`delete`、memory tool（2026-12-29）

題目在 `questions.md` 與 `prompt.md`。各自調查；協調 session 只彙整。

| 題 | 決議 | 票數 |
|---|---|---|
| Q1 `expose_as_anthropic_memory_tool` | 棄用，放在 epic 0004；在那之前由 T-0091 把頁面寫對 | 5：0 |
| Q2 `delete` 的說明 | 0.7.3 只改給模型看的說明：只計數，什麼都沒刪。真的刪除留給 session 的 epic。`str_replace` 有同樣的問題，一起改 | 5：0（`str_replace` 由 Astra、Sonnet、Opus 指出） |
| Q3 Anthropic 沒有 `max_tokens` | adapter 在呼叫端沒給時補預設值，`chat()` 與 `stream()` 都要，呼叫端的值優先 | 5：0 |
| Q3 預設值 | 4096 | 3：2（Astra、Sol：2048） |
| Q4 Gemini | 0.7.3 修；`system_instruction`、`tools` 與其他生成參數放進 `config`，並合併呼叫端自己的 `config` | 5：0 |
| Q4 與 Q3 同一張票 | 是，T-0095 | 3：2（Sol、Neon：分開） |
| Q5 不寫 spec，審查保留（給使用者的建議） | 可以 | 4：1（Astra：寫一份短 spec） |

**測試的樣子（五位一致）：** 用真的 SDK，只在 HTTP 傳輸層或本機 server 攔截；照 README 的路徑跑 `Agent`，另測 `chat()`、`stream()`、有無 `system`、有無 `tools`、預設值與覆寫；檢查送出的 JSON 與回應的解析；extras 允許的最低與最新版 SDK 都跑；在舊程式上要先失敗。把錯誤位置寫死的既有測試要改。SDK 沒裝時必須失敗，不能略過。

**要在 T-0095 查證的推論：**
- 真 SDK 的回應會帶值是 `None` 的欄位，`_translate.py` 可能因此再出錯。
- 最低版的 SDK 遇到新版 httpx 可能連 client 都建不起來；要提高下限就要做 stage 7。
- Gemini 的 `role="function"`、呼叫 tool 時的 `finish_reason`。
- 答案被截斷時，bridge 丟掉 `stop_reason`，讀者只看到 JSON 解析失敗。Sonnet、Opus 建議加一個 warning；由測試計畫提出。

**限制：** 修好之後只保證請求送得出去。預設 prompt 沒有要求 JSON 格式（OQ-015），真的模型會不會照格式回答沒有驗證過，需要真的 API key。
