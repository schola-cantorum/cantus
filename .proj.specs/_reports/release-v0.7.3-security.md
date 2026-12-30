# Release 安全審查：cantus v0.7.3（ADR-0013 gate 1）

- 日期：2026-12-30（預演）；2026-12-30 發佈前由全新 context 的 reviewer 複查 T-0101 的差異，單獨看與併入 #159 之後都看過：沒有 high 與 medium，兩項 low 已修，一項先前已決定不改
- 範圍：`v0.7.2`（`fa27913`）到發版 commit：28 個 PR（#131 到 #158）、T-0090／T-0094／T-0097 合成的 PR #159，以及 T-0101 自己的改動（文件、版本值與紀錄）。
- 方法：`.claude/skills/security-review/SKILL.md`。三位找候選（TUI；serve、channel、記憶與模型；CI、相依套件、文件與跨票的鏈），一位全新 context 的 reviewer 過濾並審查修正，另有一位逐列重讀已接受的風險。都是 `harness-reviewer`，沒有 shell；標「實測」的由主 session 執行。每張票各自的 stage 7 不重複。

## 結論

沒有 high。程式碼沒有新的項目；三位都沒有找到相對 0.7.2 的安全退步，也沒有找到和 CHANGELOG 安全承諾矛盾的行為。一項 medium 是文件缺口，已修。
這份報告只涵蓋上述差異，不代表整個專案是安全的。

## 項目

| ID | 內容 | 嚴重度／信心 | 0.7.2 | 處置 |
|---|---|---|---|---|
| C-1 | bot 頁請學生接上 agent quickstart 的 agent，而那裡的 `chat()` 讓所有人共用一份記憶：一個人傳的話會出現在下一個人的 prompt 裡；訊息裡的 `Agent: …` 一行，在 prompt 裡也分不出是誰說的 | MEDIUM／0.9 | `chat()` 有；bot 頁從這一版起才真的能用 | 實測屬實（`reports/T-0101/shared-memory.py.txt`）。已補：三個 bot 頁與 agent quickstart，寫出不用記憶與每人一份的寫法，兩種都執行過 |
| C-2 | bot 頁沒說每則訊息都會呼叫模型（最多八次） | LOW／0.9 | 有 | 已補，連到花費上限的說明 |
| C-3 | LINE 與 Telegram 的自我測試把 secret 放在命令列，同一台電腦的其他帳號可能看得到 | LOW／0.9 | 有 | 已補：共用電腦時跳過 |
| C-4 | `MarkdownMemory` 用預設權限建檔；換用新檔時，原本自己設的權限不會帶過去 | LOW／0.9 | 預設權限有 | 已補：Memory 頁寫明新檔要重新設定權限（#159）。建檔時用預設權限這一點沒有改 |
| C-5 | 建議 `ssh -L` 的四個地方沒說 server 要開認證；serve 頁沒說只連沒有別人在用的電腦 | LOW／0.9 | 有，而且指令較不安全 | 已補 |
| R-01 | server 把 `--url` 裡的帳號密碼送回來時，`cantus tui` 不會遮住 | LOW／0.85 | 有 | 已寫進 TUI 頁與指南 |
| R-02 | server 拒絕 `Host` 時，log 先建議 `http://localhost` | LOW／0.9 | 有 | T-0078 |

候選過濾後沒有誤報。

## 已接受的風險

OQ-026 到 OQ-028 逐列重讀，只讀沒有執行。照紀錄的讀法，沒有一列要重新檢視，除了：

- **K1 剩下的部分**：T-0090 之後，FastAPI 0.170 以前、自己寫的路由類別有 `handle()` 而不檢查方法、又放在有 `GET` 路由的 channel 前面時，外來的 `HEAD` 會執行那條路由，0.7.2 會擋下。寫在指南 S5。使用者在 2026-12-30 接受（OQ-026，K1 的 (d)）。
- **9、16**：照字面成立，2026-12-30 已問過使用者。
- **2、21** 的讀法（「建議 `localhost`」指的是給 `cantus tui` 用）沒有問過使用者，紀錄已寫明。

GitHub 上一個 issue 都沒有，所以 K12、11 與 14 沒有回報。Textual 最新仍是 8.2.8（15）。

## 相依套件（2026-12-30；併入 #159 之後在 2026-12-30 再查，結果和預演相同，只有 FastAPI 更新到 0.170.5）

25 種組合、Python 3.10／3.12／3.13、三個作業系統，用 `uv` 重新解析後查 OSV：345 個套件版本，六個套件的七個版本有通報，和 0.7.2 時相同：`orjson` 3.13.0、`pillow` 13.0.0（3.10 是 12.3.0）、`langchain-core` 0.3.86、`langsmith` 0.8.5，以及 3.10 上的 `filelock` 4.1.0 與 `transformers` 5.20.2。`serve`、`tui`、`mcp`、`dspy`、`providers` 沒有。`h11` 仍是 0.16.0，已知問題還在。

## 實測

- T-0090 的 `fuzz.py`，FastAPI 0.170.5 與 Starlette 1.11.2，三個種子共 4500 個應用程式：這一版 0 個洞，舊的判斷方式 43 個。
- `tests/serve`、`tests/cli`、`tests/legacy`、模型與記憶的測試，用同樣最新的 FastAPI：通過。channel 的測試另用 `websockets` 17.4 跑過（410 passed）。

## 沒有涵蓋

真的 LINE、Telegram、Discord、Google Chat、tunnel、proxy 產品與第二台電腦；Windows 的手動操作；PyPI 的設定；GitHub 的設定只讀了 `pypi` environment（需要 reviewer 核准）。發佈步驟的工具沒有固定版本，仍是 T-0103。
