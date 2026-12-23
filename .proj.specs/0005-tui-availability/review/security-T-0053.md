# Security review：T-0053（回應大小、壓縮與轉址）

- 範圍：分支 `tickets/T-0053/answer-size-limit`，base `e4ed572`（T-0052 的最後一個 commit），審查的 HEAD 為 `2130a7b`，沒有未提交的產品程式碼。之後的修正由另外的 reviewer 看過，記在 `reports/T-0053/stage6.md`。
- 方法：專案 `security-review` skill。一個 `harness-reviewer` 列出所有候選，不套門檻；另一個獨立的 agent 逐項嘗試推翻，並在 loopback 上實際執行。模型都是 `claude-opus-5-6`。
- 信任邊界：server，或任何能代替它回答的人（proxy、tunnel、網路上的人）。要保護的是鍵盤與終端機、記憶體與 CPU、`bearer` 與 `api-key` 的憑證，以及使用者對畫面的理解。可用性在這個 epic 的範圍內。
- 沒有涵蓋：相依套件掃描（這張票不改相依）。

## 結果

達到報告門檻（HIGH，或 MEDIUM 且信心 ≥ 0.8）的 finding：**1**，即 S7-1，已實測證實並修正。它不是這張票引入的，0.7.1 也有。

| id | 候選（節錄） | 檢查後 | 處置 |
|---|---|---|---|
| S7-1 | 惡意 server（或中間的 proxy）用一行約 100 kB 的標頭，就能觸發 h11 正規表示式的平方級回溯，讓整個 TUI 停住，估計數十秒。5 秒期限、q 與 aclose 在這段時間都不起作用。base 也有同樣問題，但本票沒有解決它；R2-10 所說「chunk 框架與 1xx 只受期限約束」因此不成立。 | high, confirmed | 已修：資料進入 h11 之前先檢查，經過三版；見下方說明 |
| S7-2 | 惡意的 https server 若在 TLS 握手時選了 client 沒有提供的 ALPN「h2」，httpcore 會去 import h2 套件。該套件沒有安裝時會丟 ModuleNotFoundError，不在 `except (httpx.HTTPError, ssl.SSLError)` 之內，整個 TUI 因此結束。這違反「no answer the server can send ends the app」。base 也有同樣問題。 | medium, unclear | 已修（`8b1a87a`）：握手後檢查 server 選的協定，不是 HTTP/1.1 就視為連線失敗。真實 server 能否觸發未證實，測試以模擬方式進行 |
| S7-3 | 壞掉的回應所產生的例外訊息沒有長度上限，會整段逐字元跳脫並保存在 `FetchResult.error`。這段工作在期限之外執行，會短暫占住事件迴圈。base 也是如此。 | low, confirmed | 已修（`36eaada`）：訊息最多 500 個字元 |
| S7-4 | 超過上限時從 `async for` 中途 return，沒有明確關閉 `aiter_raw()`。內層一串非同步產生器改由垃圾回收的 hook 各自建立背景 task 來關閉，這些 task 不在 `_running` 裡，`aclose()` 也不會等它們。這是本次變更新引入的。 | low, confirmed | 接受：事件迴圈轉一次後就沒有殘留；docstring 只承諾連線已關閉 |
| S7-5 | 標頭的數量沒有上限：約 160 kB 可放五萬多個極短的標頭，每個都要經過 h11、httpcore、httpx 與 cookie 相容層逐一處理，全程同步，不在 1 MiB 上限的保護內。base 也是如此。 | low, confirmed | 接受並記在計畫的 Not covered：0.10 秒 |
| S7-6 | 在 Python 3.10.0 至 3.10.6 上，1 MiB 以內的一個巨大整數就能讓 `json.loads` 長時間占住事件迴圈，因為這些版本沒有整數位數上限，而十進位轉換是平方級。計畫中「parsing … is bounded by the size」的量測沒有涵蓋這種輸入。base 也是如此。 | low, confirmed | 接受並記在 Not covered：只影響 3.10.0 到 3.10.6 |
| S7-7 | 新的 `HTTP 302` 說明叫使用者把 `http://` 改成 `https://`，但沒有提醒：看到這一行時，token 或 API key 已經以明文送出，而且每次輪詢都送。 | low, confirmed | 已修（`36eaada`）：兩頁都說明 token 已在未加密的情況下送出，要更換 |

獨立檢查另外指出：1 MiB 以內的合法 JSON 仍能在繪製時卡住畫面（34 萬個空的 Tool，21 秒）。那是 T-0056 的範圍，已在該票修正；兩張票都合入之前，不能說大小上限解決了畫面停住的問題。

## S7-1 的說明

- 位置：h11 0.16.0 的 `h11/_abnf.py`，`header_field` 與 `chunk_header`，由 `cantus/tui/client.py` 的請求觸發。兩段相鄰的空白比對在後面接著非法字元時，會逐一嘗試所有切法，時間隨空白數的平方成長。
- **上游狀態（2026-12-23 查閱）：** 公開的 https://github.com/python-hyper/h11/pull/233 修正同一個問題，2026-12-20 開啟，尚未合入，PyPI 最新的 0.16.0 沒有修正。讀過它的 diff：`header_field` 的修改涵蓋標頭與結尾標頭，`chunk_header` 的修改涵蓋分段行，所以這裡發現的兩種形狀都在範圍內。
- 前提：使用者連到惡意 server，或中間有人能改寫 `http://` 的回應。不需要任何操作。
- 影響：90,000 個空白讓事件迴圈停住約半分鐘到一分鐘，每次輪詢都能重來；`q`、5 秒期限與關閉都沒有作用。
- **修法經過三版：**
  1. `36eaada`：只找冒號後的 1000 個空白。複查與攻擊發現分段行可以繞過，而且合法 JSON 會被誤擋，呼叫 Tool 的人能藉此藏起自己 run 的步驟。
  2. `8b1a87a`：新模組 `_framing.py` 照 h11 的方式追蹤框架，只看標頭、分段行與結尾標頭。複查發現經 SOCKS proxy 時起點不同，可以繞過；另外許多段 999 個空白仍要 0.36 秒。
  3. 目前版本：每個請求送出時重新開始；連續 100 個空白，或超過 4096 位元組的分段行，就視為壞回應。
- 驗證：`reports/T-0053/framing.txt` 的 29 種惡意格式最久占用 0.07 秒；`agreement.txt` 的隨機比對沒有誤擋合法回應，惡意回應每次處理不超過 0.05 秒；stage 8 的 `spaces` 與 `chunk-spaces` 在 0.7.1 上按鍵沒有反應，修正後正常。
- `cantus serve` 也用 h11 讀請求，同樣受影響；由協調 session 處理，不在這個 epic。
