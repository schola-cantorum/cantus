# T-0057 安全審查（stage 7）

- **範圍**：base `b3697f4`（merge-base 相同），HEAD `734e830`，分支 `tickets/T-0057/changelog-and-migration-guide`，沒有 pending 或 untracked 檔案。
- **內容**：CHANGELOG、migration guide、文件頁面、測試、probe 與紀錄。沒有產品程式碼，信任邊界沒有移動，所以審查的重點是建議與說明會不會讓讀者更不安全。
- **做法**：專案的 `security-review` skill。一位 `harness-reviewer`（`claude-opus-5-6`）提出候選，另一位獨立驗證。兩位都只讀檔，沒有執行。
- **結論**：依 skill 的門檻（HIGH，或 MEDIUM 且信心 0.8 以上），沒有 finding。成立的都是 LOW 或 INFO，都是說明不完整，已修正。沒有找到祕密、本機路徑或個資。

## 候選與處置

| # | 候選 | 驗證 | 處置 |
|---|---|---|---|
| F1 | 指南說 token 送到 proxy 與別的程式的風險「沒有改變」。0.7.2 每個請求都重讀 proxy 設定並重新連線，所以在 Windows 與 macOS 上，執行中才開啟的系統 proxy，或執行中才監聽 `[::1]` 的程式，也可能收到 token | 成立，LOW，0.9／0.8。行為本身在 `security-T-0052.md` 的 C-2 已接受並記錄 | 已修正：指南開頭與 N5、CHANGELOG 的變更與已知問題 |
| F2 | 自製 client 當掉時，報告也會印出經過的函式變數，不只是錯誤訊息 | 成立，LOW，0.9 | 已修正：指南 C1 與 A3、CHANGELOG |
| F4 | 指南沒有提醒：0.7.1 曾經當掉，或 token 曾經送出時，要換掉 token | 成立，LOW，0.9 | 已修正：指南開頭、CHANGELOG |
| F5 | 已知問題只提 token，漏了 `--url` 裡的帳號與密碼 | 成立，LOW，0.9 | 已修正：兩份都補上 |
| F6 | 頁面說 CHANGELOG 列出 0.7.2 仍存在的已知問題，其實只有 `cantus tui` 的 | 部分成立，INFO，0.85 | 已修正：頁面寫明是 `cantus tui` 的。其他已知問題是否重列，由發版時決定 |
| F7 | 「不經過 tunnel 連線」可能讓 token 改以明文傳送 | 部分成立，LOW，0.5 | 已修正：先建議關掉壓縮；只有 server 在自己電腦上時才建議不經過它 |
| F8 | 較長的 `timeout` 範例沒有但書 | 推翻，0.85：大小上限與拒絕壓縮仍在，請求在背景執行 | 不改 |
| F9 | 指南說按鍵都有作用，少了頁面上的但書 | 部分成立，INFO，不是安全問題 | 已修正：C5 |
| F10 | probe 清掉 `NO_PROXY`，在 macOS 上可能走系統 proxy | 成立，INFO，沒有真的憑證 | 已修正：清掉後設回 `NO_PROXY` |
| F11 | `mutations.py` 把整個環境傳給子行程 | 推翻，0.9：和直接執行 pytest 相同 | 不改 |
| F12 | TUI 頁把 `socksio` 當成解法，沒說中途仍可能當掉 | 成立，LOW（可用性） | 已修正：兩種語言的頁面 |
| X1 | 驗證時順帶發現：指南沒寫怎麼避免 server 送回的內容外洩 | INFO，0.6 | 已修正：指南開頭 |

候選輪另有一點是紀錄的用字，已改寫（`test-plan.md`、`challenger.md`、`contract-items.md`、`reviews.md`）。

## 沒有涵蓋

- 兩位都沒有執行程式。系統 proxy 在執行中切換、`[::1]` 監聽、自製 client 當掉的報告，都是讀程式碼加上既有輸出的推論。
- 沒有掃描相依套件的弱點；Windows 與 Linux 沒有驗證。
- `h11` 等 0.7.1 的其他已知問題不在這張票的範圍，發版時要逐項重查。
