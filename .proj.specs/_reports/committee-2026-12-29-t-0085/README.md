# 委員會：T-0085 的測試計畫（2026-12-29，計畫 `37d1ad0`）

依據：使用者 2026-12-29 的回答「核准合入，九題都照建議」，第 3 題「之後才開的票，測試計畫也由委員會審定，到 epic 0003 開始為止」。各自審查；使用者沒有讀過計畫；協調 session 只彙整。

**決議：附修改核准。** 核准 1（Opus），附修改核准 4（Astra、Sol、Neon、Sonnet）。

1. 交付報告時直接呼叫 `App.exit(self, result, 1, report)`，不經學生可以覆寫的 `self.exit`，也不改 `_leaving`；加一列：子類別的 `exit` 不呼叫 `super()` 也仍有報告、狀態碼 1、程式結束（Sonnet）。
2. 第 9、10 列補齊 TR-37 的失敗點：請求時建立 HTTP client，TLS 的握手、寫入與讀取，用 `test_no_secret.py` 既有的注入方式（Astra、Sol）。
3. 第 14 列加上：CSS 錯誤的報告沒有變數、沒有色碼；變異是把它直接交給 `panic()`（Neon）。
4. `app.error_console`：攔截只限於 Textual 在結束時印報告的那一段；程式自己直接印的 Rich 物件照舊印出，並有測試（Astra、Sol）。做得到就沒有新的公開介面改變。做不到就停下來，由協調 session 請使用者決定。

| 題 | 決議 | 票數 |
|---|---|---|
| 第十三種方式（之後的 Textual 經公開的 `panic()` 印自己的報告） | 列為風險，不擋；由 T-0089 向使用者點名 | 3：2（Astra、Sol 主張擋下） |
| `set_styles()` 的錯誤少了傳入的文字 | 接受 | 5：0 |
| `app.error_console` 的改變要不要問使用者 | 要問，除非照第 4 點避開 | 3：2（Sonnet、Opus 認為 spec 已涵蓋） |
