# Security review：T-0093（發佈前檢查版本與 tag）

- 範圍：分支 `tickets/T-0093/release-checks-version`，HEAD `6c8a095`，base `origin/main` `816ff15`：`release.yml` 新增 job `version`，以及實際執行該步驟的測試。
  之後 `release.yml` 還改過一次（`9803b04`）：註解寫明舊 tag 與舊 branch 沒有檢查，print 加上 `flush=True`，錯誤訊息用 `!r` 寫出版本。判斷條件沒有變。
- 方法：專案 `security-review` skill。一個 `harness-reviewer` 列候選，另一個獨立的 `harness-reviewer` 逐項過濾；兩者只讀檔案。C3 由主 session 查證 `actions/checkout` v6 的原始碼。
- 信任邊界：能推 tag 或 branch 的人；`pypi` environment 的人工核准；發佈用的 OIDC token；從 PyPI 安裝 cantus 的使用者。

## 結果

由這次變更引入、達到報告門檻（HIGH／MEDIUM 且信心 ≥ 0.8）的 finding：**0**。沒有找到能讓檢查誤放行的版本、tag 或 branch 名稱。

| id | 內容 | 過濾後嚴重度／信心 | 新舊 | 處置 |
|---|---|---|---|---|
| C1 | 從這張票之前的 tag 或 branch 執行時，用的是沒有檢查的舊 workflow | LOW／0.9 | 行為舊，註解新 | 註解與票已寫明；把 `pypi` environment 限定為 tag `v*` 可擋舊 branch，擋不了舊 tag，由使用者決定 |
| C2 | 只比對名稱，不確認 tag 指向的 commit 在 `main` 上或審查過 | LOW／0.95 | 舊 | 接受：需要寫入權限，之後還有 ADR-0013 的人工檢查與核准 |
| C3 | tag 在兩個 job 之間被移動 | 不成立／0.9 | 無 | 駁回：`checkout` v6（`d23441a`，`git-source-provider.ts:198-226`）抓取後會比對 commit，不符就停止 |
| C4 | `build`、`twine`、`pip`、build backend 與發佈 action 都沒有釘版，而且在有 `id-token` 的 job 裡執行 | MEDIUM／事實 0.95、可利用 0.4 | 舊 | 不在這張票，0.7.1 起已知，仍沒有票 |
| C5 | 新 job 的 action 用可移動的 tag | LOW／0.9 | 新 job、舊做法 | 接受：同樣的 action 在 `publish` 有更高的權限 |
| C6 | 版本字串裡的 `##[…]` 可能被 runner 解讀 | 資訊／0.8 | 新 | 不修：換行會跳脫；能改版本的人也能改 workflow |
| C7 | 檢查的是原始碼的版本，不是 `dist/*` | 不成立／0.85 | 無 | 駁回：版本是靜態的，改成 dynamic 時檢查會停下 |
| C8 | 管理者可以略過 `pypi` 的核准 | LOW／0.85 | 舊 | 0.7.1 的報告已列出，由使用者決定 |
| C9 | `testpypi` 沒有保護 | LOW／0.9 | 舊 | 接受：PyPI 的 publisher 綁定 `pypi` environment |
| C10 | 測試沒有固定 `shell`、`defaults` 與 `env` | LOW／0.85 | 新 | 已修，並有變異 |

## 沒有涵蓋

- GitHub 的即時設定、PyPI 的設定、runner 的原始碼。2026-12-29 經使用者同意，在 GitHub 上實際執行過一次：run 52480328540（在 `9ec04de`，一個 branch，目標是 `pypi`），`version` 擋下，`publish` 沒有執行。加上這個檢查之後，真正的發佈路徑（tag 與 `pypi` 的核准）還沒有執行過。〔2026-12-30 由 T-0099 更正；原文說還沒有在 GitHub 上執行過。〕
