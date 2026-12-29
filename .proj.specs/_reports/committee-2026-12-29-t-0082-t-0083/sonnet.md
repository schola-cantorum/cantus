**A. T-0082 計畫：修改後接受**

1. 共用 pattern 不能放在 `tests/test_distribution_config.py`。該檔第 20-21 行在 Python < 3.11 會做 module-level skip，`test_public_api.py` 一匯入它，3.10 上整個 public API 測試會被靜默跳過，CI 仍是綠的（依 pytest 行為推論）。
2. pattern 若沿用 `\d+`，會接受 `0.08.0.dev0`。打包工具會把它改寫成別的字串，違反驗收條件 2。

**B. 選 A**

`release.yml` 目前完全不檢查版號（第 34-52 行）。只在文件加一句（C）擋不住誤發。併進 T-0082（B）會卡在 T-0072，也讓純測試票多出 stage 7。A 另開票，在 T-0072 之後、epic 0003 第一次合入前完成，不必擋 0.7.3。實作時 tag 應經環境變數讀入，不要直接插進 shell（建議，屬該票 stage 7 的範圍）。

**C. T-0083 計畫：修改後接受**

1. 「server 答完第一個請求就自己結束」這個 mutation，只在送訊號前立刻 `poll()` 不一定抓得到。關閉需 0.2–0.4 秒，行程可能還活著，結果看運氣（推論）。
2. 新測試要求 `GET /tools` 回 200，但子行程繼承整個環境（現行 `test_signal_handling.py:50`）。開發者若設了 `CANTUS_SERVE_AUTH_MODE=bearer` 之類的變數，正確的程式也會失敗。

其餘部分可開工。第 4 列只改 `Settings` 的取得方式就夠，因為 `AuthMode` 是 `str` enum（`cantus/config.py:35`），reload 後比較仍成立。

```json
{"A":{"verdict":"approve with changes","changes":["Put the shared pattern in a new module with no module-level skip (e.g. tests/version_form.py), not in tests/test_distribution_config.py; check that tests/test_public_api.py still runs on Python 3.10.","Write every number in the pattern as (0|[1-9][0-9]*), including after .dev, and add 0.08.0, 0.8.00 and 0.08.0.dev0 to the refused forms of row 2."]},"B":"A","C":{"verdict":"approve with changes","changes":["Rows 1-3: after the first 200, wait a fixed 1 s, then require poll() is None and a second GET /tools answering 200, and only then send SIGINT, so the 'ends by itself' mutation is caught.","Row 1: remove every CANTUS_SERVE_* variable from the child's environment before starting cantus serve."]}}
```
