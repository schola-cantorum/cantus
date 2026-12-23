# Security review：T-0039（`Origin` 檢查與只收 JSON 的 Tool 呼叫，擋下跨站瀏覽器請求）

- 範圍：分支 `tickets/T-0039/origin-and-json-block-cross-site-calls`，base `origin/main` `7bafc69`（= merge-base），HEAD `facb2c2`（四個 commit）。審查時工作樹乾淨、沒有未追蹤的檔案。Git 範圍由主 session 擷取成 diff 交給 reviewer。
- 方法：專案 `security-review` skill。一個 `harness-reviewer` 依 upstream 方法論列出所有候選（不套用嚴重度與信心門檻），共 11 個；另一個獨立的 `harness-reviewer` 逐一做誤報過濾，並補了 2 項候選沒涵蓋的觀察（FP-1、FP-2）。兩個 reviewer 都沒有 shell：下面的判定是讀程式碼推論，只有標明「實測」的部分由主 session 執行過。
- 信任邊界（spec「Trust boundaries」）：同一台機器上瀏覽器裡的網頁（跨站請求、DNS rebinding、跨站 WebSocket 握手）；網路上的其他電腦；放在 loopback server 前面的中繼；讀 server log 的人；營運者的環境變數與設定。
- 本次變更的攻擊面：routing 之前的 `Origin` 檢查與它的解析、own origin 的判定、`Settings.allowed_origins`、哪些請求免做 `Origin` 檢查、只收 JSON 的規則與路徑分類、兩種拒絕紀錄與建議句、文件。

## 結果

達到報告門檻（HIGH／MEDIUM 且信心 ≥ 0.8）的 finding：**0**。兩個 reviewer 各自嘗試建構、都沒有建構出來的有四項：瀏覽器網頁對預設 loopback server 執行 Tool 的請求；被接受卻由外站頁面送出的 `Origin`；被接受而瀏覽器跨站不需 preflight 的 `Content-Type`；`serve()` 的 app 裡 `is_tool_call` 漏掉的 Tool 路由。這次變更關掉了 T-0038 交給 chain analysis 的一條路（跨站 `text/plain` POST 會執行 Tool）。

| id | 位置（審查快照） | 類別 | 候選嚴重度／信心 | 過濾結果 | 處置 |
|---|---|---|---|---|---|
| C-1 | `_guard.py` `is_own_origin`；`serve.md` own origin 段 | XSS／信任錨 | medium（前提成立時）／0.35 | 既有、未加重（low，0.1）：需要學生接入說明來自不受信任來源的 Tool、開 `/redoc`、auth 為 `none`。讀了 `fastapi/openapi/docs.py`（0.167.0）：`/redoc` 沒有 `untrusted-spec`，兩個文件頁的 script 來自 CDN、沒有 SRI。ReDoc 預設不消毒是 reviewer 的認知，沒有讀到原始碼 | 已修文件：own origin 上能執行 script 的東西都被完全信任；Tool 說明來源不受信任時把 `redoc_url` 設成 `None`。改預設值屬契約面，留給使用者決定 |
| C-2 | `is_own_origin`：只看 port | 授權邏輯 | low／0.3 | 已接受的殘留（low，0.1）：D12，文件已揭露；跨站網頁自己做不到 | 不改 |
| C-3 | `origin_checked = not arrived_on_remote_ip(scope)` | CSRF | low（有 opt-out 時 medium）／0.5 | 行為面是已接受的殘留（D14「left open」、SEC-2、FP-1）；文件有新缺口（low，0.7）：「relies on auth」在 opt-out 下不成立，Origin 段沒提 container | 已修文件，中英文同步。opt-out 下對遠端 IP 也檢查 `Origin` 會改 AC-01，沒有採用 |
| C-4 | `serve.md`、quickstart、`tui.md` | 文件／虛假的安全感 | low／0.45 | 文件缺口，屬實（0.85）：跨站的 `GET`／`HEAD`（圖片標籤、`no-cors`）不帶 `Origin` | 已修文件：送 `Origin` 的時機改精確；「你自己的路由」補上不要讓 `GET` 改動狀態或執行 tool；quickstart 與 `tui.md` 的句子收窄 |
| C-5 | `PAGE_ADVICE` | 不安全的引導 | low／0.25 | 已接受的殘留（low，0.1）：D16 是使用者核准的用字，同 T-0038 的 SEC-5；文件已寫「紀錄裡的值可能是攻擊者的頁面」 | 程式不改。要不要在句子裡加「仔細核對名稱」由使用者決定 |
| C-6 | `origin` 拒絕紀錄 | log 洪泛 | low／0.6 | 已接受的殘留：T-0037 的 D2、T-0039 的 D14 最後一項；upstream 的 DoS 與 log 排除項適用 | 不改；交給 chain analysis |
| C-7 | `_allowed_origin_entry`；文件表格 | 不安全的設定引導 | low／0.3 | 強化加文件缺口（low，0.15）：需要同網段攻擊者；與 base 相比沒有變糟 | 已修文件：`allowed_origins` 段補上 `.local` 與明文 `http` 的警告 |
| C-8 | `_header_values`、讀 `allowed_origins` | fail-open | low／0.15 | 誤報（0.05）：header key 是 `str` 的 ASGI server 上，`Host` 檢查先回 400；其餘例外都是 500 | 順手強化：讀 `allowed_origins` 改用 `getattr` |
| C-9 | 沒有 `Origin` 就放行 | XS-Leak | low／0.2 | 既有、未變（0.05）；upstream precedent 5 適用 | 文件補半句：讀不到回應，但看得出有沒有回應 |
| C-10 | `NO_ORIGIN_ADVICE` | 不安全的引導 | low／0.2 | 誤報（0.02）：語意是「放到 HTTP 伺服器上」 | 不改；用字是否改成「http or https」由使用者決定 |
| C-11 | `app_path`、`is_tool_call` | 路徑正規化 | low／0.1 | 在已安裝版本上是誤報（0.05）：`starlette/_utils.py`（1.10.0）與 `app_path` 邏輯逐行相同；`root_path` 由營運者設定 | 不改；starlette 的最低版本列為未驗證 |

候選以外的觀察：

- **FP-1（low，0.2，文件缺口）**：先前在同一個 port 上由別的程式提供、還開著的頁面，或它註冊的 service worker，也算 own origin。已在文件 own origin 段補上，並建議用沒有其他程式在用的 port。
- **FP-2（low，0.1，在這次 diff 之外）**：`cantus/adapters/mcp_server.py` 的 HTTP transport 是另一個會執行 Tool 的 HTTP 面，不經過 `RequestGuard`，預設 port 也是 8765。它是否能用沒有驗證（環境沒裝 `mcp`；MCP adapter 對 SDK 1.x 已知是壞的）。交給 chain analysis 與 MCP adapter 所在的 epic。

## 給 epic 收尾 chain analysis 的輸入

- SEC-1 的現況：auth 開著時，rebinding 網頁把請求標成經過中繼，仍然可以用 `GET` 試 token、用猜中的 token 讀 `GET` 路由；它的 `POST` 帶自己的 `Origin`，執行不了 Tool（D14 選項 B）。
- C-3：從遠端 IP 進來的請求不檢查 `Origin`（綁 `0.0.0.0`、container 發佈的 port、另一台機器上的中繼）；opt-out 下擋在跨站網頁前面的只剩只收 JSON 的規則與沒有 CORS 標頭這件事。學生自己的 WebSocket 路由與非 Tool 的 `POST` 路由沒有保護。
- C-1、C-2、FP-1：own origin 上能執行 script 的東西等同完全信任（`/redoc` 的說明渲染、CDN、同 port 的其他 loopback 位址、先前的頁面與 service worker）。
- C-6 與 C-5 的組合：任何網頁都能無限觸發 `refused origin` 紀錄，每筆都帶同一句建議。
- C-4：跨站的 `GET` 不帶 `Origin`；學生自己會改動狀態的 `GET` 路由沒有保護。
- FP-2：MCP server 的 HTTP transport。

## 修正的 delta review（Security 軸）

- 範圍：commit `6b9b541` 相對於 `facb2c2` 的 shipped diff，由一個新的 `harness-reviewer` 在 Standards、Spec、Security 三個面向審查（2026-12-11）。reviewer 沒有 shell。
- 結論：沒有任何修正放寬檢查。本來被拒絕的 `Origin` 現在仍被拒絕，本來要過檢查的請求沒有跳過。`is_own_origin` 改成一次呼叫、`on_remote_ip` 同時推得兩個旗標，這兩處經逐值推理，行為與修正前相同。
- ASCII 比對與 port 範圍這兩項修正都只會讓更多值被判成無效。header 以 Latin-1 解碼，產生不了 U+017F，所以對請求來說觀察不到差異；會受影響的只有設定值。
- 複審發現（處置在 `reports/T-0039/stage6.md` 的 D 表）：D-7，拿掉 `bytes(...)` 之後，header 值若是 `memoryview` 會在 guard 內丟例外（500，不是放行），不處理；D-8 與 D-11 是文件，已修。
- 修正這些發現的 commit（`bf84303`）在 `cantus/` 底下只改 docstring 與一行註解，沒有再做一次複審。

## 沒有涵蓋的範圍

- 兩個 reviewer 都沒有執行測試、請求或攻擊重現。瀏覽器行為（何時送 `Origin`、CORS safelist、service worker、ReDoc 的預設值）依 reviewer 對規範與函式庫的認知；主 session 在 stage 8 用真的 Chromium 實測了其中三項：跨站 `text/plain` POST 帶 `Origin`、JSON 會先送 preflight、加了 `X-Forwarded-For` 的跨站請求只送出 preflight。
- 第三方原始碼讀的是這個 checkout 的環境（fastapi 0.167.0、starlette 1.10.0、uvicorn 0.56.0）；`pyproject.toml` 允許的最低版本沒有讀。
- uvicorn 以外的 ASGI server、HTTP/2、Chromium 以外的瀏覽器，沒有驗證。
- 相依套件掃描、可用性與流量限制依 upstream 規則不在範圍內。
- 跨票的 chain analysis 在 epic 收尾時做。
