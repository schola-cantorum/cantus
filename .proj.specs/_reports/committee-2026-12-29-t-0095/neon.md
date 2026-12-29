以下依據 2026-12-29 實測（`probe.txt`）、原始碼與官方文件紀錄提出審查意見：

### A. 測試計畫：`approve with changes`
計畫架構紮實：以真實 SDK 搭配本機 loopback server、覆蓋最低與最新 0.x 版，包含 mutation 檢查及 Stage 7／8 驗證，也正確補齊 Gemini `None` 欄位、`thought` part、`STOP` 含 tool call 與 `role="user"` 等實測問題。

僅提一項必要修改，防止錯誤實作通過測試：
- **Row 5 須同時覆蓋 `GoogleChatModel.stream()` 的 `config` 合併與呼叫端不變性。** 目前 `google.py` 的 `chat()` 與 `stream()` 分開組裝請求；Row 4 雖測兩者但未帶 `config`，Row 5 與 mutation 皆未明確測 `stream()`。若實作只在 `chat()` 合併而漏改 `stream()`，全套測試仍會通過，違反驗收條件 3。

（若 C 採 `yes`，Row 10 清單順帶補入兩份 README 即可，不另列阻擋項目。）

### B. Anthropic 預設 `max_tokens`：`16000`
改選 **16000**（原 4096 所據之 Claude 3 已退場）：
1. quickstart 模型 `claude-sonnet-5-5` 預設開啟 thinking 且計入 `max_tokens`，思考階段就可能耗盡額度導致空回應；`Agent` 與 bridge 又無法調高上限，設太低會讓學生卡死。
2. 正常回合未達上限不會多收費；反之若設 4096／8192 遭截斷，`Agent` 會因解析失敗反覆重試至回合上限，既花錢又無結果。
3. 16000 對齊 Anthropic 官方範例，且安全低於 SDK 非串流限制（21,333）。最壞 8 輪失控約 $1.28，搭配 D 項警告可及早止損，權衡下優於 4096／8192。

### C. 文件中的 Gemini 模型名稱：`yes`
在本票一併將兩份 README、`model-providers.md` 與其鏡像改為 `gemini-3.6-flash`。`gemini-2.0-flash` 已於 2026-06-01 停用、`gemini-2.5-flash` 已轉由 `gemini-3.5-flash-lite` 回應；若留待他票，修完 adapter 照 README 執行仍會失敗，Stage 8 驗證也失真。文件仍須依 Row 10 如實註明未以真實 API key 實測 0.x SDK 回應。

**合併順序**：`T-0091` 先合（它亦提交前次委員會報告），`T-0095` rebase 後合，`T-0092` 接續 rebase，降低 README 與文件衝突。

### D. Bridge 截斷警告：`yes`
同意於 `ChatModelAsHandle.generate()` 對所有 provider 在 `stop_reason == "max_tokens"` 時發一次 `UserWarning`，避免學生只見 `json_syntax` 錯誤卻不知原因，且不外洩內容或金鑰。

提案文案基本合適且誠實（未誤導學生調整 `Agent` 不支援的 `max_tokens`），但對高中生可微調得更直覺、可行動，例如：
`"The reply was cut off at the output limit (stop_reason=max_tokens), so it may be empty or incomplete and Agent may fail to parse it; try a shorter prompt or task."`

```json
{"A":{"verdict":"approve with changes","changes":["Row 5 須同時覆蓋 GoogleChatModel.stream() 的 config 合併與呼叫端不變性，避免 chat()/stream() 分開組裝請求時漏修 stream() 仍通過測試"]},"B":16000,"C":"yes","D":"yes"}
```
