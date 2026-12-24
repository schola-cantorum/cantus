# Security review：T-0052（每個請求一個期限）

- 範圍：分支 `tickets/T-0052/one-deadline-per-request`，base `main` `60371a8`，審查快照為 `8d9f370` 加上 staged 變更（tree `14c43fef`）。之後的修正由另外的 reviewer 看過，記在 `reports/T-0052/stage6.md`。
- 方法：專案 `security-review` skill。一個 `harness-reviewer` 列出所有候選，不套門檻；另一個獨立的 agent 逐項嘗試推翻，並在 loopback 上實際執行。模型都是 `claude-opus-5-6`。
- 信任邊界：惡意、故障或緩慢的 server，以及它與 TUI 之間的 proxy 或 tunnel。要保護的是鍵盤、記憶體與 CPU、環境變數中的 token，以及使用者以為自己在看的是哪個 run。可用性在這個 epic 的範圍內。

## 結果

達到報告門檻（HIGH，或 MEDIUM 且信心 ≥ 0.8）的 finding：**1**，即 C-1，已修正並有測試。遠端 server 無法觸發它。

| id | 候選（節錄） | 檢查後 | 處置 |
|---|---|---|---|
| C-1 | 每個請求都重新建立 httpx.AsyncClient，建構時丟出的例外不是 httpx.HTTPError，所以沒有被接住。TUI 開著時如果系統 proxy 設定變成無法解析的值，下一次輪詢就會讓整個 app crash；如果發生在取 trace 時，則誤報為 invalid run id。 | confirmed，medium | 已修：建立連線設定失敗時回傳錯誤結果，不丟例外，也不顯示可能含有 proxy 密碼的訊息 |
| C-2 | proxy 設定從「啟動時讀一次」變成「每個請求都重讀」，執行中的 TUI 會默默改走新出現的系統 proxy，並把 token 一起送過去。 | confirmed，low | 接受並記錄：每個請求都讀目前的 proxy 設定。能改系統 proxy 的人，在舊版等使用者重新啟動也能達成；https 目標仍驗證憑證 |
| C-3 | http:// 目標經過 HTTP proxy 時，只要連上 proxy 就算 connected。後面的 server 沒有開或連不上、而 proxy 沒有回應時，畫面會說 timed out，也就是「已連上 server」。 | confirmed，low | 已修說明文字：改寫成「已連上」與「中間的網路、proxy、tunnel」；client 無法分辨這兩種情況 |
| C-4 | tui extra 宣告 anyio>=4,<5，允許已知會留下未關閉 socket 的版本。這次新增的明確關閉機制依賴 connect_tcp.complete 事件，正好蓋不到這個情況。 | confirmed，low | 已修：下限改為 `anyio>=4.16` |
| C-5 | 新設的 httpcore 下限 1.0.6 仍然允許帶有已知 h11 弱點的組合。httpcore 1.0.9 才要求 h11>=0.16，也就是修正 CVE-2025-43859（chunked encoding 解析過於寬鬆）的版本。 | confirmed，low | 已修：下限改為 `httpcore>=1.0.9` |
| C-6 | 連線不再重用，所以每個請求都要重新做 DNS 查詢、TCP 連線與 TLS 握手。以前健康的 keep-alive 連線不受 DNS 故障影響；現在 DNS 一慢或一壞，正常的 server 就會顯示為連不上，還沒結束的 getaddrinfo 執行緒也會延後程式結束。 | confirmed，low | 接受並記錄：連線不再重用的代價；DNS 失效時顯示連不上是正確的 |
| C-7 | 呼叫者被取消時，_get 直接重丟 CancelledError，不看 task 的結果。如果 _fetch 同時以例外結束，該例外就不會傳出去，只會在回收時由 asyncio 記為「Task exception was never retrieved」。另外，區域變數 cancelled 與它的 traceback 互相參照，會讓這個 frame 與 task 的結果留到下次 garbage c… | confirmed，low | 接受：取消優先；參照循環已隨改寫消失 |
| C-8 | 新的測試工具直接 import cryptography，但 dev extra 沒有宣告它，目前只靠 serve extra 經由 google-auth 間接帶入。 | confirmed，low | 已修：`dev` extra 宣告 `cryptography` |
| C-9 | rich>=14.2 沒有上限，與同一個 extra 內 textual、httpx、anyio、httpcore 都封住下一個主版號的做法不一致。 | refuted，low | 駁回（獨立檢查也推翻）：Textual 自己的宣告相同 |

獨立檢查另外指出兩點：

- 含 token 的 header 以一般 dict 存在 client 上，印出屬性時會外洩。已修：client 不再保存 token，並有測試。
- 「舊版更常留下 socket」的說法無法重現。已修：改以 `anyio>=4.16` 排除該情況，計畫中的說法也已更正。

## C-1 的說明

- 位置：`cantus/tui/client.py`，建立每個請求的 HTTP client 時。
- 前提：TUI 執行期間，系統 proxy 設定變成 httpx 不支援的值，例如 Windows 的 SOCKS 設定會變成 `socks4://…`。
- 影響：下一次輪詢丟出 `ValueError`，TUI 結束，traceback 的區域變數含有 `Authorization`。這是本票引入的：舊版只在啟動時讀 proxy 設定。
- 修正：這類失敗成為「連不上」的結果。測試：`test_a_proxy_setting_that_becomes_unusable_is_a_failed_request`。

## 給 T-0054 與 epic 收尾的輸入

- 建立 HTTP client 的動作現在每個請求都會發生，不只在啟動時；token 也在每個請求讀取。`MemoryError` 等例外仍會帶著持有 header 的 frame 離開 client。
- 既有問題（舊版相同）：token 結尾有換行時，`FetchResult.error` 會含有 token（`LocalProtocolError: Illegal header value …`）。畫面不顯示，但會記錄這個欄位的程式會寫出來。由 T-0054 處理（R2-6、K2-9 的範圍）。

## 沒有涵蓋的範圍

- 相依套件掃描由 CI 的 `pip-audit` 執行。Windows 與 macOS 系統 proxy 設定的實際切換沒有測試，以環境變數代替。
- 這份報告不代表整個專案是安全的。
