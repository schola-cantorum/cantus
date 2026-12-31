# Security review：T-0036（安裝提示改用 `cantus-agent`，CLI 不需要 serve extra 也能執行）

- 範圍：分支 `tickets/T-0036/install-hints-cantus-agent`，base `main` `3ac4c51`（= merge-base），審查快照 HEAD `8b2717c`（5 個 commit，工作樹乾淨）。Git 範圍由主 session 擷取成 diff（2259 行）交給 reviewer，並說明 checkout 路徑。stage 6 之後的修正（`8109f07`、`866f9ce`）另有 delta review，含 Security 軸，記在 `reports/T-0036/stage6.md`。
- 方法：專案 `security-review` skill。一個 `harness-reviewer` 依 upstream 方法論列出所有候選（不套用嚴重度與信心門檻），共 6 個；另一個獨立的 `harness-reviewer` 逐一做誤報過濾，並自行檢查候選以外的路徑。兩者都沒有 shell，以下判定都是讀程式碼的推論；實際執行過的只有 stage 8（`reports/T-0036/stage8/`）。
- 信任邊界：學生把錯誤訊息與文件裡的指令貼進 shell（裝到別的套件、shell metacharacter、裝到另一個環境）；CLI 使用者的環境與參數；`--registry-import`、`--channels` 指定的模組（設計上就會執行程式碼）；server 的 auth 設定（字串轉 enum 不能讓 auth 變鬆）。
- 本次變更的攻擊面：私有 helper `cantus/_install_hint.py`；17 處提示改用它；`cantus/cli.py` 模組層不再 import `pydantic_settings` 與 `cantus.config`，`_cmd_serve` 先探測 `uvicorn`、`fastapi`、`pydantic_settings`；`--auth-mode` 改為字串再以 `AuthMode(value)` 轉換；tui 子命令的 help formatter；docstring、註解與文件頁。

## 結果

達到報告門檻（HIGH／MEDIUM 且信心 ≥ 0.8）的 finding：**0**。誤報過濾的結論是這次變更在安全上是淨改善：舊提示叫使用者安裝 PyPI 上另一個專案 `cantus`，現在全部指向本專案的 `cantus-agent`。

| id | 位置（審查快照） | 類別 | 候選嚴重度／信心 | 過濾結果 | 處置 |
|---|---|---|---|---|---|
| C1 | `docs/quickstart-desktop.md:71, 138`、`docs/site/protocols/adapters.md:10-11, 164-169`（含鏡像）未加引號的 `pip install cantus-agent[...]` | 裝到錯的套件（shell glob） | low／0.25 | 既有，非本 diff 引入（low，0.05）。過濾者補充：zsh 在有相符檔案時一樣會展開；專案資料夾剛好叫 `cantus-agents` 時，`[serve]` 會被展開成另一個 PyPI 名稱 | 移到 D30 的 `0000-maintenance` 票（清單已補上這幾處） |
| C2 | `cantus/_install_hint.py:22-23` 一行放兩個指令加括號 | 可複製指令的 shell 語法 | low／0.2 | 誤報（low，0.05）：整行貼上時 bash、zsh、PowerShell 都是語法錯誤，什麼都不執行；cmd.exe 下 pip 會在解析需求時因 `(in` 中止（推論，未在 Windows 執行） | 不改 |
| C3 | 同上，裝到哪個環境取決於 PATH／`VIRTUAL_ENV`，未鎖版本 | 安裝到錯的環境 | low／0.15 | 誤報（low，0.05）：D26 的設計取捨，舊提示同樣如此；PATH 屬可信環境 | 不改；stage 8 實測 uv venv 與 `python -m venv` 兩種環境，照提示安裝後都成功，ticket build 仍在 |
| C4 | `cantus/cli.py` 的探測把任何 `ImportError` 都說成沒裝 | 錯誤遮蔽 | low／0.15 | 不是安全問題（low，0.05） | 已修（`8109f07`、`866f9ce`，stage 6 的 J-3）：只有被探測的模組本身不存在才印提示，`cantus serve` 與 `cantus tui` 都一樣 |
| C5 | `install_command(extra)` 不驗證 `extra` | 防禦強化 | low／0.1 | 強化項（low，0.02）：所有呼叫點都是常數或 `_EXTRAS_HINT` 的固定值，輸出只是錯誤訊息 | 不改 |
| C6 | 歷史頁、`docs/migrations/`、`pyproject.toml` 註解裡的 `pip install cantus[...]` | 裝到錯的套件 | low–medium（既有）／本 diff 0 | 既有，D30 決定歷史頁保留 | 不改；列為 chain analysis 的輸入 |

候選以外的檢查（誤報過濾的 reviewer）：`--auth-mode` 的 choices 與 enum 值完全一致，`AuthMode(x)` 對無效值丟 `ValueError`，不會降級成 `none`，CLI > env > 預設值的優先順序不變；搬進函式內的 `SettingsError` 處理，例外集合與 base 相同，且都在探測通過之後才執行；探測的模組名稱是常數；印出的指令在 bash、zsh、PowerShell、cmd.exe 都沒有注入字元；`_KeepCommandsWhole` 只影響排版。都沒有找到弱點。

stage 6 之後的兩個修正 commit 各有一次 delta review（含 Security 軸），都沒有找到可被利用的缺陷；`_cmd_serve` 重新丟出例外的路徑在讀取設定與 token 之前，traceback 不含機密。

## 給 epic 收尾 chain analysis 的輸入

- C6：歷史頁（`docs/protocols/adapters-batch2.md`、`adapters-batch3.md`，從 `docs/README.md:37` 連過去）與舊的 migration guide 仍叫讀者安裝 PyPI 上另一個專案 `cantus`。
- C1：未加引號的 `cantus-agent[...]` 在有相符檔名的目錄會被 shell 展開成別的名稱；交給 `0000-maintenance` 票修。

## 沒有涵蓋的範圍

- 沒有在 Windows（cmd.exe、PowerShell）執行；C2 的判斷是推論。
- 沒有做相依套件掃描（這張票沒有改相依），也沒有審查 DoS 或 rate limiting。
- `tests/` 依方法論排除，只確認邊界。
- 這份報告不代表整個專案是安全的。
