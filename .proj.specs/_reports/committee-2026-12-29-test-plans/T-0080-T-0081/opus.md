**A. T-0080：approve**

我對照程式碼，計畫站得住：

- `main()` 只回傳狀態碼（`cantus/cli.py:535`）。TLS thread 是具名的 daemon（`cantus/tui/_tls.py:69`），所以在外層包一個私有函式就能分開「指令」與「程式呼叫」。
- 只限 `tui` 是對的，`cantus serve` 會載入學生自己的模組。
- 現有測試靠 `atexit` 留證據（`tests/tui/test_leaving.py:47`），第 1 列改成三種結果：活著又跑到 `atexit` 就立刻失敗，不會漏判。
- 第 10 列補回「不能改成非 daemon」的防護。
- 不必改計畫。

**a1：yes。** 本來約 95 次才出現 1 次，300 次有效離開也沒有重現。留著只會偶爾紅燈，綠燈也證明不了什麼。條件是照計畫把剩下的風險寫進文件。

**a2：不是公開介面。** Charter 列的是公開符號、seam、CLI 旗標、HTTP endpoint、設定欄位。指令名稱、旗標、狀態碼與 `main()` 都不變。0.4.4 升級指南確實寫過 `cantus.cli:main`（`docs/migrations/MIGRATION_v0.4.3_to_v0.4.4.md:99`），所以仍該問使用者。問的時候要說明代價：從 metadata 載入進入點再呼叫的程式，可能被直接結束。

**a3：yes。** 0.1 秒在委員會定的 50 到 200 ms 內。8192 位元以下的 360 次離開，359 次在時間內結束。0.2 秒也救不了 10,000 位元的情形，還會縮小測試能碰到的空窗。

**B. T-0081：approve with changes**

方向正確。佇列在 server 行程的記憶體裡（`cantus/serve/channels/line.py:60`），`send()` 也需要同一個 app（`:100`），所以單一行程是 0.7.2 公開 API 下可行的寫法。需要兩處修改：

1. **第 8 列要求 Telegram 頁寫一句不正確的話。** 它要兩頁都寫「沒有大小上限」。LINE 是先讀完 body 才驗簽章（`line.py:68-70`）；Telegram 先比對 secret header，不符就回 401，之後才讀 body（`cantus/serve/channels/telegram.py` 的 `_handler`）。T-0065 也這樣記載，`docs/site/protocols/serve.md:208` 只點名 LINE 與 Discord。照原列做，測試會強迫頁面寫錯，也違反驗收條件 5 的「as it applies to that channel」。
2. **Windows 沒試過，頁面卻說都可以。** LINE 頁寫 macOS、Windows、Linux「都沒差」（`docs/site/zh-tw/channels/line.md:9`）。新寫法改由學生的程式自己啟動 uvicorn、處理 Ctrl-C，而計畫的測試與試跑都不含 Windows。quickstart 已有「Windows 未測試」的寫法可沿用（`docs/site/quickstart-desktop.md:23`）。

五個選擇：

- **(1) yes。** `http_client` 在 lifespan 裡先建好，之後才可能有訊息進佇列（`cantus/serve/app.py:185-193`）。原本的順序在 port 被占用時會印出一長串 traceback。
- **(2) yes。** 少一個檔案，也不經 tunnel 公開任何 tool。
- **(3) yes。** handler 已回 type 5，放進佇列的又是沒有 `interaction` 鍵的原始 payload（`cantus/serve/channels/discord.py:283-284`）。保留那些步驟，等於白開一個 port。
- **(4) yes。** 寫在程式裡，環境變數就關不掉驗證。
- **(5) yes。** 寫實際試過的版本。

**b6：建議讀作「未成立」，由使用者決定。** K10 的風險是學生的 route 沒有 `require_auth`。這份程式沒有加 route，cantus 也沒有新增入口。不過條件的前半句是「cantus offers a way to run a student's agent or worker in the server」，官方頁面教這種寫法，照字面很接近。問使用者時要講明這一點，並保留「自己加的 route 要有 `Depends(require_auth)`」那句。

**b7：讀得懂要改的部分，整份讀不懂。** `answer()` 和 `for` 迴圈沒問題；`async`、`create_task`、`to_thread` 超出半年的程度（推論，沒有找學生試讀）。

- 可以拿掉 `main()` 裡的 `try/finally` 與 `worker.cancel()`：`asyncio.run()` 結束時本來就會取消剩下的 task。`worker =` 要留著，免得 task 被回收。拿掉後重跑第 2 列與第 5 列。
- 頁面先說「只需要改 `answer()`，其餘照抄」。

這兩點是建議，不是核准條件。

```json
{"A":{"verdict":"approve","changes":[],"a1":"yes","a2":"not public","a3":"yes"},"B":{"verdict":"approve with changes","changes":["第 8 列依 channel 分開：LINE 頁（兩種語言）在 cloudflared 指令之前寫明 webhook 在驗簽章前會讀完整個請求、沒有大小上限；Telegram 頁不得這樣寫，改寫適用於它的已知問題（不用 token 也可能讓 server 停住，或用大量很長的 header 佔用記憶體）。兩頁都寫下課後關閉 tunnel。測試分別檢查，並檢查 Telegram 頁沒有大小上限那句。","Windows：stage 8 加一次 Windows 實跑（發佈的 0.7.2 wheel、本機假平台，LINE 的 bot.py 啟動、回覆一則訊息、Ctrl-C 以狀態 0 結束且沒有 traceback）。如果不跑，LINE 與 Telegram 頁的兩種語言都要寫明 bot.py 沒有在 Windows 上試過，並刪去 LINE 頁第 0 節「哪個系統都沒差」的說法，由第 13 列檢查。"],"1":"yes","2":"yes","3":"yes","4":"yes","5":"yes","b6":"not met","b7":"要改的 answer() 與迴圈讀得懂，asyncio 的部分讀不懂（推論）。建議拿掉 main() 的 try/finally 與 worker.cancel()，保留 worker = 的指派，並在頁面說明只需要改 answer()，其餘照抄。"}}
```
