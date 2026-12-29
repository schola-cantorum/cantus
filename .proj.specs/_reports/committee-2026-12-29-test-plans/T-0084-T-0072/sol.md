**A｜approve with changes。** 可立即按下列修訂開工。第 8 階段保留真實 `cantus serve` 的原始 HTTP 檢查，確認 `HEAD` 回應在標頭後沒有內容（`PLANS/T-0084-ticket.md:33`）。

1. 第 3 列把單一路由探針的預期套用到 cantus 自己的 GET 路由。四個內建文件端點沿用既有 HEAD 斷言。`auth_mode=none` 時只比對方法行為，無憑證或錯誤憑證不得回 2xx 的斷言限於要求驗證的路由。否則推論舊版 FastAPI 會在文件端點誤報失敗（`cantus/serve/app.py:383`、`tests/serve/test_documentation_routes.py:321`）。
2. 第 4 列固定測 `/tools/add`、`/skills/add`，三種驗證模式皆須回 405。推論若只從當下的 POST-only 清單挑路由，誤把 `HEAD` 加進原路由的方法集合就會讓該路徑退出測試（`cantus/serve/app.py:442`、`:453`）。
3. 驗收記錄完整測試套件實際使用的 FastAPI 版本。沿用符合條件的 CI 結果，平行補跑缺少的版本，尤其是目前只安排 HTTP 探測的 0.169.1（`PLANS/T-0084-ticket.md:29`、`PLANS/T-0084-plan.md:49`）。

**B｜approve with changes。**

1. 第二輪開始前，要求 3.10–3.14 的必要測試全綠、3.13 三平台安裝與稽核通過，並留下 3.15 失敗可見且流程仍成功的紀錄。現行順序只點名 3.13，推論可能在 3.14 還紅時就改安裝頁（`PLANS/T-0072-plan.md:76`、`PYTHON-RECORD/README.md:11`）。
2. 第 3 列和第 8 階段要求稽核安裝與 `pip-audit` 使用同一個 `setup-python` 直譯器，核對 log 的實際版本，並確認把 3.13 的稽核直譯器寫死為 3.12 會失敗。推論目前只核對設定與豁免筆數，兩組可能稽核同一個環境（`.github/workflows/supply-chain.yml:149`、`:164`、`:257`）。
3. **b2｜no。** 現行頁面已建議 3.11 以上。把新環境的指令固定為 3.13，實質上是更換教學建議。ADR 與計畫應把學期中上線列為須由使用者明確核准的例外，若延後，CI 與相依更新可先送審（`README.md:30`、`PYTHON-RECORD/README.md:12`、`:14`）。

**b1｜yes。** 接受原測試未再捕捉到堆疊。歷史紀錄已定位到 `_wakeup`，計畫回報獨立腳本與對照能重現；原警告是否來自同一對 TLS 連線仍是推論。這份 clone 未附腳本，我依書面紀錄判斷，前次要求交付腳本、對照與輸出仍適用（`PYTHON-RECORD/facts.md:202`、`tests/tui/loopback.py:94`、`PLANS/T-0072-earlier-resolution.md:27`）。

```json
{
  "A": {
    "verdict": "approve with changes",
    "changes": [
      "第 3 列限定 FastAPI 探針適用於 cantus 的 GET 路由，四個內建文件端點沿用既有 HEAD 斷言，憑證拒絕斷言限於要求驗證的路由。",
      "第 4 列固定測試 /tools/add 與 /skills/add，三種驗證模式的 HEAD 均須回 405。",
      "記錄完整測試套件實際使用的 FastAPI 版本，沿用符合條件的 CI，平行補跑缺少的驗收版本。"
    ]
  },
  "B": {
    "verdict": "approve with changes",
    "changes": [
      "第二輪須等 3.10–3.14 必要測試、3.13 三平台安裝與稽核通過，並記錄 3.15 失敗可見且不阻擋流程。",
      "稽核安裝與 pip-audit 共用 setup-python 的直譯器，核對實際版本，並驗證寫死為 3.12 時會失敗。",
      "學期中上線須取得使用者明確核准。若延後，CI 與相依更新可先送審。"
    ],
    "b1": "yes",
    "b2": "no"
  }
}
```