**A：A1**（信心 0.85）
查了：兩個失敗的測試把 405 寫死（`tests/legacy/test_alias_routes.py:247-258`、`:413-429`）。文件路由本來就回應 HEAD 且照樣驗證（`tests/serve/test_documentation_routes.py:322-325`）。憑證判斷靠 `route.matches`（`cantus/serve/_guard.py:651-657`）；若新版的 HEAD 不算 FULL match，結果是加查 Host，偏向拒絕（推論）。`cantus/serve` 裡查到的 GET 路由沒有串流。本機沒有 FastAPI 原始碼，0.170 的行為我採計畫的量測，未自行驗證。
結論：不改出貨內容。A2 會擋住日後修補，A3 改了 runtime 行為。
改變想法的條件：某條 GET 路由的 HEAD 不需 token 就通過，或 HEAD 觸發有副作用的處理。

**B：B1**（0.8）
查了：classifiers 只到 3.12（`pyproject.toml:21-23`）。紀錄中 3.15 要 Linux 全綠加 Windows、macOS 安裝測試才宣告（`PYTHON-RECORD/README.md:22`）。3.14 沒有排安裝測試，`runtime` 在 3.14 用 pip 會退回舊版 `outlines`（`assessment.md:51`）。
改變想法的條件：3.14 也進三系統 smoke，且 `runtime` 的問題寫清楚或解掉。

**C：S**（0.9）
查了：`test.yml` 不鎖版本安裝（`:57-60`、`:84-87`；`uv.lock` 未納入 Git）。T-0072 分兩輪，還要 stage 6 到 8，其他 PR 不該等。小票只改測試，走輕量路徑，不需 stage 7。開 PR 後要確認整個 CI 轉綠，包含 lint/mypy：計畫只量了 pytest。
改變想法的條件：T-0072 第一輪當天就能合入，且沒有其他 PR 在等。

**D：accept with changes**（0.75）
1. 第 9 列（移到小票）：刪掉「no body」斷言與「a body」mutation。Starlette 的 TestClient 本來就丟棄 HEAD 的 body（憑對其原始碼的記憶，未在本機驗證），這項檢查沒有行為也會過。
2. 第 9 列：不用「405 或同 GET」二選一，依安裝的 FastAPI 版本寫死預期（`<0.170` 為 405，否則同 GET）。驗證檢查不只抽 8 個路徑，改由 app 的路由表列出全部 GET 路由，含舊名，bearer 與 api-key 兩種模式。3.10 與 3.11+ 剛好各跑一種行為。
3. 第 1、3 列：除了 matrix 內容，還要斷言 `setup-python` 真的用 matrix 的版本，smoke 的 `SMOKE_PYTHON` 取自該步驟。否則矩陣列了 3.13，步驟仍寫死 `"3.12"`（現況見 `cross-platform-install.yml:46-63`）也會通過。mutation：寫死 3.12 必須轉紅。
4. Design 增加一項：`CHANGELOG.md` 的 [Unreleased] 記下 `serve` 要求 `h11>=0.16`（CVE-2025-43859）與 3.13 宣告。這會改變使用者裝到的版本，目前計畫沒寫。

改變想法的條件：實測 TestClient 會保留 HEAD 的 body（撤回第 1 點），或既有測試已綁住 matrix 與步驟（撤回第 3 點）。

```json
{"A":"A1","B":"B1","C":"S","D":{"verdict":"accept with changes","changes":["第9列刪除 no body 斷言與 a body mutation（TestClient 本就丟棄 HEAD body）","第9列依 FastAPI 版本寫死預期（<0.170 為 405，否則同 GET），驗證檢查涵蓋路由表中所有 GET 路由與舊名、bearer 與 api-key","第1、3列斷言 setup-python 使用 matrix 版本且 SMOKE_PYTHON 取自該步驟，mutation：寫死 3.12 須轉紅","CHANGELOG [Unreleased] 記錄 serve 要求 h11>=0.16 與宣告 3.13"]}}
```
