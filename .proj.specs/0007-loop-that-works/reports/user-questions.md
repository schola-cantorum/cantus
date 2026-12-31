# Questions the user decided, word for word

Copied on 2026-12-31 from epic `0003-async-core` (branch `specs/0003-async-core`, commit `681f49c9`), where they were asked; paths in it are those of that epic. All were asked and answered in the coordinating session and relayed by it.

## 2026-12-31, the opening of epic 0003

> 1. **預設 prompt 要不要告訴模型「請用 JSON 回答」？** 現在沒有寫，所以真的模型可能不照格式回答，agent 就跑不起來。**建議要**，並用本機模型實測；手邊有 API key 的話，也可以由你試一次。
> 2. **v0.8.0 什麼時候發佈？** 它會放棄舊版 Python，也會影響舊程式。**建議排在寒暑假**，不在學期中；做好但還沒放假，就先等。
> 3. **測試計畫要不要繼續由委員會審定？** 你先前的授權只到 epic 0003 開始為止。**建議繼續**；規格、會影響舊程式的改變、合入和發佈，仍由你決定。
> 4. **原本要在 Colab 上做的驗證怎麼辦？** Colab 已延後。**建議改在這台電腦的 Jupyter 上測**，並在說明裡寫明 Colab 沒有驗證過。
>
> 你同意後，下一步是寫規格並做對抗式審查，完成後再請你確認，那時仍然不會動程式。這幾項會一起放進同一份規格；如果拆票時超過約 8 張，我會先問你要不要分批。
> 四件事都照建議，並開始寫 epic 0003 的規格嗎？

Answer: 「都照建議，開始寫」

## 2026-12-31, after the prototypes

Asked and answered in the coordinating session, relayed by it. The wording is that session's.

> 1. **按 Ctrl-C 時，正在執行的工具會不會跟著停。** 實測結果是，照原本的設計，按了之後工具還會繼續跑，notebook 裡建立的 `sqlite3` 連線也不能在工具裡用；一層層互相呼叫的 agent 還可能卡死。它建議換一種做法，讓這些都和現在一樣。改用 `await agent.arun()` 時，限制仍然存在，會寫進說明。
> 2. **下載兩個小模型來測新的預設 prompt。** 合計約 1.8 GB，測完就刪除，硬碟還有約 14 GB。電腦上現有的唯一模型太小，三種寫法都答不出正確格式，所以看不出哪一種 prompt 比較好。
> 3. **學生改寫過 agent 內部兩個函式（`step`、`_build_prompt`）的舊程式怎麼處理。** 新版不再走這兩處，不處理的話，學生的改寫會默默失效。它建議在定義類別時就報錯，並告訴學生新寫法。

Answer: 「三項都照建議」


## 2026-12-31, after review round 2

Asked and answered in the coordinating session, relayed by it.

> 集中的檢查函式也有具體的設計了，還沒寫進規格，等你同意。學生大概會這樣寫：`class MyAgent(Agent): def allow_tool(self, tool_name, args): return input(f"要執行 {tool_name} 嗎？(y/n) ") == "y"`。每次執行工具前都會先問過它；回傳 `True` 才執行，回傳 `False` 就不執行，並讓模型知道「不允許」。忘了寫 `return` 會直接報錯，不會默默放行。檢查之後，沒有東西能再改工具的參數。以後做完整的權限功能時，學生寫的這個函式仍然能用。它管不到兩種情況：從 HTTP 呼叫工具，以及學生自己直接呼叫工具。說明會寫清楚。這三項仍等你決定，我都建議同意：1. 採用嚴格的規則讀模型的回答。2. 新增上面這個集中的檢查函式。3. 重新下載 Qwen3 1.7B（984 MB），保留到 epic 0003 驗證完。三項都照建議嗎？

Before it, about 1, the coordinating session had said in substance (its words in brackets, not the question): (會先思考的模型才能用，網頁內容被誤當成工具呼叫的情況會多兩種，說明頁會提醒。)

Answer: 「都照建議」

**Known since: "two more cases" was too few.** Every reply that holds nothing but the page's object, with closed thinking or a code fence around it, is a call now (`../ticket-rules.md`, rule 11). Passed on to the coordinating session on the same day; whether the user has been told is not recorded here.

## 2026-12-31, the split

Asked and answered in the coordinating session, relayed by it. **The question is here in substance only:** that session passed on what its message named, not the wording; the wording is in its conversation. It named:

- the split as in `../ticket-rules.md`, section 4: a first epic for v0.8.0 (prompt and reading rule, replaceable prompt, validated objects, `max_retries`, `allow_tool`, Python 3.12, about 6 tickets) and a second one (background loop, `arun()`, async Tools, about 4 or 5);
- the reason: each round of repairs of the async core brought new faults;
- the cost: two upgrades with breaking changes, bots wait for the second, the first needs a short spec and a review of its own;
- that the sentence about `allow_tool`, that nothing can change the arguments after the check, was wrong, and that `allow_tool` is asked again with the new spec;
- that the trial missed its mark in the questions with two Tools: 1 of 4, 2 needed, the same with 1,024 tokens.

Answer: 「拆」

The names `0007-loop-that-works` and `0003-async-core`, the versions v0.8.0 and v0.9.0 and the order 0007, 0003, 0004 were given by the coordinating session on the same day; it says that the user confirmed the order.
