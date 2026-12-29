# 委員會：T-0096 的測試計畫與說明文字（2026-12-29，計畫 `f0224a7`）

使用者已同意不寫 spec，並委由委員會審定計畫。各自審查；使用者沒有讀過計畫；協調 session 只彙整。

**決議：附修改核准，5：0。** 文字要改 5：0。用本機小模型比較新舊文字：不做，5：0（作者擱置的 O15，會告知使用者）。

**文字**（協調 session 由五份建議合成；共同點是不成立的句子要拿掉，三位要求直接告訴模型不要說已刪除：Sonnet、Sol、Astra）

| 位置 | 文字 |
|---|---|
| `AutoMemory` 的 `delete` | Deletes nothing. Looks up stored turns with the query and only returns how many came back. That number can include turns that do not contain the query. Do not tell the user that anything was deleted. |
| `AutoMemory` 的 `str_replace` | Looks up stored turns with the query. For each one that contains `old`, stores an edited copy with `old` replaced by `new`. Stores no copy if `old` is empty or if the copy would be blank or unchanged. Does not edit or delete the original turn, so the old text can still be in the memory. Do not tell the user that the old text is gone. Returns how many copies were stored. |
| adapter 的 `delete` | Asks to delete the stored turns that match the query. A cantus Memory cannot delete turns; the program that runs this command decides what happens. Do not tell the user that anything was deleted unless the result says so. |
| adapter 的 `str_replace` | Asks to replace `old` with `new` in stored turns. A cantus Memory cannot edit or delete the original turns on request, so the old text can remain; the program that runs this command decides what happens. |

作者若發現其中一句對某個 backend 或某次呼叫不成立，就停下來回報，不自行改寫。兩個 `query` 的說明不變（Astra、Sol 主張改成中性的說法）。

**測試**
1. 第 5 列加上三種不存副本的情況：`old` 是空字串、`old` 等於 `new`、替換後兩欄都空白，結果都是 0（Astra、Opus）。
2. 第 4 列的 `MarkdownMemory` 加一個查得到的查詢，並比對整個檔案前後相同；變異是計數後刪掉符合的 turn（Opus、Neon）。
3. `AutoMemory.tools` 與 `_StrReplaceTool` 的 docstring 有同樣不成立的說法，一起改（Opus）。

**限制：** `delete` 的結果仍然只是一個數字，模型還是可能說「已刪除」。
