## A. 計畫：`approve with changes`（一項）

機制可行，各列也抓得到錯誤結果。限制：clone 的 `.venv` 沒有 Textual，以下關於 Textual 內部的說法來自記憶或推論，我沒有執行任何程式。

**要改的一項：交付報告時，不要經過可覆寫的 `exit()`。**

- **理由：** `CantusTUI.exit`（`cantus/tui/app.py:477`）是公開方法，學生可能覆寫。0.7.2 當掉時，`_fatal_error` 不呼叫 `exit()`（記憶）。新做法若呼叫 `self.exit(return_code=1, message=…)`，簽名較窄的覆寫會在處理當掉時再丟例外，沒呼叫 `super()` 的覆寫會讓 app 不結束。另外它會設 `_leaving = True`（`app.py:481`），之後其他 worker 的錯誤只記 log（`app.py:272`），第二個錯誤與 NOTE 可能消失（推論）。
- **確切改法：** "What changes" 第 2 點寫明呼叫 `App.exit(self, result, 1, report)`，`result` 沿用既有值，不呼叫 `self.exit`，也不改 `_leaving`。
- **加一列 R：** 子類別覆寫成 `def exit(self, result=None)` 且不呼叫 `super()`，app 與 worker 各當掉一次，仍印出我們的報告、status 1、程式結束。mutation：改回 `self.exit(...)`。

## B. 三點

- **b1：接受。** 這要未來的 Textual 改走公開的 `panic()` 才會發生，擋掉則違反 TR-39。前提是每週以新套件跑的測試包含第 9 列。計畫說 T-0072 會抓到，我沒有查證。
- **b2：接受。** 那段文字原本就是變數值，D9 決定不印。報告仍有屬性名稱、原因與呼叫位置。第 14 列要確認印出的是可讀的句子，不是物件的 `repr`。
- **b3：在已核准範圍內。** 已合入的 spec 寫明這個公開屬性在最後「印我們的報告，或一行固定文字」（`spec.en.md:63`）。不必另外詢問。但它屬於 contract surface，合入 PR 的說明應點名一句，讓使用者看得到。頁面教學生自己印例外時，不要用 `error_console`。

附帶揭露：查 Textual 原始碼時，我一度下了搜尋整個檔案系統的 `find`，超出指定範圍。它逾時轉為背景工作後我就停掉了，沒有看到任何結果。

```json
{"A":{"verdict":"approve with changes","changes":["What changes 第 2 點：交付報告時直接呼叫 App.exit(self, result, 1, report)（result 沿用既有值），不經可覆寫的 self.exit，也不改 _leaving；加一列 R：子類別覆寫 def exit(self, result=None) 且不呼叫 super()，app 與 worker 各當掉一次，仍有我們的報告、status 1、程式結束；mutation 為改回 self.exit"]},"b1":"accept","b2":"accept","b3":"within"}
```
