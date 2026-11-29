# Stage 7 安全審查：T-0029（install smoke 驗證安裝好的 wheel）

- 日期：2026-11-29
- 分支：`tickets/T-0029/install-smoke-installed-package`
- Base：`main` = merge-base = `6fbda1c`；HEAD `176fa56`
- Worktree：主要 checkout（沒有 linked worktree）
- 審查方法：`.claude/skills/security-review/SKILL.md`，方法論見 `references/upstream-security-review.md`

## 範圍

所有變更都已 commit（`fe0410d`、`8d5c93d`、`176fa56`），沒有未 commit 的修改，也沒有 untracked 檔案。

| 檔案 | 變更 |
|---|---|
| `scripts/smoke_install.sh` | 重寫成三個 OS 共用的唯一 smoke：<br>- 在暫存資料夾建 venv；<br>- local 模式先把 git 追蹤的檔案複製到暫存資料夾，再用 `uv build`（先 sdist、再從 sdist 建 wheel）；<br>- import 檢查一律加 `python -I`，並正向斷言 cantus 來自 venv 的 site-packages；<br>- 新增檔案完整性檢查與負向檢查；<br>- PyPI 模式的 `VERSION` 參數先用 regex 驗證 |
| `.github/workflows/cross-platform-install.yml` | 三個 OS 都以 `shell: bash` 跑上面的 script；透過 `env:` 傳入 setup-python 的直譯器路徑；PR 觸發條件加入 `MANIFEST.in`；權限維持 `contents: read` |
| `.gitattributes` | 新增，只有 `*.sh text eol=lf` 一條規則 |
| `.proj.tickets/0000-maintenance/T-0029-install-smoke-installed-package.md` | 票本身。依方法論，Markdown 文件不審 |

沒有改到 `cantus/`、`tests/`、`pyproject.toml`、`release.yml` 或其他 workflow。

信任邊界：
1. GitHub Actions runner 執行 PR 的 workflow 與 script，token 是 `contents: read`；fork 的 PR 拿不到 secrets。
2. 學生或貢獻者在自己的電腦上執行 script。
3. PyPI 模式下，PyPI 是套件來源。
4. checkout 的檔案是建置的輸入。

## 審查過程

1. **候選審查**：兩位 `harness-reviewer` 各自在 fresh context 中，從不同角度審同一份 diff：
   - `ci-supply-chain`：workflow、token、運算式、快取、`.gitattributes`，以及 release gate 會不會被騙過；
   - `script-local-execution`：注入、暫存目錄、script 信任的環境變數、Step 8 在 checkout 中執行的程式碼、PyPI 名稱信任。

   兩位依 skill 規定，所有疑似缺陷都要回報，不套用門檻。
2. **假陽性過濾**：每個候選都另外交給一位獨立的 `harness-reviewer`（fresh context）判定，共 13 位。
3. reviewer 沒有 shell，Git 範圍由 parent 擷取（`git diff main...HEAD`、`git log`、`git status`）。這次是由 workflow 依序派出 15 個 agent，沒有任何 agent 失敗。

## 結論

**沒有可回報的 finding。** 13 個候選全部 LOW；獨立過濾後全部判為 false positive，嚴重度 none，信心 0.85–0.93。

候選審查對這次變更差異的結論，parent 已逐點對照程式碼確認：

- **惡意 PR 沒有多出任何能力。** 舊 workflow 本來就在 PR 的 checkout 上跑 setuptools build（PR 控制的建置程式碼），也在 repo 根目錄 import checkout 裡的 `cantus/`，PR 也本來就能改 workflow 本身。
- **權限與 secrets 都沒有新增。** token 仍是 `contents: read`，沒有新增 action，也沒有 `secrets.` 參照。
- **沒有 expression injection。** `${{ steps.python.outputs.python-path }}` 是經由 `env:` 傳入，不在 `run:` 裡，而且值來自 setup-python，不是攻擊者能控制的輸入。
- **`VERSION` 進不了指令。** 它先用有錨點的 regex 驗證，才會組成 requirement 字串；stage 8 前的本機示範中，五個不合法的參數都以 exit 2 結束。
- **build 的暴露面變小了。** 改成在暫存資料夾的副本裡 build，副本沒有 `.git/config`，比在 checkout 裡 build 更不會碰到 checkout 保存的 token。
- **`.gitattributes` 不影響 release 產物。** 它只作用於 `*.sh`；`scripts/` 在 `MANIFEST.in` 裡被 prune，不會進 sdist 或 wheel。所有追蹤中的 `.sh` 在 index 裡本來就是 LF。
- **uv cache 沒有投毒路徑。** GitHub Actions cache 依 ref 隔離，PR 寫入的 cache 讀不到 main 或 tag；`release.yml` 也不使用 uv。

這份報告只涵蓋上述 diff，不代表整個專案是安全的。

## 候選的處置

| ID | 嚴重度／信心 | 內容 | 獨立過濾的判定 |
|---|---|---|---|
| ci-supply-chain-1 | LOW／0.4 | workflow 的 step id 若被改名，`SMOKE_PYTHON` 會變成空值，script 改用 uv 自己找到的直譯器，smoke 仍是綠燈 | FP（0.85）。目前的 HEAD 一定有值；沒有攻擊者，屬於 hardening。Step 0 會在 log 印出版本與 `base_prefix` |
| ci-supply-chain-2 | LOW／0.3 | 完整性檢查只比對檔名，不比對內容，但訊息寫成「files match」 | FP（0.85）。能換掉內容的人本來就能改原始碼；這是用詞精確度問題，不是安全問題（見下方「非安全面的備註」） |
| ci-supply-chain-3 | LOW／0.4 | PR 觸發條件沒有涵蓋 `.gitattributes`、`setup.py`、`cantus/**` | FP（0.88）。`cantus/**` 是使用者決定不加；push 到 main 時一定會跑 |
| ci-supply-chain-4 | LOW／0.2 | log 會印出主機的絕對路徑（本機執行時含使用者名稱） | FP（0.92）。只輸出到使用者自己的終端機；CI 上是 runner 路徑 |
| ci-supply-chain-5 | LOW／0.3（既有） | PyPI 模式沒有固定 index | FP（0.88）。既有行為；index 設定屬於使用者自己的信任範圍 |
| ci-supply-chain-6 | LOW／0.6（既有） | checkout 沒有設 `persist-credentials: false` | FP（0.85）。既有，由 SEC-T0020-3 的票處理；這次改在副本裡 build，暴露反而略為減少 |
| ci-supply-chain-7 | LOW／0.5（既有） | action 用 tag 固定，沒有用 commit SHA | FP（0.93）。既有，這次沒有新增 action |
| script-local-execution-1 | LOW／0.4 | Step 8 不帶 `-I` 在 checkout 根目錄執行，會跑到 checkout 裡的程式碼，並清掉使用者設的 `PYTHONSAFEPATH` | FP（0.85）。執行的就是使用者自己的 checkout，使用者本來就在跑這個 repo 的 script，沒有跨越信任邊界 |
| script-local-execution-2 | LOW／0.15 | `tar --null -T -` 遇到以 `-` 開頭的追蹤檔名時，可能被當成選項 | FP（0.9）。能放進這種檔名的人就是 repo 或 PR 的作者，本來就能改 script，也能經由 build backend 執行程式碼。另外，reviewer 依記憶認為 GNU tar 1.29 起 `--null` 隱含 `--verbatim-files-from`，名稱會照字面處理；這點沒有實測 |
| script-local-execution-3 | LOW／0.3（既有） | PyPI 模式與建置依賴信任 uv 從設定和環境找到的 index | FP（0.85）。同 ci-supply-chain-5 |
| script-local-execution-4 | LOW／0.15 | `TMPDIR` 是相對路徑時，Step 8 在 `cd` 之後會用 checkout 為基準去解析直譯器路徑 | FP（0.93）。只會讓 script 失敗，不會放行；`TMPDIR` 是使用者自己的環境 |
| script-local-execution-5 | LOW／0.15 | `REPO` 由呼叫路徑推導，沒有解析 symlink | FP（0.9）。只會讓 script 失敗或測錯資料夾，不會造成安全影響 |
| script-local-execution-6 | LOW／0.15 | 暫存路徑含空白或特殊字元時，`wheel 路徑[extras]` 的解析結果不明確 | FP（0.93）。可攜性問題，由 stage 8 的 Windows job 驗證 |

## 非安全面的備註（交給使用者決定，不屬於 stage 7 finding）

- ci-supply-chain-2：Step 7 的 `ok: N files match the tracked sources` 與 workflow 註解，實際上只證明檔名清單一致，沒有比對檔案內容。可以把用詞改成「file names match」，或改成比對 sha256。
- ci-supply-chain-1：可以在 `CI=true` 時要求 `SMOKE_PYTHON` 不可為空，或在 Step 0 斷言預期的 Python 版本，讓 release gate 的證據更嚴謹。
- script-local-execution-4：可以先把 `TMPDIR` 轉成絕對路徑。
- ci-supply-chain-3：可以把 `.gitattributes` 加進 `pull_request.paths`，讓改到它的 PR 在合入前就跑 Windows smoke。

## 沒有涵蓋的範圍

- 沒有實際執行任何攻擊重現，全部依程式碼推理。只有 `VERSION` 參數的驗證有 parent 在本機實際執行的示範（`.scratch/T-0029/evidence/guard-failures.txt`，本機檔案）。
- 依方法論排除：依賴套件掃描（另有 `supply-chain.yml`）、可用性與 DoS、log 偽造、低嚴重度的 hardening 建議。
- setup-uv v8.1.0 的 cache 預設值是候選 reviewer 依記憶判斷，沒有讀上游原始碼確認。不過 cache 依 ref 隔離，結論不受影響。
- 三個 OS 的實際執行結果（包括 Windows 上的路徑轉換）屬於 stage 8，這份報告沒有涵蓋。
