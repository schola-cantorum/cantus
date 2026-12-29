## A. T-0084：`approve`

**現況與計畫相符**
- 會失敗的兩處是 `tests/legacy/test_alias_routes.py:225` 的 `client.head("/skills")`，以及 `:423` 斷言 405 的那行（行號由節錄推算，可能差一兩行）。其他用到 `HEAD` 的地方只檢查有沒有標頭，不受影響。
- 舊名稱的標頭與 log 由 `cantus/serve/_aliases.py` 的 `AliasNotice` 依 `scope["route"]` 加上，不看方法，也不看狀態碼。所以第 1、2 列在新舊行為下都能成立。
- 存取檢查掛在路由的 `dependencies`，舊名稱沿用同一份。guard 包在整個 middleware 之外，外來的 `Host`、`Origin` 在路由之前就被拒絕。計畫的量測表與這個結構一致。
- 升級指南 R7 確實把 `HEAD` 列為 405，需要補那一句。

**測試擋得住錯誤結果**
- 預期取自一個空白的 FastAPI 應用程式，不比對版本號。
- 變異包含「沒有憑證檢查的 `HEAD` 路由」與「guard 放行 `HEAD`」，正好對應要防的兩種錯。
- 「沒有內容」改用真的 server 與 socket 驗證，並寫明 uvicorn 可能自己丟掉內容，沒有過度宣稱。

**給執行者的提醒（不是修改條件）**
- 第 3 列從應用程式讀路由時，要排除 FastAPI 自己的文件頁。它們在舊版就回應 `HEAD`（`app.py` 的 `_gate_documentation_routes` 照原本的 methods 重新註冊），套用空白應用程式的 405 會失敗。計畫在表格下方已寫明這些頁由別的測試負責，在 0.169.1 上跑也會立刻看到。

## B. T-0072：`approve`

**先前的八點**：第 1 至 4 點與第 6 至 8 點都已納入，第 5 點部分達成（見 b1）。

**查證**
- `cross-platform-install.yml:36-40` 的 smoke 寫死 3.12，`supply-chain.yml` 三組也都是 3.12。第 3 列的變異能抓到「矩陣加了版本，實際仍跑 3.12」。
- 記憶體測試確實是 6 個案例加 2 個對照（`tests/tui/test_client_answers.py:480`、`:487`），在 Linux 會略過。第 5 列要求剛好 8 個通過，不會因為全部略過而顯示綠燈。
- 缺少 `persist-credentials: false` 的 checkout 在 `docs.yml`、`release.yml`、`repo-hygiene.yml`、`supply-chain.yml`，以及 `cross-platform-install.yml` 的 smoke job。第 6 列逐一檢查，範圍足夠。
- `serve` 目前沒有 `h11` 下限，`tui` 只透過 `httpcore>=1.0.9` 間接取得。第 8 列有必要。
- `uv.lock` 被 `.gitignore:106` 忽略，不必列入交付。
- `enforcement: manual` 的 ADR 必須有 `## Enforcement` 一節，既有測試會檢查，漏寫不會通過。
- `openhands` 在 3.13 會裝成空的，但 adapter 頁已寫明「僅 Python 3.12」，建議 3.13 不會誤導照頁面操作的人。

分兩輪、等 3.13 的測試、smoke 與稽核都綠了才改安裝頁，順序正確。`test_leaving.py` 約十六次有一次紅燈的估計已經寫明，也規定不得用重跑掩蓋，可以接受。

**b1：接受。** 機制說得通：連線集合變空時會喚醒等待者，第二次等待者已是 `None`，所以出現該 `TypeError`（依我對 CPython 的了解推論，未執行）。腳本在三個版本都能重現，3.12 與單一連線的對照不出現。警告只印出、不拋出，而且需要 `asyncio.Server`，`cantus tui` 不會啟動它。再追堆疊不會改變是否建議 3.13 的結論。條件是紀錄維持現在的寫法：最後一步是推論，19 次執行都沒有再出現。

**b2：接受。** 「不在學期中更換」要避免的是學生已照頁面裝好的版本被換掉。頁面現在只寫「3.10 以上，建議 3.11 以上」，指令是不指定版本的 `uv venv`，所以第一次寫明 3.13 沒有取代任何指定版本，3.11、3.12 也繼續可用。不指定版本時，學生可能拿到 3.15，而 `runtime` 在那裡裝不起來，因此早一點寫明對學生較有利。這仍是對使用者決定的解讀，合併安裝頁時必須照計畫明白詢問「現在改，還是學期後改」。

**限制**：我只讀檔案，沒有執行測試，也沒有連網。量測數字、`pip-audit` 結果與 GitHub 設定都採用計畫所述。計畫提到的探測與重現腳本不在工作目錄裡，我沒有看到內容。

```json
{"A":{"verdict":"approve","changes":[]},"B":{"verdict":"approve","changes":[],"b1":"yes","b2":"yes"}}
```
