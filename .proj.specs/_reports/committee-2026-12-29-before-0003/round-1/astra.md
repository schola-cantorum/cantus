# cantus 決策委員會・第一輪獨立調查

查閱版本為 `2580608`。全程唯讀，未執行測試、安裝套件或連線至外部服務。以下的「實測」指儲存庫既有紀錄或題目提供的結果，另行標示我的推論。工單引用以唯一的票號代替完整檔名。

## Q1．0003 前的工作

| 工單 | 決定 | 理由 |
|---|---|---|
| T-0032 | **before** | 完成已承諾的七組審查意見分類，最多開三張後續票，不要求全部先修完。`T-0032:12–26` |
| T-0033 | **before** | 學生現在就會讀到錯誤保證。例如 `docs/site/core/agent.md:74` 說所有錯誤都不會拋出，但 `cantus/core/agent.py:223,263` 沒有攔截模型例外。文法與 prompt 留給 OQ-015。 |
| T-0034 | **before** | T-0072 測新版，這張驗證宣告的最低版本。兩者互補，先建立 async 改寫前的基準。`T-0034:18–24`、`T-0072:13,24–26` |
| T-0043 | **before** | 只補紀錄。#81 已合併，後續新 session 已實際跑出 `xhigh`。見 `.proj.specs/0002-serve-hardening/review/retrospective.md:117–118`、`.proj.specs/0000-maintenance/reports/T-0050/stage8.txt:49–53`。 |
| T-0065 | **later** | 風險確實存在，400 MB 請求曾耗用約 986 MB。但限於掛上相關 gateway 的部署，另需決定上限、並行與回應契約。排在下次 channel／serve epic，開放課堂公開 webhook 前處理。`T-0065:10–30` |
| T-0076 | **before** | 即使沒開 channel，每次啟動仍建立 HTTP client，錯誤可能印出 proxy 密碼。優先修啟動與 Discord 重試訊息。`cantus/serve/app.py:185`、`cantus/serve/channels/_realtime.py:254` |
| T-0077 | **later** | 認證相關兩項先移入 token epic。其餘相依套件相容性問題尚屬推論，T-0072 的每週 CI 先監測。`T-0077:15–33` |
| T-0078 | **later** | 多為低風險，隨 OQ-011 處理。Discord 文件提醒移入 Q4。`T-0078:15–35` |
| T-0079 | **before** | 先決定九項規則，執行必要的文字修訂，避免新 epic 中途再改核准方式。`T-0079:16–37` |

**安排。** T-0072 先行，T-0034 等它合併後再改同一批 CI。T-0032、0033 可由同一 session 依序處理，0032 先排除重複工作。0043、0079 可由同一行政整理 session 處理。退出修正先於 token epic 對 TLS 路徑的修改。0076 可獨立進行，須取得個案豁免或另立 spec；開始時重新檢視 0078 的觸發條件。

以上**既有工單都不能共用實作分支**。開票檔案例外，並行實作各用自己的 worktree。見 `docs/agents/workflow.md:102–105,277–282`、`docs/agents/runtime.md:174–178`。

**信心 0.88。** 若已有學校準備公開 webhook，0065 提前；若最低版本測試需要大幅重訂相依套件，0034 先完成查核，再分開處理相容性。

## Q2．退出時崩潰

### a．最可能原因

**OpenSSL 結束清理與尚未完成的 TLS 執行緒發生競爭，信心 0.76。** 這是推論，尚無原生呼叫堆疊證實。

- `cantus/tui/_tls.py:63–78` 使用 daemon thread，取消等待後仍讓工作繼續。`cantus/tui/client.py:512–521` 等待請求工作，沒有等待該原生計算結束。
- `.proj.specs/0005-tui-availability/review/security-T-0069.md:10` 的 C1 已精確預告這個風險，當時以 195 次正常退出為接受依據。
- `CI-CRASH-LOG.txt:29–30,45–52` 顯示失敗者收到 SIGSEGV，終端機設定及畫面已還原，Python `atexit` 仍看見一條 TLS 執行緒。正常退出也有同樣的執行緒，因此「還活著」只是必要線索。
- `tests/tui/test_leaving.py:39–54,128–143` 顯示 2.7 秒是按鍵到父行程觀察到結束的總時間。可能包含排程延遲、退出清理或 core dump，無法證明握手持續 2.7 秒。空白 faulthandler 檔案符合 Python 已進入後期清理、處理器已失效的可能性，也不足以定位 OpenSSL。
- 其他平台與小型重現的零次失敗削弱必然發生的說法，仍符合低機率競爭。

**最便宜的驗證**是在相同 Linux、Python、OpenSSL 組合重跑既有測試，保留失敗子行程的 core，讀取所有執行緒的原生 backtrace。另記錄握手返回、`atexit` 進出時間，對照等待 TLS 完成才退出的版本。若看到 `OPENSSL_cleanup` 與另一條仍在使用相關資源的呼叫堆疊，證據就強得多。若崩潰落在其他函式庫或握手早已結束，我會改判。

### b．修法

**選 E，將 TLS 計算執行緒改為非 daemon，讓 Python 正常收尾，信心 0.79。**

既有設計讓執行緒只操作 TLS 物件和記憶體緩衝，網路等待不在裡面，見 `security-T-0069.md:20–21`。先驗證這個最小改動的退出延遲。保留 `aclose()` 的半秒契約、CLI 的 0／1、正常 `atexit` 和函式庫呼叫端的行程所有權。

A 會跳過清理，直接放進 `main()`、`run_tui()` 或 client 都可能殺掉宿主。B 逾時後仍有原本的競爭。C 可隔離故障，但成本高。D 已有實際失敗，且違反 `T-0069:23`。

代價是尚未完成的計算可能拖慢整個行程退出。三個作業系統都要量測，Windows 用真正的 console。測試應改在退出清理開始前證明工作仍在進行，另驗證 `atexit` 時已結束，否則現行 `test_leaving.py:227–234` 會把成功修復當成失敗。若原生工作可以無限期卡住，或無法維持退出時限，我改選 C。

### c．流程

**yes，信心 0.90。** 限上述小修正，由維護者明確批准個案豁免，保留獨立設計與測試計畫審查、stage 6–8 及合併核准。`T-0066:104–106`、`T-0067:25–28`、`T-0069:52–54` 都有個別決定。ADR-0012:12–22 本身不授權。若改成子行程架構或變更公開契約，我改投 no。

## Q3．Token epic

查閱 `.proj.specs/OPEN-QUESTIONS.md:1294–1345`、`.proj.specs/0002-serve-hardening/review/chain-analysis.md:122–127`、`.proj.specs/0005-tui-availability/review/chain-analysis.md:50–59`。後者已有 J1–J3、K4、K5、K7 的實測紀錄。

### a．J3 — C

**預設拒絕透過非 loopback 的 HTTP 傳送憑證。** 提示改用 HTTPS，確有需要才明確允許明文。無憑證的 HTTP 照常使用。CLI 與 Python API 遵守同一原則。

固定首次 IP 仍信任第一次解析，也處理不了明文傳輸和 proxy。每次比較地址又會碰到合法的多地址及切換。C 的規則較容易教，也能解決第一次就指錯主機的部分風險。保留已決定的 K2、K3，HTTPS 仍驗證原始主機名稱與憑證。

### b．K4 — B

**文件提醒。** `cantus/tui/client.py:355–370,437–448` 每個請求都建立新連線。兩次刷新之間若服務直接換人，可能完全沒有一次可察覺的失敗。按鍵確認只保護部分情境，還會破壞暫時斷線後的自動恢復。

明列先關 TUI、每次啟動換新 token、共用電腦使用 HTTPS。由維護者具名接受剩餘風險。

### c．K7 — A

**遮蔽已知 token 的完整字面值。** 五個分頁、版本、401、錯誤與崩潰輸出都納入，在截短或轉義前處理。保留原始 run ID 作為查詢與選取依據。直接驗證實際畫面，避免只測單一格式化函式。`cantus/tui/client.py:238–245,472–478` 已有不同輸出路徑。

只承諾完整原值；分段、轉碼或刻意重新排列仍可能顯示，文件保留此限制。

### d．範圍

- **0077 納入兩項**，拒絕未知 `auth_mode`、拒絕 URL 內嵌帳密。`client.py:208–210,301–329`。依 OQ-028:1361–1362 重新檢視 J6、J7。
- **0076 不併入**。它處理 server 啟動與 channel log，可共用固定錯誤訊息的原則，驗收面不同。
- **K5 一起收斂**。Python client 建立時固定自己的憑證，輪替時重建 client，避免第二個 server 的環境變數影響第一個。現況明載每次重讀，見 `client.py:284–285,400–404`、`OPEN-QUESTIONS.md:1276–1278`。這是契約變更，需遷移說明。CLI 指向錯誤 HTTPS 伺服器的風險仍須提醒。

### e．規模

**一個完整規格的 epic，約五張票。** ① 憑證來源與輸入檢查、② loopback 路由與 IPv4／IPv6、③ 明文 HTTP 政策、④ 畫面遮蔽、⑤ 雙語文件、遷移與整體驗收。K4 記錄於第五張。依 `AGENTS.md:54–56`、`docs/agents/workflow.md:52–64` 做完整規格與信任邊界審查。

**信心 0.86。** 若教室確有大量非 loopback HTTP 認證需求，重新評估 C 的使用方式；若遮蔽明顯破壞正常畫面或效能，縮小遮蔽保證。若已有可靠的伺服器身分機制，再改判 K4。

## Q4．學生的 channel worker

**選 A，信心 0.93。** 現在開一張小型文件票，英、繁中同步。

查到 LINE、Telegram、Discord 分別仍要求另外執行 worker，見 `docs/site/channels/line.md:132–138`、`telegram.md:105–132`、`discord.md:121–165`。LINE 的 `deque`、`mount()` 與 `send()` 可見 `cantus/serve/channels/line.py:60–65,94–106`，Telegram 同樣見 `telegram.py:83–88,116–128`。另一個 Python 行程拿不到原佇列。

`cantus/serve/app.py:11–12,119–135,182–205,300–305` 已提供必要組件。因此可以教學生自行寫啟動腳本，維持既有公開 API。

建議驗收如下。

- LINE、Telegram 各提供一份可直接執行的完整範例。單一行程、單一 uvicorn worker、同一個 channel 實例，啟動完成後再收送，結束時取消並等候 worker。保留 bearer，閘道不執行 agent。
- 原有 CLI 啟動步驟一併調整，避免同一個 port 起兩次。LINE 的 `curl` 自測使用假 reply token，見 `line.md:140–155`，須避免啟動中的 worker 將它送往真實平台。
- Discord 明示互動事件的資料形狀與原範例不符，`discord.py:283–284` 放入原始 payload 並已回 type 5，頁面卻讀 `event["interaction"]`。後續 callback 是否被平台拒絕仍屬推論。
- Google Chat 明示目前無法照頁面回覆。`googlechat.py:145,190–199` 的 `_app` 未綁定，網址還可能重複 `spaces/`。

使用已安裝的 0.7.2、真 uvicorn、模擬的兩個平台，分別驗證收件、回覆、停止。題目只給了 LINE 的成功結果，Telegram 仍待驗證。這也會觸發 OQ-026 的 K10 重新檢視，見 `OPEN-QUESTIONS.md:1189`。不新增學生 HTTP route，不宣稱真實平台已驗證，OQ-011 繼續保留。

**改判條件。** 若無法用現有公開 API 寫出穩定、簡短且可驗證的啟動腳本，改選 B，先撤掉會誤導學生的成功敘述。

## Q5．T-0079 的九項決定

逐項對照 `T-0079:18–26`。以下文字可作為規則草案。

| # | 決定 | 建議文字 |
|---|---|---|
| 1 | **change** | 涉及 CI 權限、相依套件信任來源、降低防護或接受安全風險的計畫，由維護者核准；一般測試矩陣調整可委派。 |
| 2 | **yes** | 啟動作者的 session 若未參與計畫內容，可核准，並在既有核准紀錄註明原始委派範圍。 |
| 3 | **yes** | ADR-0012、0014 各加一行具日期的修訂，測試計畫可按 workflow stage 5 委派，其餘授權不變。 |
| 4 | **change** | 修改 agent 的工具權限、信任來源、可執行指令、核准或審查門檻時執行 stage 7；一般文字、角色說明與 effort 調整免做。 |
| 5 | **yes** | 後續修正若改動 workflow 執行行為、相依套件或防護腳本，與程式碼一樣重新審查。 |
| 6 | **yes** | 合併核准綁定 PR 與當時 HEAD SHA；執行者核對維護者原始答覆及目前 HEAD，內容變動後重新取得核准。 |
| 7 | **yes** | 發版前重讀 OQ-026、027、028 尚有效的例外與重啟條件，只有維護者簽核發版清單。 |
| 8 | **no** | 維持現有掃描範圍；有實際漏失證據再開獨立防護票，暫不導入全庫例外清單。 |
| 9 | **change** | 保留套件版本一致性測試，發版時才核對明確列出的現行版本標記，排除歷史紀錄、開發版及刻意固定的舊版。 |

**查證依據。** 委派與複查規則在 `docs/agents/workflow.md:142–149,199–211`，合併授權在 `:267–270`。`docs/adr/0013-release-gate.md:21–30` 已指定維護者，`docs/DOCS_RELEASE_SIGNOFF.md:19` 只列兩個 OQ。

`scripts/check_no_dev_paths.sh:37–55` 明載全庫掃描會撞到測試假憑證及歷史資料。`tests/test_distribution_config.py:180–186` 已檢查套件版本一致性，`T-0075:20–24` 也明載 Colab 刻意維持 0.7.1。`task_template.ipynb` 的 `main` 選項等恢復 Colab 時處理。

**信心 0.89。** 若出現委派者實際自行核准自己設計的案例，我會收緊第 2 項；若有真實憑證逸出現有掃描範圍，重新評估第 8 項。

## Q6．還缺的三件事

### 1．先解除 `0.8.0.dev0` 與現有測試的衝突

`.proj.specs/OPEN-QUESTIONS.md:754–755` 記錄 0003 第一次合併即改為 `0.8.0.dev0`。然而 `tests/test_distribution_config.py:170–177` 與 `tests/test_public_api.py:374–379` 都以完整比對要求 `X.Y.Z`。

**依程式碼可直接判定兩者不相容。** 先開一張維護票，允許已決定的開發版本格式並保留正式發版限制，避免 specs PR 一開始就紅燈。

### 2．把 0003 已決定的範圍同步到最新基準

`docs/adr/0017-rename-skill-to-tool.md:75–97` 已將 MCP、HTTP dispatch 分給 0004，worker 更晚處理。`OPEN-QUESTIONS.md:696–707` 又決定 0.8.0 不等 Colab，Charter 的延期標註仍待完成。目前 `main` 沒有 `.proj.specs/0003-async-core/`，我無法核對那條分支的實際內容。

恢復工作時先核對舊決議與最新 `main`，同步 OQ-010、012、013、014、019、022 的實際處置，更新 Python 3.12 最低版本涉及的 metadata、CI 與教學說明。尤其 `pyproject.toml:10,21–23,281` 目前仍保留 3.10 基準。只討論尚未決定或已被新證據推翻的部分。

### 3．先穩定現有的中斷與關機測試

`tests/cli/test_signal_handling.py:53–64` 固定 port 18081 並等 1.5 秒。`.proj.specs/0002-serve-hardening/review/retrospective.md:121` 已記錄負載下失敗。另有 `T-0054:164` 的測試順序相依。

開一張測試維護票，改成動態 port、確認服務就緒後送訊號，修掉已知順序相依。ADR-0016:27–38 即將變更背景 event loop、取消與 SIGINT 行為，先有可信的舊版基準，才能判斷新失敗是否來自 async 改寫。

**信心 0.94。** 若 0003 未公開分支已包含前兩項並有有效證據，就直接沿用。第三項若在最新版本無法重現，保留可驗證的就緒檢查即可，不擴張成全面測試重整。

```json
{
  "Q1": {
    "T-0032": "before",
    "T-0033": "before",
    "T-0034": "before",
    "T-0043": "before",
    "T-0065": "later",
    "T-0076": "before",
    "T-0077": "later",
    "T-0078": "later",
    "T-0079": "before"
  },
  "Q2a": "最可能是 OpenSSL 結束清理與 daemon TLS 執行緒競爭，待原生呼叫堆疊證實",
  "Q2b": "E",
  "Q2c": "yes",
  "Q3a": "C",
  "Q3b": "B",
  "Q3c": "A",
  "Q3d": "納入 T-0077 的 auth_mode 驗證與拒絕 URL 內嵌帳密，另處理 K5 的 client 憑證隔離。T-0076 獨立處理",
  "Q3e": "一個完整規格的 epic，約五張票",
  "Q4": "A",
  "Q5": {
    "1": "change",
    "2": "yes",
    "3": "yes",
    "4": "change",
    "5": "yes",
    "6": "yes",
    "7": "yes",
    "8": "no",
    "9": "change"
  },
  "Q6": [
    "解除 0.8.0.dev0 與兩項版本格式測試的衝突",
    "同步 0003 既有決議、Colab 延期及 Python 3.12 基準",
    "修正固定 port、固定等待及測試順序相依，建立可靠的中斷與關機基準"
  ]
}
```