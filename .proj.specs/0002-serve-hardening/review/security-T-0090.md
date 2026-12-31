# T-0090 安全審查（stage 7）

範圍：`1f4a75f`，base `a219c68`。候選由全新 context 的 `harness-reviewer` 找出；另一位全新的 reviewer 檢查 false positive，並審查修正 `3ca7e4d`。兩位都只讀程式；C1、C2 由主 session 以測試實證（修正前 30 個失敗）。
**結果：**FastAPI 與 Starlette 原本的路由類別沒有找到繞過的方法。兩個低度問題出現在自訂類別，已修正。

| # | 嚴重度 | 內容 | 處理 |
|---|---|---|---|
| C1 | 低，這次改動造成的退步 | 第二次查詢會選到對 `HEAD` 回答「不符合」的 channel 路由，請求因此豁免，實際執行的卻是 host 的 `GET` 路由 | 已修（`3ca7e4d`）：只問部分符合的路由 |
| C2 | 低，部分是原本就有 | FastAPI 只把 `HEAD` 交給自己的路由類別，守衛卻接受任何類別 | 已修（`3ca7e4d`） |
| C3 | 低，0.170 以前才有，比原本多一種情況 | host 較早的路由有自訂的 `handle()` 會回應 `HEAD`，後面又有 channel 的 `GET` 路由 | 列為界線：需要專門寫的類別 |
| C4 | 資訊 | 每種 method 都會展開整份路由清單 | 已修 |
| C5、C6 | 資訊 | `HEAD` 多問一次 matcher，而且 method 是 `GET` | 接受：只有沒被完整接受的 `HEAD`；docstring 要求 matcher 沒有副作用 |
| C7 | 資訊 | 0.170 以前，較多外來 `HEAD` 會到 host 的 middleware 與 405 | 接受：計畫已寫明 |
| C8 | 低，原本就有 | channel 自己接受 `HEAD`，又有把 `HEAD` 改成 `GET` 的 middleware | 列為界線（T-0060 的 D51） |
| F1 | 低，原本就有 | 自訂 `matches()` 沒把路由資訊交給 FastAPI | 列為界線並寫進 docstring；serve 頁已經要求不要覆寫 `matches()` |

**沒有涵蓋：**可用性、相依套件漏洞、Windows、0.170.1 之後的 FastAPI。2026-12-30 發佈前以 FastAPI 0.170.5 與 Starlette 1.11.2 重跑過 `tests/serve` 與 `fuzz.py`，沒有發現問題。
