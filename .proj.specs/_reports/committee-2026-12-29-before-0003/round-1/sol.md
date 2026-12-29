我在 `2580608` 獨立查閱程式碼、票單、流程規則與本機 CI 紀錄。以下的實測結果引自既有紀錄或題述。本輪只讀檔與搜尋。

## Q1　0003 前的工作

| 票 | 時程 | 理由 |
|---|---|---|
| T-0032 | `before` | 一次處置既有審查遺留項目，補票至多三張。先完成分流即可。`T-0032-triage-epic1-unanswered-review-items.md:12–26` |
| T-0033 | `before` | 修仍存在的事實錯誤及雙語頁面。已修項目直接引用證據，文法與 prompt 項目等 OQ-015。`T-0033-fix-known-factual-errors.md:12–27` |
| T-0034 | `before` | 趁 Python 3.10 仍受支援，建立直接相依套件下限的基線。從乾淨環境跑 `lowest-direct`，核對實際解析版本，走 stage 7。`T-0034-ci-lower-bound-job.md:12–24`、`pyproject.toml:119–125,201–207` |
| T-0043 | `before` | 只收尾。設定已是 `xhigh`，T-0050 記錄了新開 Claude Code session 的實際委派。`.claude/agents/harness-challenger.md:6`、`.proj.specs/0000-maintenance/reports/T-0050/stage8.txt:49–53` |
| T-0065 | `later` | LINE、Discord 都先整包讀取才驗證，票內有記憶體量測。排為下一次公開 webhook 工作的優先項，先定串流上限與相容性。`cantus/serve/channels/line.py:68–70`、`cantus/serve/channels/discord.py:235–242`、`T-0065-webhook-body-limit.md:15–30` |
| T-0076 | `later` | 啟動錯誤及 Discord log 可能洩露 proxy 密碼，值得另修。與 TUI token 的接收者是不同的程式路徑。`cantus/serve/app.py:182–185`、`cantus/serve/channels/_realtime.py:254` |
| T-0077 | `later` | 主體等相容性測試出現破壞，或下一輪 TUI 維護。憑證選擇的兩個小項先移入 token epic。`T-0077-tui-survives-library-updates.md:15–33` |
| T-0078 | `later` | Discord 文件勘誤可隨 Q4 處理，Telegram log 可在 T-0076 一起查。其餘在 OQ-011 或相關 webhook 票逐項處置。`T-0078-small-points-of-the-channels.md:17–35` |
| T-0079 | `before` | 先定 Q5，僅修改已取得決定的規則。掃描器和發版檢查若要改，各按自己的範圍排程。`T-0079-rules-that-the-release-review-questioned.md:16–37` |

T-0032、T-0033 可同一 session，先核對重疊清單，各自開分支。T-0043 收尾和 T-0079 也可同一 session。T-0034 可平行；Q4 與 T-0033 若碰同頁，後開的分支承接已合併版本。每張既有票各用自己的分支，T-0032 分支可帶它新開的票檔。`docs/agents/workflow.md:277–282`

**信心 0.88。** 若近期有課程要對外開 LINE 或 Discord webhook，我會提前 T-0065。若有實際的共用 log 洩漏，或最低版本測試重現 T-0077 的故障，就提前對應修正。

## Q2　TUI 結束時崩潰

**a. 最可能是原生結束清理與仍在執行的 TLS 工作競爭，OpenSSL 清理是首要假設。** TLS 呼叫在 daemon thread，取消等待會留下執行緒。失敗時 `atexit` 記到 `thread=1`，終端設定、替代畫面及游標都已復原。這支持崩潰發生在應用程式收尾之後。2.7 秒是送出 `q` 到 PTY harness 觀察程序結束的時間，遠長於該次約 0.33 秒的成功對照，無法用來定位清理階段。空的 faulthandler 檔只表示沒有寫出堆疊，與 handler 已撤除的晚期崩潰相容。`thread=1` 也無法證明當下還停在 `SSL_do_handshake`。題述的 1/95 和其餘零次只支持低發生率。`CI-CRASH-LOG.txt:28–52`、`tests/tui/test_leaving.py:34–56,119–143`、`cantus/tui/_tls.py:63–78`

最省的是在同一 Linux、Python、OpenSSL 組合先重跑現有 PTY 測試並收 core dump。若仍難重現，再用同一握手的最小子程序同步退出時機，取所有執行緒的原生堆疊，對照先 `join` 的版本。OpenSSL 清理與握手同時出現在相關堆疊，才足以把假設收窄到 OpenSSL。**信心 0.72。** 若堆疊落在 CPython 執行緒拆除或其他原生元件，我會改判。

**b. 選 E：先做 B，逾時才用 A。** 確認根因後，在已重現的平台，讓獨立 CLI 入口於 Textual 復原終端後，短暫等待它自己的 TLS 執行緒。等完就正常退出並執行 `atexit`。仍存活才 flush stdout、stderr，再 `os._exit(status)`，保留 `q=0`、應用程式錯誤 `=1`。逾時路徑會略過 Python 與原生退出處理，應用已安裝 wheel 的真實 CLI 測到，含 `python -m cantus`。直接呼叫 `main()`、`run_tui()` 或 `IntrospectionClient` 仍由呼叫端掌控程序。Windows 保持正常退出，並驗證主控台模式與狀態碼。單做 B 逾時後仍有競態。`cantus/cli.py:488–520`、`cantus/tui/__init__.py:63–88`、`cantus/tui/client.py:512–521`、`tests/tui/test_leaving.py:185–226`  
**信心 0.78。** 若相關退出處理必須全部執行，或 Python 函式庫使用者也能穩定重現，我會重新評估 C。

**c. `yes`，由維護者明確授予這張票例外。** 三張先例都有個別決定。保留測試計畫核准、stage 6、7、8 與合併核准。**信心 0.97。** 若修法改到 Python API 的關閉契約或引入子程序，我會要求完整流程。`docs/agents/workflow.md:296–316`、`T-0066-discord-reconnect.md:103–107`、`T-0067-discord-large-event.md:26–29`、`T-0069-tls-off-the-event-loop.md:50–58`

## Q3　Token epic

- **a. `C`。** 非 loopback 的明文 HTTP 預設拒送 token，使用者明確 opt in 才允許。`localhost` 依 K3，loopback 依 K2；HTTPS 保留主機名稱與憑證驗證。現行 client 每次請求重建連線，J3 已有換址後送出 token 的實測紀錄。固定或監測解析結果只能處理部分換址情況，明文仍可被讀取。opt in 也保留 J3 風險。`cantus/tui/client.py:355–370,436–448`、`.proj.specs/0005-tui-availability/review/chain-analysis.md:50–52`
- **b. `A`。** 已連上的本機目標若發生可辨識的失聯，先暫停該目標所有帶 token 的輪詢與 trace，等使用者明確恢復。若換手發生在兩次請求之間，而且程式未觀察到失聯，仍可能送出 token。文件保留這個限制與每次 server 啟動換 token 的做法。`.proj.specs/0002-serve-hardening/review/chain-analysis.md:124,352`、`cantus/tui/app.py:289–296,418–438`
- **c. `A`。** 在顯示邊界遮蔽已知 token，涵蓋欄名、欄值和錯誤文字，先遮再截斷或跳脫。保留內部原始 run ID；另驗證它進入錯誤報告時也會遮蔽。保證範圍限已知 token 的原文。`cantus/tui/client.py:238–245,488–505`、`.proj.specs/0005-tui-availability/review/chain-analysis.md:56,91`
- **d. 取 T-0077 的 `auth_mode` 驗證與 URL 帳密優先順序。** 遇到無效模式或兩種憑證來源衝突時，給明確錯誤。同時處理 K5 的 Python 案例，讓 client 建立時綁定憑證，避免第二個 client 改環境變數後，第一個 client 把第二份 token 送出去。CLI 指向別人的 server 仍須選對 token。T-0076 的 serve 啟動與 channel log 另票處理。`T-0077-tui-survives-library-updates.md:20–25`、`cantus/tui/client.py:208–235,398–404`、`.proj.specs/OPEN-QUESTIONS.md:1276–1278`
- **e. 一個 spec，約四張票。** K2/K3/J3 的傳輸規則、K5 與憑證選擇、K4 的續連、K7 的遮蔽。文件與遷移說明隨各票驗證。`.proj.specs/OPEN-QUESTIONS.md:1299–1310,1331–1345`

**信心 0.88。** 若課堂確實依賴明文 LAN，我會調整 opt in 的操作方式。若 K4 的正常暫停頻率高到妨礙課堂，我會改以每次啟動換 token 為主。若發現合法的雙憑證用途，我會在 spec 明定優先順序。

## Q4　Channel 教學

**選 A。** LINE、Telegram、Discord 頁面仍叫學生另開 shell 跑 worker。LINE 和 Telegram 的 queue 屬於 channel 實例，回覆還要用 `serve()` lifespan 建立的 HTTP client。英、繁中 LINE 和 Telegram 頁面應改用同一個 channel 實例，在同一程序、同一事件迴圈跑 `uvicorn.Server.serve()` 與學生的 echo worker，示範啟動與關閉順序。題述的假 LINE 已收發成功。我查到 Telegram 的對應程式路徑，實際刊出前應用已安裝的 0.7.2 wheel 和本機假端點驗證雙向收發。

Discord 的 interactions handler 將原始 payload 入列並回 type 5，但範例等 `event["interaction"]`，而 `send()` 的互動路徑又是 `/callback`。後續呼叫會被平台拒絕屬推論。Google Chat 的 `_app` 起始為 `None`，目前的 `serve()` 無法替它接上 `send()` 所需的 app，頁面還把 `spaces/` 放進會再加前綴的設定。兩頁直接標出中斷點。`docs/site/channels/line.md:135`、`docs/site/channels/telegram.md:131`、`docs/site/channels/discord.md:139–165`、`cantus/serve/channels/line.py:60–106`、`cantus/serve/channels/telegram.py:83–128`、`cantus/serve/app.py:182–205,300–307`、`cantus/serve/channels/discord.py:283–284,317–322`、`cantus/serve/channels/googlechat.py:145,190–199`、`docs/site/channels/google-chat.md:97`

**信心 0.94。** 若 Telegram 的本機收發或關閉驗證失敗，該頁先改成明確警示，LINE 可照常修正。

## Q5　T-0079 九條規則

核對了原題與現行規則。`T-0079-rules-that-the-release-review-questioned.md:18–26`、`docs/agents/workflow.md:142–149,194–211,267–270,314–316`、`docs/DOCS_RELEASE_SIGNOFF.md:19`、`scripts/check_no_dev_paths.sh:35–59`、`scripts/smoke_install.sh:148–155`、`T-0075-release-v0-7-2.md:20–24,34–37`

1. `change`　涉及 CI 權限、相依信任來源、guard 涵蓋範圍或接受安全風險的決定，由維護者核准；其餘測試計畫依原授權辦理。
2. `change`　只負責啟動作者的 session 可審定計畫，但須記錄交辦原文與參與範圍，供查核是否參與撰寫。
3. `no`　委派測試計畫的條件以 `workflow.md` 為準。
4. `change`　Agent 設定或規則改變權限、工具或命令執行、資料外送或核准邊界時，做 stage 7。
5. `yes`　後續修正若改變 workflow 行為、依賴解析結果或 guard 涵蓋範圍，重新審查該差異。
6. `yes`　合併核准須對應 PR 和 head commit，執行 session 查閱維護者的原始核准，head 改變須重取核准。
7. `yes`　發版重新檢視 OQ-026、OQ-027、OQ-028，由維護者簽核，其他人可整理證據。
8. `no`　維持現有掃描範圍；遇到具體漏檢再另開 guard 票，評估誤報並做 stage 7。
9. `change`　發版時自動核對套件版本及指定的目前版本標記，刻意保留的歷史 pin 依其自身版本核對。

**信心 0.87。** 若有紀錄顯示交辦者實質代寫、核准被誤用到別的 commit，或憑證反覆漏出現有掃描範圍，我會加強對應條文。

## Q6　議程還缺兩項

1. **定 0.7.x 的收尾條件。** 決定 token epic 和已確認的退出修正是否合發一次 0.7.x，以及 Python 3.10、3.11 使用者最後可用且受維護的版本。現行套件仍宣告 `>=3.10`，CI 涵蓋 3.10～3.12，`SECURITY.md` 列最新版本受支援。`pyproject.toml:10`、`.github/workflows/test.yml:47–52`、`SECURITY.md:17`
2. **在 0003 凍結 spec 前對齊驗收。** 把已定的 Colab 延後，以及 MCP、HTTP dispatch、worker 的歸屬寫進 0003 的文件。決定如何讓舊 `_dispatch_tool` override 無法默默失效，並以真實 Jupyter kernel 和 Windows Ctrl-C 驗證同步 wrapper。舊 override 可能是學生唯一的權限檢查。`.proj.specs/OPEN-QUESTIONS.md:496–525,696–707`、`docs/adr/0017-rename-skill-to-tool.md:80–96`、`docs/adr/0016-async-core-with-sync-run-wrapper.md:23–38,74–77`

**信心 0.91。** 若維護者已有明確的 0.7.x 發版與維護決定，第一項只需補齊紀錄。若 0003 的分支已有上述驗收與遷移決定，第二項只需核對後沿用。

```json
{
  "Q1": {
    "T-0032": "before",
    "T-0033": "before",
    "T-0034": "before",
    "T-0043": "before",
    "T-0065": "later",
    "T-0076": "later",
    "T-0077": "later",
    "T-0078": "later",
    "T-0079": "before"
  },
  "Q2a": "最可能是程序退出清理與存活的 TLS 執行緒競態。用相同環境的原生堆疊和先 join 的對照確認。",
  "Q2b": "E：CLI 先限時等待，已確認受影響的平台才在逾時時 flush 並以原狀態碼 os._exit。",
  "Q2c": "yes",
  "Q3a": "C",
  "Q3b": "A",
  "Q3c": "A",
  "Q3d": "取 T-0077 的 auth_mode 驗證與 URL 帳密優先順序；T-0076 另票。",
  "Q3e": "一個有 spec 的 epic，約四張票。",
  "Q4": "A",
  "Q5": {
    "1": "change",
    "2": "change",
    "3": "no",
    "4": "change",
    "5": "yes",
    "6": "yes",
    "7": "yes",
    "8": "no",
    "9": "change"
  },
  "Q6": [
    "決定是否合發最後一個 0.7.x 修補版，以及 Python 3.10、3.11 的維護界線。",
    "對齊 0003 的 spec 範圍與驗收，含 Colab 延後、舊 dispatch override、Jupyter 與 Windows Ctrl-C。"
  ]
}
```