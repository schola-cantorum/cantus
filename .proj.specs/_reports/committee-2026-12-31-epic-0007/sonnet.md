**投 C**（v0.8.0 不做，維持傳 dict）。

**最強理由：** A、B 都會讓學生原本寫的防護檢查在沒有任何錯誤訊息下放行。這是安全行為悄悄改變，換來的好處目前沒有任何課程或範例用到。

**最強反對理由：** 型別註記寫 `Book`，實際收到 dict，是框架在騙初學者。越晚改，依賴 dict 的程式越多。比較表也漏了一點：「之後用 `@tool(objects=True)` 就不破壞任何東西」只在它永遠是選項時成立，之後若想改成預設，同一筆帳還要再付一次。使用者可能因此留下兩套寫法要教。

**C 若勝出，頁面上必須有這句：** 見下方 JSON。另外，alias 陷阱（缺值時靜默套用預設值）要在同一頁寫明 `populate_by_name=True`，因為 `model_validate` 那一行本身擋不住它。

```json
{"choice":"C","sentence":"即使參數標註的是 `Book`，你的 Tool 和 hook 收到的仍是模型送來的 dict；要用 `book.title`，請先寫 `book = Book.model_validate(book)`。"}
```
