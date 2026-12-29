# 委員會：T-0082 與 T-0083 的測試計畫，以及怎麼擋下開發版（2026-12-29）

依據：使用者 2026-12-29 對「九題都照建議嗎」的回答「核准合入，九題都照建議」，第 3 題「之後才開的票，測試計畫也由委員會審定，到 epic 0003 開始為止」。五位成員各自審查；使用者沒有讀過計畫。協調 session 只彙整，不投票。

## T-0082（計畫 `3250e95`）：附修改核准

票數：附修改核准 4（Astra、Sol、Sonnet、Opus），核准 1（Neon）。

1. 共用的版號格式放在一個不會整個被略過的模組，不放 `tests/test_distribution_config.py`：該檔在 Python 3.10 會整個略過，連帶讓公開 API 測試也不執行，而 CI 仍是綠的。確認 `tests/test_public_api.py` 在 3.10 仍會執行（四位各自發現）。
2. 每一段數字只接受 ASCII 的 `0` 或不以 0 開頭的整數，`.dev` 後面也一樣；反例加上 `00.8.0`、`0.08.0`、`0.8.00`、`0.08.0.dev0` 與全形數字（Astra、Sol、Sonnet）。

## 怎麼擋下被誤發的開發版：A，5：0

另開一張票 T-0093：`release.yml` 在建置前檢查，發到 `pypi` 時版本必須是 `X.Y.Z`；由 GitHub release 觸發時，tag 必須是 `v` 加上該版本。要做 stage 7，排在 T-0072 之後、epic 0003 第一次合入之前。TestPyPI 不受限制。tag 經環境變數讀入，不直接放進 shell（Sonnet 的建議）。

## T-0083（計畫 `956b0a7`）：附修改核准

票數：附修改核准 4（Astra、Sol、Sonnet、Opus），核准 1（Neon）。

1. 第 3 列：第一次 200 之後觀察 1 秒，再送一次 `GET /tools` 仍是 200、行程還在、stderr 沒有 `Shutting down`，才送 SIGINT。「回應一次後自己結束」的變異要包含 uvicorn 正常關閉的形式，重複 10 次都要失敗（Sonnet、Opus）。
2. 第 1 列：啟動前移除子行程環境裡所有 `CANTUS_SERVE_*` 變數（Sonnet）。
3. 第 2 列的紅燈證據改成：第 1 列完成後，在忽略 SIGINT 的父行程下，讓 `KeyboardInterrupt` 漏出的變異仍會通過；修正後必須抓到（Astra）。
4. 第 4 列：執行時才取得 `Settings` 與 `AuthMode`，用 `is AuthMode.BEARER` 比對；直接指派字串的變異必須失敗（Sol）。
5. stage 8：在 checkout 外用安裝好的 wheel 跑一次同樣的檢查（Sol）。
