### A．T-0082 — approve with changes

1. **共用正規表示式移到不會觸發 `pytest.skip` 的測試輔助模組。** `tests/test_distribution_config.py:20-23` 在 Python 3.10 會跳過整個模組，CI 仍測 3.10（`.github/workflows/test.yml:52`）。推論若依計畫第 1 列從該模組匯入，可能連帶跳過公開 API 的測試。
2. **第 2 列補上拒絕 `00.8.0`、`0.08.0`、`0.8.00.dev0`、`0.8.0.dev１`，四個數字欄位都限定為 `0|[1-9][0-9]*`。** 現有 `\d+`（`tests/test_public_api.py:377`、`tests/test_distribution_config.py:175`）接受前導零與非 ASCII 數字。推論只收緊 `devN` 仍會讓不符合驗收條件 2 的版本過關。

### B．選 A

`.github/workflows/release.yml:39-47` 在建置與上傳之間只執行 `twine check`，兩種正式發佈入口都沒有版號檢查。T-0072 已要修改同一檔案（`PLANS/T-0072-plan.md:58`）。另開票接在其後，執行 stage 7，於 epic 0003 首次合入前完成。0.7.3 先發佈（`PLANS/earlier-resolutions.md:21`），因此沒有必要讓兩項測試修改等待工作流程調整。

### C．T-0083 — approve with changes

1. **第 2 列改用「第 1 列完成後，父行程忽略 SIGINT，讓 `KeyboardInterrupt` 逸出的變異仍誤判成功」作為紅燈證據，修正後須抓到該變異。** 現況固定等待後送訊號（`tests/cli/test_signal_handling.py:62-66`）。推論第 1 列改成等候回應後，慢啟動已無法重現第 2 列指定的失敗。計畫已有可區辨的變異（`PLANS/T-0083-test-plan.md:17-19,34-36`），無須增加測試範圍。

第 4 列保留型別檢查並延後查找 `Settings`，與 `cantus/cli.py:412` 一致，足以處理 `tests/serve/test_config.py:30-31` 的重新載入。

```json
{"A":{"verdict":"approve with changes","changes":["共用正規表示式移到不會觸發 pytest.skip 的測試輔助模組。","四個數字欄位限定為 0|[1-9][0-9]*，第 2 列補拒絕 00.8.0、0.08.0、0.8.00.dev0、0.8.0.dev１。"]},"B":"A","C":{"verdict":"approve with changes","changes":["第 2 列改以第 1 列完成後，父行程忽略 SIGINT 時誤放行 KeyboardInterrupt 逸出變異作為紅燈證據，修正後須抓到該變異。"]}}
```