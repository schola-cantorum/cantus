本輪獨立審查 `2580608` 與 `PLANS/`，只讀檔案，未執行測試。實測數字均引自計畫，以下判斷是我的推論。

## A．T-0080 — approve with changes

同意既有 D1 決議。計畫能驗證指令是否避開 Python 結束時的清理工作，當機原因仍未證實。

**要求三項修改**

1. **第 5 列改用真正的 SIGINT。** 在等待期間暫時安裝訊號處理函式，收到 SIGINT 就結束等待，保留原狀態碼。測試在第一次 `join` 時觸發訊號，驗證仍走強制結束路徑。不得吞掉 `KeyboardInterrupt` 或放寬既有檢查。原計畫直接模擬 `join` 拋出例外，與 ADR-0002 的限制衝突。見 `PLANS/T-0080-plan.md:40,54`、`docs/adr/0002-base-exception-guard-scope.md:7-17`、`tests/serve/channels/test_exception_policy.py:247-283`。
2. **第 10 列增加無參數的 `main()`。** 設定 `sys.argv` 為真正的 `tui` 指令，保留執行中的 TLS thread，確認下一行、`atexit` 和呼叫端自己的狀態碼都正常。加入「只在 `argv is None` 時強制結束」的突變。現有 `main([...])` 測不到這種錯誤。見 `cantus/cli.py:508-520`、`PLANS/T-0080-plan.md:59`。
3. **第 11 列拆出真正的 `serve` 案例。** 放在安裝兩種 extra 的一般 CI，確認 registry 確實載入且 thread 已啟動。跨平台 job 保留其他案例。它只安裝 `tui`，缺少 `serve` 時會提前返回。見 `.github/workflows/cross-platform-install.yml:83-90`、`.github/workflows/test.yml:64-70`、`cantus/cli.py:398-415`。

**a1．yes。** 接受 CI 不再監測 Python 呼叫端的舊當機。第 10 列仍守住 daemon 行為，指令則有真正的 OpenSSL 測試。C1 原本承諾持續監測，應如計畫更新紀錄。見 `.proj.specs/0005-tui-availability/review/security-T-0069.md:10`。

**a2．not public。** 建議使用者將 script 指向哪個函式視為安裝實作細節。`main()` 本身仍是公開契約，指令及旗標也保留。舊升級指南確實提過該目標，但未承諾透過套件 metadata 載入後可安全地在同一行程執行。見 `AGENTS.md:54-56`、`pyproject.toml:39-40`、`docs/migrations/MIGRATION_v0.4.3_to_v0.4.4.md:99`。

**a3．yes。** 接受所有 thread 共用 0.1 秒。依計畫實測，8192 位元以下涵蓋 359/360 次，延長到 0.2 秒仍不足以涵蓋最慢一組。見 `PLANS/T-0080-plan.md:21-22,34`。

## B．T-0081 — approve with changes

**要求三項修改**

1. **第 3 列增加學生的 `answer()` 拋出例外。** LINE、Telegram 各測第一則失敗、第二則成功。例外訊息放入假的秘密，確認輸出不含秘密。三份草稿都把 `repr(error)` 改成固定提示與例外類別名稱，避免學生投影時印出例外中的敏感內容。見 `PLANS/T-0081-draft-bot-line.py:31-39`、`PLANS/T-0081-draft-bot_telegram.py:31-36`、`PLANS/T-0081-draft-bot_discord.py:33-38`。
2. **第 4 列也測 Telegram。** 兩頁各自阻塞 `answer()`，確認 server 仍回應，解除阻塞後確認原訊息及下一則都有回覆。兩份腳本各自維護，只有 LINE 受測會漏掉 Telegram 移除 `to_thread` 的錯誤。見 `PLANS/T-0081-plan.md:32`、`PLANS/T-0081-ticket.md:33-34`。
3. **第 8 列分開驗證兩個平台的警告。** LINE 在驗簽前讀完整份內容，Telegram 先驗證 secret header，再讀取內容。兩頁都應在開 tunnel 前說明適用的限制及課後關閉方式，不能讓同一段錯誤警告通過兩頁測試。見 `cantus/serve/channels/line.py:67-74`、`cantus/serve/channels/telegram.py:90-96`。

**五項選擇均為 yes。**

| 選擇 | 理由 |
|---|---|
| 1 | 初始佇列為空，lifespan 先建立 HTTP client 才啟動即時連線。`cantus/serve/app.py:182-195` |
| 2 | 單檔避免跨行程佇列問題，空 Registry 不會註冊 Tool。`cantus/serve/app.py:238-252` |
| 3 | 一般訊息走 Gateway，互動請求則已回覆 type 5。`cantus/serve/channels/discord.py:182-198,283-284` |
| 4 | 明確指定 bearer 可避免沿用預設 `none`。`cantus/config.py:216` |
| 5 | 0.7.2 是實際試過的版本，適合作為教學基準。`PLANS/T-0081-plan.md:64-77` |

**b6．met。** 建議使用者重新檢視 K10。兩個觸發條件以「或」相連。OQ-011 明列學生自行建立 app 並啟動 worker 的腳本也是候選方案。現在官方教學已提供可運作的寫法，即使稱為過渡方案，我認為第一個條件已成立。沒有新增路由，足以支持重新評估後繼續接受風險。見 `.proj.specs/OPEN-QUESTIONS.md:440-443,1189,1263`。

**b7．能讀懂主要流程，難以獨立寫出整份。** 我會拿掉 `repr(error)`，保留非同步處理、空佇列等待及關閉流程。教學先讓學生改 `answer()`，再讀取訊息與回覆的迴圈，最後才解釋伺服器啟動與取消工作。見 `PLANS/T-0081-draft-bot-line.py:15-55`。

```json
{"A":{"verdict":"approve with changes","changes":["第5列以真正的SIGINT測試等待中斷，使用訊號處理函式並遵守ADR-0002。","第10列增加設定sys.argv後直接呼叫無參數main()的案例及突變。","第11列的serve案例移至安裝serve與tui的CI，確認registry及thread確實啟動。"],"a1":"yes","a2":"not public","a3":"yes"},"B":{"verdict":"approve with changes","changes":["第3列增加answer()拋出含假秘密的例外及下一則成功回覆，三份腳本只印固定提示與例外類別。","第4列涵蓋LINE與Telegram，解除阻塞後驗證原訊息及下一則回覆。","第8列分別驗證LINE先讀內容再驗簽、Telegram先驗證header再讀內容的警告。"],"1":"yes","2":"yes","3":"yes","4":"yes","5":"yes","b6":"met","b7":"能讀懂主要流程。拿掉repr(error)，保留非同步與關閉流程，從answer()開始教。"}}
```