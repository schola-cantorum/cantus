# Security review：T-0042（serve 參考頁、CHANGELOG、migration guide，以及 S-11）

- 範圍：分支 `tickets/T-0042/serve-reference-changelog-migration`，base `main` `60371a8`（= merge-base），審查快照 HEAD `818014f`，工作樹乾淨，沒有 pending 或 untracked。之後改到出貨檔的 commit 都有 delta review，記在 `reports/T-0042/stage6.md`。明確指定 Security 軸的是 `cf3d3eb`、`f99c284`、`746c0f9`、`34ee4fc`、`9a3f57e`、`898fb6d`；`47c769b` 與 `e39f988` 的複審只問敘述是否屬實、建議是否正確，沒有指名軸。`b95ddbb`（CHANGELOG 的幾個字）當時沒有複審，後來由主 session 的獨立 agent 與第七次複審讀過。
- 方法：專案 `security-review` skill。一個 `harness-reviewer` 列出所有候選（不套門檻），共 17 個；另一個獨立的 `harness-reviewer` 逐一過濾誤報，另外提出 5 項。兩者都沒有 shell，判定是讀程式碼的推論；標「實測」的由主 session 執行。兩次都以 `model: opus` 啟動；transcript 的每筆 assistant 紀錄都是 `claude-opus-5-6`、effort `high`、Claude Code 2.1.354。
- 信任邊界：HTTP client 與瀏覽器網頁（serve）、學生自己的程式（registry、channel、路由）、送 pull request 的人（在 CI 執行文件頁與 guide 的程式碼），以及照文件操作的學生。

## 結果

達到報告門檻（HIGH，或 MEDIUM 且信心 ≥ 0.8，而且由本分支引入）的 finding：**0**。

- **S-11**：建置檢查失敗時走 `return 1`，到不了 `uvicorn.run`；檢查在重新註冊路由之前就丟出例外，不會留下沒有保護的路由；訊息只含文件路由的路徑，不含 token。
- **Page runner**：pull request 本來就能經 pytest 執行任意 Python，`test.yml` 只有 `contents: read`、沒有 secret。前置碼的改動沒有給它新能力。ADR-0003 說的「防意外，不是 egress control」仍然正確。
- 其餘都是文件把保護說得太滿、或建議不夠安全。

嚴重度與信心是過濾後的值。

| id | 內容 | 過濾結果 | 處置 |
|---|---|---|---|
| C1、N1 | CHANGELOG 對「`cantus tui` 當掉時印出 token」的條件與避開方式寫得太窄 | 弱點早於本分支（MEDIUM／0.9，T-0054）；本分支引入的是文字，LOW／0.95。過濾的 reviewer 指出也可以評為 MEDIUM，修法相同 | 已修。實測：非 ASCII token、`ALL_PROXY`／`HTTP_PROXY`／`HTTPS_PROXY`／`https_proxy` 指向 SOCKS5、`ALL_PROXY=socks4://`、`SSL_CERT_FILE` 指向不存在的檔案，都會印出 token 且結束狀態是 0；裝 `socksio` 只解決 SOCKS5。Windows 系統 proxy 沒有實測 |
| C2 | guide 說 opt-out 不會關掉其他檢查，但從其他 IP 位址進來的請求不經過 `Host` 與 `Origin` 檢查 | LOW（文字 0.9、利用 0.5）；使用者已選擇開放，啟動時也有正確的警告 | 已修；實測：LAN 位址加外來 `Host`、`Origin` 得到 200 |
| C3 | guide 建議關 auth 來用 Swagger UI，沒有前提 | LOW／0.45 | 已修：只限自己用的電腦、loopback、前面沒有 tunnel 或 proxy，用完改回 |
| C4 | guide 的範例以字面 `<token>` 綁 `0.0.0.0` | LOW／0.35 | 已修：範例改為產生隨機 token，並說明 `<token>` 是佔位 |
| C5 | 叫人開 auth，沒說自己加的路由因此對遠端開放 | LOW／0.45；0.7.0 也是如此 | 已修：R1、M1、W1 與 CHANGELOG 直接寫出後果 |
| C6 | R3 用 `allowed_hosts` 重新開放路由，沒說會包含 `/tools` 與 `/events` | LOW／0.35 | 已修：改以帶憑證為範例，並列出會開放的路徑 |
| C7 | `allowed_origins` 的警語不足 | LOW／0.2，強化 | 已修：不要列共用網域、代管 notebook 或 port proxy 的網域 |
| C8 | `CORSMiddleware` 沒提醒不可用 `*` | 誤報：同頁已有警告 | 仍補上一句 |
| C9 | `--host 0.0.0.0` 沒提明文 HTTP | LOW／0.2，強化 | 已修 |
| C10 | 共用電腦上，`curl` 的命令列會露出 token | LOW／0.3，強化 | 已修：建議用只有自己能讀的檔案加 `-H @file` |
| C11 | 「測試你的伺服器」把 `app` 換成沒開 auth 的版本 | LOW／0.15，強化 | 已修：改名 `test_app` |
| C12 | runner 註解說「頁面無法建立新的 socket」 | 誤報；註解不準確 | 已修註解 |
| C13 | pull request 裡的 guide 也會被執行，ADR-0003 沒記 | 誤報：pull request 本來就能執行任意 Python | 不改 ADR |
| C14 | channel 裡巢狀呼叫 `serve()` 而觸發同一檢查時，看不到 traceback | 誤報：伺服器仍不啟動 | 不改 |
| C15 | guide 檢查器認不得 `powershell` 等 fence | 誤報；驗證缺口 | 已修：`text`、`json` 以外都要標記 |
| C16 | C1 條目的範例沒有驗證 webhook 請求 | 誤報；強化 | 已修：範例比對 secret |
| C17 | 留在 0.7.0 的人沒看到緩解方法 | LOW／0.3 | 已修 |
| N2 | J1 叫人把表單路由移走，沒說會離開 JSON 規則 | LOW／0.25，強化 | 已修：移到 `/channels/` 以外並加 `require_auth` |
| N3 | H1 以 `dev.local` 為例，沒帶上 `.local` 的警告 | LOW／0.2，強化 | 已修 |
| N4、N5 | 「擋下跨站請求」說得太滿；`orjson` 的影響範圍寫漏 | 文字 LOW／0.9 | 已修（與 stage 6 的 S-7、S-1 相同） |

## 給 epic 收尾 chain analysis 的輸入

- `cantus tui` 啟動時當掉會印出 token（C1、N1）。這更正 `security-T-0041.md` 的 C8，修正排在 T-0054；`SSL_CERT_FILE` 與 Windows 系統 proxy 兩個觸發條件還沒列進那張票。
- 之後的 delta review 又找到一個（`stage6.md` 的 K-1，已實測，0.7.0 也有）：用 `--auth-mode api-key` 時，server 回應轉到 `//xn--a/` 的轉址，會讓 `cantus tui` 當掉並把 key 印在畫面上。httpx 的標頭顯示只遮 `Authorization` 與 `Proxy-Authorization`，不遮 `X-API-Key`。server 本來就收得到這個 key，風險在於使用者分享畫面。
- opt-out 加上非 loopback 的 host：DNS rebinding 的網頁可以執行每個 tool。這是使用者明確選擇後的已知結果，現在各份文件都寫明。
- 開了 auth 之後，沒有 `require_auth` 的自訂路由（含 WebSocket）對連得到的人開放。文件已寫明，程式不會警告。

## 沒有涵蓋的範圍

- 相依套件掃描（這張票沒有改相依）；advisory 編號只與 workflow 和研究紀錄核對，沒有查上游。
- Windows；瀏覽器對區域網路存取的限制；nginx 改寫 `Host`；其他使用者看得到行程命令列這件事。
- 這份報告不代表整個專案是安全的。
