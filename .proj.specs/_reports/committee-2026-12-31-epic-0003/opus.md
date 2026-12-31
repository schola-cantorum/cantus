以下只憑讀規格、程式與紀錄，沒有執行任何東西。

**1. 投 `N+`**

- **最強理由**：讓會思考的模型能用，物件後面又不收一般文字。單則回覆 20 題，Qwen 答對 18（`mine` 19，差一題不算差異），Gemma 兩者都是 11。`mine` 卻多放行 3、4、8、9。模型先照抄網頁的物件、再說「這是網頁寫的」，很平常，這時不該執行 Tool。
- **最強反對**：這條規則還沒跑過完整對話；11/12 是更寬鬆的舊規則測得的。`N+` 也不是安全邊界，形狀 5 在 0.7.3 就會執行。
- **形狀 6 在課堂上才重要**：Qwen 預設會思考，課堂又常讀網頁。網頁只要放 `</think>` 加一個物件，模型在思考中照抄後停下，就成了呼叫。從文字上分不出它和正常回覆，要擋就得連正常的思考回覆一起拒絕。它通常要有人刻意布置，網頁還得猜中 Tool 名稱。
- **形狀 7 影響小**：模型開頭就輸出那個物件，接著結束，實質上等於形狀 5。
- 說明頁應寫明：會刪除、寄送或付款的 Tool 要先問人，不能靠解析規則保護。

**2. 投 `other`：維持 `async def`，另給一個在呼叫端執行同步檢查的方法**

```python
async def _dispatch_tool(self, action):
    if await self.run_sync(input, "allow?") != "y":
        return ToolErrorObservation(...)
    return await super()._dispatch_tool(action)
```

`run_sync(fn, *args)` 照規格既有的「學生同步程式」規則：`run()` 下在呼叫端執行緒，`input()` 不卡別人，`sqlite3` 可用；`arun()` 下在另一條執行緒，`sqlite3` 連線要在函式裡開。

- **最強理由**：`pre_hook` 取代不了這個檢查點。它要逐一掛在 Tool 上，漏一個就默默沒檢查；它收不到 Tool 名稱；文件還寫明匯入的遠端 Tool 沒有 hook。`analyzer.md` 也勸人別在裡面做 I/O，與規格的建議相衝。
- **最強反對**：多一個公開名稱，高中生還得寫 `await`。漏寫時，`if self.run_sync(check):` 裡的 coroutine 會被當成真而放行。所以它回傳的物件在 `bool()` 和 `==` 時必須丟錯。

**`keep` 做得到嗎？** 應該可以：覆寫在呼叫端執行，`super()` 把工作交給 loop，等待時繼續代跑同步程式，和巢狀 `run()` 同理。async Tool 因此也能跑。會出問題的地方：
- `super()` 要看情況回傳 observation 或 coroutine。Jupyter 主執行緒本來就有 loop，不能靠「有沒有 loop」判斷。
- `def` 與 `async def` 混在同一條繼承鏈會壞，只能在定義類別時拒絕。
- `arun()` 下覆寫換了執行緒，`sqlite3` 仍失敗；取消後，還在等 `input()` 的覆寫不可再啟動 Tool。

若使用者不要新名稱，我的次選是 `keep`，不是 `spec`。

```json
{"1":{"choice":"N+","change":"規則不改。說明頁寫明形狀 5、6 仍會變成呼叫，有副作用的 Tool 要先問人；發版前用這條規則跑完整對話，Qwen 開啟思考。"},"2":{"choice":"other","change":"_dispatch_tool 維持只收 async def，def 覆寫在定義類別時丟 T5。Agent 新增公開方法 run_sync(fn, *args)，須 await：run() 下在呼叫端執行緒執行，arun() 下在獨立 daemon 執行緒執行；漏寫 await 時，回傳物件在 bool() 與 == 丟 TypeError。T5 與遷移指南改示範 await self.run_sync(input, ...)，不再把整個 agent 的檢查導向 pre_hook，並說明 pre_hook 只管單一 Tool，匯入的遠端 Tool 沒有 hook。"}}
```
