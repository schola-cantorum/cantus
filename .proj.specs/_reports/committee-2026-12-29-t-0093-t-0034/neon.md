### 1. T-0093 計畫：`approve`
- **最強支持理由**：將檢查獨立成 `publish` 前的 `version` job（無 environment、僅 `contents: read`），在審核與建置前即擋下錯版；測試實跑 workflow 腳本，涵蓋 `pypi`/`testpypi`、注入、變異與 T-0072 的 `leaving` 斷言，規模恰當。
- **最強反對理由**：正式路徑須等 0.7.3 實跑，且 Row 1 未明列 `publish` 不得設 `if: always()`（但 Stage 7 與既有 guardrail 會把關）。

### 2. T-0093 選項 A：`A2`
- **最強支持理由**：不論 release 或 `workflow_dispatch`，發佈到不可覆寫的 PyPI 都須站在 `vX.Y.Z` tag，杜絕從未發佈分支誤傳且邏輯更單純。
- **最強反對理由**：比原先「僅 release 驗 tag」多一步；若發佈後才發現 workflow 有錯，須新 commit 並重打 tag 或升版。
- **PyPI 掛掉等外部失敗時**：不需改碼或重打 tag，直接在 GitHub Actions 按 Re-run 重跑即可，或待恢復後執行 `gh workflow run release.yml --ref vX.Y.Z -f target=pypi` 從原 tag 觸發，兩者皆會通過 `version` 檢查並完成發佈。

### 3. T-0034 計畫：`approve`
- **最強支持理由**：已先實測 `lowest-direct` 抓出三個真實下限缺陷；`lowest` job 綁定 `requires-python` 最低版且在 CI 先紅後綠驗證，搭配多平台解析與 wheel 實測，並順手收斂 T-0072 文件與 `llms.txt` 測試，精準無贅工。
- **最強反對理由**：調高 `serve` 的 `websockets>=14.1` 與 `uvicorn>=0.30.3` 可能影響舊環境（為修 Ctrl-C 異常，合併前會告知使用者並記於 CHANGELOG）；另 CI 僅測 Linux 3.10，不含中間版本組合。

### 4. T-0034 選項 A：`A1`
- **最強支持理由**：FastAPI 0.115–0.136 與 0.137+ 皆拒絕該請求且不執行工具，差異僅在 401 與 400；以裸 app 探測後斷言對應狀態碼，既不放水也能避免強迫使用者升上較新的 FastAPI 0.137。
- **最強反對理由**：此邊界情境會隨 FastAPI 版本回傳 401 或 400，行為略不一致且測試多一層探測邏輯。

```json
{"1":{"verdict":"approve","changes":[]},"2":"A2","3":{"verdict":"approve","changes":[]},"4":"A1"}
```
