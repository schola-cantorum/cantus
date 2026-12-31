本輪以唯讀方式查核 `2580608` 的程式碼、需求、決議與既有探測紀錄。

**Q1｜選 (a)**。旗標用 `--allow-token-over-http`，Python 參數用 `allow_token_over_http`。現有 CLI 用 `--allow-…` 表達明確放行，TUI 文件也用 HTTP 和 token 說明風險。名稱直接寫出允許的動作，說明文字再交代本機免加旗標。信心高。若學生試用時普遍誤以為本機也要加，會改選含 `remote` 的名稱。`cantus/cli.py:151`、`docs/site/tui.md:139`、`docs/site/tui.md:159`

**Q2｜選 (b)**。URL 帳密只在實際有 bearer token 時拒絕。探測證實 Basic 會覆寫 `Authorization`，但可與 `X-API-Key` 同時送達。我推論保留後者能相容於入口驗 Basic、後端驗 API key 的部署。信心中高。若實際部署顯示這種組合常讓入口帳密流到不該收到的後端，我會改投 (a)。`httpx/_auth.py:135`、`cantus/tui/client.py:225`、`PLANS/epic-0006-probe-baseline.txt:23`、`PLANS/epic-0006-requirement.md:73`

**Q3｜選 (a)，交使用者確認**。本機的區網 IP、`0.0.0.0` 和電腦名稱都走非 loopback 規則。`serve` 已有純字面判斷，TUI 範例也用 `127.0.0.1`。我推論沿用這條界線可讓學生光看 URL 就知道會套用哪條規則。信心高。若課堂確實依賴這類位址，且三個支援平台都有可靠的直接連線判定，再考慮 (b)。`cantus/serve/_guard.py:184`、`docs/site/tui.md:13`、`PLANS/epic-0006-requirement.md:74`

**Q4｜選 (b)，交使用者確認**。每個請求重建連線，原型紀錄顯示 IPv4 服務重啟期間沒有改問 IPv6，服務回來後也恢復更新。我建議以 IPv4 的 TCP 連線成功為準，同一 client 此後固定用 IPv4，並讓並行中的備援在送出 header 前重查。信心高。若課堂確實需要在同一 client 自動切換位址，且能確認兩端是同一服務，我會重議。`cantus/tui/client.py:23`、`cantus/tui/client.py:419`、`PLANS/epic-0006-probe-prototype.txt:19`、`PLANS/epic-0006-probe-prototype.txt:21`

**Q5｜選 (b)**。當機報告省略區域變數，保留堆疊位置，並遮蔽例外訊息與例外群組成員中的 token，短 token 也要遮蔽。現行測試明確要求印出變數，原型則保住了短 token 和群組例外。信心高。若學生實際除錯需要變數，且有可驗證的安全欄位清單，我會重議。`tests/tui/test_crash.py:148`、`tests/tui/test_crash.py:156`、`PLANS/epic-0006-probe-prototype.txt:42`

**Q6｜凍結前補兩項**

1. **D4 應明列可攜帶 token 的 URL scheme。** `httpcore` 1.0.9 接受 `ws`，直接連線時只對 `https` 和 `wss` 啟動 TLS。據此推論，只攔非本機 `http` 會漏掉可明文送 token 的路徑。建議帶 token 時，在連線前只接受解析後的 `http` 或 `https`。信心高，未實測。若既有共同入口已保證這項限制，我會撤回。`cantus/tui/client.py:348`、`httpcore/_async/connection_pool.py:210`、`httpcore/_async/connection.py:140`
2. **D7/D9 要涵蓋 Textual 的自訂例外渲染。** 8.2.8 遇到有 `__rich__` 的例外會直接交給 `panic`。據此推論，只覆寫 `_fatal_error` 會漏掉這條輸出路徑。信心高。若實作攔在兩條路徑分流之前，且測試證明報告已遮蔽 token，我會撤回。`textual/app.py:3263`、`textual/app.py:3278`、`PLANS/epic-0006-requirement.md:40`

```json
{"Q1":{"flag":"--allow-token-over-http","argument":"allow_token_over_http"},"Q2":"b","Q3":"a","Q4":"b","Q5":"b","Q6":["D4 帶 token 時須在連線前只接受 http 或 https，避免漏掉 ws 的明文路徑。","D7/D9 須涵蓋 Textual 的 __rich__ 例外渲染路徑。"]}
```