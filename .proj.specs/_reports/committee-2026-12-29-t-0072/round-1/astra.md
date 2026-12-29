**結論：A1、B1、S，測試計畫 accept with changes。**

查核基準為 `2580608`。我只讀取本機檔案，沒有執行測試。FastAPI 的版本比較採用協調 session 提供的實測結果。

## A．A1，信心 97%

原規格要求新舊路由的狀態、驗證一致，舊路由附加兩個淘汰通知標頭，首次使用留下一筆 log，沒有規定 `HEAD` 必須回 405（`.proj.specs/0001-tool-rename-phase-one/spec.en.md:113`）。實作也讓兩條路由共用 handler 與驗證（`cantus/serve/dashboard.py:64-87`）。

目前兩個測試把 405 寫死（`tests/legacy/test_alias_routes.py:247-258,413-428`）。**我的推論**是 FastAPI 改變了測試依賴的預設行為，尚無證據顯示 cantus 違反契約。A2 會縮小現有相依版本範圍（`pyproject.toml:120`），A3 則增加執行時行為，兩者都欠缺理由。

若找到明文保證拒絕 `HEAD`，或實測發現驗證不一致、額外副作用，我會重新考慮 A3，必要時先用 A2。

## B．B1，信心 92%

維護者核准的六點沒有要求新增哪些 classifiers（`PYTHON-RECORD/README.md:7-14`）。最低版本維持 3.10，等 v0.8.0 才提高，符合 `pyproject.toml:10,20-23` 與 `CHANGELOG.md:15`。

3.13 有實際安裝、匯入與 Colab 使用紀錄。3.14 的 pip 會退回無法匯入的 `outlines`，uv 則會裝到違反 Python 版本限制的版本（`PYTHON-RECORD/facts.md:121-126,291`）。安裝 smoke 確實安裝 `runtime`，但沒有驗證 `outlines` 能匯入（`scripts/smoke_install.sh:159-190`）。

**我的判準**是 3.13 完整測試、三平台安裝與稽核通過後才新增 classifier，並說明支援範圍。若未通過就選 B3。若 3.14 解決上述相依問題，且補足跨平台安裝與匯入證據，就選 B2。

## C．S，信心 99%

現有 CI 每次 PR 都重新安裝相依套件（`.github/workflows/test.yml:3-6,64-70`）。T-0072 的交付項目沒有修正 alias 測試（`.proj.tickets/0000-maintenance/T-0072-python-versions-and-package-drift-in-ci.md:22-29`）。專案也要求一個分支只處理一張票，自動修 CI 遇到其他原因造成的失敗須另開票（`docs/agents/workflow.md:277-289`）。

**我的推論**是先合入獨立的小票，可以讓其他 PR 更新基底後立即恢復驗證，不必等兩輪文件與 CI 審查。若上游已修復且現有測試重新通過，或證明兩項修改無法獨立驗收，我才改票。

## D．accept with changes，信心 94%

同意每週跑完整套件，這次漏網的測試正好在 `tests/legacy`。同意第 6–8 列、九份安裝文件的範圍、分兩輪交付、保留 stage 7，以及用故意失敗的 commit 驗證 3.15 不擋合併。以下五項須在寫測試前改定。

1. **第 9 列移到獨立票，補足判定條件。** 兩組新舊 GET 路由在同一環境須一致拒絕 HEAD，或一致遵循 GET 的 200／401。涵蓋 bearer、API key、缺少與錯誤憑證，保留兩個標頭、首次 log 和其他方法的 405。以實際 uvicorn 連線驗證空 body，避免測試客戶端自行捨棄內容造成假通過（推論）。依據 `tests/legacy/test_alias_routes.py:171-190,247-258,413-428`、`docs/adr/0018-stage-8-runs-the-real-process.md:24`。
2. **第 1、3、4 列驗證矩陣確實生效。** 檢查 `setup-python` 使用矩陣值、smoke 收到該直譯器、稽核使用正確 extras 與平台、排程實際執行完整 pytest。加入把版本固定為 3.12、把 mlx 移到 Linux 的反例。後者會安裝空集合（`pyproject.toml:211-221`、`.github/workflows/cross-platform-install.yml:36-56`）。
3. **第 5 列要求兩版各八例實際通過。** 六個記憶體案例與兩個對照案例均不得跳過。只檢查名稱和 `-k` 非空，漏掉整組對照仍可能成功（`tests/tui/test_client_answers.py:475-490`）。
4. **第 12 列前補上 asyncio 歸因證據。** 計畫引用的重現腳本未隨本次資料提供。現有測試伺服器確實呼叫 `writer.close()`（`tests/tui/loopback.py:94-113`），而 3.13.18 六次有兩次警告（`PYTHON-RECORD/evidence/runs-3.15-and-3.13.18.txt:6-12`）。保存最小重現、對照與實際警告堆疊，說明兩者關聯及是否有未關閉的連線，再決定建議版本。這是維護者第三點。
5. **修正成本與偶發失敗估計。** `test_leaving.py:31,206-234` 有兩種情境，各要觀察三次、最多嘗試十次。正常成功時合計至少六次、最多二十次，並非兩次。記錄首輪 CI 的實際耗時、排隊與退出次數，勿把 16 分鐘當作保證，也勿直接把單次退出失敗率當成整項工作的失敗率。

若補齊這五項且證據成立，我改投 accept。若查出 asyncio 警告源自 cantus 實際連線未釋放，則暫緩安裝建議，重新評估範圍。

```json
{"A":"A1","B":"B1","C":"S","D":{"verdict":"accept with changes","changes":["第9列另開先合入的小票，驗證新舊路由的HEAD一致性、驗證、淘汰通知、首次log與實際HTTP空body。","第1、3、4列驗證矩陣值確實傳到直譯器、安裝、稽核與完整測試，加入固定版本及錯誤平台反例。","第5列要求兩個macOS版本各六個記憶體案例及兩個對照案例均實際通過。","建議3.13前保存asyncio最小重現、對照及實際警告的歸因證據。","修正退出程序次數及偶發失敗風險估計，以首輪CI記錄實際成本。"]}}
```