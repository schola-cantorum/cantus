### 1. 模型回覆解析規則：選 `N+`

- **最強支持理由**：在教學可用性與安全性間取得最佳平衡。`strict` 會讓思考模型與 MLX 上的 Gemma 完全無法運作（0/12）；`N+` 在單輪測試拿下 Qwen 18/20、Gemma 11/20（幾乎追平 `mine` 的 19/20），同時擋下 `mine` 額外放行的 5 種附帶後文的誤觸發／提示注入型態（3、4、8、9）。
- **最強反對理由**：開啟 thinking 的完整多輪迴圈尚未以 `N+` 實測（11/12 來自更寬鬆規則），且放行多餘括號與 end marker 截斷仍留下型態 6、7 的風險。
- **課堂上型態 6 與 7 的影響**：**型態 7 更具實務風險**。只要網頁在假 JSON 後夾帶模型的 end marker，即便模型後續接著說明或反駁，字串截斷仍會丟棄後文而執行工具（典型分隔符注入）；型態 6 則需模型複述 `</think>` 與物件後恰好停住（否則會落入被擋下的型態 3），較難自然觸發。

### 2. `_dispatch_tool` 覆寫機制：選 `spec`

- **最強支持理由**：維持單一執行模型與可教學的架構。若採 `keep`，`super()._dispatch_tool()` 要同時支援同步回傳 `Observation` 與非同步 `await`，在 Python 中只能靠脆弱的 descriptor 黑魔法，破壞靜態型別與可讀性；執行期還必須把 `def` 覆寫送回呼叫執行緒，再於 `super()` 內做可重入的事件迴圈橋接（trampoline），否則同步 Tool 會死鎖、支援 async Tool 得來回跨執行緒排程，而在 `arun()` 下既無呼叫執行緒，`sqlite3` 仍因落到 daemon thread 而失敗，取消時也會遺留背景執行緒。
- **最強反對理由**：`pre_hook` 屬個別 Tool 層級，失去 0.7.x 在 `_dispatch_tool` 集中控管全部 Tool（含外部匯入工具）的便利性；學生若把檢查直接改成 `async def` 卻保留 `input()` 或 `sqlite3`，仍會卡住迴圈或拋出例外。

```json
{"1":{"choice":"N+","change":"補測 thinking 開啟的多輪迴圈，並讓 MLXChatModel 改以 stop token ID 截斷以消除型態 7"},"2":{"choice":"spec","change":"在 T5 錯誤訊息與遷移指南明確警告勿於 async _dispatch_tool 使用 input()/sqlite3，並附批次掛載共用 pre_hook 範例"}}
```
