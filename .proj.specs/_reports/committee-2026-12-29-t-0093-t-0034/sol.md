1. **T-0093 計畫｜approve with changes**。獨立的 `version` job 能在建置與人工核准前擋下錯誤版本，也能直接測試 workflow 裡的檢查腳本。主要代價是每次發佈多跑一個 job，GitHub 上的成功路徑要等首個正式 tag 才能驗證。第 1 列須防止檢查被略過，並確認檢查與建置用的是同一份原始碼。
2. **T-0093 選項 A｜A2**。手動發佈也要求版本與 tag 一致，可防止未打 tag 的分支先占用不可覆寫的 PyPI 版本。代價是手動補跑也受原 tag 約束。若 PyPI 故障且版本尚未上傳，服務恢復後可在 GitHub 重跑原 run，也可從同一 tag 手動啟動 `pypi`，無須改版號或移動 tag。
3. **T-0034 計畫｜approve with changes**。最低相容組合的 CI 已找出 Discord bot 結束過慢及 `cantus serve` 結束碼錯誤。主要代價是舊環境升級 `[serve]` 時必須更新 `websockets` 與 `uvicorn`，既有鎖版可能造成相依衝突，合併前須告知使用者。`lowest-direct` 仍可能因其他相依條件選到較高版本，須證明原票點名的兩個下限確實有跑到。
4. **T-0034 選項 A｜A1**。保留 FastAPI 0.115，因為兩條路徑都會拒絕無效憑證。代價是 `/included` 的拒絕狀態碼會隨版本而異。若一律接受 400 或 401，新版略過 Host 檢查時也可能因路由回了 401 而誤判通過。

```json
{
  "1": {
    "verdict": "approve with changes",
    "changes": [
      "第 1 列加入三個必須使測試失敗的變異：版本檢查 step 設 if: false、該 step 設 continue-on-error: true、publish job 設 if: always()。",
      "第 1 列驗證 version 與 publish 的 checkout 都使用事件 SHA，可沿用預設；任一 checkout 改用 main 時測試須失敗。"
    ]
  },
  "2": "A2",
  "3": {
    "verdict": "approve with changes",
    "changes": [
      "第 2 列綠燈驗證須核對實際安裝的 FastAPI 為 0.115.0、Textual 為 8.0.0，並記錄被其他相依條件墊高的直接套件，例如 Pydantic。",
      "第 4 列只放寬 /included：FastAPI 0.137.0 前須回 401，自 0.137.0 起須回 400 與 HOST_BODY；/extra-param 一律須回 400 與 HOST_BODY。兩條路由皆驗證缺少或錯誤憑證時不執行 handler，正確憑證可通過。"
    ]
  },
  "4": "A1"
}
```