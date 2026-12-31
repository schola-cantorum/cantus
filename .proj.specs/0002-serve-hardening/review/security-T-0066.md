# Security review：T-0066（Discord gateway client 何時停止、何時重連）

- 範圍：分支 `tickets/T-0066/discord-reconnect`，base `8ac8e1a`（= merge-base），head `327e622`，沒有未提交的變更。之後的修正（`12bbf12`、`ccd0398`）只改說明文字、頁面與測試，見最後一節。
- 方法：專案 `security-review` skill。一個 `harness-reviewer` 列出所有候選，不套用門檻；另一個獨立的 `harness-reviewer` 逐項過濾並自行再找一次。兩者都沒有 shell；執行過的驗證由主 session 進行，另外標明。
- 信任邊界：WebSocket 的對端（Discord，或能冒充它的人）控制每個 frame、關閉代碼、理由文字與時機；網路；Discord 伺服器裡的使用者；顯示 log 的終端機；照頁面操作的學生。主要的秘密是 bot token。可用性也在範圍內。

## 結果

達到報告門檻（HIGH／MEDIUM 且信心 ≥ 0.8）的 finding：**0**。這次變更沒有引入可利用的弱點。

| ID | 候選 | 過濾結果 | 處置 |
|---|---|---|---|
| C-1 | READY 後立刻作廢的迴圈不再於第 10 次停止；同一個 token 有兩份程式時，一天可能超過 1000 次登入 | 屬實，LOW。單一 client 最多 726 次 | 使用者 2026-12-24 核准的行為改變；頁面與警告都叫人檢查另一個程式 |
| C-2 | 一個關閉代碼就能讓 bot 停止 | 屬實，INFO | 使用者的選擇，也是 Discord 文件的要求 |
| C-3 | RESUME 一直失敗時不會改成重新登入，某些情況沒有訊息 | 屬實，LOW，原本就有 | 不在核准範圍；列入留給 OQ-011 的清單 |
| C-4 | 找不到另一個程式時，頁面沒說可能是 token 外洩 | 屬實，INFO | 已修（`12bbf12`、`ccd0398`） |
| C-5 | `4014` 的訊息叫人開啟可能用不到的 intent | 屬實，INFO | 已修：只開啟你所要求的 |
| C-6 | 對端可在關閉理由裡偽造一行 log | 安全上是誤報：對端要先通過 TLS。這次讓六個停止代碼不再印理由 | 不改 |
| C-7 | 對端可讓每次重連印出很長的警告 | INFO，前提同上，原本就有 | 不改 |
| C-8 | CHANGELOG 的登入次數保證沒排除同一個 token 的第二個 channel | 屬實，INFO | 已修 |
| C-9 | 重新登入的事件會留在沒有上限的 queue | INFO，增量可忽略 | OQ-011 |
| C-10 | `4004` 的訊息提到 `bot_token=` | 誤報：叫人放回原來的位置，頁面另外寫明不要寫進原始碼 | 不改 |
| P-1 | 大於 1 MiB 的事件（票上的 D9） | 原本就有，這次沒有變差，不在核准範圍 | 列入留給之後的清單 |
| P-2 | 等 HELLO 或 READY 時沒有逾時 | LOW，原本就有 | OQ-011；READY 的部分是新記下的 |
| P-3、P-4、P-6 | 等待不歸零；連續 10 次拒絕就停；`stop()` 在交握時遺失 | LOW 到 INFO，已在測試計畫的 Left out | 維持 |
| P-5、P-7 | 對端回送 token；proxy 環境變數影響測試 | 誤報 | 不改 |
| N-1 | 還沒登入過就說「logs in again」 | INFO，只有對端異常時 | 不改 |
| N-2 | Reset Token 之後，用同一個 token 的其他 cantus 會停止 | INFO | 頁面已寫明要一起換 |

## 檢查過而沒有發現問題

- 新增的 log 只有固定文字與整數，沒有 token，也沒有對端的文字。`_log_stopped` 不接收對端的文字。
- 登入間隔的計算沒有可以歸零或繞過的路徑。
- 只讀收到的關閉代碼，client 自己送出的代碼不會讓它停止。
- 測試只連 `127.0.0.1`，由一個一直啟用的 fixture 擋下其他位址。

## 主 session 實際執行的驗證

- 模擬三天與隨機的 gateway：每 24 小時最多 726 次（`reports/T-0066/design_simulated_day.txt`，原型；正式程式由測試第 10、10b 列檢查）。
- 真實 `cantus serve`：32 次執行的輸出都沒有 token（`reports/T-0066/stage8/README.md`）。

## 沒有涵蓋

真實的 Discord、Windows、websockets 17.4 的原始碼、相依套件弱點掃描。

## 修正的 delta review

兩輪，各由一個新的 `harness-reviewer` 審查：`327e622..12bbf12` 與 `12bbf12..ccd0398`。第一輪確認 `_realtime.py` 的邏輯沒有改變。意見與處置見 `reports/T-0066/stage6.md`。
