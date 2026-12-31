**1. 回覆讀法：`N+`**

- **最強理由**：比 0.7.3 多出的危險形狀只有 6、7，`mine` 則多了 3、4、6～9。實測單次回覆，Qwen 是 18/20，`mine` 是 19；Gemma 兩者都是 11。差 1 題不值得讓「先抄網頁物件、再說話」變成呼叫。
- **最強反對**：`N+` 還沒跑過完整多輪。回覆多一句話就會被拒；若某模型的 `<think>` 寫在提示裡、回覆只有 `</think>`，也會失敗（我推測，未測）。
- **6、7 哪個要緊**：我判斷是 7。它不需要思考模式，學生刻意做注入實驗時，在物件後面加上結束標記即可。6 要模型引出 `</think>`、寫完物件剛好停住，難得多。不過最容易的仍是形狀 5（0.7.3 就會執行），所以頁面要寫明：解析規則不是權限檢查。
- **條件**：AC-14(b) 要用定稿規則實跑。

**2. `_dispatch_tool`：`other`**

保留 spec（`async def`；`def` 覆寫在定義類別時就報錯），另加一個 Agent 層級的檢查：

`def _check_tool(self, action) -> bool`

- 迴圈在每次呼叫 `_dispatch_tool` 之前執行它，也可寫成 `async def`。
- `def` 版依 spec 對學生程式碼的既有規則：`run()` 下在呼叫端執行緒，`input()`、`sqlite3` 照常可用。
- 只有 `True` 放行；`False` 回 `ToolErrorObservation`；其他值（含忘了 `return`）丟 `TypeError`。
- T5 訊息與遷移指南改指向它。

- **最強理由**：原本一處檢查涵蓋所有 Tool。改成逐一掛 `pre_hook`，漏掛一個（或之後匯入的遠端 Tool）就毫無檢查，而且不會報錯。
- **最強反對**：多一個公開介面，之後的權限 epic 可能又要改；要看或改執行結果的覆寫仍得改寫成 `async def`。

**不選 `keep`**：我認為做得出來，`def` 版的 `super()` 把工作送回共用迴圈，原執行緒邊等邊代跑同步程式，async Tool 在 `run()`、`arun()` 下都能 await。問題在於：
- 同一個 `super()` 要依呼叫者回傳值或 coroutine，mixin 混用兩種寫法時很容易壞。
- `arun()` 下覆寫跑在別的執行緒，`sqlite3` 照樣失敗。
- `arun()` 取消後，卡在 `input()` 的執行緒停不下來；之後輸入 y，必須另外擋住，否則 Tool 仍會執行。
- 在事件迴圈上直接呼叫它只能報錯。

以上只讀文件與程式碼，沒有執行任何東西。

```json
{"1":{"choice":"N+","change":"規則不變；AC-14(b) 以定稿規則實跑，頁面寫明解析規則不是權限檢查"},"2":{"choice":"other","change":"保留 spec 的 async def 與類別定義時報錯，另加 Agent 層級的 _check_tool(action) -> bool（可 def 或 async def）：迴圈在 _dispatch_tool 之前呼叫，def 版依學生程式碼規則執行，只有 True 放行，False 回 ToolErrorObservation，其他值丟 TypeError；T5 與指南改指向它"}}
```
