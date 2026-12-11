# Security review：T-0040（auth 開著時文件路由需要憑證）

- 範圍：分支 `tickets/T-0040/documentation-routes-under-auth`，base `main` `f3b828a`（= merge-base），HEAD `8f9a178`（一個 commit）。審查時 `cantus/`、`tests/`、`docs/` 沒有未提交的變更；未追蹤的只有 `.proj.*` 底下的紀錄檔，不在範圍內。Git 範圍由主 session 擷取成 diff（1141 行）交給 reviewer，並說明 checkout 路徑。
- 方法：專案 `security-review` skill。一個 `harness-reviewer` 依 upstream 方法論列出所有候選（不套用嚴重度與信心門檻），共 11 個；另一個獨立的 `harness-reviewer` 逐一做誤報過濾，並自行檢查候選以外的路徑。兩者都沒有 shell：以下判定都是讀程式碼的推論，執行過的驗證另外標明。
- 信任邊界：瀏覽器裡任何 origin 的網頁（跨站請求、DNS rebinding）；網路上的其他電腦（LAN、tunnel、中繼）；auth 開著時沒有憑證的 client 與有憑證的 client；營運者的設定與環境視為可信，但會悄悄開洞的設定值列為強化項。
- 本次變更的攻擊面：auth 開著時把 FastAPI 的文件路由重新註冊在 `require_auth` 之後（`_gate_documentation_routes`）、建置時的路徑比對、拒絕 `/channels/` 底下與含 `{` 的文件 URL（`_refuse_unguardable_documentation_url`）、中繼請求對這些路由不再做 `Host` 檢查（T-0038 的 D9）、三則新的錯誤訊息、改寫的文件。

## 結果

達到報告門檻（HIGH／MEDIUM 且信心 ≥ 0.8）的 finding：**0**。兩個 reviewer 各自嘗試建構、都沒有建構出來的有兩項：auth 開著時不帶有效憑證讀到 schema 或文件頁；auth 為 `none` 時讓文件路由落在 request guard 之外。

誤報過濾先查證的事實（fastapi 0.167.0、starlette 1.10.0）：`router.routes` 是真正的 list，`clear()` 確實拿掉原本沒有閘門的路由；`setup()` 只透過 `add_route` 註冊文件路由；路徑參數只能由 `{name}` 產生，其餘字元都經過 `re.escape`，所以「含 `{`」加「以 `/channels/` 開頭」涵蓋所有會對到 `/channels/…` 的寫法；guard 的 `app_path` 與 Starlette 的 `get_route_path` 對 `root_path` 的處理一致。

| id | 位置（審查快照） | 類別 | 候選嚴重度／信心 | 過濾結果 | 處置 |
|---|---|---|---|---|---|
| S-1 | `_guard.py` `_relayed_exempt`；`app.py` 重新註冊的路由 | 授權邏輯／DNS rebinding | low／0.1 | 誤報（none，0.03）：rebinding 網頁把請求標成經過中繼時，從 400 變成 401，讀不到內容；猜 token 的 oracle（SEC-1）原本就在，`POST /tools/*` 也提供同樣的訊號。變更前，`Host` 在允許名單內的中繼請求不帶憑證就讀得到 schema，這次收緊了 | 不改；交給 chain analysis |
| S-2 | 401／404／`redirect_slashes` 的 307 | 路由列舉 | low／0.6 | 既有行為（none 到 low，0.05）：`/docs/` 在 dependency 之前回 307 屬實；Tool 名稱本來就能用同樣方式列舉；沒有內容外洩 | 不改 |
| S-3 | `docs_url="/channels"` 被接受 | guard 邊界 | low／0.2 | 強化項（none 到 low，0.05）：`GET /channels/` 不經過 guard，`redirect_slashes` 回一個指向 `/channels` 的 307，沒有資料；照著轉址送出的請求會經過 guard | 不改：核准的測試計畫列明 `"/channels"` 可接受；列為 chain analysis 的輸入 |
| S-4 | `_DOCUMENTATION_URL_WITH_PARAMETER` | 訊息正確性 | low／0.7 | 屬實，不影響安全：`/redoc/{anything}` 不會對到 `/channels/` | 已修（`4d37c8d`）：訊息改成「可能」，並把 `{` 說成 brace |
| S-5 | 建置檢查只看 `app.router.routes` | fail-open 的可能性 | low／0.15 | 目前版本是誤報（none，0.02）：就算未來版本在別的清單另外註冊一份，有閘門的那份會先比對到；只註冊在別處則集合不相等，啟動失敗 | 不改；文件的句子在 stage 6 已改窄 |
| S-6 | `serve.md` 文件路由一節 | 文件造成的安全感 | low／0.35 | 文件完整性（low，0.05）。其中「學生在 `serve()` 之後自己加的 `/docs`」不成立：有閘門的路由排在最前面，會先比對到。兩個 `*_requires_auth=false` 旗標確實讓 `/tools`、`/introspection/tools` 公開同樣的 Tool 資料，屬營運者的選擇 | 已修文件（`4d37c8d`）：該節補上這兩個旗標的說明，中英文 |
| S-7 | `serve.md` Swagger UI 表格列 | 可用性壓力 | low／0.2 | 不是弱點：文件給的是 `curl`，沒有建議關 auth；關了 auth 遠端閘門仍在。spec 的 S3 已接受 | 不改 |
| S-8 | `serve.md`、quickstart、channel 頁 | 文件精確度 | low／0.3 | 屬實（low）：外來 `Host` 的本機請求回 400、外來 `Origin` 回 403，都比文件說的嚴。`serve.md` 新加的「有沒有帶憑證都回 404」不成立 | 已修（`4d37c8d`）：拿掉那半句，中英文。quickstart 與 channel 頁講的是 cloudflared 與本機請求，句子正確，不改 |
| S-9 | `fastapi/openapi/docs.py` 的字串插值 | 自我 XSS | low／0.1 | 既有、營運者可信的輸入（none，0.01）：uvicorn 不從標頭設定 `root_path`；auth 開著時頁面本身需要憑證 | 不改 |
| S-10 | OAuth2 redirect URL 不在 `/channels/` 檢查內 | 強化 | low／0.05 | 誤報：`serve()` 不設這個參數，`Settings` 沒有這個欄位，auth 開著時它在比對集合裡 | 不改 |
| S-11 | `cli.py` 只攔 `ValueError` | 錯誤處理 | low／0.5 | 不是安全問題：`RuntimeError` 讓伺服器不啟動（fail-closed），印出的是 traceback；在 0.167 上沒有任何設定組合觸發得了 | 不改；列在下面的未處理事項 |

候選以外的檢查（誤報過濾的 reviewer）：`HEAD` 由 API route 處理，dependency 一樣會跑；其他方法回 405，不碰 handler；guard 的豁免判斷與實際路由都取主清單裡第一個完全比對，沒有落差；`dependency_overrides` 與建置後把 `auth_mode` 改成 `none`，對文件路由和對 `/tools` 的作用相同（D20 的既有設計，改成 `none` 後遠端閘門關上）；大小寫、`//channels/…`、`..`、`%2F` 的變形，guard 與 router 看到的是同一個字串。都沒有找到新的弱點。

Stage 6 找到並已修的一項屬於同一個邊界，記在這裡供對照：`docs_url="/{p}/docs"` 這類帶路徑參數的值不以 `/channels/` 開頭，卻對得到 `/channels/docs`。主 session 實測過：auth 為 `none` 時，LAN 位址與帶外來 `Host` 的中繼請求都回 200。依使用者 2026-12-11 的決定，含 `{` 的文件 URL 一律拒絕（`reports/T-0040/stage6.md` P-2）。本報告審的 `8f9a178` 已含這個修正。

## 給 epic 收尾 chain analysis 的輸入

- SEC-1 的現況：auth 開著時，rebinding 網頁把請求標成經過中繼，可以拿文件路由（以及原本就有的其他 `GET` 路由）試 token；猜中之後讀得到 `/openapi.json`。這次沒有增加能力，只多了可以試的路徑。
- S-2：不帶憑證看得出某條路徑有沒有路由（401 對 404；尾端斜線的 307）。Tool 名稱與自訂的文件路徑都適用。
- S-3：文件 URL 剛好是 `/channels` 時，`/channels/` 在 guard 之外回一個 307。
- S-6：`dashboard_requires_auth=false` 或 `introspection_requires_auth=false` 時，Tool 的名稱、說明與參數 schema 不帶憑證就讀得到，雖然文件路由需要憑證。
- S-11：建置檢查失敗時 `cantus serve` 印 traceback。

## 修正的 delta review（Security 軸）

`8f9a178` 之後的修正在 `4d37c8d`（訊息文字、註解、文件用字；沒有行為變更）。一個新的 `harness-reviewer` 以 Spec、Standards、Security 三軸審了這段差異；結果記在 `reports/T-0040/stage6.md` 的最後一節。

## 沒有涵蓋的範圍

- 兩個 reviewer 都沒有執行任何測試或請求。執行過的驗證只有主 session 的測試、mutation 與 stage 8。
- 第三方原始碼只讀了已安裝的版本（fastapi 0.167.0、starlette 1.10.0）。宣告的下限 fastapi 0.115 沒有讀，只有主 session 手動跑過一次探測。
- uvicorn 以外的 ASGI server 如何組 `scope["path"]` 與 `root_path`、HTTP/2、Chromium 以外的瀏覽器。
- 候選審查進行時，主 session 在同一個 checkout 跑了約一分鐘的 mutation，reviewer 讀到過被暫時改動的 `app.py`；它改以擷取的 diff 為準，行號對的是還原後的檔案。誤報過濾與 delta review 進行時 `cantus/`、`tests/`、`docs/` 沒有變動。
- 誤報過濾的 reviewer 沒有開 upstream 方法論檔與前兩張票的安全報告，信心分數依任務說明的 0 到 1 尺度給定。
- 相依套件掃描、可用性與速率限制、低嚴重度強化之外的項目，依 upstream 方法論不在這次審查內。
