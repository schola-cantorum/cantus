# Questions the user decided, word for word

## 2026-12-31, after the prototypes

Asked and answered in the coordinating session, relayed by it. The wording is that session's.

> 1. **按 Ctrl-C 時，正在執行的工具會不會跟著停。** 實測結果是，照原本的設計，按了之後工具還會繼續跑，notebook 裡建立的 `sqlite3` 連線也不能在工具裡用；一層層互相呼叫的 agent 還可能卡死。它建議換一種做法，讓這些都和現在一樣。改用 `await agent.arun()` 時，限制仍然存在，會寫進說明。
> 2. **下載兩個小模型來測新的預設 prompt。** 合計約 1.8 GB，測完就刪除，硬碟還有約 14 GB。電腦上現有的唯一模型太小，三種寫法都答不出正確格式，所以看不出哪一種 prompt 比較好。
> 3. **學生改寫過 agent 內部兩個函式（`step`、`_build_prompt`）的舊程式怎麼處理。** 新版不再走這兩處，不處理的話，學生的改寫會默默失效。它建議在定義類別時就報錯，並告訴學生新寫法。

Answer: 「三項都照建議」

The four questions that opened the epic, with their answer, are at the top of `../requirement.md`.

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
