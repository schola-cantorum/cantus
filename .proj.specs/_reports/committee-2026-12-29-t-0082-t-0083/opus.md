**A. T-0082：`approve with changes`（一項）**

方向正確。兩個測試目前都寫死 `X.Y.Z`（`tests/test_distribution_config.py:175`、`tests/test_public_api.py:377`），相等檢查也已存在（同檔 184 行）。列出的反例與突變足以證明「其他寫法照樣拒絕」。

問題在共用樣式的位置。計畫把它放進 `tests/test_distribution_config.py`，但這個檔案在 Python 3.10 會整個模組 skip（20–21 行，`allow_module_level=True`）。

- 若 `test_public_api.py` 在檔頭 import 它，3.10 上整個公開 API 測試檔會跟著 skip，CI 仍是綠燈（依 pytest 的行為推論，未執行）。
- 若改在測試函式內 import，則只有版本測試會 skip。
- 目前 `test_public_api.py` 在 3.10 會執行，`test.yml` 的矩陣也含 3.10。計畫只在 3.13 量測，看不到這件事。

所以樣式與第 1、2 列要放在不會 skip 的檔案。

**B. 選 A**

- `release.yml` 確實不檢查版本，也不比對 tag（39–47 行），上傳前只剩使用者在 `pypi` environment 的核准。這是真的缺口，值得由機器擋下。
- 不選 B：T-0072 正在改同一個檔案，這張只改測試的小票會被卡住，還要多跑 stage 7。
- 不選 C：發版清單只靠人看，而 PyPI 的版號用過就不能重用。
- 開發版號要到 epic 0003 第一次合入才會出現，因此新票在那之前完成即可，不必擋 0.7.3。TestPyPI 的 dry-run 不受限制，這點計畫已寫明（只限 `pypi`）。

**C. T-0083：`approve with changes`（一項）**

`--port 0`、等到 200 才送訊號、還原 SIGINT 預設處理，都對準現有缺陷（`tests/cli/test_signal_handling.py:53-64`）。第 4 列也對：`cli.py:412` 在呼叫時才 import `Settings`，測試卻在檔頭 import（`test_auth_mode_mapping.py:18`）。Windows 與 SIGTERM 留到之後，合理。

問題在第 3 列。「送訊號前程序仍在執行」不足以證明 server 還活著。如果 server 回應第一個請求後就自行正常關閉，收尾要一點時間（計畫量到 SIGINT 後要 0.2–0.4 秒才結束），這段期間 `poll()` 仍是 `None`。此時送出 SIGINT，結果一樣是狀態 0、有 `Application shutdown complete.`、沒有 traceback，測試會誤過（推論）。這正是驗收條件 2 要抓的情況，對應的突變也會時過時不過。

解法是送訊號前先觀察一小段時間。這段等待只會讓錯誤更容易現形，機器慢也不會讓正確的程式失敗。

```json
{"A":{"verdict":"approve with changes","changes":["第 1、2 列的共用樣式與其參數化測試，不放在 tests/test_distribution_config.py（該檔在 Python 3.10 整個模組 skip），改放在 3.10 也會執行的地方：tests/test_public_api.py 或一個不 import tomllib 的小 helper，由 test_distribution_config.py 去 import 它。驗收加一項：在 Python 3.10 上，tests/test_public_api.py 與第 1、2 列確實執行，沒有因此 skip。"]},"B":"A","C":{"verdict":"approve with changes","changes":["第 3 列的「the process is still running right before the signal」改為：第一次 200 之後觀察 1 秒，接著用新連線再送一次 GET /tools 必須是 200，且此時程序仍在執行、stderr 尚未出現 `Shutting down`，然後才送 SIGINT。突變「回應第一個請求後自行結束」要包含經 uvicorn 正常關閉（should_exit）的形式，並重複執行 10 次，每次都必須失敗。"]}}
```
