---
synced_from: spec.en.md
synced_from_sha: d18181280d3b36b54db11ad274e59a86a0df15e0
---

# Spec：serve 強化

本檔是 `spec.en.md` 的稽核用譯本，正文以英文版為準。所有驗收條件（AC）都由
[traceability.md](traceability.md) 推導而來，traceability 是唯一的事實來源。

- Epic：`0002-serve-hardening`
- 狀態：依 review 第 1 輪修訂，準備進入第 2 輪
- 列與驗收條件的事實來源：`traceability.md`（本 spec 由它推導）
- 需求：`requirement.md`（stage 1，2026-12-05 確認；本 spec「其他說明」註明取代之處，以本 spec
  為準）
- 發行：v0.7.0 之後的第一個 release。版號在準備該 release 時決定；該 release 要通過 ADR-0013 的
  gate。
- 相依：T-0031（把 ADR-0018 推廣成專案的 stage 8 規則）必須在本 epic 任何一張票進入 stage 5 之前
  落地。

## 問題陳述

學生在自己的筆電上用預設值（loopback、不驗證身分）執行 `cantus serve`，並用同一個瀏覽器上網。
他造訪的任何網頁都能讓瀏覽器對這台 server 送出 request，而 server 就會執行 Tool：2026-12-05 在
真實的 Chromium 瀏覽器中重現過，一個跨 origin 的 `text/plain` POST 執行了 Tool 本體，只是瀏覽器把
回應藏起來（`reports/c2-browser-probe/`）。由於 server 從不檢查 `Host` header，使用 DNS rebinding
的網頁還能讀到 server 的回應，包括 Tool 清單與它們的 schema。

旁邊還有三個相關的缺口。沒有任何機制阻止學生在不驗證身分的情況下綁定 `0.0.0.0`，不論是透過
`--host`，還是自己把 host 傳給 `uvicorn.run`，這樣會把每個 Tool 暴露給區域網路；在 loopback
server 前面接 tunnel 或 reverse proxy，則會把它暴露給整個網際網路。開啟身分驗證之後，文件 route 仍然
會把每個 Tool 的說明提供給任何來問的人。而終端機儀表板 `cantus tui` 會把 server 傳來的字串當成
Textual markup 渲染，並讓終端機控制字元直接通過，所以一個刻意設計的值就能讓它當掉、埋入可點擊的
動作，或寫入終端機。另外，整個套件裡的安裝提示仍寫著 `cantus[...]`，那是 PyPI 上另一個專案。

## 解法

server 把每個送到它自己路徑的 request 分成 **local**（從 loopback 位址進來，且沒有帶 forwarding
header）和 **remote**（其他所有情況，涵蓋其他機器、tunnel、reverse proxy 與容器網路）。remote
request 必須通過身分驗證，除非 operator 明確選擇關閉這項要求。local request 必須以 loopback host 名稱
（或 operator 加入的名稱）指稱 server，而且如果是瀏覽器送出的，必須來自 server 自己的 origin（或
operator 加入的 origin）；因此網頁不論是跨站還是 rebinding，都無法使用這台 server。Tool 呼叫必須是
JSON。channel webhook 路徑照常運作，因為這些檢查會略過 `/channels/`。

server 也會拒絕在沒有身分驗證的情況下於非 loopback 位址啟動，除非 operator 選擇關閉這項要求，而關閉時
會明確發出警告。開啟身分驗證時，文件 route 也需要身分驗證。TUI 把每個 server 值都顯示成經過跳脫的純文字，
遇到格式錯誤的資料也不會當掉。安裝提示改寫成 `'cantus-agent[...]'`。

## 使用者故事

1. 身為在筆電上執行 `cantus serve` 的學生，我希望我造訪的網頁無法執行我的 Tool 或讀取我的
   server，這樣上網就不會讓陌生人透過我的 agent 行動。
2. 身為需要自訂本機 host 名稱的學生，我希望能在設定中加入允許的 host 名稱與 origin，寫錯時能得到
   清楚的錯誤，這樣保護機制就不會把我鎖在外面，也不會悄悄變弱。
3. 身為透過 tunnel 串接聊天平台的學生，我希望 webhook 路徑照常運作，這樣強化 server 不會弄壞我的
   channel。
4. 身為把 server 綁定 `0.0.0.0` 或在前面接 tunnel 的學生，我希望除非開啟身分驗證，否則來自其他機器的
   request 一律被拒絕，而且 server 在沒有身分驗證時拒絕在非 loopback 位址啟動，這樣我就不會意外暴露我的
   Tool。
5. 身為在信任的網路上刻意執行開放 server 的 operator，我希望有一個明確的關閉選項，並清楚告訴我它會
   暴露什麼，這樣我仍然可以有意識地這麼做。
6. 身為開啟身分驗證的 operator，我希望文件 route 也需要身分驗證，這樣我的 Tool 清單與 schema 就不會公開。
7. 身為用 `cantus tui` 連到學生的 server 的老師，我希望每個值都顯示成文字，並能容忍格式錯誤的資料，
   這樣刻意設計的值就無法讓我的終端機當掉或被操控。
8. 身為 request 被拒絕的學生，我希望 server log 和 TUI 會說明是哪一項檢查拒絕了它，這樣我可以修正
   設定，而不是把保護關掉。
9. 身為遇到缺少選用相依套件的學生，我希望提示寫出我真的能安裝的套件名稱，而且格式是我的 shell 能
   接受的。

## 驗收條件

### Request 分類與檢查

- **AC-01** 受保護的 request 若其連線位址存在且不是 loopback 位址，或帶有 forwarding header，就是
  remote；否則是 local（包括連線位址不存在的情況）。當 auth 為 `none` 且未設定關閉選項時，remote
  request 會以 403 `Remote access requires authentication` 拒絕；否則它略過 `Host` 與 `Origin`
  檢查，既有的身分驗證照現行方式套用。（TR-01–08）
- **AC-02** local 的受保護 request 若 `Host` header 缺少、重複，或指名的 host 不是 `localhost`、
  loopback IP literal 或 `allowed_hosts` 中的項目（忽略 port、不分大小寫），會以 400
  `Host not allowed` 拒絕。`/channels/` 底下的路徑不檢查；其他所有路徑都檢查，包括未註冊的路徑，以及
  `serve()` 回傳後才加入的 route。（TR-09–15）
- **AC-03** local 的受保護 request 若帶有的 `Origin` 既不是自己的 origin（由連線的 port 組成），也不是
  `allowed_origins` 中的項目（這類 Origin 包括 `null`、空值、重複的 header、另一個本機 port，以及等於
  request 自己的 `Host` 但未設定的 origin），會以 403 `Origin not allowed` 拒絕；若是 WebSocket handshake，
  則改以 code 1008 關閉。沒有 `Origin`、來自自己 origin 或來自已設定 origin 的 request 會被接受；
  來自自己 origin 的 preflight 照現行方式回應 405。（TR-16–26）
- **AC-04** guard 在 routing 與身分驗證之前執行，順序依 traceability §2.3；每個拒絕回應都恰好是
  `{"detail": "<text>"}`，不回顯任何 header 值、不記錄 session、不帶 alias 的 deprecation header，
  並在 logger `cantus.serve` 寫入一筆 `WARNING` 紀錄，寫明檢查項目、method、路徑，以及經過跳脫與截斷
  的被拒值。（TR-27–32）
- **AC-05** `/tools/` 或 `/skills/` 底下受保護的 `POST`，若 media type 不是 `application/json`
  （缺少、空值、form 編碼、`text/json`、`+json` 類型），會在 routing 之前以 415 拒絕，local 與 remote
  request 皆然，未知的 Tool 名稱也一樣；帶參數或任何大小寫的 `application/json` 都會被接受。
  （TR-33–38）

### 設定與啟動

- **AC-06** `Settings` 有 `allowed_hosts`、`allowed_origins`（預設為空 list）與
  `allow_unauthenticated_remote`（預設為 false），各自可從對應的 `CANTUS_SERVE_*` 變數讀取；無效項目
  （traceability §2.1）會引發寫明欄位名稱的檢核錯誤；格式錯誤的環境變數值對 `cantus serve` 使用者
  呈現為 `cantus serve: error: ...` 並以 exit 1 結束。（TR-39–43）
- **AC-07** 對於 auth 為 `none`、未設定關閉選項的非 loopback 綁定，`serve()` 會引發寫明
  `--allow-unauthenticated-remote`、`bearer` 與 `api-key` 的 `ValueError`；對 loopback 綁定（包括
  `127.0.0.2`、`LOCALHOST`、`[::1]`）與有身分驗證的綁定則建立 app；當 auth 為 `none` 且設定了關閉選項時，
  建立 app 並恰好發出一個內含 `allow_unauthenticated_remote is set` 的 `UserWarning`，開啟身分驗證時則
  不發出。（TR-44–48）
- **AC-08** 不論透過 `--host` 或 `CANTUS_SERVE_HOST`，`cantus serve` 都會把拒絕訊息印成
  `cantus serve: error: ...`，並在不綁定的情況下以 exit 1 結束；`--allow-unauthenticated-remote` 與
  對應的環境變數都能啟動 server，並在 stderr 印出警告；`--help` 會列出這個 flag。
  （TR-49–51）

### 文件 route

- **AC-09** auth 為 `bearer` 或 `api-key` 時，四個文件 route（包括 `<docs_url>/oauth2-redirect`）
  在沒有憑證或憑證錯誤時回應 401，憑證有效時回應 200，不受 `dashboard_requires_auth` 與
  `introspection_requires_auth` 影響；auth 為 `none` 時回應 200；把某個 URL 設定設為 `None` 或 `""`
  會關閉該 route（404），app 仍能建立；重新註冊的 route 不出現在 `/openapi.json`，但出現在
  `gated_routes`。（TR-52–57）

### TUI

- **AC-10** TUI 從 server 收到的每個值（traceability §3.9 列出的、位於 Sessions、Inspector、Tools、
  Queue、Health、Permissions 與 Dataflow 窗格的欄位）都渲染成字面文字，除換行以外的 C0 與 C1 控制
  字元顯示成 `\xNN`；格式錯誤的結構在受影響的儲存格顯示 `?`，app 在下一次 poll 繼續更新；server 回傳的
  400 或 403 會在 Health 窗格顯示其狀態碼與 `detail`。匯出的 `format_*` helper 仍回傳 `str`。
  （TR-58–64）

### 安裝提示

- **AC-11** `cantus/` 底下的每個安裝提示，不論是在任何例外型別中引發、由 CLI 印出，或寫在 docstring
  裡，包括拆成多個字串 literal 的提示，都寫成 `pip install 'cantus-agent[<extra>]'`；有測試逐一確認
  每個列出的位置確實是這個寫法，並有掃描確認 `cantus/` 中除了 `cantus-agent[` 以外沒有 `cantus[`。（TR-65）

### 文件與紀錄

- **AC-12** traceability TR-66 列出的錯誤陳述，在所列頁面及其鏡像頁中都已不存在；serve 頁面及其鏡像
  頁描述 TR-67 列出的新行為；`protocols/serve.md` 納入頁面 runner 的範圍，CI 無法執行的區塊加上
  `vv:skip` 標記，且頁面 runner 與 zh-tw parity 檢查都通過。（TR-66–68）
- **AC-13** `CHANGELOG.md` 的 `[Unreleased]` 條目（以 `/tw-emoji-release-note` 產生）與
  `docs/migrations/` 中的一份 migration guide，寫出 TR-69 列出的每個項目與兩個升級步驟。（TR-69）

### 真實介面（stage 8，各票的 ticket build；依 T-0031 推廣後的 ADR-0018）

- **AC-14** 在真實的 Chromium 中，從 checkout 外一個空資料夾、以 `localhost:8899` 提供的 C2 probe，
  對 v0.7.0 會建立 `marker.txt`，對 ticket build 則不會建立，且 ticket build 的 log 顯示
  `POST /tools/add` 與 `OPTIONS /tools/add` 都回應 403；真實的 `cantus serve` 對帶
  `Host: attacker.example:8765` 的 `curl` 回應 400。（TR-70、TR-71）
- **AC-15** 真實的 `cantus serve --host 0.0.0.0` 在 auth 為 `none` 時不綁定並以 exit 1 結束；使用
  `--host 127.0.0.1 --allow-unauthenticated-remote` 時會啟動並發出警告；以預設 `Settings` 建立、用
  `uvicorn.run(host="0.0.0.0")` 執行的 app，會以 403 拒絕來自區域網路另一台機器的 JSON request，並
  正常處理來自 `127.0.0.1` 的 request。（TR-72、TR-73）
- **AC-16** 在真實終端機中執行的真實 `cantus tui`，連到存有刻意設計之值的真實 server 時，會以字面方式
  渲染這些值、不改動剪貼簿，並持續運作至少三次 poll。（TR-74）
- **AC-17** 透過真實的 cloudflared quick tunnel，auth 為 `none` 的 server 上的 `POST /tools/add`
  會以 403 `Remote access requires authentication` 拒絕，簽章錯誤的 `POST /channels/line` 得到該
  channel 的 401，而 auth 為 `bearer` 時 TUI 能透過 tunnel 連線；若該服務無法使用，這項條件記錄為
  未實測並附上錯誤、維持 open，在它仍 open 時關閉 epic 需要使用者明確核准。（TR-75）

## 實作決策

- **單一 guard，位於 routing 之前。** 一個 ASGI 層級的 guard 包住 `serve()` 回傳的 app，處理 `http`
  與 `websocket` scope；`lifespan` 原封不動通過，所以即時 channel 與共用的 HTTP client 照現行方式
  啟動與停止。它對 request 分類、套用 traceability §2.3 的檢查、記錄拒絕，其餘情況就呼叫 app。它在
  建立時讀取一次 `Settings`，每個 request 讀取連線位址。它不是公開 symbol。
- **為什麼依連線分類，而不是依綁定。** `serve()` 看不到 `uvicorn.run` 綁定的位址，所以以
  `Settings.host` 為準的檢查會漏掉 `uvicorn.run(app, host="0.0.0.0")`，而且在 port 不同時會拒絕
  所有 request。連線位址才是 ASGI server 實際接受該 request 的位址（uvicorn 回報的是所接受 socket
  的本機位址；2026-12-05 已實測確認：綁定 `0.0.0.0` 時，loopback 連線回報 `127.0.0.1`，區域網路連線
  回報區域網路位址）。forwarding header 用來標示經由 tunnel 或 proxy 轉送、而該 tunnel 或 proxy 本身
  透過 loopback 連線的 request。加上 forwarding header 只會讓 request 受到更嚴格的檢查，而瀏覽器
  不經 preflight 就無法附加這種 header；preflight 不帶這種 header，因此會遇到 `Origin` 檢查。
- **Port 的處理。** `Host` 檢查忽略 port，因為 rebinding 網頁一定使用網域名稱，絕不會是 loopback IP
  literal 或 `localhost`。`Origin` 檢查保留 port（取自連線位址），因為另一台本機 server（例如
  `localhost:8899` 上的網頁）是不同的 origin。
- **啟動拒絕** 保留在 `serve()` 裡，作為以 `Settings.host` 為準、提早出現且易讀的錯誤；每個 request
  的 remote gate 才是不依賴 `Settings` 的保護。CLI 透過既有的錯誤路徑印出拒絕訊息與設定檢核錯誤。
- **身分驗證下的文件 route。** 開啟身分驗證時，app 不讓 FastAPI 註冊文件 route；改為在身分驗證 dependency
  後面註冊等效的 route，並排除在 schema 之外。這時瀏覽器無法開啟 `/docs`；serve 頁面會說明如何用
  `curl` 加 token 讀取 `/openapi.json`（決定 S3）。
- **既有的警告。** auth 為 `none` 時的 introspection 與 dashboard 警告維持不變。以「the legitimate local-teaching use of an open server」（開放 server
  在本機教學上的正當用途）來說明理由的程式碼註解，改寫為：除非 operator 選擇關閉要求，否則開放 server
  只限本機使用。
- **TUI。** 各窗格先把除換行以外的 C0 與 C1 控制字元替換成 `\xNN`，再用 server 值建立 rich `Text`
  物件（不解析 markup）；匯出的 `format_*` helper 保留 `str` 回傳型別。列的 key 不再只來自 server
  id，所以重複的 id 不會相撞。client 回報 4xx 回應時會附上狀態碼與 `detail`。
- **安裝提示** 改寫成 `pip install 'cantus-agent[<extra>]'`（加引號以相容 zsh）。斷言舊子字串的測試
  一併修改。
- **契約範圍（contract surface）**（Charter 第 2 項）：三個設定及其檢核、CLI flag、啟動拒絕與關閉選項的警告、request
  分類、四種拒絕、文件 route 的行為，以及安裝提示文字。每一項都寫進 CHANGELOG 與 migration guide。

## 測試決策

- 測試只透過公開邊界進行：對 `serve()` 回傳之 app 的 ASGI/HTTP request（依各列設定連線位址與
  header）、`Settings` 的建構、`cantus serve` process，以及透過 Textual pilot 搭配 stub HTTP client
  驅動的 TUI app。測試斷言狀態碼、回應內容、log 紀錄、Tool 記錄到的呼叫與 session 清單，絕不斷言
  guard 的內部細節。
- in-process HTTP 測試把 client 的 base URL 設為 `http://127.0.0.1:8765`，所以連線位址與 `Host` 都是
  local；關於 remote request 的列則設定非 loopback 的連線位址或 forwarding header。既有的 serve
  測試也用同樣方式更新；test client 的預設 host 絕不加進 production 預設值。
- 真實 HTTP server 無法產生的情況（缺少或重複的 `Host`、不存在的連線位址），以建構好的 scope 直接
  呼叫 ASGI app 來測試。
- 既有參考：`tests/serve/test_app.py` 與 `tests/serve/test_security.py`（HTTP 行為與身分驗證）、
  `tests/serve/test_config.py`（從環境變數讀取設定）、`tests/serve/test_app_webhook_integration.py`
  （掛在真實 app 上的 channel）、`tests/tui/test_app.py`（以 pilot 驅動的 TUI）、CLI subprocess
  測試（需要 `PATH` 上有 `cantus`），以及文件頁面 runner（ADR-0003）。
- stage 8 依照 T-0031 推廣後的 ADR-0018：每張票在自己的 ticket build 上執行自己的介面。AC-14 在
  checkout 外的空資料夾執行 probe，並以 v0.7.0 為基準。AC-15 的區域網路檢查只在檢查期間綁定
  `0.0.0.0`，並使用沒有副作用的 Tool，這是僅針對這一項檢查、明確延伸 ADR-0018 的 loopback-port
  harness；關閉選項的執行仍留在 loopback。AC-17 在 harness 中加入 tunnel；它的可行性在 stage 1
  無法探測（Cloudflare 的服務失敗），這也是它可能以未實測收尾的原因。

## 範圍外

- HTTP dispatch 執行輸入檢核與 hook（OQ-019，epic `0004-async-surfaces`）。
- 學生的 worker 如何與 server 並行執行（OQ-011）。
- 超出 `allowed_origins` 的第三方網頁前端 CORS 支援（不加入任何 CORS header）。
- 以 `application/json` 送出的非 JSON body（目前回應 500；epic 0001 的 chain C4）。
- 以 framing 對 `/docs` 進行 clickjacking，以及 Swagger UI 的第三方 CDN script（既有問題；review
  第 1 輪 R-F6、R-F7）。
- 啟動訊息以外的 token 強度建議（review 第 1 輪 R-F14）。
- rate limiting、TLS 與 multi-tenant serving（Charter：延後）。
- 公開 origin 上的攻擊網頁，以及 Chromium 的 local-network-access 提示：這次修正不依賴瀏覽器的
  行為。

## 其他說明

- 2026-12-05 在 `/to-spec` 確認的介面：S1（設定、flag、拒絕與狀態碼）、S2（除 `/channels/` 以外
  的每個路徑都檢查）、S3（開啟身分驗證時文件 route 需要身分驗證，並接受這時瀏覽器無法開啟 `/docs`；這修正了
  stage 1 認為 Swagger UI 的 Authorize 按鈕能讓 `/docs` 繼續可用的理由）。
- review 第 1 輪後的修訂（使用者 2026-12-05 的裁決，`review/round-1.md`）：S2 的「只限 loopback
  綁定」以及 requirement.md 依綁定進行的 `Host` 與 `Origin` 檢查，改由每個 request 的 local/remote
  分類取代；`allowed_hosts` 的項目是不含 port 的 host 名稱；允許值會經過檢核；拒絕會記錄到 log；TUI
  也會處理控制字元與格式錯誤的資料；安裝提示加上引號，並涵蓋所有例外型別。
- DNS rebinding 的讀取路徑（OQ-018 的推論）對 local request 而言由 `Host` 檢查封住，與是否開啟身分
  驗證無關。
- 信任邊界（回顧觀察 16）：任何 origin 的瀏覽器網頁連到本機 server；其他機器連到非 loopback 綁定；
  tunnel、reverse proxy 以及容器或 notebook 的 port proxy 透過 loopback 轉送網際網路流量；server 或其
  client，其值最後會送進 TUI。
