**A：`approve with changes`　B：`change`　C：`leave out`**

靜態閱讀程式與測試，沒有執行任何指令。列 1–7 的設計可用，列 1–3 改為比對下列新文字即可。

**改動 1：`AutoMemory` 的兩段文字**

原因：
- `str_replace` 的「每個含 `old` 的 turn 都會存副本」不成立。`old` 為空、`old == new`，或替換後兩欄都空白時，不會存任何副本。最後一種正是模型想用 `new=""` 抹掉內容的情況。
- `ShortTermMemory` 滿了時，原 turn 會因這次寫入而被擠掉，所以只能說「這個工具不移除」。
- 只陳述事實不夠，小模型需要一句直接的指示，告訴它不要跟使用者說什麼。

`delete`：
> Deletes nothing. Looks up stored turns with the query and only returns how many came back. That number can include turns that do not contain the query. Do not tell the user that this call deleted or forgot anything.

`str_replace`：
> Looks up stored turns with the query. Where replacing a non-empty `old` with `new` changes a returned turn and does not leave both of its fields blank, stores the changed copy. This tool does not edit or remove the original turn, so the old text can still be in the memory. Do not tell the user that the old text is gone. Returns how many copies were stored.

**改動 2：adapter 的兩段文字**

原因：「Look up … to delete them」讀起來仍像會刪除。「does not remove the original turns」在 host 程式自行刪改，或 buffer 擠掉舊資料時不成立。

`delete`：
> Asks to delete the stored turns that match the query. The cantus `Memory` interface cannot delete turns; the program that runs this command decides what happens. Do not tell the user that anything was deleted unless the result of this command says so.

`str_replace`：
> Asks to replace `old` with `new` in the stored turns that the query finds. The cantus `Memory` interface cannot edit or remove a turn, so the old text can remain; the program that runs this command decides what happens. Do not tell the user that the old text is gone unless the result of this command says so.

**B 的限度**

改完後，對內建 backend 的各種呼叫都成立。但敘述無法保證模型照做，`delete` 回傳的仍是一個裸數字。計畫中「Not covered」那段要照樣告訴使用者。

**C**

不做。它需要下載模型，單一小模型的一次比較證明力有限，也不是 gate。仍照流程告知使用者。

```json
{"A":{"verdict":"approve with changes","changes":["AutoMemory delete = \"Deletes nothing. Looks up stored turns with the query and only returns how many came back. That number can include turns that do not contain the query. Do not tell the user that this call deleted or forgot anything.\"; str_replace = \"Looks up stored turns with the query. Where replacing a non-empty `old` with `new` changes a returned turn and does not leave both of its fields blank, stores the changed copy. This tool does not edit or remove the original turn, so the old text can still be in the memory. Do not tell the user that the old text is gone. Returns how many copies were stored.\"","Adapter delete = \"Asks to delete the stored turns that match the query. The cantus `Memory` interface cannot delete turns; the program that runs this command decides what happens. Do not tell the user that anything was deleted unless the result of this command says so.\"; str_replace = \"Asks to replace `old` with `new` in the stored turns that the query finds. The cantus `Memory` interface cannot edit or remove a turn, so the old text can remain; the program that runs this command decides what happens. Do not tell the user that the old text is gone unless the result of this command says so.\""]},"B":"change","C":"leave out"}
```
