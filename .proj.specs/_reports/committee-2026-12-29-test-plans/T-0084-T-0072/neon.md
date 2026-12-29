### A. `PLANS/T-0084-plan.md`：核准（`approve`）

本計畫完整落實票面交付與驗收條件（`PLANS/T-0084-ticket.md:21-33`）及委員會前次四項要求（`PLANS/T-0072-earlier-resolution.md:16-20`），足以讓工程師直接開工，不應因非阻斷細節拖慢被擋住的其他 PR：

1. **對準現有失敗點且不弱化原有覆蓋**：`tests/legacy/test_alias_routes.py:251` 與 `423` 為目前紅燈位置（第 270 行 `client.head("/tools")` 僅檢查無廢棄標頭而未斷言 405）。第 1、2 列保留既有 `GET`、`OPTIONS`、`POST` 與 500 斷言，並要求 `HEAD` 在新舊行為下皆維持雙標頭與首次 log（`PLANS/T-0084-plan.md:34-35`）。
2. **動態預期與嚴密變異測試**：以裸 FastAPI app 的 `HEAD` 回應（200 或 405）決定預期而不比對版號，並涵蓋 `none`/`bearer`/`api-key`、無/錯/對憑證、外來 `Host`/`Origin` 與 `POST`-only 路由，搭配 6 組跨 0.169.1／0.170.1 的變異測試（`PLANS/T-0084-plan.md:29-45`），可防止錯誤實作混過。
3. **實測無 body 與文件修正**：計畫指出 `TestClient` 會自行剝除 `HEAD` body，故在 Stage 8 以真實 `cantus serve` 搭配原始 socket 探針驗證 0.169.1 與最新版，並由 CI 覆蓋 3.10（0.162.5）與 3.11/3.12（`PLANS/T-0084-plan.md:24-25,49-51`）；第 6 列亦涵蓋升級指南修正。
4. **實作時無須改計畫的提醒**：`serve()` 路由含文件頁與 `/events`、`/introspection/workflows/{run_id}`（`tests/legacy/test_alias_routes.py:609-621`）；文件頁計畫已註明由既有測試涵蓋（`PLANS/T-0084-plan.md:41`），其餘特殊路由若在讀取 `app.routes` 時觸發掛起或 404，工程師於紅綠循環即會顯性發現，不會導致錯誤結果靜默通過（推論）。

---

### B. `PLANS/T-0072-plan.md`（第二版）：核准（`approve`）

前次委員會八項要求（`PLANS/T-0072-earlier-resolution.md:22-30`）已逐項納入，並與現行 workflow 現況吻合：

1. **CI 矩陣、稽核與安全防護無漏網**：
   - 第 1、2、3 列完整鎖定 `test.yml:46-70`、`cross-platform-install.yml:36-56` 與 `supply-chain.yml:35,150-152` 的版本傳遞、`SMOKE_PYTHON`、job 命名、`mlx` 限 macOS 與 `openhands` 限 3.12，並以具體變異防範寫死版號（`PLANS/T-0072-plan.md:85-87`）。
   - Stage 8 透過暫時性失敗 commit 驗證 3.15 為「job 紅、workflow 綠」（`PLANS/T-0072-plan.md:104-105`），對應 job 層級 `continue-on-error` 之實質效果。
   - 第 5 列要求 macOS 記憶體測試於 3.10/3.13 皆須 8 案全過、零 skip，搭配 rename／skip 變異，避免 `pytest -k` 僅在 0 案時失敗的盲點（`PLANS/T-0072-plan.md:53-54,89`）。
   - 第 6、7 列將 `persist-credentials: false` 擴及全部 workflow——核對現檔確有 `cross-platform-install.yml:34`、`docs.yml:18`、`release.yml:27`、`repo-hygiene.yml:18,31` 與 `supply-chain.yml:147` 缺漏；`release.yml` 僅建置與 OIDC 上傳、無 git push，加上不影響發佈。
   - `mlx` 已先於 macOS 14/15 完成 3.13 解析與 `pip-audit`（`PLANS/T-0072-plan.md:23`）；`h11>=0.16`、兩階段審查順序（先 CI 綠燈再改 classifiers 與安裝頁）、`CHANGELOG.md` 與 `pillow` 檢查點皆合理（`PLANS/T-0072-plan.md:71-77,92-96`）。

2. **關於 (b1)：接受（`yes`）**
   - 計畫已附上可 100% 重現的腳本與對照組（`asyncio-server-warning.py`），證實為 CPython 3.13+ `asyncio.Server` 改用 `WeakSet` 後，兩條未關閉連線同時 GC 時重複呼叫 `_wakeup()` 的競態；既有紀錄 `facts.md` T7 已留存相同堆疊，且 `unclosed_transports.py` 證實 `tests/tui/test_no_secret.py` 會產生該前置條件（`PLANS/T-0072-plan.md:32-42`）。
   - 正式出貨的 `cantus tui` 不啟動 `asyncio.Server`，`cantus serve` 由 uvicorn 管理且即使發生亦僅為結束時雜訊（`PLANS/T-0072-plan.md:43-44`，推論）。在已重跑 19 次仍未再現的非決定性 GC 時機下，強求重捕原堆疊只會無謂耗時，不改變任何工程與教學結論。

3. **關於 (b2)：接受（`yes`）**
   - 使用者 2026-12-26 決定第 4 點與第 6 點（`PYTHON-RECORD/README.md:12,14`）並存時，將「首次明定建議版本為 3.13」區別於「後續學期中更換建議版本」合乎實務：既不破壞原本使用 3.11／3.12 的師生，又能避免新讀者因 `uv` 自動選用 3.15 而踩到 `runtime` 無法安裝的錯誤（`T-0072-python-versions-and-package-drift-in-ci.md:16`）。
   - 更重要的是，計畫已明定在第二輪請求合併安裝頁時，將直接請使用者明確拍板「現在或學期後」才改動（`PLANS/T-0072-plan.md:13,66-68`），未越權代決。

```json
{"A":{"verdict":"approve","changes":[]},"B":{"verdict":"approve","changes":[],"b1":"yes","b2":"yes"}}
```
