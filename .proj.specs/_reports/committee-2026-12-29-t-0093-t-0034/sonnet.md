**1. T-0093 計畫：approve with changes**
- 贊成的最強理由：獨立的 `version` job 在人工核准與建置之前就擋下錯誤版本，而且沒有 `id-token`。
- 反對的最強理由：它只防手誤。從舊 ref 手動觸發時，跑的是舊 workflow，不會有這項檢查。
- 兩項修改都是堵住「測試全綠，開發版仍可能上傳」的缺口，內容見 JSON。

**2. A2**
- 最強理由：PyPI 上的版本不能更換，手動與 release 觸發用同一條規則最不容易出錯。
- 最強反對：比委員會原文多一步。若 tag 上的 workflow 本身有錯，不能從 `main` 補發，只能移動 tag 或換版號。
- PyPI 故障等外部原因造成失敗時，可在 GitHub 按 Re-run（同一個 tag，檢查會通過），或執行 `gh workflow run release.yml --ref vX.Y.Z -f target=pypi`。兩者仍要維護者親自核准。若已上傳一部分，重建的檔案可能被 PyPI 拒絕；這點與選項無關，我未驗證。

**3. T-0034 計畫：approve with changes**
- 贊成的最強理由：實測已抓到真問題（Ctrl-C 後 bot 逾 20 秒才結束、`cantus serve` 結束狀態 -2）。
- 反對的最強理由：每次多跑 11 到 15 分鐘；固定 `websockets<14.1` 的專案將裝不了新版。合併前要告知使用者。
- 缺口：核心唯一相依套件宣告 `pydantic>=2.0`，實測裝到的卻是 2.7.0。2.0 從未測過，job 仍是綠燈。

**4. A1**
- 最強理由：兩種狀態碼都是拒絕且工具不執行，不值得為此強迫所有人升級 FastAPI。
- 最強反對：依 401 或 400 分支處理的 client，在不同版本上行為不同。

```json
{"1":{"verdict":"approve with changes","changes":["Row 1: the test also holds that `publish` has no job-level `if` and no `continue-on-error`. Mutation: `if: always()` on `publish` turns it red.","Row 1: the test also holds the `if` of both upload steps word for word, so that the upload to PyPI runs only when TARGET is `pypi`. Mutation: a PyPI condition that is true for `inputs.target == 'testpypi'` turns it red."]},"2":"A2","3":{"verdict":"approve with changes","changes":["Design 1 and Row 1: job `lowest` gets one more step. In a fresh environment, `uv pip install --resolution lowest-direct .` (no extras); fail unless the installed pydantic is the declared floor (2.0); then import cantus, register one tool and call it through dispatch. A test holds the step. If it fails, raise the pydantic floor and tell the user before the merge."]},"4":"A1"}
```
