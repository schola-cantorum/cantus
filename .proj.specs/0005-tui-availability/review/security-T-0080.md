# Security review：T-0080

- **範圍**：`7246102...13741ba`，branch `tickets/T-0080/leaving-does-not-crash`；之後的修正 `3b34958`、`b127964` 由誤報過濾與複查涵蓋。
- **做法**：一位 `harness-reviewer`（新的 context，只讀檔）列出候選；另一位獨立的 `harness-reviewer` 逐項過濾，並看過 `3b34958`。兩位都沒有執行程式；標「實測」的由主 session 執行。
- **威脅模型**：server、proxy 或中間的任何人可能有惡意；畫面會被別人看到；token 與 proxy 密碼不能印出來；鍵盤的可用性算在內。輸入指令的使用者可信。
- **結論**：沒有 HIGH 或 MEDIUM。沒有找到能利用到「結束時當掉或延遲」以上的方式，也沒有新的祕密外洩路徑。惡意 server 能多做的只有一件事：讓 `atexit` 函式不執行（X3）。

| 編號 | 內容 | 嚴重度，信心 | 處置 |
|---|---|---|---|
| X1 | `os._exit` 不等不是 daemon 的 thread，Textual 正在儲存的截圖可能被截斷 | LOW，高 | 已修，實測：最多等 5 秒。超過時檔案可能不完整，CHANGELOG 有寫 |
| X2 | 輸出或印例外時仍忽略 SIGINT；沒有人讀輸出時，Ctrl+C 不能結束指令 | LOW，高 | 已修，在 POSIX 實測。只有最多 0.1 秒的等待會忽略 SIGINT。Windows 沒有測試這一項 |
| X3 | 對方能決定 `atexit` 函式是否執行；從 zip 載入的 certifi 會留下暫存憑證檔 | INFO，高 | 接受。cantus 沒有註冊 `atexit`，憑證是公開資料。CHANGELOG 有寫 |
| X4 | `cantus -- tui` 沒有走新的出口 | INFO，高 | 已修，實測 |
| X5 | 仍會走 Python 收尾的情形：`main()` 返回後幾微秒內的 SIGINT、app 執行中的 `SystemExit`、剛離開 `threading.enumerate()` 的 thread | INFO，高；最後一點中 | 接受，和 0.7.2 相同，只讀碼。複查發現的第二個空窗已修，有測試 |
| X6 | 被換掉的輸出物件或失敗的 `sys.excepthook` 會回到 Python 的收尾 | INFO，高 | 已修，實測。hook 自己丟出 `SystemExit` 的情形沒有處理 |
| X7 | 在 Windows 上，`os._exit` 仍會讓 DLL 執行收尾 | INFO，中低 | 接受。0.7.2 的正常結束最後也走這一步。實測見 `reports/T-0080/stage8/` |
| X8 | 在自己的行程裡執行 `cantus` 進入點的程式可能被結束 | INFO，高 | 使用者決定這不算公開介面。CHANGELOG 有寫 |
| X9 | 暫時的 workflow；stage 8 的工具會在指定的環境寫入 `sitecustomize.py` | INFO，高 | workflow 只有 `contents: read`、沒有 secret，開 PR 前移除。工具只用在拋棄式環境 |
| N1 | 等待 thread 時沒有先喚醒閒置的 `ThreadPoolExecutor` worker，和 Python 不同 | INFO，高 | 加上 5 秒上限。`cantus tui` 沒有這種 executor |

## 檢查後沒有發現問題

- **祕密**：唯一新增的輸出是以 `sys.excepthook` 印出離開 `main()` 的例外，和 Python 原本印的相同，不含變數。T-0054 的清理在更早的地方，沒有改變。
- **拖住指令**：TLS thread 合計最多等 0.1 秒，event loop 結束後不會再有新的。其他 thread 都不是 server 能建立的。
- **終端機**：Textual 在 `main()` 返回前就還原，不靠 `atexit`。
- **連線**：被留下的 thread 只碰記憶體，不會再送出請求；憑證檢查沒有改變。
- **測試**：server 只聽 `127.0.0.1`，金鑰在執行時產生，SIGINT 只送給測試自己的行程。

## 沒有涵蓋

- 相依套件掃描由 CI 執行；這張票沒有改相依。沒有讀 OpenSSL 與 Windows C runtime 的原始碼。
