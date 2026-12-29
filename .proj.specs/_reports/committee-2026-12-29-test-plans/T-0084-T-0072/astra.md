## A．T-0084 — approve with changes

兩個受影響的斷言確實把 `HEAD /skills` 寫死為 405（`tests/legacy/test_alias_routes.py:251,423`）。新版以獨立 FastAPI 應用程式決定預期值，保留其他方法的斷言，並以實際 HTTP 回應驗證沒有內容，符合前次決議。舊名稱的標頭與首次使用紀錄也確實共用同一個處理位置（`cantus/serve/_aliases.py:87-91`）。

**只改一處。** 第 8 階段補上 FastAPI 0.169.1 的完整 pytest 測試結果，可在本機執行，不必新增 CI job。驗收條件明列三個版本（`PLANS/T-0084-ticket.md:29`），目前 0.169.1 只明列變異測試及 HTTP 驗證（`PLANS/T-0084-plan.md:43-51`）。CI 未鎖版，另兩個版本也應以實際安裝紀錄為準。

可立即開工。

## B．T-0072 第二版 — approve with changes

前次要求的版本傳遞、記憶體測試、classifiers、變更紀錄及 ADR 原則均已納入。接受每週跑完整測試，這次漏在 `tests/legacy` 的案例已說明理由。

**只改一處。** 第 3 列及第 8 階段要求兩個 `mlx` 稽核 job 在執行 `pip-audit` 前確認已安裝 `mlx-lm`，缺少就失敗，並加入把 `extras` 改空的變異測試。`pyproject.toml:220-222` 同時限定 macOS 與 arm64。現有 workflow 依 `matrix.extras` 安裝，直接稽核環境（`.github/workflows/supply-chain.yml:164-168,257`），既有測試只收集群組名稱（`tests/test_guardrail_config.py:288-294`）。**推論**，即使版本與作業系統名稱都正確，仍可能漏掉整組相依套件而成功。

**b1：接受。** 測試確實刻意讓連線處理失敗，並啟動自己的 TLS server（`tests/tui/test_no_secret.py:484-496,520-525`、`tests/tui/loopback.py:105-113`）。依計畫記載，重現腳本有對照組，19 次未再捕捉到原警告，且已明列因果關係為推論（`PLANS/T-0072-plan.md:32-44`）。本次提供的 `PLANS/` 未附腳本，我無法獨立核實，但不要求繼續追捕原堆疊。

**b2：接受。** 現行建議是 3.11 以上，建立環境時未指定版本（`README.zhTW.md:30-33`）。首次指定 3.13 可視為縮小新安裝的選擇範圍，既有教學環境仍可沿用。接受在 CI 通過後交由使用者決定是否於學期中合入。

```json
{"A":{"verdict":"approve with changes","changes":["第 8 階段補跑 FastAPI 0.169.1 的完整 pytest，並記錄三個驗收版本的實際安裝版本與測試結果。"]},"B":{"verdict":"approve with changes","changes":["第 3 列及第 8 階段要求兩個 mlx 稽核 job 在 pip-audit 前確認已安裝 mlx-lm，缺少即失敗，並加入將 extras 改空的變異測試。"],"b1":"yes","b2":"yes"}}
```