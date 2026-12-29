**A．有條件核准（approve with changes）。** 兩項修正即可，無須擴大驗證範圍。

1. 第 2、5 列修正 `str_replace` 文案，並在第 5 列加入三種回傳 0、沒有寫入的案例：`old` 為空字串、`old == new`、替換後兩欄都只剩空白。現行實作都會略過，新文案卻承諾只要含有 `old` 就會寫入。
2. 第 3 列修正轉接器兩項命令及其 `query` 說明。轉接器只提供命令格式，無法保證執行方式；`ShortTermMemory` 也可能因容量不足淘汰原始紀錄。

**B．修改。** AutoMemory 的 `delete` 保留新版。開頭的「Deletes nothing.」清楚直接，後文也排除了把回傳值當成符合查詢筆數的誤解。工具名稱和純數字回傳值仍可能讓模型誤報刪除成功，文案無法保證消除這種錯誤。

其餘建議全文如下。

**AutoMemory `str_replace`**

Returns 0 if `old` is empty. Otherwise, looks up stored turns with the query and replaces every occurrence of `old` with `new` in both fields of each result. Stores a copy only if the text changes and at least one field contains non-whitespace text. Does not edit originals in place. Old text may remain in memory. Returns the number of copies written.

**轉接器 `delete`**

Requests deletion of stored turns. The cantus Memory interface has no delete operation. The host program decides what happens. Do not report deletion unless the host confirms it.

**轉接器 `str_replace`**

Requests replacement of `old` with `new` in stored turns. The host program decides how to apply the changes. Original text may remain in memory.

**轉接器兩項命令的 `query`**

Query used to look up stored turns. The host program determines how it is interpreted.

**C．略過（leave out）。** 單一小模型的比較有探索價值，但不足以證明其他模型會如何回答。這張票以實際提示詞、工具行為及儲存結果為驗證範圍已足夠。合併前仍應告知使用者未實測模型的自然語言回答。

```json
{"A":{"verdict":"approve with changes","changes":["修正 AutoMemory str_replace 文案，補測三種不寫入的情況。","修正轉接器兩項命令及 query 說明，明確交代由主程式決定執行方式。"]},"B":"change","C":"leave out"}
```