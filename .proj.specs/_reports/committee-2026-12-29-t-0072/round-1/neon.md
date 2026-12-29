### A. FastAPI 0.170 在 `GET` 路由回應 `HEAD`

- **已查核**：`tests/legacy/test_alias_routes.py:247-258` 與 `:413-429` 僅因 `client.head("/skills")`（`:251`、`:423`）預期 `405` 而失敗，其餘 `GET`/`OPTIONS`/`POST` 仍測試 `405` 路徑；`cantus/serve/_aliases.py:105-112` 顯示 `RequestGuard` 包在路由與 middleware 之前、`AliasNotice` 包在最外層；`add_alias_route`（`:134-147`）將同一組 `dependencies` 交給 FastAPI 並登錄路由至 `AliasState`。`pyproject.toml:120` 宣告 `fastapi>=0.115,<1`。`T-0072-TEST-PLAN.md:11-12` 實測 0.170.1 下 `HEAD` 與 `GET` 同狀態、無 body 且未繞過驗證與 guard；`:101` 確認文件未承諾 `HEAD` 回 `405`。
- **結論**：**A1**。讓測試接受 `405`（舊版 FastAPI）或與 `GET` 相同的狀態碼且空 body（新版），同時驗證棄用標頭、首次 warning log、權限驗證與 `RequestGuard` 不被繞過。A2 會卡死安全更新且與既有範圍策略衝突；A3 改動 `cantus/` runtime 行為，依 `docs/adr/0012` 無法走 lightweight path，且拒絕標準 HTTP `HEAD` 無安全效益。
- **信心**：0.92。
- **什麼會改變我的看法**：若公開文件或既有契約明確承諾 `HEAD` 必須回 `405`，或 `HEAD` 在某條路由會繞過驗證、引發昂貴副作用或洩漏資訊。

### B. `pyproject.toml` 的 Python `classifiers`

- **已查核**：`pyproject.toml:9-10,21-23` 目前為 `requires-python = ">=3.10"`、classifiers 3.10–3.12。`PYTHON-RECORD/README.md:11-12`（維護者 6 項決定第 3–4 點）要求 CI、安裝 smoke 與 `pip-audit` 通過後，安裝頁改建議 3.13；`:62`（執行前條件 5）明確記錄 4 位委員一致要求「處理 `outlines` 後才宣告支援 3.14、3.15」。`T-0072-TEST-PLAN.md:105` 稱「3.13 與 3.14 無條件」，與 `PYTHON-RECORD/README.md:62` 不符（`:46` 僅指原始選項文字漏寫）。`T-0072-TEST-PLAN.md:110` 亦指出 3.14 缺 Windows/macOS 安裝測試且 `runtime` 在 `pip` 下會退回舊版 `outlines`。
- **結論**：**B1**（Round 1 CI 綠燈後，於 Round 2 僅新增 3.13）。3.13 將具備完整 Linux 測試、三平台安裝 smoke、`pip-audit` 與 macOS 記憶體測試，且與 README（PyPI 首頁來源，`pyproject.toml:9`）的建議一致；B2 違反條件 5 且缺 3.14 跨平台與稽核證據；B3 會使 PyPI metadata 與 README 互相矛盾。
- **信心**：0.85。
- **什麼會改變我的看法**：若維護者要求 classifiers 須先完成 `PYTHON-RECORD/README.md:64` 的 Colab 3.13 實跑才更新（則改 B3）；或 `outlines` 提前解決且補齊 3.14 跨平台 smoke 與稽核（則可考慮 B2）。

### C. A 項改動的歸屬

- **已查核**：目前 `main` 因上游 FastAPI 0.170.1 使所有 PR 皆紅，且有多張票即將開 PR。`T-0072-TEST-PLAN.md:48-49,74-80` 顯示 T-0072 橫跨兩輪實作、workflow/依賴/文件改動、Stage 7 安全審查與刻意失敗的 3.15 驗證 commit，且 `mlx` 3.13 尚未實測（`:15`），合併週期長。依 `docs/adr/0012`，僅修改測試的 `0000-maintenance` 票不觸碰 `cantus/`、workflow 或 `pyproject.toml`，可跳過 Stage 2、3、7，可快速核准合併。
- **結論**：**S**。另開小型測試修復票先合入 `main` 解除全面阻塞，再讓 T-0072 基於其上推進，亦避免將票外問題混入 T-0072 審查。
- **信心**：0.95。
- **什麼會改變我的看法**：若所有其他待開 PR 實際上都被 T-0072 阻擋，或維護者偏好合併為單次核准以省去一張票的流程成本。

### D. T-0072 測試計畫審查

- **已查核**：逐項比對 `T-0072-TEST-PLAN.md:1-113`、`T-0072`（`:1-42`）、`PYTHON-RECORD/README.md`、五個 `.github/workflows/*.yml` 與 `tests/test_guardrail_config.py`。
- **結論**：**`accept with changes`**。整體兩輪切分（先 CI 綠再改安裝頁）與週排程合併進 `test.yml`（比票面只跑 `tui`/`serve` 更能抓到像 `tests/legacy` 的漂移）設計合理，但在開始寫測試前有五處必須修改：
  1. **移除 Row 9（依 C=S）**：將 FastAPI `HEAD` 改動與 Row 9 移出 T-0072，改由先行小票處理，T-0072 標記 `blocked_by` 該票（另提醒：該小票的 Row 9 應補上 `RequestGuard` 的非法 `Host`/`Origin` 與 `LOG_DASHBOARD` 斷言，對應 `T-0072-TEST-PLAN.md:12` 與 `test_alias_routes.py:423-424`）。
  2. **補齊 Row 3 的防空轉斷言與 job 命名**：目前 Row 3（`T-0072-TEST-PLAN.md:59`）只檢查 3.13 存在，若誤刪 3.12、`cross-platform-install.yml:40` 忘了把寫死的 `"3.12"` 改成 `${{ matrix.python }}`、或把 `mlx` 3.13 錯放到 `ubuntu-latest`（`pyproject.toml:221`、`supply-chain.yml:138-139` 使它在 Linux 上什麼都不稽核），Row 3 仍會通過；此外 `cross-platform-install.yml:26` 與 `supply-chain.yml:35` 的 job `name:` 未含 Python 版本，新增 3.13 後會重名。應修改 Row 3，明確斷言 3.12 與 3.13 皆保留、`install-smoke` 的 `setup-python` 使用 matrix 變數且 `fail-fast: false`、`mlx` 3.13 跑在 `macos-latest`，且兩個 workflow 的 job `name:` 包含 `${{ matrix.python }}`。
  3. **修正 ADR-0019 的範圍與控制落差（Design 7 與 Row 2）**：`T-0072:22-36` 並未包含撰寫 ADR-0019；更重要的是，Row 2（`:58`）僅檢查 `pyproject.toml` 與 `test.yml` 的版本一致性，完全無法強制執行第 6 點（`PYTHON-RECORD/README.md:14`）的實質規則（EOL 最遲下一 minor 移除、跟進 Colab 須過 CI 與實跑、學期中不更換）。若直接把 Row 2 當成 ADR-0019 的自動控制，只會讓 `test_guardrail_config.py:781` 形式上通過卻留下無效護欄。應保留 Row 2 作為設定一致性測試，並將 ADR-0019（若納入須先補進 T-0072 交付物，否則拆票）標為 `enforcement: manual` 並寫明 `## Enforcement`（依 `test_guardrail_config.py:752-764`）。
  4. **補上 Row 1、Row 5 與 Stage 8 的靜默繞過防線**：Row 1（`:57`）應同時檢查 job 層與 step 層皆無誤設 `continue-on-error: true`（比照 `test_guardrail_config.py:310-314`）；Row 5（`:61`）雖提及 `pytest -k` 選不到測試會回傳 5，但若選到的記憶體測試全部被 `SKIPPED`，pytest 仍回傳 0 綠燈（推論：依 pytest 預設行為）。應在 Row 5 斷言 `fail-fast: false`、無 `continue-on-error: true` 且 `setup-python` 綁定 matrix，並在 Stage 8 明確查核 macOS job log 確認記憶體測試確實執行並通過而非 skipped。
  5. **移除 Stage 8 冗餘項目並補記風險**：`T-0072-TEST-PLAN.md:79` 本地重測未改動的 `pillow` stale 檢查腳本（`supply-chain.yml:227-270`）屬多餘；反之 `T-0072-TEST-PLAN.md:15` 承認 `mlx` 3.13 從未實測卻未列入風險，且 Design 4（`:39-40`）嘗試在 Actions 使用 YAML anchor 有語法被拒的風險（推論：GitHub Actions 歷史上不支援 YAML anchor，計畫本身亦對此存疑）。應刪除 Stage 8 第 79 行、將 `mlx` 3.13 未預測風險寫入風險節，並於 Design 4 直接比照 `openhands`（`supply-chain.yml:132-137`）明寫兩份 `acknowledged`。
- **信心**：0.88。
- **什麼會改變我的看法**：若維護者已口頭將 ADR-0019 併入 T-0072（仍須補 `enforcement: manual`）；或實測確認現行 GitHub Actions 已正式支援 YAML anchor；或委員會在 C 項選擇 T（則保留 Row 9 並補齊 `Host`/`Origin` 與 log 斷言）。

```json
{"A":"A1","B":"B1","C":"S","D":{"verdict":"accept with changes","changes":["將 FastAPI 0.170 HEAD 修復與 Row 9 移出 T-0072，改由獨立 lightweight 測試票先行合併，T-0072 改為 blocked_by 該票","擴充 Row 3：斷言 install-smoke 與 supply-chain 同時保留 3.12 與 3.13、install-smoke 的 setup-python 改用 matrix 變數且 fail-fast: false、mlx 3.13 限定 macos-latest，且兩者 job name 包含 matrix.python","修正 Design 7 與 Row 2：Row 2 僅作 pyproject.toml 與 test.yml 一致性護欄；ADR-0019 若留在本票須補入 T-0072 交付物並標記 enforcement: manual 與 ## Enforcement，否則另開票處理","補齊 Row 1、Row 5 與 Stage 8：斷言 3.10-3.14 與 macOS memory job 在 job 與 step 層皆無 continue-on-error: true 且含 fail-fast: false，並在 Stage 8 檢查 macOS CI log 確認記憶體測試實際通過而非 skipped","刪除 Stage 8 第 79 行冗餘的本地 pillow stale 測試，改將 mlx 3.13 尚未預測列入風險節，且 Design 4 放棄 YAML anchor 改於 main 3.12/3.13 直接明寫 acknowledged"]}}
```
