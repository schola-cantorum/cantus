**1. T-0093 計畫：approve with changes**
- 贊成：檢查放在獨立的 `version` job，會在要求核准和建置之前就停下，而且這個 job 沒有發佈用的 token。
- 反對：多一個 job，而且檢查若寫錯，要到正式發佈時才會擋住人。
- 修改：第 1 列只要求 `version` 沒有 `if`，沒有管 `publish`。`publish` 若寫了 `if: always()`，`needs` 失敗後仍會執行，測試卻照樣通過。

**2. 選 A2**
- 贊成：PyPI 上的版本不能更換。A1 可以從任何 branch 發佈尚未打 tag 的 `0.7.3`，只剩人工核准能擋。
- 反對：超出委員會原本的文字。它比 A3 多出的好處也不大，因為從 tag 手動啟動時，用的同樣是 tag 裡的舊 workflow。
- PyPI 當機時：先在 GitHub 按「Re-run failed jobs」，commit 不變，需重新核准。也可以執行 `gh workflow run release.yml --ref v0.7.3 -f target=pypi`，tag 相符就會通過，不必發新版本。若已有部分檔案上傳，重跑會因檔案已存在而失敗，三個選項都一樣，要由人處理。

**3. T-0034 計畫：approve with changes**
- 贊成：實測已找到使用者會遇到的問題：Discord bot 要 20 多秒才結束，`cantus serve` 的結束狀態是 -2。提高下限就能修好。
- 反對：每次多跑 11 到 15 分鐘；把 `websockets` 固定在 14.1 以下的專案裝不了新版。
- 修改一：測試大量使用 `importorskip`（`fastapi` 28 處、`textual` 21 處）。最低版本若在 import 時就失敗，整個模組會被略過，job 仍是綠燈。
- 修改二：核心唯一的相依套件宣告 `pydantic>=2.0`，job 實際裝的是 2.7.0，所以這個下限沒有測到。

**4. 選 A1**
- 贊成：兩種狀態碼都是拒絕，工具也沒有執行，不值得為此強迫大家升級 FastAPI。
- 反對：行為仍隨版本而異，測試若寫得太寬會漏掉退步。第 4 列已用對照測試和 mutation 防住。

```json
{"1":{"verdict":"approve with changes","changes":["Row 1: the test also holds that the job `publish` has no `if` and no `continue-on-error`; add the mutation `if: always()` on `publish`, which would run it although `version` failed."]},"2":"A2","3":{"verdict":"approve with changes","changes":["Row 1: before pytest, the job `lowest` imports, with the interpreter that runs pytest, fastapi, uvicorn, pydantic_settings, httpx, nacl, websockets, textual, smolagents and cryptography, and fails if one import fails, because `importorskip` would turn that into a skip; mutation: this step taken out.","Design 4 and the ticket name that the job installs pydantic 2.7.0, so the declared core bound `pydantic>=2.0` is not covered by it; stage 8 measures it once on Python 3.10 in an environment of `.[dev]` with `lowest-direct` and without the other extras, running the core tests; if they fail because of pydantic, the bound is raised to the lowest version that passes."]},"4":"A1"}
```
