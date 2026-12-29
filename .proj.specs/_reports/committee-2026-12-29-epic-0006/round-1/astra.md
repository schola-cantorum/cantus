### Q1　選 (a)｜信心高

`--allow-token-over-http`、`allow_token_over_http`。

查過 `cantus/cli.py:152-160,186-208`，既有旗標用 `allow` 表達放寬限制，學生也已在 `--url` 看過 `http://`。推論這個名字最容易理解。說明文字須寫明涵蓋 API key、本機免加、代理伺服器也可能讀到。若學生試用時常誤以為本機也要加，我會改選 (c)。

### Q2　選 (b)｜信心高

只拒絕與非空 bearer token 並用的帳密。`cantus/tui/client.py:225-235`、`cantus/serve/security.py:102-110` 顯示兩種驗證讀取不同標頭。`PLANS/epic-0006-probe-baseline.txt:23,32` 確認帳密與 API key 可同時送達。推論 `0.7.3` 應保留這個既有用法，文件明說兩者都會送出。若發現支援版本的 HTTP 函式庫也會悄悄取代 API key，我會改選 (a)。

### Q3　選 (a)｜信心高，須使用者確認

`cantus/serve/_guard.py:184-202` 與 `tests/serve/test_startup_refusal.py:23-50` 已明確區分這些位址。建議沿用，自己的區網 IP、`0.0.0.0`、電腦名稱都按遠端處理。推論學生換網路後，同一個 IP 可能已屬於別人，查詢本機介面還會增加跨平台維護成本。若有實際課堂必須以本機區網位址連線，且無法使用 loopback，我會重新評估 (b)。

### Q4　選 (b)｜信心高，須使用者確認

`PLANS/epic-0006-probe-baseline.txt:19-22` 與 `PLANS/epic-0006-probe-prototype.txt:19-22` 的重啟紀錄顯示，原型能避免連到另一個程式，也能在原伺服器恢復後繼續使用。`cantus/tui/app.py:249-259` 會自動輪詢。推論這值得讓改成只聽 IPv6 的伺服器要求重開 TUI。若課堂確實需要伺服器在兩種位址間自動切換，我會重議。

### Q5　選 (b)｜信心很高

省略變數，遮蔽例外訊息，保留例外類型與程式位置。`cantus/tui/client.py:193-205` 已說明變數與例外鏈的問題。`PLANS/epic-0006-probe-prototype.txt:42-46,116-120` 涵蓋短 token、特殊字元與例外群組。推論少掉變數的除錯成本可以接受。若 Textual 日後提供正式介面，能可靠遮蔽所有形式的敏感值，我會重議 (a)。

### Q6　兩項｜信心高

1. **D2、Q4 要定義連線成功的時點。** `cantus/tui/client.py:421-434` 區分 TCP、TLS 與送出標頭。推論應以 TCP 建立成功為準，之後 TLS 驗證失敗、逾時或 HTTP 錯誤都不得改連 IPv6。若已有同義驗收條件，我撤回。
2. **D5 要限定 Python 只有 `True` 能放行。** `PLANS/epic-0006-requirement.md:38` 只寫預設關閉。推論學生若傳入字串 `"False"`，一般真假值判斷反而會放行。建議拒絕非布林值。若已有嚴格型別檢查，我撤回。

```json
{"Q1":{"flag":"--allow-token-over-http","argument":"allow_token_over_http"},"Q2":"b","Q3":"a","Q4":"b","Q5":"b","Q6":["D2、Q4 以 TCP 建立成功為準，後續 TLS 或 HTTP 失敗不得改連 IPv6。","D5 的 Python 參數只接受布林值，只有 True 能放行。"]}
```