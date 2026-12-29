# Security review：T-0096（記憶 tool 給模型看的說明）

- 範圍：分支 `tickets/T-0096/memory-tools-tell-the-truth`，base 與 merge-base 為 `816ff15`，審查的 HEAD 為 `edd0104`（committed）。`cantus/` 只改四段說明文字與 docstring，沒有改變行為。審查後的修正只動 docstring、頁面、CHANGELOG、測試排版與紀錄。
- 方法：專案 `security-review` skill。一個 `harness-reviewer` 列出候選，另一個獨立的 `harness-reviewer` 做誤報過濾。兩者都沒有 shell；結論來自讀程式碼。
- 信任邊界：寫程式的學生、模型、在聊天平台上對 bot 說話的人（他們的訊息可能存進 Memory），以及讀取 tool 說明的 HTTP 用戶端。

## 結果

達到報告門檻（HIGH／MEDIUM 且信心 ≥ 0.8）的 finding：**0**。沒有新的輸入、權限或資料流；說明是固定字串，不含使用者的資料。

| 候選 | 內容 | 過濾後 | 處置 |
|---|---|---|---|
| C1 | 說明沒有提到查詢可能漏掉資料 | LOW，既有 | 記到 OQ-009 |
| C2 | adapter 的「unless the result says so」遇到只有數字的結果 | LOW | 回報協調 session，文字由委員會定稿；OQ-029 處理這個函式 |
| C3 | adapter 的 `str_replace` 沒有「不要說舊內容已消失」 | LOW | 同 C2 |
| C4 | adapter 的 schema 仍寫 selecting turns to delete | INFO，既有 | 委員會決定保留 |
| C5 | 「Do not tell the user」可能被讀成隱瞞 | LOW | 回報協調 session；前一句已寫明什麼都沒刪 |
| C6 | 移除資料的做法不完整 | LOW | 已修正兩個語言的 adapters 頁 |
| C7 | 沒有提醒舊版 bot 可能已經說過「已刪除」 | LOW | 已寫進 CHANGELOG |
| C8 | 複本可能擠掉別人的 turn | LOW，既有 | 記到 OQ-009 |
| C9 | 文件仍寫 full CRUD | INFO，既有 | 不改：這是警告，緊接著就說明 `delete` 不會移除資料 |

## 沒有涵蓋

真正的模型會怎麼回答、BM25 與 embeddings 的實際執行、`cantus serve`、匯出到其他框架後的說明，以及相依套件掃描。這份報告不代表整個專案是安全的。
