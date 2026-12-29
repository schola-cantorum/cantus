**1. 計畫：`approve with changes`（一項）**

修改：在「Texts (row 23)」明列，`docs/site/tui.md` 與鏡像頁要寫出這句（TR-70 的「`[::1]` with `localhost`, for each client anew」），並據此改寫現有的「To another program」那一項，0.7.2 的建議保留：
「從 0.7.3 起，寫 `localhost` 時，只要這個 client 對 `127.0.0.1` 的嘗試都被拒絕（例如 server 還沒啟動就先開 TUI），`[::1]` 上的程式仍會拿到 token；每個新 client 重新算起。請寫 `127.0.0.1`。」

- 最強理由：計畫的文字清單沒有這項已接受的風險。只寫「`localhost` 先連 `127.0.0.1`」，學生會以為已經安全，token 可能交給別人；row 22 只檢查 `NO_PROXY` 的句子，抓不到漏寫。
- 最強反方：T-0089 會通讀全部頁面，可以到那時再補；「what `localhost` means」也可能本來就打算包含。

設計與測試列本身我沒有要改的。

**2. Windows 的 2 秒：`A`**

- 最強理由：要省掉等待，不是在 `127.0.0.1` 拒絕前就碰 `[::1]`（違反 AC-02），就是把「太慢」當成拒絕（token 可能在 `127.0.0.1` 還能回應時送出），或自寫平台專屬的連線層（過大）。預設網址是 `127.0.0.1`，只有自己寫 `localhost` 的人受影響。
- 最強反方：受害的正是 Windows 學生。沒有 server 時每次約 4 秒，離 5 秒期限很近；機器一忙而逾時，依 reading 1，這個 client 就永遠不再試 `[::1]`。

**3. Windows 紅燈證據：`keep`**

- 最強理由：已核准的 AC-16 明寫這個測試要在 `2580608` 上失敗過一次。拒絕耗時與位址順序在 Windows 不同，只看綠燈無法證明測試抓得到問題。
- 最強反方：Linux、macOS 已能證明測試邏輯。這個 workflow 只在 `main`、tag 與 PR 觸發，丟棄用的 branch 還得另改觸發條件，多一次工。

```json
{"1":{"verdict":"approve with changes","changes":["Texts (row 23): docs/site/tui.md 與鏡像頁明寫 TR-70 的剩餘風險，並據此改寫「To another program」項目（保留 0.7.2 的建議）：「從 0.7.3 起，寫 localhost 時，只要這個 client 對 127.0.0.1 的嘗試都被拒絕（例如 server 還沒啟動就先開 TUI），[::1] 上的程式仍會拿到 token；每個新 client 重新算起。請寫 127.0.0.1。」"]},"2":"A","3":"keep"}
```
