# 委員會：epic 0006 的五個選擇（2026-12-29）

依據與成員同 `../committee-2026-12-29-before-0003/`。題目是 `.proj.specs/0006-token-recipient/requirement.md` 的 Q1 到 Q5。各自調查後只有 Q1 有一票不同，理由已寫明，所以沒有第二輪。

| 題 | 決議 | 票數 |
|---|---|---|
| Q1 公開名稱 | `--allow-token-over-http`、`allow_token_over_http`。說明第一句寫「連本機不需要」，並寫明也涵蓋 API key、proxy 也可能讀到 | 4：1（Neon：名稱加上 remote） |
| Q2 `--url` 帳密與 API key | 只在有 bearer token 時拒絕；訊息指出兩者用同一個標頭，可改用 `api-key` | 5：0 |
| Q3 本機自己的區網位址、`0.0.0.0`、主機名稱 | 當成另一台電腦，訊息先指向 `127.0.0.1`。**縮小使用者的 K2，要由使用者確認** | 5：0 |
| Q4 server 重新啟動時的 `localhost` | `127.0.0.1` 連上過之後，這個 client 不再試 `[::1]`。**縮小使用者的 K3，要由使用者確認** | 5：0 |
| Q5 當機報告 | 不印變數，遮蔽訊息 | 5：0 |

## spec 凍結前要補的（協調 session 彙整 Q6）

1. 「連上」指 TCP 連線建立。之後 TLS 失敗、逾時、中斷或 HTTP 錯誤，都不得改試 `[::1]`；同時進行的請求也一樣（Astra、Sonnet、Opus、Sol）。
2. 是否本機、是否 `http`，依實際連線所用的同一份 URL 解析結果判斷，並用怪異的 URL 測試（Sonnet）。
3. 帶 token 時只接受 `http` 與 `https`。httpcore 也接受 `ws`，可能明文送出（Sol，讀碼推論，未實測）。
4. Python 參數只接受布林值，只有 `True` 放行；字串 `"False"` 不能變成放行（Astra）。
5. 當機報告靠替換 Textual 8 的私有方法：方法不存在或不再被呼叫時，不得退回會印變數的預設報告；帶 `__rich__` 的例外走另一條路，也要涵蓋；用真的當機測最低版與最新的 8.x（Opus、Neon、Sol、Sonnet）。
6. 少於 8 個字元的 token 在當機訊息裡怎麼處理，D7 與 D8 要一致；`app.py` 的 `self.log.error` 也要看（Neon、Sol）。
