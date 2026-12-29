A：`approve with changes`。第 1–3 列應逐字比對下列定稿，第 3 列也比對兩個 `query` 說明。

B：模型仍可能把 `delete` 回傳的整數當成刪除筆數。直接交代該怎麼回覆。`str_replace` 也可能略過含有 `old` 的回合，adapter 則由主程式執行。

**AutoMemory**

- `delete` — Deletes nothing. Tell the user nothing was deleted. Returns the number of turns retrieved using `query`, even if some lack the query text.
- `str_replace` — Returns 0 for empty `old`. Otherwise, retrieves turns using `query` and replaces every exact `old` with `new` in both fields. Calls `remember` for each changed copy with nonblank text. The original may remain. Returns the number of completed `remember` calls.

**Anthropic adapter**

- `delete` — Requests deletion. The host decides what is deleted. Report deletion only if the host confirms it.
- `str_replace` — Requests replacing `old` with `new`. The host decides how to apply the change.
- 兩個 `query` 欄位均用 “Query for selecting turns.”

C：`leave out`。單一小模型只能提供樣本。寫測試前告知使用者省略下載與比較，並說明真人會收到什麼回覆仍未驗證。

```json
{"A":{"verdict":"approve with changes","changes":["第 1–2 列逐字比對上述 AutoMemory 文案","第 3 列逐字比對上述 adapter 文案及兩個 query 說明"]},"B":"change","C":"leave out"}
```