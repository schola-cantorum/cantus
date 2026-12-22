# Security review：T-0047（認列 pillow 13.0.0 的 CVE-2026-137940）

- 範圍：分支 `tickets/T-0047/pillow-imagemath-advisory`，base `origin/main` `3ac4c51`（= HEAD，審查時變更尚未 commit）。shipped 的變更只有 `.github/workflows/supply-chain.yml`：`main` 與 `openhands` 各多認列一筆，稽核步驟改成每筆認列都帶著自己的套件與版本。
- 方法：專案 `security-review` skill。一個 `harness-reviewer` 列出所有候選（不套門檻），另一個獨立的 `harness-reviewer` 做誤報過濾，第三個審查修正的 diff。三者都沒有 shell；執行過的證據來自主 session（`reports/T-0047/step-local-run.txt`）。
- 信任邊界：GitHub Actions 的 `pull_request` 與 `schedule`；這個稽核要守的 supply chain；依賴綠燈做判斷的人；版本檢查這個控制本身。

## 結果

達到報告門檻（HIGH／MEDIUM 且信心 ≥ 0.8）的 finding：**0**。沒有新增外部輸入、action、相依套件或權限（仍是 `contents: read`）；matrix 值經由 `env:` 進入腳本。

| id | 位置 | 類別 | 過濾後嚴重度／信心 | 處置 |
|---|---|---|---|---|
| SEC-1 | 稽核步驟 | fail-open：只刪版本、漏刪 ID 時，該 ID 沒有任何版本檢查 | low／0.9，這次變更引入 | 已修：每筆改成 `<package>==<version>:<ID>` |
| SEC-2 | 稽核步驟 | ID 沒有綁定所屬套件 | low／0.8，既有 | 不改：規則說明已寫明，T-0021 已接受 |
| SEC-3 | 稽核步驟 | 多行的 `acknowledged_for` 會漏掉版本檢查 | low／0.7，這次變更引入 | 已修：欄位移除；多行的 `acknowledged` 只會少認列，結果是檢查失敗 |
| SEC-4 | `::error::` | workflow command injection | 誤報／0.1 | 不改：要控制內容得先讓惡意套件裝進環境，那時已能執行程式碼 |
| SEC-5 | `--ignore-vuln` | 依 alias 跨套件比對 | low／0.3，既有 | 不改：規則說明已寫明 |
| SEC-6 | pillow 的說明 | 沒寫 resolver 不選修正版時會維持綠燈 | info／0.5 | 已補在說明與票 |
| SEC-7 | 票的 zh-TW 段落 | 「風險到 13.1.0 為止」會誤導 | info／0.6 | 已修：寫明只有 CI 的認列到那時為止，已安裝的環境要自己升級 |
| SEC-8 | 票的 zh-TW 段落 | 沒寫掃描的限制 | info／0.7 | 已補 |
| SEC-9 | 說明與研究報告 | 當掉是 x86 的行為；影響範圍來自公告的評定 | info／0.5 | 已補 |
| SEC-10 | 研究報告 | `memory` 可能帶進 pillow | 不成立／0.1 | 不改：sentence-transformers 6.3.0 的 metadata 與解析結果都沒有 pillow |
| SEC-11 | 錯誤訊息 | 沒說要刪哪些認列 | info／0.9 | 已修：訊息會列出套件與版本 |
| SEC-12 | 驗證 | 沒有已提交的測試執行這個步驟 | info／0.9 | 記在票裡：加測試要先核准測試計畫 |
| SEC-13 | workflow | PR 自己的 workflow 決定檢查結果 | info，既有 | 不改：靠人工審查 workflow 的 diff 與每週排程 |
| F-1 | 修正後的稽核步驟 | `<沒安裝的套件>==none:<ID>` 永遠不會過時 | low／0.95（修正的審查發現） | 已修：版本必須以數字開頭，並實測 |

## 使用者需要知道的殘留風險

- 這張票讓稽核轉綠，**沒有降低任何使用者的風險**：裝了 `runtime`（含 `all`）、`huggingface` 或 `openhands` 的環境仍然有受影響的 `pillow`。
- 已知路徑只有使用者自己的程式用 `ImageMath` 對不可信的圖片做整數除法或取餘數。這是文字搜尋 Python 原始碼的結論；`torch`、`triton`、`bitsandbytes` 與 NVIDIA 相關套件沒有掃。
- 13.1.0 發布後，新安裝會自動裝到修正版，已安裝的環境不會。是否替 extras 加上版本下限由使用者決定。

## 沒有涵蓋的範圍

- reviewer 沒有執行任何東西，也沒有查證公告內容；公告資料來自主 session 的研究。
- Colab 預裝的 pillow 版本沒有查；公告的攻擊範例沒有執行。
- Linux 上只有 PR 的 workflow 會執行這個步驟，而且只跑正常情況。
