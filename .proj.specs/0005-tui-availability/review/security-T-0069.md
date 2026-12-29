# Security review：T-0069

- **範圍**：`19ae3c0...932b27a`（base 與 merge-base 都是 `19ae3c0`），branch `tickets/T-0069/handshake-off-the-loop`；沒有未提交或未追蹤的檔案。之後的產品程式修正（`a65ba75`）由 stage 6 的複查與下面的誤報過濾涵蓋。
- **做法**：一位 `harness-reviewer`（新的 context，只讀檔）列出所有候選；另一位獨立的 `harness-reviewer` 逐項過濾。兩位都沒有執行程式；標「實測」的由主 session 執行。
- **威脅模型**：server、proxy 或中間的任何人可能有惡意；終端機的輸出會被別人看到；本 epic 把鍵盤的可用性算在內。輸入指令的使用者可信。
- **結論**：沒有 HIGH 或 MEDIUM。憑證與主機名稱的檢查、送出請求的時機、對 HTTP/2 的拒絕都沒有變弱，也沒有新的 token 或密碼外洩路徑。

| 編號 | 內容 | 嚴重度，信心 | 處置 |
|---|---|---|---|
| C1 | `_tls.py`：程式結束時，daemon thread 可能還在 OpenSSL 裡，和 OpenSSL 的結束清理重疊 | LOW，機制 0.7、可利用 0.1 | 接受。結束時 thread 仍在工作的紀錄：CI 三個系統 36 次、原型在 Linux 與 macOS 159 次，全部正常結束。這不能證明絕不會發生；後果限於結束時當掉。CI 的新 job 會持續檢查 |
| C2 | `_outcome` 的例外、traceback 與 frame 形成參照循環，TLS 物件要等垃圾回收才釋放；寫入失敗時，frame 裡有含 token 的請求 | INFO，0.9 | 不改。實測（`probes/memory.txt`）：每個請求留下 0.22 kB，`main` 是 0.12 kB；握手被拒時 0.04 與 -0.01 kB；沒有看到持續累積，TLS 物件最多 32 個，`main` 是 33 個。被放棄的呼叫也沒有累積，這一項 `main` 沒有對照。token 本來就在行程的環境變數裡，離開 client 的例外也已換新 |
| C3 | 之後的 anyio 4.x 如果不再呼叫被覆寫的 private method，TLS 會無聲回到 event loop | LOW，0.9 | 接受，協調 session 的決定。`test_client_tls.py` 會失敗，但要等 CI 下次裝到新版；已安裝的使用者不會知道 |
| C4 | 每次呼叫 OpenSSL 都開一個 thread，對方能讓次數變多，耗用 CPU | LOW，0.9 | 接受。同時最多一個，每次都讓出 event loop，期限會結束這個請求，但下次刷新可以再來。文件已寫明「一個 CPU 核心很忙」 |
| C5 | 新的 CI job 安裝沒有釘版的套件，action 用可移動的標籤 | INFO，0.95 | 接受，沿用現有慣例。觸發是 `pull_request`、push 到 `main` 與版本標籤；只有 `contents: read`，沒有 secret，也不保留 checkout 的憑證（旁邊的 job 沒有設這一項） |
| N1 | httpcore 每次連線都對共用的 context 設定 ALPN，這時被放棄的握手可能還在用同一個 context | INFO，0.5 | 只記錄。TLS 物件在 event loop 上建立時就複製了設定，之後的握手不再讀 context 的那一份（讀碼與對 OpenSSL 的了解，沒有執行），每次設定的值也相同 |

## 檢查後沒有發現問題

- **送出時機**：`wrap` 要等握手的結果；失敗或取消都不會有 `start_tls.complete`，所以請求不會先送出。內外兩層 TLS 都一樣。
- **被放棄的 thread**：只碰自己的 TLS 物件與記憶體緩衝，不碰 socket，所以不會用到接手同一個檔案描述子的連線。結果只交給自己的 future。
- **數量**：每個 client 最多一個沒人等的呼叫；等待中的請求可以由期限或 `aclose()` 結束，鎖會釋放。
- **framing**：換行、換段與 `restart()` 都會重設計數，跨切點只算一次；與 `main` 比對 51 萬個隨機回應，判定相同（實測）。
- **測試與工具**：server 都只聽 `127.0.0.1`，金鑰在執行時產生，沒有提交私鑰。

## 沒有涵蓋

- 相依套件掃描由 CI 的 `pip-audit` 執行；這張票沒有改相依。沒有檢查 4.16.0 以外的 anyio。

## 補記（2026-12-29，T-0080）

C1 接受的情形發生了兩次，都在 Linux x86_64、OpenSSL 3.5.5，以 SIGSEGV 結束，當時 TLS thread 還在工作：2026-12-27，CI run 52138128833，Python 3.13.18，按 `q` 後；2026-12-29，CI run 52440877424，Python 3.12.16，app 當掉後。另外試了 300 次有效的離開，沒有重現，原因沒有找到。T-0080 讓 `cantus tui` 指令在這種時候略過 Python 的收尾。自己呼叫 `run_tui()` 或 `IntrospectionClient` 的程式仍有這個風險，只寫進文件；CI 也不再監測這條路（委員會 5：0 接受）。上面的表保留當天的內容。
