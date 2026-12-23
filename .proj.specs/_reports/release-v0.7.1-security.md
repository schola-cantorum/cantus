# Release 安全審查：cantus v0.7.1（ADR-0013 gate 1）

- 日期：2026-12-23
- 範圍：`v0.7.0`（`1950448`）到發版 commit，分兩段，合起來涵蓋完整的 diff：
  - **第一部分** `v0.7.0..fae26b7`：所有要發佈的程式碼（32 個 commit，513 個檔案）。
  - **第二部分** 發版 commit 本身（T-0064）：版本字樣、CHANGELOG、文件更正、紀錄。審的是 `28b9143` 在本機的第一版；`28b9143` 與 `b5848a3` 的修正由另外的 reviewer 做 delta review。
  - 改到 `.proj.*` 以外檔案的 commit 只有 `28b9143`、`b5848a3` 與 `a19091f`；其他 commit 只加紀錄。
- Branch：`tickets/T-0064/release-v0-7-1`（PR #115）；merge-base 是 `fae26b7`。
- 方法：`.claude/skills/security-review/SKILL.md`。候選與過濾由不同的 `harness-reviewer` 執行，每位都是新的 context，沒有 shell；標「實測」的由主 session 或協調 session 執行。
- 完成狀態：每一段的 reviewer 都跑完，沒有失敗或中斷。第一部分過濾的四位經讀 transcript 確認是 `claude-opus-5-6`；其餘以同樣的設定啟動，沒有逐一確認。

## 結論

**沒有阻擋發版的 finding，也沒有任何一項讓 0.7.1 比 0.7.0 差。** 第一部分 55 個候選（不含另外審的流程文字 proc-01 到 proc-06），沒有 high：52 個屬實（多數很小或已有紀錄），3 個誤報。沒有人在受支援的設定下找到繞過 `Host`、`Origin`、遠端與 JSON 檢查的新方法。
需要在發版前處理的都是文字，已依使用者 2026-12-23 的決定改好（T-0064，決定 3 到 8）。 第二部分 20 個候選，沒有 high，都至少部分屬實，也都是文字或紀錄問題；18 項已修正或部分修正，2 項沒有改（rc-06、rc-15，理由見下）。各位 reviewer 的原始報告不在 repo 裡，這裡是整理後的結果。

這份報告只涵蓋上述 diff，不代表整個專案是安全的。

## 審查過程

1. **第一部分，找候選**（4 位）：serve 與設定；TUI；adapters、provider、CI 與供應鏈；跨票的鏈與對外文字。輸入包括 epic 0002 的 `chain-analysis.md`、OQ-026、OQ-027 與各票的 stage 7 報告，並要求不要重述已知項目，除非紀錄有錯、變嚴重，或能串成新的鏈。
2. **第一部分，過濾**（4 位，與找的人不同）：逐項嘗試推翻，並判斷 0.7.1 有沒有變差、出貨的文字有沒有錯。第一次漏給的 `AGENTS.md`、`docs/agents/`、ADR 的 diff 在這一步補審（proc-01 到 proc-06）。
3. **第二部分**（1 位找、1 位過濾）：20 個候選，加上修正之後的 delta review。

## 影響到這一版的項目

| ID | 內容 | 嚴重度 | 怎麼確認 | 處置 |
|---|---|---|---|---|
| chain-01 | LINE 與 Discord 在驗簽章之前收完整個請求，沒有大小上限（`cantus/serve/channels/line.py:68`、`discord.py:236`）；auth 擋不住。epic 0002 記為 K19、W-10，沒有負責的票 | medium | 實測（LINE、Discord；0.7.0 相同） | CHANGELOG 已知問題、serve 頁；T-0065 |
| serve-10 的延伸 | CHANGELOG 說三個新設定指派錯誤值都會報錯；opt-out 那個不會，文字 `"false"` 會打開它 | low | 實測 | 改正文字 |
| core-01 | 五個 provider 缺 SDK 時沒有安裝提示，文件說有 | low | 實測 | 改正文字；程式留給之後的票 |
| ci-04、ci-08 | 相依套件的已知問題漏列或過時（`langchain-core`、`langsmith`、`orjson`、Python 3.10；上限在 `pyproject.toml:94-96`） | low 到 medium（對 cantus 的用法；上游評級見表下） | 重新解析並查 OSV | CHANGELOG |
| serve-02 | 只設 token、沒設 auth mode 時沒有認證，頁面讀起來相反 | low | 實測 | serve 頁補一句 |
| chain-04、chain-07、chain-11、chain-15 | `h11` 提醒不在 tunnel 頁；Discord 頁的 reverse proxy 沒說要開 bearer；TUI 頁開頭；Google Chat | low 到 medium | 讀文件 | 改正文字 |
| tui-03、tui-06 | TUI 頁對兩個旗標與 `?` 的說明不正確 | low | 讀程式碼 | 改正文字 |
| chain-06 | README 與 `llms.txt` 的啟動範例沒提 auth | low | 讀文件 | 補上 |
| chain-13 | `SECURITY.md` 的「0.7.x」讓人以為 0.7.0 還會收到修補 | info | 讀文件 | 使用者同意後改為只支援最新版 |
| K7（OQ-027） | server 送回的憑證會顯示在畫面上；拒絕原因是這一版新增的位置 | low | 實測（兩版、兩種 auth） | CHANGELOG 已知問題 |
| `h11` 記憶體 | 大量標頭很長的請求讓 server 佔用大量記憶體，不需要憑證 | medium | 實測（macOS，兩個 session；Linux 一種環境沒有出現） | CHANGELOG、serve 頁 |

**相依套件的上游評級較高**：Python 3.10 的 `pillow` 12.3.0 有 44 筆，其中 5 筆 critical、24 筆 high；`langchain-core` 與 `langsmith` 各有一筆 high。cantus 自己沒有用到受影響的功能，但使用者的程式可能會用到。

**`h11` 記憶體**由協調 session 發現，不是這次 diff 引入，0.7.0 也有。這份報告只寫到 CHANGELOG 的詳細程度。截至 2026-12-23 還沒有回報上游；使用者決定照樣列入（「照原決定列入」），並先保留給維護者的回報（「先不送」）。

## 跨 epic 的鏈

- **chain-02**：`h11` 的停頓可以讓使用者以為 server 停了而去重開，讓 K4（別的程式佔用 port 後收到 `cantus tui` 的憑證）從等待變成可以促成。兩者都已揭露，照著做（先結束 TUI、重開時換 token）的人不受影響。low，不改。
- **chain-03**（新）：server 停了而 tunnel 還開著時，佔用 port 的程式會收到 webhook 內容、經 tunnel 送來的 bearer token，以及 Telegram 固定的 secret。前提是共用的電腦。low；頁面只寫了 `curl` 與 TUI 的情形，可以在之後的文件票補上關閉順序。
- **chain-07**：照字面，K9 的重開條件在使用者接受時就已成立。使用者 2026-12-23 確認讀法，K9 與 K10 維持接受（OQ-026）。
- 沒有找到新的方法，能讓沒有憑證的人在 bearer 下執行 tool，或在預設的 loopback server 上從網頁執行 tool。

## 其他屬實但這一版不處理的項目

除了 proc 系列（這段期間新增的流程文字）以外，0.7.0 都有。沒有票的項目，使用者 2026-12-23 決定這一版不處理，發佈後再整理開票（協調 session 問「a 到 d 都照建議嗎？」，回答「都照建議」）。

| ID | 內容 | 嚴重度 | 備註 |
|---|---|---|---|
| serve-01 | 核心層轉送（pf、DNAT）到 loopback 的 LAN 請求會算本機 | low | K9 的變體；要先實測 |
| serve-03 | 設定錯誤的訊息會印出寫錯欄位的值 | low | 實測；T-0037 C-7 與 T-0038 SEC-11 判為誤報的理由不完整 |
| serve-04、serve-05 | client 能讓某些中繼拿掉標記；標頭清單沒有涵蓋全部 | low | K9 範圍 |
| serve-06、serve-07、serve-08 | 同步 tool 卡住 event loop；introspection 偶發 500；Tool 請求沒有大小上限並保留最近 100 次 | low | 第一項由 async core 處理（ADR-0016）；K18 的前提寫得太窄 |
| serve-09（tui-11、chain-17c） | `/events` 失敗時回應帶著例外文字 | low | K8 範圍 |
| serve-12、tui-01 | token 前後有空白或換行時永遠 401；TUI client 的 `error` 欄位會含有它 | low | 後者實測；T-0054 處理 |
| core-02 | `OllamaChatModel(api_key="")` 會改用 `OPENAI_API_KEY` 並送到 Ollama 端點 | low | 實測；沒有票 |
| core-03、core-04 | 套件壞掉被說成沒裝；`openhands` 的提示不完整 | info 到 low | 沒有票 |
| ci-01、ci-02 | 發佈 job 同時有 OIDC 權限與未釘版的建置工具（`.github/workflows/release.yml:22-24`、`:34-40`）；可手動從任何 ref 發佈（`:6-15`），`pypi` environment 原本沒有保護 | low 到 medium | 使用者 2026-12-23 加上了 reviewer，已從 API 確認；管理者仍可略過；拆 job 沒有票 |
| ci-03、ci-05、ci-06、ci-07 | audit 不在 gate 裡、只檢查 3.12、`dspy-ai<3` 沒有作用、部分角色的工具清單沒有檢查 | low | 沒有票 |
| tui-02、tui-04、tui-05、tui-07、tui-08、tui-09、tui-12 | TUI 顯示不完整或過期的狀態、少數隱形字元、輪詢間隔沒有檢查 | low | 部分屬 epic 0005 |
| chain-05 | Discord 重連的計數只增不減（`_realtime.py:139-183`、`:314`） | low | 頁面已改正；程式沒有票。使用者回答之後，更正頁面時以假的 gateway 實測又發現：token 錯誤（`4004`）或沒開 intent（`4014`）時，每分鐘重試一次而不會停下，而 Discord 文件說 24 小時內 IDENTIFY 達到 1000 次會重設 token；第 1025 次斷線時，計算等待時間會溢位，bot 的連線工作就此結束 |
| chain-08、chain-09、chain-10、chain-14 | channel 頁的 `curl` 沒有 proxy 提醒；queue 沒有上限；INFO log 會寫出 Telegram token；MCP 頁沒說沒有保護 | low | OQ-011、W-11 相關 |
| chain-12、chain-16、chain-17a、chain-17b | 重用舊環境、警告的順序、`PYTHONPATH`、shell history | info 到 low | 文件 |
| core-05 | 舊指南隨 sdist 出貨，寫著別的套件名稱 | low | 已記錄（T-0036 C6） |
| proc-01 到 proc-06 | CI 自動修正的禁改清單沒列護欄本身、修正後只看一個審查軸、stage 7 沒有「未完成」規則等 | info 到 low | 流程規則，由使用者決定 |

## 誤報

| ID | 理由 |
|---|---|
| tui-10 | Windows 舊編碼下 TUI 本來就畫不出自己的標題，與 server 的字元無關 |
| serve-11 | 目前沒有缺陷，描述的是上游未來可能的改動 |
| core-06 | 只能造成例外，沒有找到通往執行的路 |

ci-07 對 reviewer 角色的部分也不成立：`tests/test_collaboration_workflow.py` 有檢查它的工具清單。


## 第二部分：發版 commit 本身

20 個候選（rc-01 到 rc-20），由另一位 reviewer 逐項判定。`cantus/` 只改了版本字串與一段 docstring，沒有新的程式路徑。

| ID | 內容 | 嚴重度 | 現況 |
|---|---|---|---|
| rc-01 | 紀錄裡有一處不必要的參照 | low 到 medium | 已移除；第一版只存在本機，沒有 push 過 |
| rc-02 | `h11` 記憶體的上限寫低了 | medium | 已修正，兩種量法都寫 |
| rc-03 | Python 3.10 條目漏了 `mlx` | low 到 medium | 已補（重新解析確認） |
| rc-04 | `h11` 的子項分不清停住與記憶體 | low | 已修正 |
| rc-05 | K7 條目沒說送錯 server 時要換自己的憑證 | low | 已修正，TUI 頁也補上 |
| rc-06 | `diskcache` 的 advisory 沒有揭露或理由 | info | 新安裝的是 5.6.4，OSV 沒有列出弱點；audit 裡的忽略應該已經過時，沒有票 |
| rc-07、rc-08、rc-09 | webhook 的建議、tunnel 的說法沒有實測、Discord 的部署建議 | low | 已修正 |
| rc-10 | CHANGELOG 建議 3.11 以上，安裝頁仍寫 3.10 以上 | low | 使用者同意後已補（安裝頁與 README，中英文） |
| rc-11、rc-13、rc-16、rc-17、rc-18 | 3.10 條目的範圍、OQ 的過時句子、README、`llms.txt`、T-0065 | low | 已修正 |
| rc-12 | OQ-026 沒寫 0.4.4 指南那句還提到可以隱藏警告 | low | 紀錄已補；使用者 2026-12-23 同意它不算 K9 的重開條件 |
| rc-14、rc-19 | 「effective」與 `factory.py` 模組 docstring 的舊說法 | low | 頁面已改；`cantus/` 的其他 docstring 不在使用者同意的範圍 |
| rc-15 | 合入到發佈之間，文件指向還不存在的版本 | low | 接受：連結與安裝會失敗，不會裝到別的東西；票寫了中途停下時的處置 |
| rc-20 | 零星措辭 | info 到 low | 大多已改 |

**修正之後的複審**（兩輪，各一位新的 reviewer）：第一輪找到 2 個 medium。一是 serve 頁暗示較大的測試也在 Linux 上做過；二是照 `llms.txt` 的寫法，匯入模組時會先啟動一個沒有認證的 server。兩個都已修正，後者另外在真的 server 上照著做過（沒帶 token 得到 `401`）。
第二輪沒有 low 以上的 finding。PR 開啟後，協調 session 另外派四位 agent 檢查 `da4fb88`，沒有找到阻擋發版的問題；文字更正在 `b5848a3`，再經過兩次 delta review，Discord 的文字另外複審一次。`a19091f` 補上 Discord 重連的已知問題，同樣經過複審。逐項紀錄在 `.proj.specs/0000-maintenance/reports/T-0064/stage6.md`。

## 沒有涵蓋的範圍

- 相依套件由 `supply-chain.yml` 稽核，只有 Python 3.12；這次另外用 OSV 查了幾個套件。
- 沒有實測：真實的 tunnel、第二台電腦、Windows、真的 DNS rebinding、chain-01 從瀏覽器送、pf 或 DNAT 轉送。
- `h11` 的細節不在這份報告裡。
