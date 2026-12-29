**A. T-0080：`approve`**
- 做法、列與對照足以開工。`atexit` 時 thread 仍活著即立刻失敗，名稱不在 `pyproject.toml:40` 指向的舊行為能被抓到。
- (a1) 接受。CI 不再看舊當機，仍要求至少遇到一次 OpenSSL 工作中（`cross-platform-install.yml:89-90`）。
- (a2) 建議視為非公開介面：指令、旗標、狀態碼與 `main()` 都不變。0.4.4 升級指南提過該 entry point（`MIGRATION_v0.4.3_to_v0.4.4.md:99`），仍由使用者決定。
- (a3) 同意 0.1 s。

**B. T-0081：`approve with changes`**

1. **迴圈可能無聲死掉。** LINE 草稿的 `event["type"]`、`event["message"]` 判斷在 `try` 之外（`T-0081-draft-bot-line.py:29-31`）。學生在那裡加程式出錯時，worker task 結束，server 照常跑，bot 不再回話（推論）。
   改法：三支腳本在 `receive()` 之後、處理一則事件的全部程式（含過濾）都放進 `try`。
2. **錯的結果會通過。** 驗收條件 2 適用整個 bot，但第 4 列只測 LINE，第 2 列不含 Discord。拿掉 Telegram 或 Discord 的 `to_thread` 不會有測試失敗；Discord 上這還會卡住 heartbeat（推論）。
   改法：第 2、4 列涵蓋 LINE、Telegram、Discord 三支腳本，Discord 用 starter。
3. **Windows 完全沒測。** Charter 要求支援 Windows，學生很可能用它，而 Ctrl-C 與事件迴圈行為和 POSIX 不同。
   改法：stage 8 增加一次 Windows 實跑（可用暫時 workflow）：用 0.7.2 wheel 與假平台跑 LINE 的 `bot.py`，確認簽章 webhook 有回覆、Ctrl-C 結束且無 traceback。跑不了就在頁面寫「Windows 未驗證」。

**五個選擇：** 全部 `yes`。

**(b6) 建議讀為 `met`。** K10 的第一個條件是「cantus 提供在 server 裡執行學生 agent 或 worker 的方法」（`OPEN-QUESTIONS.md:1189`）。頁面教的正是這件事，即使沒有新增入口。第二個條件（頁面展示學生 route）確實未成立。建議請使用者重讀後再次接受風險，並保留 `Depends(require_auth)` 那句。這不需要改程式。

**(b7) 讀得懂，前提是頁面說明只需改 `answer()`，`main()` 是固定樣板。** `async`、`create_task`、`to_thread` 對半年經驗偏難，各需一行註解。可拿掉 `main()` 裡的 `try/finally` 與 `worker.cancel()`：`asyncio.run` 結束時本來就會取消剩下的 task（推論，需由第 2 列確認）。`worker =` 的參照要保留。

```json
{"A":{"verdict":"approve","changes":[],"a1":"yes","a2":"not public","a3":"yes"},"B":{"verdict":"approve with changes","changes":["三支腳本在 receive() 之後、處理一則事件的全部程式（含過濾判斷）都放進 try，避免 worker task 無聲結束","第 2、4 列涵蓋 LINE、Telegram、Discord 三支腳本（Discord 用 starter）","stage 8 增加 Windows 實跑 LINE 的 bot.py（0.7.2 wheel、假平台、回覆與 Ctrl-C）；跑不了就在頁面標示 Windows 未驗證"],"1":"yes","2":"yes","3":"yes","4":"yes","5":"yes","b6":"met","b7":"讀得懂，但頁面要說明只改 answer()、main() 是固定樣板，async 相關行加註解；可拿掉 try/finally 與 worker.cancel()"}}
```
