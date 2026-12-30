# Security review：T-0097（`MarkdownMemory` 讀回的對話）

- 範圍：本機分支 `tickets/T-0097/markdown-memory-line-ends`，base `8267080`；候選審查看 `ea8493d`，誤報過濾看到 `519ab8e`。之後的 `fd1972e` 修正 F1，其餘只改說明文字。
- 方法：專案 `security-review` skill，只用 Claude 的 `harness-reviewer`，一個找候選，另一個做誤報過濾。兩者都沒有 shell；需要執行的由主 session 執行。
- 信任邊界：在聊天平台上對 bot 說話的人（他們的文字可能進到 `assistant`）、透過 `create` 與 `str_replace` 寫入的模型，以及可信、但可能用編輯器或程式改寫檔案的學生。

## 結果

達到報告門檻（HIGH／MEDIUM 且信心 ≥ 0.8）的 finding：**0**。沒有找到能讓 cantus 自己寫的檔案讀錯、多讀、少讀或讓 `recall` 出錯的輸入。

| 候選 | 內容 | 過濾後 | 處置 |
|---|---|---|---|
| F1 | 新檔裡的 U+2028、U+0085、`\x0b` 等字元，被程式以 `splitlines()` 重寫後會變成換行 | LOW，既有 | 依審定後的決定修正（`fd1972e`），有測試 |
| F2 | 用程式 `read_text` 再 `write_text`，後果和編輯器一樣 | 已解決 | 已重現，並寫進 docstring、CHANGELOG 與 ticket |
| F3 | 兩個程序的寫入互相穿插 | LOW，既有 | 不改；docstring 與驗收條件限定一次一個程序 |
| F4 | 兩個程序同時寫入，可能留下半個字元 | LOW，既有 | 不改；同上 |
| F5 | `type` 巢狀很深時 `RecursionError` | LOW | 在 Python 3.14 與 3.15 重現，已修，有測試 |
| F6 | CHANGELOG 先教重存、後教檢查 | LOW | 已修 |
| I1 到 I5 | 半個 emoji、`top_k`、`str_replace` 放大文字、被切斷的 JSON、測試揭露手法 | 資訊 | 不改；測試在 2026-12-30 發佈日和修復一起公開 |

## 沒有涵蓋

真正的 Windows、真正的聊天平台與模型是否會送出單獨的 `\r`、兩個程序同時寫入的實際執行，以及相依套件掃描。這份報告不代表整個專案是安全的。
