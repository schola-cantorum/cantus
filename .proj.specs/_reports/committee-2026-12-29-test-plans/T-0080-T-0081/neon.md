## A. `PLANS/T-0080-plan.md` — 結論：`approve`

第二版測試計畫已完整吸收 `PLANS/T-0080-challenger.md:5-25` 的全部 19 項異議，驗收條件 A1–A5（`PLANS/T-0080-ticket.md:26-30`）皆對應到具體測試列與 mutation（`PLANS/T-0080-plan.md:48-62`），並補足跨平台（Linux/macOS/Windows × Python 3.10/3.13）的 Stage 8 wheel 驗證（`PLANS/T-0080-plan.md:72-84`）。`cantus/cli.py:87-92` 的根 parser 沒有全域旗標，因此以第一參數是否為 `tui` 判斷（Decision 2）不會誤判；`cantus/tui/_tls.py:69` 的執行緒名稱與 `daemon=True` 守衛也由 Row 10 保留。無阻擋開工的缺陷。

- **(a1) 接受 CI 不再監測舊當機：`yes`**。`tests/tui/test_leaving.py:64-65` 原本透過 `main()` 走完整 Python 收尾而暴露已知非確定性 SIGSEGV（Linux 3.13 約 95 次中 1 次，`PLANS/T-0080-ticket.md:13-14`）。繼續在 CI 跑已知會隨機當機的 Python API 路徑只會製造 flaky 紅燈；若忽略失敗則失去監測意義。此風險已明列於 Not covered 與文件（A5）。
- **(a2) `pyproject.toml` 的 `cantus` script 目標是否屬公開介面：建議 `not public`（由使用者決定）**。對照專案 Charter 契約清單（公開符號、seam、CLI 旗標、HTTP endpoints、settings 欄位），`cantus` 指令、旗標、狀態碼及 `cantus/cli.py:508-520` 的 `main()` 均未變更；`[project.scripts]` 冒號後的分派函式（改指 `_command`，並同步更新 `cantus/__main__.py:1-5`）屬打包內部入口。唯若外部程式透過 `importlib.metadata` 載入並於同行程呼叫，現在會遇到 `os._exit`，且 0.4.4 指南曾稱該入口不變（`PLANS/T-0080-plan.md:10-12`），請使用者確認；若判定為公開介面，須補走 spec 與 Stage 3。
- **(a3) 0.1 秒等待：`yes`**。實測顯示常規連線與 4096-bit 以下 DHE 在 `main()` 返回時已無殘留（240/240），8192-bit 有 359/360 在 0.1 秒內結束，而 10,000-bit 至少殘留 0.46 秒（`PLANS/T-0080-plan.md:21-22,34`）。0.1 秒落在委員會原訂 50–200 ms 內、體感無延遲，且為測試保留足夠餘裕命中 `os._exit`。

---

## B. `PLANS/T-0081-plan.md` 與草稿 — 結論：`approve with changes`

五項草稿設計決策皆正確，但測試計畫本身有三處與票據驗收條件脫節，修改後方可開工：

1. **補齊 AC 9 的 Stage 8 驗證區段**：`PLANS/T-0081-ticket.md:45` 要求以「完稿頁面中未修改的腳本」對已發布的 `0.7.2` wheel 與本機假平台做 Stage 8，但 `PLANS/T-0081-plan.md:27-41` 的表格涵蓋 Criterion 1–8 卻漏掉 9，且 `PLANS/T-0081-plan.md:64-80` 僅為開工前以草稿檔執行的紀錄。**確切修改**：在計畫新增「Stage 8」區段，明訂從定稿後的 LINE、Telegram、Discord 頁面直接擷取 `# bot.py` 與 `curl` 區塊，於乾淨環境安裝已發布的 `cantus-agent[serve]==0.7.2` wheel（Discord 不加 starter），針對本機假平台執行並留存紀錄。
2. **Row 8 涵蓋所有含 `cloudflared` 指令的頁面（防漏 Google Chat）**：AC 5 要求開 tunnel 前必先說明 T-0065 限制並提醒課後關閉（`PLANS/T-0081-ticket.md:38-39`），但 Row 8 僅查 LINE 與 Telegram（`PLANS/T-0081-plan.md:36`）。【推論】因 `google_chat.md` 未貼附，依 `PLANS/T-0081-ticket.md:26`（訊息可進入佇列）與 `PLANS/T-0081-plan.md:35`（保留 `cantus serve`）推斷該頁可能仍含 `cloudflared` 指令。**確切修改**：將 Row 8 的 Scope 由 `both, both languages` 改為「所有包含 `cloudflared` 指令的頻道頁面（LINE、Telegram，以及若保留 tunnel 的 Google Chat），雙語皆檢查」。
3. **Row 9 補上 Discord 的 Ctrl-C 乾淨結束與密鑰不外洩驗證**：AC 2 要求 Ctrl-C 以狀態碼 0 且無 traceback 結束（`PLANS/T-0081-ticket.md:33`），`PLANS/T-0081-draft-bot_discord.py:41-54` 與 LINE/Telegram 共用同一啟動與中斷架構，且 `PLANS/T-0081-draft-plat.py:62-65` 已測過 gateway close code 1000，但 Row 2 僅列 `both`，Row 9（`PLANS/T-0081-plan.md:37`）漏驗結束行為。**確切修改**：於 Row 9 的 Test intent 與 Boundary conditions 加入發送 `SIGINT` 後須回傳狀態碼 0、無 traceback、輸出不含任何密鑰，且假 gateway 以 close code 1000 關閉。

### 五項草稿選擇與 (b6)、(b7)

- **(1) `yes`**：`PLANS/T-0081-draft-bot_literal.py:42-49` 在 port 被占用時 `while not server.started:` 會無窮等待（`PLANS/T-0081-draft-plat.py:43,64`）；改在 `serve()` 前建立 worker task（`PLANS/T-0081-draft-bot-line.py:42-48`），啟動前佇列為空只會安全輪詢，port 衝突時則能直接退出並回報原因。
- **(2) `yes`**：單檔加空 `Registry()`（`PLANS/T-0081-draft-bot-line.py:12`）省去 `mytools/app.py`、`PYTHONPATH` 與雙終端機負擔，且 tunnel 不會暴露任何 Tool。
- **(3) `yes`**：Discord 舊頁的 tunnel、Interactions URL 與 `/ping`（`docs/site/channels/discord.md:80-169`）只通往目前壞掉的路徑（`PLANS/T-0081-plan.md:38,77`），一般訊息走 Gateway WebSocket 不需開對外埠，移除可避免學生白開 tunnel。
- **(4) `yes`**：在腳本寫死 `Settings(auth_mode="bearer")`（`PLANS/T-0081-draft-bot-line.py:10`）可防止環境變數 `CANTUS_SERVE_AUTH_MODE=none` 意外關閉驗證，直接滿足 AC 3。
- **(5) `yes`**：0.7.2 已發布且為本票實測與 Stage 8 目標版本（`PLANS/T-0081-ticket.md:17,45`），統一要求 `>=0.7.2` 合理。
- **(b6) OQ-026 K10：建議 `not met`（由使用者決定）**。本票未改動 `cantus/` 也未新增伺服器內執行 agent/worker 的官方入口（那屬 OQ-011），範例腳本本身未註冊任何自訂 route，且頁面明註若自行加 route 須掛 `Depends(require_auth)`（`PLANS/T-0081-plan.md:59-62`）。但需提醒使用者：`bot.py` 將 `app` 物件直接交到學生主程式手邊，實務上拉近了誤加未保護 route 的風險，待 OQ-011 設計時必觸發 K10。
- **(b7) 16–18 歲學半年 Python 的學生讀得懂 LINE 腳本嗎？會刪什麼？**：**結構上可讀、核心可改，但非同步底層只能當模板**。全檔 55 行，學生能直覺找到並修改 `answer(text)`（`PLANS/T-0081-draft-bot-line.py:15-17`）與事件字典處理（28–37 行）；但 `asyncio.to_thread`、`create_task`、`uvicorn.Config/Server`、`KeyboardInterrupt` 超出半年程度，而 `except IndexError` 是受限於 `cantus/serve/channels/line.py:94-97` 的 API。功能上**幾乎不應刪除任何邏輯**（每段皆對應 AC 2/3 的安全與防卡死需求），頂多移除 `handle_messages`/`main` 的 `-> None` 型別標註，並在 `main()` 上方加一行分隔註解標明「以下為伺服器啟動模板，無須修改」。

```json
{"A":{"verdict":"approve","changes":[],"a1":"yes","a2":"not public","a3":"yes"},"B":{"verdict":"approve with changes","changes":["新增 Stage 8 區段對應 AC 9：從定稿後的 LINE、Telegram、Discord 頁面直接擷取未修改的 # bot.py 與 curl 區塊，在乾淨環境安裝已發布的 cantus-agent[serve]==0.7.2 wheel（Discord 不使用 starter），針對本機假平台執行驗證並留存紀錄。","擴充 Row 8 的 Scope（對應 AC 5）：由 both, both languages 改為所有包含 cloudflared 指令的頻道頁面（LINE、Telegram，以及若仍保留 tunnel 的 Google Chat），雙語皆須驗證警示與課後關閉提醒位於指令之前。","補強 Row 9（對應 AC 2）：針對 Discord 的 bot.py 補測發送 SIGINT 後以狀態碼 0 結束、無 traceback、輸出不含任何密鑰，且假 gateway 以 close code 1000 正常關閉。"],"1":"yes","2":"yes","3":"yes","4":"yes","5":"yes","b6":"not met","b7":"結構可讀且能直接修改 answer() 與訊息字典，但 asyncio/uvicorn 啟動與取消機制超出半年程度、需當作固定模板。功能上不建議刪除任何邏輯（均對應 AC 2/3），頂多移除 handle_messages/main 的 -> None 標註並加分隔註解標示模板區。"}}
```
