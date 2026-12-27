# Security review：T-0067（單一事件上限 16 MiB）

- 範圍：分支 `tickets/T-0067/discord-large-event`，base `ec8de4c`（= merge-base），head `e140c0b`，沒有未提交的變更。之後的修正（`2361fb7`、`a1fa2c1`）只改註解、文字與測試。
- 方法：專案 `security-review` skill。一個 `harness-reviewer` 列出所有候選，不套用門檻；另一個獨立的 `harness-reviewer` 逐項過濾並自行再找一次。兩者都沒有 shell，結論來自讀碼；執行過的驗證由主 session 進行，另外標明。
- 信任邊界：WebSocket 的對端（Discord，經 TLS）控制每個 frame、關閉代碼與時機；網路；顯示 log 的終端機；照頁面操作的學生。主要的秘密是 bot token。可用性與記憶體也在範圍內。

## 結果

達到報告門檻（HIGH／MEDIUM 且信心 ≥ 0.8）的 finding：**0**。沒有找到會洩漏 token、執行程式碼或繞過認證的路徑。

| ID | 候選 | 過濾結果 | 處置 |
|---|---|---|---|
| C-1 | 大事件的資源用量 | 屬實，LOW | 記錄 |
| C-2 | 大事件的資源用量 | 屬實，LOW | 記錄，留給 OQ-011 |
| C-3 | 大事件的資源用量 | 屬實，LOW | 記錄 |
| C-4 | `last_error` 的 traceback 會讓最後收到的訊息晚一點才釋放 | 屬實，LOW，原本就有 | 記錄 |
| C-5 | 重試時下載量可能變大 | 部分屬實，INFO。這是繼續重試的後果 | 使用者的決定 |
| C-6 | 罕見情況下，新訊息說錯原因或沒有出現 | 屬實，INFO，沒有安全影響 | 已寫在測試計畫與 docstring |
| C-7 | 停止途中仍可能印出「tries again」 | 屬實，INFO，沒有安全影響 | 不改 |
| N-1、N-2 | 對端送出不正常的 HELLO 或 READY | LOW、INFO，原本就有，這次略有影響 | 記錄 |
| N-3 | 舊版直譯器的既有限制 | LOW，原本就有 | 記錄 |
| N-4 | 連線逾時的既有限制 | LOW，原本就有 | 與 T-0066 的 P-2 一起處理 |

處置為「記錄」的項目，這兩次審查只讀了程式碼（read only），由 0.7.2 發版前的安全審查或下一次弱點鏈分析接手。

## 檢查過而沒有發現問題

- 新訊息只有固定文字與一個整數，沒有 token、事件內容、對端或函式庫的文字。
- 只有 client 自己因上限關閉時才會印出新訊息；對端送來的 `1009`、斷線與 heartbeat 逾時都不會。
- 登入間隔沒有可以歸零或繞過的路徑。
- 壓縮的訊息以解壓縮後的大小計算，解壓縮時就會停在上限。
- 測試與腳本只連 `127.0.0.1`，沒有真實的憑證。

## 主 session 實際執行的驗證

- 訊息、`last_error` 與登入次數：測試計畫第 2 到 5 列與它們的 mutation（`reports/T-0067/mutations.txt`）。
- 真實 `cantus serve`：12 次執行的輸出都沒有 token（`reports/T-0067/stage8/README.md`）。

## 沒有涵蓋

真實的 Discord、Windows、websockets 13 到 16 除了 14.2 以外的原始碼、相依套件弱點掃描。
