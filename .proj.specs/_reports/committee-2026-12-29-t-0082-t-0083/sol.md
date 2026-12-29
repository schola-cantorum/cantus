**A｜T-0082：修改後核准。**

1. 將共用版號驗證移到 `tests/version_format.py`，讓兩個測試模組引用。推論：依第 1 列直接從分發測試匯入，會讓 Python 3.10 連公開 API 測試也一併略過。`PLANS/T-0082-test-plan.md:21`、`tests/test_distribution_config.py:20`、`.github/workflows/test.yml:52`
2. 第 2 列補上 `00.8.0`、`0.08.0`、`0.8.00`、`0.8.0.dev１`，全部須拒絕。對原始字串做完整比對，每段只接受 ASCII 的 `0` 或非零開頭的十進位整數。推論：沿用 `\d+` 會放過這些寫法。`tests/test_distribution_config.py:175`、`tests/test_public_api.py:377`

**B｜選 A。** T-0072 合入後另開票，做第 7 階段審查，並在 epic 0003 首次合入前加上建置前檢查。GitHub Release 與手動選 `pypi` 都須驗證 `pyproject.toml` 的正式版號，Release 事件另須核對 `v` 加版號的 tag。以 `0.7.3` 作放行案例。推論：目前兩條路都能走到上傳，人工清單無法在 workflow 擋下開發版。`.github/workflows/release.yml:39`、`.github/workflows/release.yml:45`、`PLANS/T-0072-plan.md:58`、`docs/adr/0012-lightweight-path.md:19`

**C｜T-0083：修改後核准。**

1. 第 4 列在測試執行時取得 `Settings` 與 `AuthMode`，用 `is AuthMode.BEARER`，並確認直接指派字串 `bearer` 的變異會失敗。推論：`AuthMode` 繼承 `str`，現有 `==` 會讓字串通過。`tests/serve/test_config.py:30`、`cantus/config.py:35`、`tests/cli/test_auth_mode_mapping.py:83`
2. 第 8 階段用乾淨環境安裝 wheel，在 checkout 外用暫存 Registry 跑一次同樣的 HTTP 就緒與 SIGINT 驗證。現有測試把原始碼目錄放進 `PYTHONPATH`，無法證明執行的是安裝版本。`tests/cli/test_signal_handling.py:40`、`docs/adr/0018-stage-8-runs-the-real-process.md:42`

```json
{"A":{"verdict":"approve with changes","changes":["將共用版號驗證移到 tests/version_format.py，維持 Python 3.10 公開 API 測試的覆蓋。","完整比對原始版號，各段限定 ASCII 且禁止前導零，補上四個拒絕案例。"]},"B":"A","C":{"verdict":"approve with changes","changes":["第 4 列執行時取得目前的 Settings 與 AuthMode，以 enum 身分比對並驗證直接指派字串會失敗。","第 8 階段在 checkout 外用安裝的 wheel 驗證 HTTP 就緒與 SIGINT 關閉。"]}}
```