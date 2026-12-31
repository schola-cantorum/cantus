# Release 安全審查：cantus v0.7.2（ADR-0013 gate 1）

- 日期：2026-12-27
- 範圍：`v0.7.1`（`a9a4173`）到發版 commit。第一部分 `v0.7.1..b0365d1`（16 個 PR）；第二部分是一起發佈的 T-0067（PR #130，另有自己的 stage 7：`.proj.specs/0002-serve-hardening/review/security-T-0067.md`）與發版 branch 自己的改動（T-0075，PR #129）。T-0067 改了 `cantus/serve/channels/_realtime.py`、Discord 頁與測試；T-0075 除了版本值，只有文件與紀錄。
- 方法：`.claude/skills/security-review/SKILL.md`。五位找候選，兩位過濾，都是新的 context 的 `harness-reviewer`，沒有 shell；T-0067 合入後，另一位 reviewer 再把 `_realtime.py` 與所有對外文字合起來讀一次。標「實測」的由主 session 執行。原始報告不在 repo 裡，這裡是整理後的結果。
- 五個部分：TUI；serve 與 channel；workflow、相依套件與流程規則；告訴人什麼是安全的文件；跨票的鏈。

## 結論

沒有 high。TUI 這一版的新程式碼沒有 medium 以上的項目；TLS 的執行緒、期限、取消、離開、遮住憑證、不再重新要步驟這幾項合在一起，沒有找到新的外洩、當掉或卡死的路。需要在發版前處理的是文字：0.7.2 的 CHANGELOG 原本沒有列出 `cantus tui` 以外仍存在的已知問題，已補上。
這份報告只涵蓋上述 diff，不代表整個專案是安全的。

## 影響到這一版的項目

| 部分 | 內容 | 嚴重度 | 0.7.1 | 處置 |
|---|---|---|---|---|
| 文件、serve、跨票 | `[0.7.2]` 沒有列出 `h11`、webhook 大小、相依套件與 Python 3.10 的已知問題，讀起來像已修正 | low（背後的問題 medium） | 不適用 | 已補：CHANGELOG、升級指南、serve 頁 |
| 文件 | 桌面版 quickstart、README、`llms.txt` 在指令之後才提醒 proxy 會收到 token，或沒有提醒 | low | 有 | 已改（中英文） |
| 文件 | Python 3.10.0 到 3.10.6 上按鍵會停約 10 秒，只有紀錄裡有 | low | 有 | 已補 |
| 文件 | 會解密的 proxy、run id 放進指令、關 tunnel 前先結束 TUI、換 token | info 到 low | 部分有 | 已補 |
| 跨票（K9） | 建議用反向代理提供 `https://` 的句子沒說 server 仍要開認證 | low | 新 | 已補；OQ-026 記下重讀結果 |
| 文件 | Discord 頁仍接受 0.7.1 | low | 不適用 | 已改成 0.7.2 |
| 文件、流程 | `SECURITY.md` 說發版前會掃描憑證，實際上沒有 | low | 有 | 已改正 |
| 文件 | 命令列與 shell 歷史紀錄裡的 token、轉址、看儀表板的代價、步驟文字不一定可信 | info 到 low | 多半有 | 已補（中英文；升級指南只有英文） |
| serve | `cantus serve` 啟動失敗，或 Discord 連線出錯時，訊息可能含有 proxy 網址裡的密碼 | low 到 medium | 有 | 實測。使用者 2026-12-27 決定：這一版不改程式，寫進已知問題與 serve 頁，發佈後開票 |
| 流程 | 沒有常設文件寫明 agent 不得核准 `pypi` 部署 | low 到 medium | 有 | 使用者 2026-12-27 同意，已寫進 ADR-0013 與 `workflow.md` |
| serve | LINE 與 Discord 的 webhook 沒有大小上限（T-0065） | medium | 有 | 使用者 2026-12-27 確認這一版不含修正，CHANGELOG 寫明 |
| 文件 | 說得太滿或容易誤讀的句子 | info 到 low | 不適用 | 已改 |

## 屬實但這一版不處理的項目

都是 low 或 info，0.7.2 沒有一項需要在發佈前改程式。使用者 2026-12-27 決定發佈後開票；每一列的去處見 T-0075 的 Comments。

| 部分 | 內容 | 嚴重度 | 0.7.1 |
|---|---|---|---|
| TUI | TUI 用到 httpcore 與 anyio 的私有名稱；它們的小版本更新可能讓 TUI 無法使用（不會外洩），而測試只在 push 時跑 | low | 新 |
| CI 與套件 | 套件改版時沒有排程的測試；版本條件的下限沒有實際安裝測試過；TUI 的記憶體測試沒有在 CI 的 macOS 上跑 | info 到 low | 部分新 |
| CI 與套件 | `serve` extra 沒有要求 `h11` 0.16 以上；重用舊環境時可能留著 CVE-2025-43859 的版本 | info 到 low | 有 |
| serve | 同一個 channel 物件列兩次會有兩個 gateway client，每日登入上限的保證不成立 | low | 有，這一版略寬 |
| serve | T-0067 留給發版審查的項目（`security-T-0067.md`）：已讀程式碼複核，不擋發版 | info 到 low | 多半有 |
| serve | 事件佇列沒有上限，也看不到長度 | low | 有 |
| serve | 各 channel 的小缺口：交接時沒有逾時、簽章的重送、關機順序、公鑰長度、INFO log 裡的網址等 | info 到 low | 有 |
| TUI、跨票 | TLS 計算留下來時 Health 顯示 `down (server unreachable)`；連線中斷時 Inspector 顯示沒有步驟。TUI 頁都有說明 | low | 前者新 |
| TUI | Python API 的小缺口：不認得的 `auth_mode` 沒有報錯、網址裡的帳密會取代 token、每個 client 各有自己的 TLS 執行緒等 | info | 部分新 |
| 跨票 | server 停住會讓 Discord bot 也離線；重啟前沒先關 TUI；反覆移動游標會重新要大的步驟 | low | 有 |
| 文件 | channel 頁的 worker 在另一個 process，收不到事件（OQ-011，另一個 epic） | info | 有 |
| 文件 | notebook 仍提到可以用 `main`；徽章開的是 `v0.7.1` tag，改不到 | info | 有 |
| 流程 | 流程規則（委派核准的範圍、審查的觸發條件） | info 到 low | 部分新 |

## 誤報

| 候選 | 理由 |
|---|---|
| 指南示範較長的 `timeout`，沒說風險 | 1 MiB 上限與拒收壓縮仍有效，指南已要求只連信任的 server |
| TUI 頁對變更紀錄的說明太窄 | 原句正確 |
| 清單沒說由人簽核 | ADR-0013 已寫明由維護者檢查 |

## 相依套件（2026-12-27）

每個 extra 單獨、以及 `langchain` 與 `google`、`providers`、`all` 的組合，在 Python 3.10、3.12、3.13 與三種作業系統（Linux、macOS 15、Windows）上重新解析，再查 OSV。結果和 0.7.1 列的相同：`orjson` 3.13.0、`pillow` 13.0.0（3.10 是 12.3.0）、`langchain-core` 0.3.86、`langsmith` 0.8.5，以及 3.10 上的 `filelock` 4.1.0 與 `transformers` 5.20.2。macOS 13 會裝到有通報的舊版 `torch` 與 `setuptools`，macOS 14 起不會。`h11` 仍是 0.16.0，上游的修正還沒合入。

## 沒有涵蓋的範圍

真的 Discord、tunnel、proxy 產品與第二台電腦；Windows；PyPI 與 GitHub 的設定（只讀了 `pypi` environment：有 reviewer）；epic 0002、0005 已接受的風險只重讀條件，沒有重新實測。
