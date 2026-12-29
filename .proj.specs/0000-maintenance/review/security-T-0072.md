# Security review：T-0072 第一輪（CI 的 Python 版本、每週執行、稽核、`h11` 下限）

- 範圍：分支 `tickets/T-0072/python-versions-in-ci`，HEAD `e45fb45`，base `origin/main` `7246102`。包含六個 workflow、`pyproject.toml` 的 `serve` extra、執行 workflow 步驟的測試，以及 `reports/T-0072/` 的兩支腳本。
- 方法：專案 `security-review` skill。一個 `harness-reviewer` 列出所有候選（不套門檻），另一個獨立的 `harness-reviewer` 逐項過濾。兩者都沒有 shell，只讀程式碼。
- 信任邊界：fork 的 PR 在 CI 執行自己的程式（ADR-0003：沒有 privileged trigger、沒有 secret、不留憑證、`contents: read`）；從 PyPI 安裝、沒有鎖版的套件；`release.yml` 以 OIDC 發佈；安裝 `cantus-agent[serve]` 的使用者。

## 結果

達到報告門檻（HIGH／MEDIUM 且信心 ≥ 0.8）、由這次變更引入的 finding：**0**。

| id | 位置 | 內容 | 過濾後嚴重度／信心 | 新舊 | 處置 |
|---|---|---|---|---|---|
| C1 | `tests/test_guardrail_config.py` | 舊 guard 用 `pip-audit` 找稽核步驟，指令改成 `-m pip_audit` 後就認不出；job 層級的 `continue-on-error` 運算式也會通過 | LOW／0.9 | 部分新 | 已修，並有變異證明 |
| N1 | 同上 | 沒有測試看守稽核的 `if:` 與結尾的 `exit "$audit_rc"` | LOW／0.85 | 舊 | 已修：測試實際執行該步驟，有發現或認列過期時必須失敗 |
| C2 | `supply-chain.yml` | 除了 `mlx`，空的環境仍可能顯示綠燈 | LOW／0.85 | 舊，這次縮小 | 已修：每一組指定一個預期套件 |
| C3 | `test.yml` | 只在 3.15 失敗的安全測試不會擋 workflow | INFO／0.95 | 新，使用者決定 | 接受；3.15 不會被宣告支援 |
| C4 | `supply-chain.yml` | `python -m` 會把 checkout 的根目錄放進 `sys.path` | INFO／0.9 | 部分新 | 已修：以 `-I` 執行。能放檔案的人原本就能改 workflow，沒有跨越邊界 |
| C5 | `supply-chain.yml` | `pip-audit` 與被稽核的套件在同一個環境，後裝的 `pip-audit` 也可能改動共用相依的版本 | LOW／0.85 | 舊 | 不改，記錄在此 |
| C6 | `supply-chain.yml` | 兩個 `main` 共用認列清單 | 不成立／0.9 | 新 | 駁回：每個 job 各自比對版本，不符就失敗 |
| C7 | `pyproject.toml` | 不升級的環境、`--no-deps`，以及沒有下限的 extra（providers、`mcp`、`openhands`）仍可能留著舊的 `h11` | LOW／0.85 | 舊，這次改善 | 接受：`tui` 經 `httpcore` 已有下限；cantus 只有 `serve` 用 `h11` 對外提供服務 |
| C8 | `release.yml` | `id-token: write` 給整個 job，建置工具與發佈 action 沒有釘版 | MEDIUM／事實 0.95、可利用 0.4 | 舊 | 不在這張票；0.7.1 的 gate 已知，仍沒有票，回報給協調 session |
| C9 | `supply-chain.yml` | 稽核不含已宣告的 3.10、3.11 | 3.10 為 LOW 到 MEDIUM／0.85，其餘 LOW | 舊 | 0.7.1 與 0.7.2 的 CHANGELOG 已揭露 3.10；v0.8.0 起最低版本是 3.12 |
| N2 | `supply-chain.yml` | 共用清單的 `PYSEC-2026-2447`（diskcache 5.6.3）可能已不需要：3.13 現在解析到 5.6.4 | LOW／0.6 | 舊 | 不在這張票，回報 |
| N3 | guard 測試 | 看不到 composite action 或 reusable workflow 裡的 checkout | INFO／0.6 | 舊 | 目前沒有這種用法 |
| N4 | `supply-chain.yml` | `main` 只在 Linux 稽核，不含 Windows 與 macOS 專屬的相依 | INFO／0.8 | 舊 | 記錄在此 |

**第一次 CI 之後的改動**（macOS 記憶體 job 改用 uv 安裝 Python，`c983671` 之後）由另一個獨立的 `harness-reviewer` 審查：沒有 HIGH 或 MEDIUM。

| id | 位置 | 內容 | 嚴重度／信心 | 處置 |
|---|---|---|---|---|
| U1 | `test.yml` 的 `memory` | `setup-uv` 的 tag 理論上可移動，也沒有測試看守 | LOW／高 | 與另外兩個 workflow 用同一版，新增測試要求所有 workflow 都是同一個完整版號；沒有改用 commit SHA，與其他 action 一致 |
| U2 | 同上 | `setup-uv` 預設可能寫入 cache，供其他 workflow 還原 | LOW／中 | 這個 job 設 `enable-cache: false`；另外兩個 workflow 是舊的，不在這張票 |

多出來的信任對象是 uv 與它下載的 Python（python-build-standalone）。這個 job 只有唯讀 token，沒有 secret；matrix 值經 `env` 傳入。

**第二輪**（`879b4a5..4b06236`：宣告 3.13、路徑篩選加一個檔案、安裝頁改為 `uv venv --python 3.13`）由一個新的 `harness-reviewer` 列候選：沒有 HIGH 或 MEDIUM，所以沒有再做誤報過濾。

| id | 位置 | 內容 | 嚴重度／信心 | 處置 |
|---|---|---|---|---|
| R1 | 安裝頁 | `uv venv --python 3.13` 會沿用電腦上已有的舊 3.13.x，可能缺安全修正；`uv` 下載的 Python 也不會自動更新 | LOW／中 | 接受：以前不寫版本時也一樣，頁面不加更新步驟 |
| R2 | `test.yml` 的 `memory` | `enable-cache: false` 的註解像在描述現況，也沒有測試看守 | LOW／中 | 註解已改成說明目的；不加測試 |

照頁面操作的讀者，若電腦上沒有 3.13，會多信任 `uv` 下載的 Python（python-build-standalone）。頁面原本就要求安裝 `uv`。

## 查過、沒有攻擊路徑

- **`schedule` 與 `workflow_dispatch`**：排程只跑預設 branch，手動啟動需要寫入權限；token 仍是 `contents: read`，沒有 secret，也沒有設定 cache。
- **運算式注入**：matrix 的值都是檔案內的常數，新增的值經 `env` 進入腳本。
- **`persist-credentials: false`**：發佈走 OIDC，建置不需要 Git 憑證；`docs.yml` 只在本機做 `git diff`。

## 沒有涵蓋

- 第三方 action 的原始碼、GitHub 的 environment 與權限設定、各 extra 實際解析到的 `h11`。
- 審查時還沒有 CI 執行結果；YAML anchor 與稽核輸出由 PR 的第一次 CI 確認。
