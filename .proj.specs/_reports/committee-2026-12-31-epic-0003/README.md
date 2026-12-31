# 委員會：epic 0003 的兩個公開行為（2026-12-31）

五個模型各自審查，彼此看不到答案。審的是 `ad1fe33e` 的規格，題目在 [prompt.md](prompt.md)。兩題都會改變公開行為，所以這裡只是建議，由使用者決定。

| 題目 | astra | sol | neon | sonnet | opus | 結果 |
|---|---|---|---|---|---|---|
| 1 怎麼讀模型的回答 | N+ | N+ | N+ | N+ | N+ | **建議 N+，5:0** |
| 2 學生在 `_dispatch_tool` 裡的檢查 | 另設集中的檢查 | 照規格 | 照規格 | 另設集中的檢查 | 另設在呼叫端執行的方法 | **建議另給一個集中的地方，3:2** |

沒有人選擇讓 `def _dispatch_tool` 原樣繼續可用：`super()` 要看情況回傳結果或 coroutine，遇到 async Tool 也容易互等。opus 把它列為次選。

## 第 1 題要補的

1. 用定稿的規則、開啟思考、跑完整流程實測；11/12 是較寬鬆的舊規則測得的（五位都提到還沒測過）。
2. 頁面寫明：解析規則不是權限檢查，會寫檔、送訊息、刪除或付款的 Tool 要先問人（astra、sonnet、opus）。
3. 讓 `MLXChatModel` 依結束的 token ID 停止，不是比對文字（neon）。
4. 剩下的兩種情況哪一種在課堂上要緊，意見不同：sol、opus 認為是 6（引文裡有 `</think>`），astra、neon、sonnet 認為是 7（物件後面接結束標記）。

## 第 2 題的兩種做法

- **集中的檢查**（astra、sonnet）：Agent 多一個方法，每次執行 Tool 之前呼叫，回傳 `True` 才放行；`False` 回 `ToolErrorObservation`。`def` 版照學生同步程式碼的規則，在呼叫 `run()` 的執行緒上跑，所以 `input()` 和 `sqlite3` 可用。回傳其他值時，sonnet 要丟 `TypeError`，astra 要當成不放行。
- **`run_sync`**（opus）：在 `async def _dispatch_tool` 裡寫 `await self.run_sync(input, "allow?")`。學生得會寫 `await`，漏寫時必須丟錯，否則會放行。
- 三位共同的理由：逐一掛 `pre_hook` 時，漏掛一個 Tool 就默默沒有檢查；匯入的遠端 Tool 也沒有 hook。
- 反對（sol、neon）：多一個公開名稱，之後的權限 epic 可能還要再改；在說明裡教學生一次替全部 Tool 掛上即可。
