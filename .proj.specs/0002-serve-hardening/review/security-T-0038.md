# Security review：T-0038（本機請求的 Host 檢查，防 DNS rebinding）

- 範圍：分支 `tickets/T-0038/host-check-blocks-dns-rebinding`，base `origin/main` `1145413`（= merge-base），HEAD `a4d7169`（兩個 commit：`e369dcb` 的 test plan 與票，`a4d7169` 的實作）。審查時工作樹乾淨、沒有未追蹤的檔案。Git 範圍由主 session 擷取成 diff 交給 reviewer。
- 方法：專案 `security-review` skill。一個 `harness-reviewer` 依 upstream 方法論列出所有候選（不套用嚴重度與信心門檻），共 13 個；另一個獨立的 `harness-reviewer` 逐一做誤報過濾，並補了 4 項候選沒涵蓋的觀察（FP-1～FP-4）。兩個 reviewer 都沒有 shell：下面的判定是讀程式碼推論，只有標明「實測」的部分由主 session 執行過。
- 信任邊界（spec「Trust boundaries」）：同一台機器上瀏覽器裡的網頁（跨站請求、DNS rebinding 到 127.0.0.1 或 LAN 位址；能控制 method、path 與多數標頭，包含 `X-Forwarded-For`、`Authorization`，但 `Host` 只能透過它解析的名稱決定，也加不了 `Via`）；網路上的其他電腦；放在 loopback server 前面的中繼（攻擊者可控制所有標頭）；讀 server log 的人；營運者的環境變數與設定。
- 本次變更的攻擊面：routing 之前的 `Host` 檢查與它的解析、`Settings.allowed_hosts`、H2 的兩條豁免（路由查詢、與 `require_auth` 共用的憑證檢查）、`host` 拒絕紀錄與佔位符跳脫、CLI 的提示行與設定錯誤處理、文件。

## 結果

達到報告門檻（HIGH／MEDIUM 且信心 ≥ 0.8）的 finding：**0**。兩個 reviewer 都沒有找到能讓 DNS rebinding 網頁（同一台機器、loopback 連線）繞過 `Host` 檢查並讀到回應的路徑。13 個候選裡，2 個是已記錄決定下的殘留風險，其餘是強化建議或誤報。

| id | 位置（審查快照） | 類別 | 候選嚴重度／信心 | 過濾結果 | 處置 |
|---|---|---|---|---|---|
| SEC-1 | `_guard.py` H2 豁免；`security.py` 憑證檢查 | 線上猜憑證 | medium／0.55 | 既有、未變嚴重（low，0.8）：v0.7.0 沒有 `Host` 檢查，本來就能猜；回應差異來自「帶有效憑證的中繼請求可以通過」這個 D9 的取捨，拿掉規則 1 也關不掉 | 使用者決定接受（2026-12-11）：程式不改；文件註明 token 要夠長；交給 epic 收尾的 chain analysis |
| SEC-2 | `_guard.py`：連線位址不是 loopback 就不檢查 | DNS rebinding（殘留） | medium／0.8（有 opt-out） | 已接受的風險（low，0.9）：AC-01、test plan D9 最後一段、D11；v0.7.0 行為相同 | 不改；文件「它擋不到的情況」有寫 |
| SEC-3 | `_guard.py` `remote_by_address` | 分類／fail-open | low／0.3 | 強化（low，0.75）：格式異常的位址、Unix socket 路徑、其他 ASGI server 回報的 `0.0.0.0` 會讓 `Host` 檢查整個失效；uvicorn 的 TCP 連線不受影響 | 已修（使用者決定，2026-12-11）：只有「不是 loopback 也不是 unspecified 的 IP」才跳過檢查，其餘比照只因標頭而遠端的請求；mutation M36 |
| SEC-4 | `serve.md`、quickstart、channel 頁 | 文件／虛假的安全感 | low／0.35 | 強化（low，0.5）：能自己決定 `Host` 的中繼 client 可以送 `Host: localhost` 通過；程式行為與 v0.7.0 相同 | 已修文件：新增「它不是存取控制」一段，中英文同步 |
| SEC-5 | `_guard.py` 本機建議文字 | 不安全的引導 | low／0.3 | 已接受（low，0.3）：用字是使用者核准的 D8；中繼建議句也能由攻擊者觸發（FP-3） | 程式不改；文件補上「只加你自己設定的名稱，紀錄裡的 `host` 可能是攻擊網頁的網域」 |
| SEC-6 | `cli.py` 提示、`serve.md` 範例 `dev.local` | 不安全的範例 | low／0.2 | 強化（low，0.15）：需要同網段攻擊者搶答 mDNS、受害者自己去開這個名稱 | 範例不改；文件補上「`.local` 名稱由同網路上的任何人回答」 |
| SEC-7 | `_guard.py` 跳脫 | log 偽造 | low／0.6 | 誤報（依 T-0037 DC-4 與 upstream 排除項）：行為存在（h11 接受 0xA0），瀏覽器送不出 | 已修（D2 補充，使用者核准）：ASCII 空白以外的空白字元一律跳脫；mutation M38 |
| SEC-8 | `_guard.py` `log_value` | 可用性 | low／0.25 | 誤報（0.9）：線性成本，受 HTTP 層上限約束；同 T-0037 C-12 | 已強化：先取前 201 個字元再跳脫，輸出不變 |
| SEC-9 | `_guard.py` 路由查詢在錯誤處理外層 | 錯誤處理 | low／0.25 | 誤報（0.85）：同一個請求在 routing 時也會丟同樣的例外；client 看到的都是 500 | 已強化：查詢時的例外一律當成「不要求憑證」，改走 `Host` 檢查；mutation M37 |
| SEC-10 | `_guard.py` 查詢與實際分派不一致 | 授權邏輯 | low／0.15 | 誤報（0.9）：前提是學生自己的 middleware 改寫路徑或替換 router | 不改 |
| SEC-11 | `cli.py` 設定錯誤訊息 | 資訊洩漏／誤標 | low／0.1 | 誤報（0.9）：`SettingsError` 的訊息只有欄位名與 source 名稱；token 是 `SecretStr` | 不改 |
| SEC-12 | `config.py` 接受非正規的 IP 寫法 | 輸入驗證 | low／0.1 | 誤報（0.9）：只會比對完全相同的字串，瀏覽器送不出 | 不改 |
| SEC-13 | 固定的 400 內容 | 資訊洩漏（指紋） | low／0.3 | 誤報（0.9）：比 v0.7.0 揭露得少 | 不改 |

候選以外的觀察：

- **FP-1（low，0.6，文件缺口）**：從 container 或 VM 發佈在 loopback 的 port（例如 `docker run -p 127.0.0.1:8765:8765`），server 看到的連線位址是 container 的網卡位址，所以不檢查 `Host`。v0.7.0 行為相同。已在文件「它擋不到的情況」補上。WSL2 的 localhost 轉送是否類似，沒有驗證。
- **FP-2（low，0.7）**：uvicorn 的 Unix socket 會讓 auth 開啟時的 `Host` 檢查失效。與 SEC-3 同一個修正。
- **FP-3（low，0.3）**：見 SEC-5。
- **FP-4（正面變更）**：`require_auth` 改走共用的憑證檢查後，預期的 secret 為空時不接受任何憑證。先前在 build 之後把 `auth_mode` 切到沒設 secret 的模式時，空的 `X-API-Key` 或 `Authorization: Bearer ` 會被接受。列入票的合約清單，交給 T-0042 寫進 CHANGELOG。

## 給 epic 收尾 chain analysis 的輸入

- SEC-1：auth 開著時，網頁可以把請求標成經過中繼，對掛了 `require_auth` 的路由線上猜 token。
- SEC-2 與 FP-1：從非 loopback 的 IP 位址進來的請求不檢查 `Host`（綁 `0.0.0.0` 的 server、container 發佈的 port）。
- SEC-13：固定的 400 內容可用來找出 cantus 所在的 port，可當作 SEC-1 的偵察步驟。
- T-0039 落地前，跨站的 `text/plain` POST 仍然送得出去（這張票只擋讀取回應的途徑）。

## 修正的 delta review（Security 軸）

- 範圍：commit `77e6a51` 相對於 `a4d7169` 的 shipped diff，由一個新的 `harness-reviewer` 在 Standards、Spec、Security 三個面向審查（2026-12-11）。reviewer 沒有 shell，執行過的證據引用主 session 的測試與 `reports/T-0038/mutations.txt`。
- 結論：這批修正只讓檢查變嚴，沒有放寬任何保護。`arrived_on_remote_ip` 為真時 `remote_by_address` 一定為真，所以跳過 `Host` 檢查的請求一定先經過遠端閘門；本機請求一律檢查 `Host`。沒有任何連線位址能同時跳過兩道保護。
- 連線位址各種形狀的結果：沒有位址或 loopback 是本機；LAN IPv4、global IPv6、IPv4-mapped 的 LAN 位址、帶 zone 的 link-local 位址是遠端且跳過 `Host` 檢查（AC-01，與修正前相同）；`0.0.0.0`、`::`、名稱、Unix socket 路徑、空的或格式異常的值是遠端且照樣檢查，除非豁免（SEC-3）。
- 複審發現（處置在 `reports/T-0038/stage6.md` 的 E 表）：E-2，IPv4-mapped 的 unspecified 位址原本交給 Python 版本決定，已改成依對應的 IPv4 位址判斷；E-8，Unix socket 的建議網址連不到該 server、`host` 紀錄沒有 address 欄位，不處理（紀錄欄位是使用者核准的 D8）；E-13，SEC-3 的 breaking 範圍補上「Unix socket 前面放會轉送公開 `Host` 的 reverse proxy」。
- SEC-3 的 breaking 範圍：`Host` 不是允許的名稱時，開了 auth 的 app 上不需要憑證的路由，以及 opt-out 下的所有路由，對下列請求從 200 變成 400：用非 IP base URL（例如預設的 `testserver`）的 in-process 測試 client；跑在 Unix socket 上、前面有轉送公開 `Host` 的 reverse proxy 的 server。
- 修正這些發現的 commit（`4e86a9a`）在 `cantus/` 底下只改了 `_guard.py` 的 IPv4-mapped 判斷與移除一個沒有作用的 `noqa`，其餘是說明文字、`config.py` 的註解、測試、文件與紀錄；stage 8 在該 commit 上重跑。
- `4e86a9a` 的複審（第三次，2026-12-11）確認這個改動只會更嚴：唯一的行為差異是舊的 Python 修補版本上 `::ffff:0.0.0.0` 從「跳過檢查」變成「照樣檢查」。它指出一個測試缺口（F-1）：沒有測試涵蓋「連線位址是 IPv6 或 IPv4-mapped 的 loopback，再加上轉送標頭」。已補上測試與 mutation M42。

## 沒有涵蓋的範圍

- 兩個 reviewer 都沒有執行測試、請求或攻擊重現；候選 reviewer 沒有讀 `tests.diff` 的內容。
- 誤報過濾讀的第三方原始碼來自主 checkout 的環境（uvicorn 0.47.0、starlette 1.0.0、fastapi 0.136.1、pydantic-settings 2.14.1），與這張票量測用的版本（uvicorn 0.56.0、fastapi 0.166.0、pydantic-settings 2.16.4）不同。
- uvicorn 以外的 ASGI server 怎麼回報 `scope["server"]`、HTTP/2 的 `:authority`，沒有驗證。
- 瀏覽器端對 rebinding 的緩解（例如 Local Network Access）沒有納入判定。
- 相依套件掃描、可用性與流量限制依 upstream 規則不在範圍內。
- 跨票的 chain analysis 在 epic 收尾時做。
