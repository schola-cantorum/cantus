# Security review：T-0037（遠端請求需要驗證；沒開 auth 不得對外啟動）

- 範圍：分支 `tickets/T-0037/remote-requests-need-auth`，base `origin/main` `03efa53`（= merge-base）。審查對象是後來原樣 commit 成 `32109fd` 的快照：已 commit 層（`622794c`，只有 relay probe 紀錄與 test plan）、工作樹的 tracked diff（SHA-256 `a8949de534a145808dd17ff799a9ef42130d7e50dbe6c32dcb7d1a5e8b3ca1d2`）與 6 個未追蹤的新檔（`cantus/serve/_guard.py` 與 5 個測試檔）。審查後的修正另有一次 delta review，見文末。
- 方法：專案 `security-review` skill。一個 `harness-reviewer` 依 upstream 方法論列出所有候選（不套用嚴重度與信心門檻）；每個候選再交給一個獨立的 `harness-reviewer` 做誤報過濾，共 14 個。審查者只有讀檔工具，結論來自讀程式碼推理，沒有執行攻擊或 HTTP 請求。
- 信任邊界（spec「Trust boundaries」）：同一台機器上的 HTTP client，包含使用者瀏覽器裡的網頁（跨站請求與 DNS rebinding）；網路上的其他電腦；放在 loopback server 前面的中繼（tunnel、reverse proxy、port proxy）；呼叫 `/channels/` 的聊天平台。營運者自己的程式與它 import 的模組屬於可信範圍。
- 本次變更的攻擊面：新的 request guard（本機／遠端分類、遠端閘門、`/channels/` 豁免、`root_path`、WebSocket 拒絕、拒絕紀錄）、`Settings.allow_unauthenticated_remote`、`serve()` 的拒絕啟動與 opt-out 警告、`cantus serve` 的新旗標與設定錯誤處理，以及教營運者怎麼設定的文件。

## 結果

達到報告門檻（HIGH／MEDIUM 且信心 ≥ 0.8）的 finding：**0**。14 個候選裡沒有一個被判定為「本次變更新增、攻擊者可利用」的缺陷：10 個屬於強化或文件精確度，4 個是誤報。

| id | 位置（審查快照） | 類別 | 候選嚴重度／信心 | 過濾結果 | 處置 |
|---|---|---|---|---|---|
| C-1 | `_guard.py` `remote_by_address`；`serve.md` Unix socket 句 | 文件／分類依賴 ASGI server | medium／0.5 | 強化（low，0.7）：行為符合 spec（沒有連線位址算本機）；文件的絕對說法不成立 | 已修：文件改成 Unix socket 一律開 auth |
| C-2 | `serve.md`「只會更嚴」；`security.py` `require_auth` | 文件／保證過寬 | low／0.85 | 強化（low，0.85）：事後關掉 auth 會放寬本機請求，是既有行為 | 已修：文件只保證「事後關 auth 或設 opt-out 不會讓遠端通過」 |
| C-3 | `app.py` opt-out 警告條件；`_guard.py` 閘門 | 設定／潛伏的 opt-out | low／0.7 | 強化（low，0.85） | 已修（同 stage 6 P-1）：build 時有掛 auth，閘門就只看 auth 是否仍開著；mutation M16 |
| C-4 | `tui.md`、quickstart、channel 頁 | 文件／把 403 寫成通則 | low／0.55 | 強化（low，0.75）：不做標記的中繼看起來是本機 | 已修：改成「前面有中繼就開 auth」，403 限定 Cloudflare Tunnel 且沒有 opt-out |
| C-5 | `_guard.py` `/channels/` 前綴豁免 | 存取控制／豁免範圍 | low／0.45 | 強化（low，0.85）：spec 明定的契約；core 沒有這類路由 | 已修文件：不要把自己的路由放在 `/channels/` 底下 |
| C-6 | `_guard.py` 跳脫 | log 偽造 | low／0.55 | 強化（low，0.85） | 已修（使用者核准的 D2 補充）：Zl、Zp、Cf 類字元一律跳脫，截斷不切斷跳脫序列 |
| C-7 | `cli.py` 印出 `ValidationError` | 資訊洩漏 | low／0.3 | 誤報（0.85）：token 欄位是 `SecretStr`，任何字串都通過驗證，不會出現在錯誤裡；先前的 traceback 也印同樣內容 | 不改 |
| C-8 | `cli.py` 壓掉 UserWarning 後只靠 logging | 警告可能消失 | low／0.4 | 強化（low，0.8）：要讓它消失得由營運者自己的模組調低 logging | 已修：CLI 自己把警告寫到 stderr；mutation M18 |
| C-9 | `_guard.py` 沒有連線位址算本機 | 分類／其他 ASGI 介接層 | low／0.3 | 強化（low，0.8）：AC-01 明文要求；uvicorn 給的是已接受 socket 的位址 | 不改（使用者決定） |
| C-10 | `_guard.py` auth 開啟時放行所有遠端；`serve.md` | 文件／自訂路由沒有 auth | low／0.45 | 強化（low，0.85）：auth 是逐路由掛上的既有設計 | 已修文件：`serve()` 之後加的路由與 `/channels/` 外的 channel 要自己加 `Depends(require_auth)` |
| C-11 | guard 在 `ServerErrorMiddleware` 外層 | 錯誤處理 | low／0.45 | 強化（low，0.85）：攻擊者碰不到；結果是 fail-closed | 不改（使用者決定）；畸形的 `scope["server"]` 已改成算遠端 |
| C-12 | 拒絕紀錄沒有流量限制 | 可用性 | low／0.6 | 誤報（0.9）：已知並接受（R2-F7 後半）；每筆紀錄長度有上限 | 不改 |
| C-13 | WebSocket 拒絕時不看第一則訊息的型別 | 協定處理 | low／0.3 | 誤報（0.9）：符合規範的 ASGI server 第一則一定是 `websocket.connect` | 不改 |
| C-14 | `Settings.host="localhost"` 不解析 | 啟動檢查 | low／0.2 | 誤報（0.9）：spec 明定不做 DNS 解析；逐請求的閘門仍然在 | 不改 |

## 修正的 delta review（Security 軸）

修正動到 `cantus/`、`tests/`、`docs/`，所以另派一個新的 `harness-reviewer` 只看修正的 diff（`32109fd` 到工作樹，SHA-256 `cec8329728cf9b0b82d4b12bac50abe2701d4fbe10c86ad557d54094187e35a2`）。結論：沒有新的繞過路徑；新的閘門邏輯在每個分支都比舊的嚴或相同；畸形的連線位址都 fail-closed；CLI 的 log filter 只丟掉完全相同的 opt-out 文字，並在 `finally` 移除。它另外列出 6 個低嚴重度或資訊性的項目：

| id | 內容 | 處置 |
|---|---|---|
| DC-1 | 文件的「只會更嚴」仍是全稱句：營運者把 `auth_mode` 改成另一種模式卻沒設對應的 secret 時，`require_auth` 會拿空字串比對（既有行為） | 已修文件：拿掉全稱句；`require_auth` 的既有行為不在這張票處理 |
| DC-2 | 走 `cantus serve` 時 opt-out 不寫進 log | 已修文件：寫明 CLI 只印在 stderr |
| DC-3 | `header_log_value` 的 `<missing>`／`<duplicate:N>` 可被請求端偽造 | 交給 T-0038（第一張會記錄標頭值的票）決定 |
| DC-4 | Zl／Zp／Cf 以外的隱形字元不跳脫 | 不改：超出核准的範圍 |
| DC-5 | `root_path` 剛好是 `/channel` 這類前綴時，新舊切法結果不同 | 不改：和 Starlette 的 routing 一致，請求仍會經過 channel 的簽章驗證 |
| DC-6 | 沒有測試確認 log filter 會被移除 | 不改：filter 只會丟掉 opt-out 那一句 |

delta review 之後又做了幾處小修（文件措辭、`header_log_value` 不分大小寫比對名稱、測試），依規定沒有再送一輪；所有檢查與 18 個 mutation 都在最終的工作樹上重跑過。

## 給 epic close-out chain analysis 的輸入

- H2（使用者 2026-12-09 的決定）：DNS rebinding 的網頁對瀏覽器來說是 same-origin，可以不經 preflight 加上 `X-Forwarded-For`，讓請求變成遠端而跳過 `Host`／`Origin` 檢查。T-0038 要讓「只因標頭而算遠端、且路由不需要憑證」的請求仍做 `Host` 檢查；在那之前，auth 開著但 `dashboard_requires_auth=False` 的路由，以及 opt-out 的 server，都吃得到這條路。
- C-9、C-1：分類依賴 ASGI server 回報的 `scope["server"]`。nginx 預設的 `proxy_pass`、`ssh -R`、`socat` 這類不做標記的中繼會被當成本機，只能靠文件要求開 auth。
- C-10：auth 是逐路由掛上的；`serve()` 之後才加的路由與 `/channels/` 以外的自訂 channel，在 auth 開著時對遠端沒有任何保護。
- C-5：`/channels/` 豁免是路徑前綴，底下的任何路由都不受檢查。
- DC-1：`require_auth` 每個請求才讀 `auth_mode` 與 secret，執行中改設定可能讓比對對象變成空字串。
- DC-3：拒絕紀錄裡的標頭值可以偽裝成「缺少」或「重複」。

## 涵蓋範圍的限制

- 沒有執行任何攻擊或 HTTP 請求；真實行程上的行為由這張票的 stage 8 驗證（真實 `cantus serve`、cloudflared tunnel、真實 WebSocket 握手）。
- 未涵蓋：相依套件掃描、可用性與流量限制（C-12 之外）、低嚴重度的強化建議（已列給使用者）、uvicorn 0.55 以外版本回報 `scope["server"]` 的方式、wsproto 實作在 WebSocket 拒絕時的行為。
