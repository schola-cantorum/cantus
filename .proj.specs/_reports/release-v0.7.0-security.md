# Release 安全審查：cantus v0.7.0（ADR-0013 gate 1）

- 日期：2026-11-29
- 範圍：`v0.6.0`（`f0804a4`）到發版 commit，分兩段審查，合起來涵蓋完整的 diff：
  - **第一部分** `v0.6.0..0427e97`：所有要發佈的程式碼（42 個 commit，826 個檔案；程式碼、workflow、script 與 `pyproject.toml` 共 53 個檔案，+2887／-641）。
  - **第二部分** `0427e97..6dafae0`：發版 commit 本身（T-0030：版本號、CHANGELOG、README／notebook／`llms.txt` 錨點、遷移指南、`errors.md`、OQ-020）。之後在 T-0030 branch 上只再改了 CHANGELOG 的兩條揭露文字（本報告的處置）與兩份 gate 報告，沒有其他變更。
- Branch：`tickets/T-0030/release-v0-7-0`；審查用的唯讀 detached worktree 分別停在 `0427e97` 與 `6dafae0`。
- 方法：`.claude/skills/security-review/SKILL.md` 與 `references/upstream-security-review.md`。每個候選由一位獨立的 `harness-reviewer` 做假陽性過濾（fresh context）。reviewer 沒有 shell，Git 範圍由 parent 擷取。

## 結論

**沒有阻擋發版的 finding。** 第一部分 19 個 LOW 候選中，有 2 個候選（serve-01 與 cross-ticket-2）指向同一個真問題，其餘 17 個為誤報；第二部分 10 個候選中有 2 項為真（都是 CHANGELOG 揭露不完整），已修正。使用者 2026-11-29 決定帶著第一部分那一項發佈 v0.7.0，記為 OQ-020，並寫進 CHANGELOG 的 🔒 段。

| 部分 | 候選 | 為真 | 處置 |
|---|---|---|---|
| 第一部分（5 個角度） | 19 | 2 個候選，同一個問題（serve-01 = cross-ticket-2） | 帶著發佈：OQ-020、CHANGELOG |
| 第二部分（發版 commit） | 10 | 2（rc-1、rc-3） | CHANGELOG 兩條揭露補齊 |

這份報告只涵蓋上述 diff，不代表整個專案是安全的。

## 審查過程

1. **第一部分**（workflow `wf_d0d6c1ff-072`，24 個 agent，全部完成）：五位候選 reviewer 各審一個角度，每個候選再交給一位獨立 reviewer 過濾。五個角度如下：
   - serve 與 TUI；
   - core、protocols、registry、grammar；
   - adapters；
   - CI、script 與供應鏈；
   - 跨票的 chain：對照各票的 stage 7 報告、`chain-analysis.md` 與 `OPEN-QUESTIONS.md`，找票與票之間的缺口。

   manifest 列出審查前已知且已接受的項目，這些不重報，除非這次 release 讓它們變得更嚴重：C2、OQ-018、OQ-019、SEC-T0020-3（`persist-credentials`），以及 action 用 tag 固定。
2. **第二部分**（workflow `wf_f763a963-814`，11 個 agent，全部完成）：一位候選 reviewer 審發版 commit 的 diff，重點是對外說法有沒有低估或誤述已知風險；每個候選再交給一位獨立 reviewer 過濾。

## 確認為真的項目

### serve-01 / cross-ticket-2：HTTP client 控制的引數 key 會以 Textual markup 進入 TUI Inspector（LOW，v0.6.0 就已存在）

- **攻擊者前提**：能呼叫 `POST /tools/{name}` 或 `/skills/{name}`。預設 auth `none` 時，包括能連到 port 的人；依 C2 推論，也包括瀏覽器裡的網頁。另外需要 introspection 已啟用（預設），且營運者正在執行 `cantus tui`。
- **資料流**：
  1. `cantus/serve/app.py:245-264`：request body 原樣存成 `CallToolAction(args=body)`，成功與例外路徑都會存。
  2. `cantus/serve/introspection.py:372`：摘要寫成 `arg_keys={sorted(event.args)}`。
  3. `cantus/tui/widgets.py:50-56`、`:110-112`、`:252-253`：字串串接後直接交給 `Static.update`，整個 `cantus/tui/` 沒有任何 escape。
- **影響**：過濾 reviewer 讀了 Textual 8.2.7 的原始碼：以 `]` 開頭的 key（例如 `"]x[/]"`）會讓 markup 解析丟出 `MarkupError`；`"][@click=app.quit]x"` 會形成可點擊的 action。可能的結果是 TUI 結束、trace 顯示被偽造，或營運者點擊後執行 TUI action。server 本身不受影響，也不會洩漏秘密。「TUI 會在下一次輪詢時結束」是推論，沒有實際執行。
- **不是這次引入**：v0.6.0 已有相同形狀的 `CallSkillAction` 摘要與 Inspector；這次 release 只是改名，並加上同一個 handler 的 `/skills/{name}` alias。
- **處置**：使用者 2026-11-29 決定帶著發佈。記為 OQ-020，接手 SEC-T0013-1 建議、卻一直沒開的那張票；CHANGELOG 🔒 段列為已知、尚未修正的項目。修正會改到 `cantus/tui/` 的 runtime 行為，不能走輕量路徑，由下一個碰到 TUI 或 `cantus serve` 的 epic 處理。

### rc-1：CHANGELOG 的 OQ-020 條目低估風險（LOW）

- 原文只寫了 TUI 可能結束、trace 可能被偽造。漏掉的有三件事：一是可點擊的 action 注入（讀原始碼驗證）；二是那筆 run 留在 session 清單裡時，TUI 每次重啟都可能再結束（推論）；三是惡意 server 這條路：tool 名稱與說明同樣沒有跳脫，而 bearer 擋不住。
- **處置**：已改寫 CHANGELOG `[0.7.0]` 的 OQ-020 條目，三點都補上，並加上「`cantus tui` 只連到自己信任的 server」的緩解。

### rc-3：CHANGELOG 的 C2 條目沒有提到 DNS rebinding（LOW）

- C2 原文只寫了跨站請求會執行 tool。因為 server 也不檢查 `Host`，網頁還可能經由 DNS rebinding 讀到回應，包括 introspection 與 tool 的結果（推論，`chain-analysis.md` C2 有記錄）。
- **處置**：已在 C2 條目補上這一點（標為推論），並說明 bearer 保護 tool 與 introspection 路由，但不保護文件路由（OQ-018）。

## 判為誤報的候選

### 第一部分（17 項）

| ID | 嚴重度／信心 | 內容 | 過濾判定 |
|---|---|---|---|
| adapters-01 | LOW／0.35（既有） | MCP 錯誤訊息嵌入 `command_or_url`，URL 或指令裡的憑證可能進入 prompt | FP（0.8）：值由開發者自己設定 |
| adapters-02 | LOW／0.15（既有） | 遠端工具的 `validate_args` 讓模型提供的 `_pre_hook_value` 鍵原樣通過 | FP（0.85） |
| adapters-03 | LOW／0.15（既有） | 匯出到 smolagents 的工具帶著 `_cantus_tool` 屬性 | FP（0.85） |
| core-01 | LOW／0.3 | 用 `kind == "skill"` 做存取控制的 Registry 子類別會在 v0.7 靜默失效 | FP（0.75）：相容性與文件的落差，不是可利用的缺陷 |
| core-02 | LOW／0.2（既有） | 保留鍵 `_pre_hook_value` 決定呼叫慣例 | FP（0.8） |
| ci-scripts-1 | LOW／0.55 | 文件站的憑證 guard 只認 `sk-`、`ghp_`、`Bearer` 三種形狀 | FP（0.8）：hardening |
| ci-scripts-2 | LOW／0.4 | 憑證 guard 的範圍寫死為 `docs/site` | FP（0.88） |
| ci-scripts-3 | LOW／0.45（既有） | 家目錄 guard 抓不到 scratchpad 路徑裡編碼過的使用者名稱 | FP（0.85） |
| ci-scripts-4 | LOW／0.35（既有） | 共用的 `--ignore-vuln` 清單沒有群組範圍與過期檢查 | FP（0.85） |
| ci-scripts-5 | LOW／0.4（既有） | smoke 驗證的 wheel 不是 `release.yml` 上傳的那顆 | FP（0.85）：T-0029 已記錄這個限制 |
| ci-scripts-6 | LOW／0.25 | `codegraph_report.py` 的說明指示用 `npx -y` | FP（0.88） |
| ci-scripts-7 | LOW／0.15 | 家目錄 guard 以完整路徑豁免三支 sanitizer | FP（0.9） |
| ci-scripts-8 | LOW／0.2（既有） | pip-audit 沒有 `--strict`，無法稽核的套件會被略過 | FP（0.9） |
| cross-ticket-1 | LOW／0.6（既有） | `llms.txt:204` 仍示範沒有 auth 的 serve 與 tui | FP（0.8）：C2 的既有面向；T-0027 已記為不改 |
| cross-ticket-3 | LOW／0.7 | CHANGELOG 的 Security 段過時，也沒有揭露 C2、OQ-018、OQ-019 | 以安全缺陷而言是 FP（0.85）；作為文件正確性問題成立，已在 T-0030 stage 6 修正 |
| cross-ticket-4 | LOW／0.3 | 專案的 MCP 設定以 `npx -y` 抓第三方套件（T-0002） | FP（0.8） |
| cross-ticket-5 | LOW／0.3 | 憑證 guard 抓不到 T-0027 新教的 token 形狀 | FP（0.85） |

### 第二部分（8 項）

| ID | 嚴重度／信心 | 內容 | 過濾判定 |
|---|---|---|---|
| rc-2 | LOW／0.6 | C2 與 OQ-020 可串成一條鏈：預設設定下，網頁就能打掛 TUI | FP（0.7）：兩項都已揭露；修正後的 OQ-020 條目寫明 bearer 是緩解 |
| rc-4 | LOW／0.5 | OQ-017、OQ-019 放在「已知行為」，不在 Security 段 | FP（0.8） |
| rc-5 | MEDIUM／0.6 | `llms.txt` 給外部 LLM 的 serve 指引仍是 auth `none` | FP（0.75）：既有內容；可另開文件票 |
| rc-6 | LOW／0.5 | 根目錄 README 的 Serve Quickstart 以 auth `none` 啟動 | FP（0.8）：使用者在 T-0027 決定保留 |
| rc-7 | LOW／0.35 | notebook 從可移動的 git tag 安裝，repo 裡看不到 tag 保護設定 | FP（0.85）：只有具寫入權限的人能動 tag |
| rc-8 | LOW／0.4 | 合入後到 publish 前，`SECURITY.md` 已宣稱支援 0.7.x | FP（0.88）：T-0030 decision 3 已接受這段空窗 |
| rc-9 | LOW／0.7 | 發版 commit `6dafae0` 上沒有 gate 1、gate 2 報告 | FP（0.85）：報告會在合入前 commit 到這個 branch |
| rc-10 | LOW／0.3 | `AGENTS.md` 在 publish 前就宣稱 v0.7.0 已上 PyPI | FP（0.9）：同 rc-8 |

## 非安全面的建議（交給使用者決定）

- `llms.txt` 的 serve 段可以改成和 quickstart 一致的 bearer 寫法（rc-5、cross-ticket-1）。這是文件票，可以走輕量路徑。
- 為 `v*` tag 設定 GitHub 的 tag protection ruleset（rc-7）。這是 repo 設定，要你在 GitHub 上設定。
- 憑證 guard 的形狀與範圍（ci-scripts-1、ci-scripts-2、cross-ticket-5），以及 pip-audit 的 `--strict` 與群組範圍（ci-scripts-4、ci-scripts-8）。

## 沒有涵蓋的範圍

- 依方法論排除：依賴套件的漏洞掃描（由 `supply-chain.yml` 的 pip-audit 負責）、DoS 與資源用量、log spoofing、低嚴重度的 hardening 建議。
- 沒有實際執行任何攻擊重現，全部依程式碼推理。Textual 的行為是讀 8.2.7 原始碼推得；瀏覽器端的 C2 與 DNS rebinding 都是推論。
- PyPI 上實際發佈的檔案：`release.yml` 在 release 事件時會重新建置。
