依 `2580608` 的原始碼與既有紀錄審查，未執行測試。兩案皆為 **approve with changes**。

### A．T-0080

1. **修正決策 7 與第 5 列。** 在 POSIX／Python 3.10，用真實 `SIGINT` 打斷等待，讓 TLS thread 仍卡在測試控制點，驗證原狀態碼、無額外輸出、`atexit` 未執行。中斷後以具名 thread 是否仍在 `threading.enumerate()` 判斷。推論：目前只讓假的 `join()` 丟例外，抓不到 CPython 把仍在執行的 thread 誤標為停止。`PLANS/T-0080-plan.md:54`、`cantus/tui/_tls.py:69`、[CPython 3.10 threading.py:1115](<Python 3.10>/lib/python3.10/threading.py:1115)
2. **補上 Windows 真實 console 的輸出驗收。** 在 stage 8 用安裝後的 wheel 驗 `q` 離開後無額外輸出、當掉時有一份完整 traceback。可人工記錄，沿用現有自動測試驗狀態碼與 console 還原。現有 helper 看不到輸出，A4 卻涵蓋 A1 的完整輸出要求。`tests/tui/test_leaving.py:147`、`PLANS/T-0080-ticket.md:26`、`PLANS/T-0080-plan.md:84`

**a1 yes。** CI 改驗指令確實避開 Python 收尾，接受函式庫路徑的低頻當機停止監測。原紀錄證實 SIGSEGV，成因仍待確認。`CI-CRASH-LOG.txt:43`、`PLANS/T-0080-plan.md:50`

**a2 public。** 建議把已在升級指南具名列出的 script target 視為公開介面。推論：從套件 metadata 載入 callable 的程式，原先可取得回傳值，現在可能被結束。直接呼叫 `main()` 的契約仍可保留。由使用者裁定。`pyproject.toml:40`、`cantus/cli.py:508`、`docs/migrations/MIGRATION_v0.4.3_to_v0.4.4.md:99`

**a3 yes。** 採全部 TLS threads 共用的 0.1 秒預算。計畫記錄至 8192 位元的 360 次中有 359 次在預算內，0.2 秒也涵蓋不了測得最久的一組。`PLANS/T-0080-plan.md:22`、`:34`

### B．T-0081

1. **第 8 列按頻道驗警語。** LINE 在開 tunnel 前說明驗簽前會讀完整個 body，且沒有大小上限。Telegram 說明先檢查 secret header，再讀 body。兩頁都在指令前提醒下課關 tunnel。`cantus/serve/channels/line.py:67`、`cantus/serve/channels/telegram.py:90`、`.proj.tickets/0002-serve-hardening/T-0065-webhook-body-limit.md:13`
2. **第 3 列驗單筆失敗隔離及輸出。** 把單筆解析與寄送放在同一個錯誤處理範圍，將 `repr(error)` 換成固定訊息。加入已驗證但欄位不全的事件，再送有效訊息，LINE 在同一批次送。另讓假的 400 回應夾帶測試 token，驗證後續仍會回覆且 token 未被印出。推論：目前欄位存取可讓整個 task 結束，例外文字也可帶入平台的回應內容。`PLANS/T-0081-draft-bot-line.py:28`、`cantus/serve/channels/_errors.py:16`
3. **明列 stage 8。** 從定稿抽出三份原樣 `bot.py`，在 checkout 外用已發佈的 0.7.2 wheel 和本機假平台重跑 LINE／Telegram 的回覆與 `curl` 自我測試，以及 Discord 普通訊息回覆。記下實裝版本與結果。現有試跑使用草稿，票的驗收指定定稿。`PLANS/T-0081-plan.md:64`、`PLANS/T-0081-ticket.md:45`

**五項皆 yes。** ① 直接等 `serve()`，可避免啟動失敗後持續等 `server.started`。Discord 的 queue 由 Gateway 填入，HTTP client 已由 lifespan 先建立。② 一檔加空 `Registry()` 足夠，工具路由來自 registry。③ 普通訊息走 Gateway，移除 tunnel、interactions URL 和 `/ping` 步驟，保留應用程式 ID 與公鑰設定。④ 明寫 `bearer`，保留缺 token 檢查。⑤ LINE／Telegram 採已有試跑紀錄的 0.7.2。`PLANS/T-0081-plan.md:47`、`:64`、`cantus/serve/app.py:162`、`:182`、`:238`、`cantus/serve/channels/discord.py:156`、`:182`

**b6 met。** 依文件實際教的用法，建議重看 K10。草稿已教學生自行在 server 的行程內啟動 worker，正是 OQ-011 列出的做法之一。另一個觸發條件是示範把學生自訂路由放在 tunnel 後，本案未觸及。由使用者裁定。`.proj.specs/OPEN-QUESTIONS.md:440`、`:1189`、`:1263`、`PLANS/T-0081-draft-bot-line.py:42`

**b7** 推論：有半年 Python 的學生能跟讀「取訊息、判斷文字、回覆」，需要引導才能理解 task 和取消。我會拿掉示範的型別註記，把啟停細節移到程式碼下方解說，保留完整可複製的單檔與 `to_thread()`。`PLANS/T-0081-draft-bot-line.py:15`、`:20`、`:42`

```json
{
  "A": {
    "verdict": "approve with changes",
    "changes": [
      "第 5 列用真實 SIGINT 驗證 Python 3.10 等待中斷，並以 enumerate() 確認仍在工作的 TLS thread。",
      "Stage 8 補驗 Windows 真實 console 的安靜離開與完整 traceback。"
    ],
    "a1": "yes",
    "a2": "public",
    "a3": "yes"
  },
  "B": {
    "verdict": "approve with changes",
    "changes": [
      "第 8 列按 LINE 與 Telegram 的驗證順序分別驗警語。",
      "第 3 列驗單筆解析失敗及平台拒絕後仍會回覆，並用固定訊息避免印出憑證。",
      "Stage 8 以已發佈的 0.7.2 wheel 和本機假平台重跑三份定稿腳本。"
    ],
    "1": "yes",
    "2": "yes",
    "3": "yes",
    "4": "yes",
    "5": "yes",
    "b6": "met",
    "b7": "能跟讀訊息處理。拿掉型別註記，把啟停細節移到程式碼下方解說，保留可複製單檔與 to_thread()。"
  }
}
```