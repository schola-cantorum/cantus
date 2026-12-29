### A. 測試計畫審查：`approve with changes`

本計畫對照 `.proj.tickets/0006-token-recipient/T-0085-client-keeps-its-token.md:21-25`、`cantus/tui/client.py:329-334,405`、`cantus/tui/app.py:278,357,477-482` 與 `tests/tui/test_crash.py:137-202,370-382`，完整覆蓋 AC-05、AC-06（除遮罩）、AC-08（TR-52）、readings 11/13/14/16/19/20 與既有測試變更。但有兩處若不修改，錯誤實作仍可通過：

1. **Row 14 未驗證 reading 11 的「純文字且無變數」要求**（`PLANS/T-0085-test-plan.md:48,62-67`、`PLANS/epic-0006-ticket-rules.md:54,140`）：目前 Row 14 標為 `G`，僅檢查錯誤內容與位置。若實作將 `StylesheetParseError`/`TokenError` 直接交給 `panic()`（繞過本報告，將使 T-0088 遮罩失效），或在 `set_styles()`／worker 錯誤中洩漏區域變數，Row 14 仍會通過。**修改**：將 Row 14 改為部分 `R`，補驗 stderr 不含 canary（含 `set_styles()` 傳入字串與 worker 區域變數）且以無 ANSI 色碼的純文字置於本報告內，並於突變清單（`PLANS/T-0085-test-plan.md:83`）補上「將 CSS 錯誤直交 `panic()`」的突變測試。
2. **`app.error_console.print()` 宣稱的新行為未直接測試**（`PLANS/T-0085-test-plan.md:12,18,45,51,83`）：第 18 行明列「未由 app 排隊的 Rich 物件印 `LEFT-OUT`，純 `str` 照印」，第 83 行亦列 `identity becomes type (11)` 突變；但表中各列皆未測未排隊的純 `str`，也未測「`panic()`/`exit()` 已排隊同型別 Rich 物件時，另印同型別未排隊物件仍須為 `LEFT-OUT`」。**修改**：在 Row 11（或 Row 17）補上直接呼叫 `app.error_console.print()` 的這兩項斷言。

### B. 作者三項重點

- **b1：`accept`** — 依作者於 Textual 8.0.0/8.2.8 的探測紀錄（`PLANS/T-0085-test-plan.md:22-23,97`；此處依紀錄推論，未另行實測），現行 Textual 不會經公開 `panic()` 印內部 traceback。若在 `panic()` 攔截 `Traceback`，會違反 TR-39（Row 17 學生主動以 `panic()` 印 `Traceback`）。列為風險並由 T-0072 週跑把關合理；建議同步納入 T-0089 向使用者呈報的風險表（`PLANS/epic-0006-ticket-rules.md:34,121`）。
- **b2：`accept`** — 依 `PLANS/T-0085-test-plan.md:66` 所記 Textual 8.2.8 行為，`set_styles()` 的 `DeclarationError` 無 `__rich__` 繪圖，0.7.2 顯示輸入字串純屬區域變數輸出。D9/Q5 已決定移除變數，且報告仍保留屬性名、錯誤句與呼叫行號；為保留該字串而重開變數或綁死內部屬性得不償失，且已列契約清單（`PLANS/T-0085-test-plan.md:89`）。
- **b3：`ask the user`** — 註明本輪未提供 `.proj.specs/0006-token-recipient/spec.en.md`，以下依 `PLANS/T-0085-test-plan.md:18` 與 `PLANS/epic-0006-ticket-rules.md:28-34` 推論。雖 #136 已核准以 `error_console` 防守 Textual 崩潰輸出（TR-38、TR-58），但 `PLANS/T-0085-test-plan.md:18` 自承「直接呼叫 `app.error_console.print()` 傳入未排隊 Rich 物件改印 `LEFT-OUT`」對 spec 讀者屬新行為並列入契約清單，且使用者未讀過本計畫（`PLANS/T-0085-test-plan.md:5`）。`App.error_console` 為公開介面，依權責應請使用者確認；本席建議使用者同意，因這是滿足 TR-38 最穩健的做法。

```json
{"A":{"verdict":"approve with changes","changes":["Row 14 改為部分 R：補驗 CSS 錯誤報告不含區域變數 canary（含 set_styles() 傳入字串與 worker 區域變數）且以無 ANSI 色碼的純文字置於本報告內，並於突變清單補上「將 StylesheetError/TokenError 直交 panic()」的突變測試。","在 Row 11（或 Row 17）補上直接呼叫 app.error_console.print() 的斷言：未排隊的純 str 須照印；當 panic()/exit() 已排隊某型別 Rich 物件時，另行傳入同型別未排隊 Rich 物件仍須印出 LEFT-OUT。"]},"b1":"accept","b2":"accept","b3":"ask the user"}
```
