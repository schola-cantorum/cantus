# Security review：T-0045（認列 orjson 3.13.0 的 4 筆 advisory）

- 範圍：分支 `tickets/T-0045/orjson-advisories`，base `origin/main` `1145413`（= HEAD，審查當時變更尚未 commit）。shipped 的變更只有 `.github/workflows/supply-chain.yml`：在 `main` 與 `openhands` 兩個 matrix 項目加上靜態的 `acknowledged`／`acknowledged_for`，並改寫說明文字；稽核步驟的程式碼沒有改。
- 方法：專案 `security-review` skill。一個 `harness-reviewer` 列出所有候選（不套門檻），共 9 個；另一個獨立的 `harness-reviewer` 逐一做誤報過濾，並補了 2 項。兩者都沒有 shell；執行過的證據來自主 session（`reports/T-0045/step-local-run.txt`）。
- 信任邊界：GitHub Actions 的 `pull_request` 與 `schedule`；這個稽核要守的 supply chain；依賴綠燈做判斷的人；版本檢查這個控制本身。

## 結果

達到報告門檻（HIGH／MEDIUM 且信心 ≥ 0.8）的 finding：**0**。沒有找到注入、權限擴大或 fail-open 的路徑：matrix 值經由 `env:` 進入腳本，沒有內插進 `run:`；workflow 權限是 `contents: read`；套件不存在、`acknowledged_for` 為空、版本字串不同時，版本檢查都會讓 job 失敗。

| id | 位置 | 類別 | 候選嚴重度／信心 | 過濾結果 | 處置 |
|---|---|---|---|---|---|
| SEC-1 | `research.md`「version bound」一節 | 決策依據不完整 | medium／0.6 | 不是這次變更引入的漏洞（第三方套件）；缺口成立：`orjson<3.10.6` 可以避開兩個 heap overflow（-4404、-4406），研究沒有評估 | 已補：實測該限制在兩個 group 都解析到 3.10.5，寫進研究報告與票；是否另開票限制版本由使用者決定 |
| SEC-2 | 票、CHANGELOG | 風險沒有告知使用者 | medium／0.55 | 紀錄漏項成立（low，0.9）；T-0021 有對應的延後紀錄，這張票沒有 | 已補：票的 Comments 記下發版時要寫進 CHANGELOG 的 Security 段，以及要寫的內容 |
| SEC-3 | 版本檢查只看已安裝的版本 | 控制的限制 | low／0.5 | 既有機制的限制，這次沒有加重（low，0.7）：只有修正版落在上層套件的版本上限之外時，group 才會一直是綠的 | 已在兩段說明與票的「Revisit when」寫明這個情況要人工回頭看；自動警示另議 |
| SEC-4 | 規則說明；`--ignore-vuln` 的比對 | 說明不完整 | low／0.3 | 既有問題，T-0021 已接受（low，0.9）；比對規則的說明先前就不在檔案裡 | 已補：規則說明重新寫明 `--ignore-vuln` 依 id 與 alias 跨套件比對，`acknowledged_for` 只檢查一個套件的版本 |
| SEC-5 | 認列的單位是整個 group | 暴露說明可能過時 | low／0.4 | 強化（low，0.6）：新的相依路徑帶進同一個 orjson 版本也會被認列，但不會漏掉不同的 advisory | 已補：說明標上「As of 2026-12-11」與「the known paths」 |
| SEC-6 | 新增的「第二個套件」規則 | 可能把機制降級 | low／0.4 | 成立（low，0.65）：把「移到沒有版本檢查的共用清單」寫成選項 | 已修：改成擴充步驟來檢查多個套件，不移到共用清單 |
| SEC-7 | 研究報告的暴露分析 | 研究不完整 | low／0.4 | 成立（low，0.85）：沒有盤點 -4403 的 `loads` 呼叫點；說明沒寫「跨請求」 | 已補：研究報告列為未判定；workflow 說明寫出跨請求的特性 |
| SEC-8 | `openhands` 說明裡的 LiteLLM proxy | 沒有依據的說法 | low／0.35 | 成立（low，0.8） | 已補依據：研究報告記下這是讀 litellm wheel 得到的，以及 litellm 只在 `proxy` extra 宣告 orjson |
| SEC-9 | 「兩個 group 一起刪」的指示 | 維運指示不精確 | low／0.25 | 成立（low，0.75），fail-closed | 已修 |
| FP-1 | CI 的 pip-audit 沒有釘版本 | 既有 | — | 既有、已有紀錄（low，0.6） | 本機驗證的 pip-audit 版本（2.10.1）已記在 `step-local-run.txt` |
| FP-2 | 稽核步驟整段 | 注入與繞過 | — | 誤報（0.9）：只新增靜態值與說明 | 不改 |

## 使用者需要知道的殘留風險

- 這張票讓稽核轉綠，**沒有降低任何使用者的風險**：裝了 `dspy`、`langchain`（搭配 `all`）或 `openhands` 的環境仍然有 `orjson` 3.13.0 與 4 筆沒有修正版的 advisory。不裝 extra，以及單獨裝 `serve`、`tui`、`mcp`、`huggingface` 或 provider extra 的解析結果裡沒有 `orjson`（其他組合沒有解析）。
- 把 `orjson` 限制在 3.10.6 以下可以避開其中兩個 heap overflow，但要改相依宣告、會改變使用者裝到的版本，而且引用的文章不建議降版。這張票沒有做，由使用者決定是否另開票。
- 修正版若以上層套件裝不到的版本發布（例如 4.x 而 lmnr 要求 `<4`），該 group 會維持綠燈，要靠人工回頭看。

## 沒有涵蓋的範圍

- 兩個 reviewer 都沒有執行任何東西。完整的兩個 group 沒有在本機安裝；真實介面是 PR 上的 workflow 執行結果。
- pip-audit 對 alias 的比對行為沒有用含 alias 的資料實測。
- 觸發兩個 heap overflow 需要的資料形狀沒有概念驗證；-4403 的 `loads` 呼叫點沒有完整盤點。
- 這份報告之後對 workflow 說明文字的修正由下一次複審檢查。
