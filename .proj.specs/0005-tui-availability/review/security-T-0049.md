# Security review：T-0049（stage 7）

- **範圍**：`5340198..b164a83` 的 `cantus/`、`tests/`、`docs/`，以及審查後的修正。
- **執行者**：一位全新的 `harness-reviewer`（`claude-opus-5-6`）找候選，只讀程式，沒有執行。候選沒有 HIGH 或 MEDIUM，所以沒有另外找人做 false-positive 檢查；主 session 逐項對照程式碼後處理。
- **威脅模型**：惡意、緩慢或損壞的 server，或中間的任何東西，控制每個回應的時間、順序、大小與內容。

## 結果

| 編號 | 候選 | 嚴重度、信心 | 處理 |
|---|---|---|---|
| C1 | server 每次都換 run id、又從不回答 trace 時，Inspector 一直停在舊的 run；0.7.1 會在期限後更新 | LOW，高 | 接受到 T-0055：它會立刻換標題並顯示 `(loading…)`。畫面上的標題與內容仍屬於同一個 run。T-0055 已記下這個測試案例；兩張票會在同一版發佈 |
| C2 | 當掉畫面多了 worker 的 frame，會印出例外物件的完整 `repr` | LOW，高 | 屬於 T-0054，已寫進它的票：憑證不能藏在例外物件裡離開 client。沒有找到 server 能觸發的路徑 |
| C3 | Textual 的 log 會含 server 給的 run id | INFO，高 | 修好：worker 有固定的描述。只有開啟 log 或 devtools 才看得到 |
| C4 | 取消的同時請求失敗，asyncio 會印出「Task exception was never retrieved」 | LOW，中 | 修好並有測試：client 取走那個例外。以前只有離開時會取消，現在移動游標就會 |
| C5 | DNS 不回答時，連續移動游標會占滿查詢用的執行緒 | LOW，中 | 接受：有上限，只影響這個 TUI 自己；網址寫 IP 就沒有這個問題。計畫的「Not covered」 |
| C6 | 按 `q` 後的幾毫秒內，還可能送出一個帶 token 的請求 | INFO，高 | 接受：目的地相同；以前會把整個刷新做完 |

## 查過、沒有問題的部分

回應不會畫到別的 run；未取消的刷新與 trace 各最多一個；`q` 的等待有上限；token 不會送到別處；畫面內容仍經過跳脫。詳細理由在審查者的報告，要點已列在上表。

## 沒有涵蓋

相依套件的已知漏洞由 CI 的 `pip-audit` 檢查。沒有對真正的惡意 server 重跑 T-0053 的攻擊；那些情境會在 stage 8 以這張票的 build 執行。
