# Security review：T-0060（`/channels/` 的豁免只給宣告在該處的路由）

- 範圍：分支 `tickets/T-0060/channels-exemption-only-for-channel-routes`，base `origin/main` `2e59aac`（= merge-base），HEAD `7014c7c`，沒有未提交或未追蹤的變更。之後的修正見最後一節。
- 方法：專案 `security-review` skill。一個 `harness-reviewer` 列出所有候選，不套用門檻，共 9 項；另一個獨立的 `harness-reviewer` 逐項做誤報過濾，並自行另找繞過。兩者都是 `claude-opus-5-6`、effort `high`、版本 2.1.354，都沒有 shell。執行過的驗證由主 session 進行，另外標明。
- 信任邊界：任何 origin 的網頁（跨站請求、DNS rebinding）；其他電腦（LAN、tunnel、中繼）；有憑證與沒有憑證的 client。學生自己的程式可信，但他沒察覺就開的洞要算。
- 攻擊面：guard 在 routing 之前先查「哪條路由會回應」，宣告在 `/channels/` 底下才豁免。

## 結果

達到報告門檻（HIGH／MEDIUM 且信心 ≥ 0.8）的 finding：**0**。兩個 reviewer 都找不到只用 FastAPI／Starlette 標準功能，就能不經檢查到達「不是宣告在 `/channels/` 底下的路由」的請求。

| id | 候選 | 過濾結果 | 處置 |
|---|---|---|---|
| S1 | 文件叫人「結尾不加斜線」，對宣告本身帶斜線的 channel 是錯的 | 屬實，low。實測：帶斜線 200，去掉後經中繼 403 | 已修：改成「路由實際回應的完整網址」 |
| S2 | 掛在 `/channels/` 的應用程式，自己的 `/docs` 也不受檢查 | 文件不完整，low；行為原本就有。實測：bearer、中繼、沒帶憑證時 200 | 已修：頁面寫明 |
| S3 | 會改寫路徑、方法或標頭的 middleware，以及自訂 matcher，仍可繞過 | 已接受的殘留，low；base 全開，沒有變糟。實測：method override 時 `/{a}/{b}` 回 200 | 頁面寫明 middleware；matcher 寫進 docstring。不改程式：放到 middleware 之後再檢查會違反 AC-04 |
| S4 | matcher 多被問一次 | 強化項 | docstring 註明 matcher 不可有副作用 |
| S5 | preflight 的建議在 tunnel 後不夠 | 屬實，low。實測 403、400、200 | 已修，並附上 `allowed_hosts` 的代價 |
| S6 | matcher 的例外被吞掉 | 強化項，low | 已修：一筆 `DEBUG`，只記例外型別 |
| S7 | 查詢在認證之前執行，成本增加 | 誤報：只是常數倍，500 條路由約 0.25 到 0.5 ms | 不改 |
| S8 | `/channels/` 的掃描現在也寫 WARNING | 誤報：D52 核准的結果，值已跳脫並截短 | 不改 |
| S9 | scope 是淺複製 | 誤報：安裝版會還原 | docstring 改成「shallow copy」 |
| N1 | channel 的 405 由學生的例外處理器回應時不受檢查 | 資訊，base 相同 | 不改，記在這裡 |
| N2 | 手動晚掛的 channel，preflight 可能先對到學生的路由 | 資訊，方向是多擋 | 不改 |
| N3 | 依標頭改寫 `Host` 的 middleware 屬於 S3 | 資訊 | 頁面寫「路徑、方法與標頭」 |
| N4 | 超長數字讓 `{id:int}` 丟例外 | 資訊，方向是多擋 | 不改 |

## 主 session 實際執行的繞過嘗試

- 行程內 64 種請求（`reports/T-0060/bypass_attempts.py` 與 `.txt`）：六種 `root_path` 乘九種路徑（`//`、換行、`..`、`%2F`、空白等），五種 HTTP 方法，`Host` 路由、參數化的掛載點、`/channels{x}`、convertor 不符而落到較寬的路由。沒有一個讓其他路由執行。對照：同一支腳本配 `main` 的 `cantus/`，有 13 個執行了。
- 真實 `cantus serve`、raw socket 與 Chromium：`reports/T-0060/stage8/README.md`。

## 沒有涵蓋

相依套件掃描、速率限制與可用性；uvicorn 解析請求的程式碼；真實的聊天平台。FastAPI 測了八個版本，見 `reports/T-0060/mutations.txt`。

## 給收尾 chain analysis

- K1 的洞已關上。殘留只剩 S3：要有宣告在 `/channels/` 的路由，加上學生自己改寫請求的 middleware 或自訂 matcher。
- 開了 auth 時，從 LAN 位址進來的請求在每個路徑都跳過 `Host` 與 `Origin` 檢查（K10），這張票沒有改變。

## 修正的 delta review

修正分三個 commit（`1574426`、`78a9b8f`、`2845563`），各由一個新的 `harness-reviewer` 審查。第一輪逐項確認：哪些請求豁免沒有改變，`_guard.py` 只多了 docstring 與一筆 `DEBUG`；之後兩個 commit 都沒有動到 `cantus/`。三輪都沒有發現新的繞過。意見與處置見 `reports/T-0060/stage6.md`。
