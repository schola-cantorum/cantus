# Questions the user decided, word for word

## 2026-12-31, after the prototypes

Asked and answered in the coordinating session, relayed by it. The wording is that session's.

> 1. **按 Ctrl-C 時，正在執行的工具會不會跟著停。** 實測結果是，照原本的設計，按了之後工具還會繼續跑，notebook 裡建立的 `sqlite3` 連線也不能在工具裡用；一層層互相呼叫的 agent 還可能卡死。它建議換一種做法，讓這些都和現在一樣。改用 `await agent.arun()` 時，限制仍然存在，會寫進說明。
> 2. **下載兩個小模型來測新的預設 prompt。** 合計約 1.8 GB，測完就刪除，硬碟還有約 14 GB。電腦上現有的唯一模型太小，三種寫法都答不出正確格式，所以看不出哪一種 prompt 比較好。
> 3. **學生改寫過 agent 內部兩個函式（`step`、`_build_prompt`）的舊程式怎麼處理。** 新版不再走這兩處，不處理的話，學生的改寫會默默失效。它建議在定義類別時就報錯，並告訴學生新寫法。

Answer: 「三項都照建議」

The four questions that opened the epic, with their answer, are at the top of `../requirement.md`.
