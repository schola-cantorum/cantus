### A. T-0082 測試計畫：`approve`

計畫完整覆蓋交付物與三條驗收條件，工程師可直接動工：
- 抽出共用 pattern 供 `tests/test_distribution_config.py:170-177` 與 `tests/test_public_api.py:374-379` 使用；Row 1–2 的正反邊界（含 `0.8.0.dev0`、`0.8.0.dev12` 及拒絕 `0.8.0-dev0`、`0.8.0.dev01`、尾端換行等）能攔住非正規寫法（`PLANS/T-0082-test-plan.md:21-22`）。
- Row 3 及其 mutation 驗證兩處測試皆走共用 pattern 且 `tests/test_distribution_config.py:180-186` 守住版號一致，Stage 8 以 `0.8.0.dev0` wheel 實測 `/health` 亦合比例（`PLANS/T-0082-test-plan.md:23-28`）。
- 盤點開發版號影響範圍完整並維持輕量路徑，不須修改。

### B. 防止開發版誤發至 PyPI：選 `A`

- `.github/workflows/release.yml:39-53` 僅跑 `python -m build` 與 `twine check --strict`，未檢核版號或 tag 一致性，只靠 `docs/adr/0013-release-gate.md:28-30` 人工放行；選項 C 只在 `docs/DOCS_RELEASE_SIGNOFF.md:7-22` 加文字，缺乏機器防呆。
- 選項 B 會讓 T-0082 改動 workflow 而被迫跑 stage 7，且與進行中的 T-0072 在 `release.yml` 衝突互卡。
- `main` 在 epic 0003 首次合併前仍維持正式版號（先發 `0.7.3`），T-0082 未削弱既有防護（`PLANS/T-0082-test-plan.md:50-51`）。選 A 獨立開票跑 stage 7，排於 T-0072 後、epic 0003 首次合併前，保留 `testpypi` dry-run 並以機器擋下 `pypi` 開發版與 tag 不符。

### C. T-0083 測試計畫：`approve`

計畫精準解決 flakiness、訊號繼承與測試順序相依，可直接實作：
- Row 1 改用 `--port 0`、由 uvicorn stderr 讀實際埠號並驗證 `GET /tools` 回 200（停用 proxy），取代 `tests/cli/test_signal_handling.py:53-54` 與 `tests/cli/test_signal_handling.py:63` 的固定埠 18081 及 `sleep(1.5)`，並設 60s/30s 逾時（`PLANS/T-0083-test-plan.md:20-21`、`PLANS/T-0083-test-plan.md:29`）。
- Row 2 處理測試執行器忽略 SIGINT 導致子行程誤過並還原設定，Row 3 驗證送訊號前存活、stderr 含 `Application shutdown complete.` 且無 `Traceback`，六組 mutation 涵蓋預設與忽略 SIGINT（`PLANS/T-0083-test-plan.md:17-19`、`PLANS/T-0083-test-plan.md:30-36`）。
- Row 4 於測試內即時查詢 `cantus.config.Settings`，修正 `tests/cli/test_auth_mode_mapping.py:18` 與 `tests/cli/test_auth_mode_mapping.py:83` 在 `cantus.config` reload 後的類別不一致（推論：因實測僅失敗 1 項且 `tests/cli/test_auth_mode_mapping.py:110` 仍通過，`AuthMode` 應為 `str` 型別 Enum，且依 `tests/cli/test_auth_mode_mapping.py:24-25` 與 `PLANS/T-0083-test-plan.md:22-23` 可知 `_cmd_serve` 係執行期取得 `Settings`）；範圍節制，不牽動四個 `tests/serve` 模組與 Windows CI（`PLANS/T-0083-test-plan.md:52-57`）。

```json
{"A":{"verdict":"approve","changes":[]},"B":"A","C":{"verdict":"approve","changes":[]}}
```
