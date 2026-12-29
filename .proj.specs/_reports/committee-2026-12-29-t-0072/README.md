# 委員會：T-0072 的兩個選擇與測試計畫（2026-12-29）

**狀態：A、B、C 已決議；測試計畫要先依下表修改。** 依據與成員同 `../committee-2026-12-29-before-0003/`。第一輪各自調查後，A、B、C 五人一致，所以沒有第二輪。

| 題 | 決議 | 票數 |
|---|---|---|
| A. FastAPI 0.170 對 `GET` 路由回應 `HEAD` | A1：不改 cantus；測試接受新舊兩種行為，並檢查 `HEAD` 不會越過存取檢查 | 5：0 |
| B. `pyproject.toml` 宣告的版本 | B1：CI 在 3.13 全綠後只加 3.13 | 5：0 |
| C. A 的修改放在哪裡 | 另開小票先合入，T-0072 以它為 `blocked_by` | 5：0 |
| D. 測試計畫 | 修改後接受 | 5：0 |

協調 session 自己重現過：`tests/legacy/test_alias_routes.py` 在 Python 3.13，FastAPI 0.169.1 是 40 個通過，0.170.1 是 2 個失敗、38 個通過。

## 計畫的修改（協調 session 彙整）

**小票（原第 9 列）**
1. 預期依安裝的 FastAPI 行為決定，不能只寫「405 或同 GET」。只收 `POST` 的路由，`HEAD` 一律 405。`GET` 路由若回應 `HEAD`，狀態等於同一憑證的 `GET`；沒有或錯誤的憑證不得是 2xx；外來的 `Host`、`Origin` 照樣拒絕。
2. 舊名稱的兩個標頭與第一次的 log，兩種行為都要有。其他方法的 405 斷言保留。
3. 「沒有內容」用真的 `cantus serve` 與原始 HTTP 回應驗證，因為測試用的 client 可能自己丟掉內容（Sonnet、Astra、Sol）。
4. `docs/migrations/MIGRATION_v0.6.0_to_v0.7.0.md:1041` 寫了 `HEAD` 是 405，補一句說明結果隨 FastAPI 版本而異。原計畫說升級指南沒有提到，不正確（Opus、Sol）。

**T-0072**
1. 第 1、3 列：確認矩陣的版本真的傳到 `setup-python`、`SMOKE_PYTHON` 與稽核；3.12 與 3.13 都在；`mlx` 在 macOS；job 名稱看得出版本。變異：寫死 3.12、把 `mlx` 移到 Linux，都必須失敗。
2. 第 5 列：兩個 macOS 版本的 6 個記憶體案例與 2 個對照都要通過，不能略過。
3. 第二輪加一列 R：classifiers 有 3.13，沒有 3.14、3.15。
4. `mlx` 在 3.13：寫測試前先以 macOS 14 以上解析並稽核一次；有新公告就回報，不直接加進忽略清單。
5. asyncio 警告：提交重現腳本、對照與警告的堆疊，說明和 cantus 測試 server 的關係。
6. `CHANGELOG.md` 的 [Unreleased] 記下 `h11>=0.16` 與 3.13。
7. ADR-0019：寫明 `enforcement` 是人工還是測試；「不在學期中更換」與使用者第 4 點如何並存；Colab 暫停時怎麼適用。
8. 成本：`test_leaving.py` 每次至少結束 6 個程式、最多 20 個，不是 2 個；16 分鐘等 CI 實測後再寫。

**沒有採用**
- Sol 主張每週只跑 `tests/tui`、`tests/serve` 與舊名稱的測試。其他四位接受跑整套，因為這次的失敗就在原本範圍之外。
- Neon 主張刪去 `pillow` 檢查的本機試跑，並放棄 YAML anchor。留給執行的 session：計畫已寫明 anchor 不行就寫兩份。
