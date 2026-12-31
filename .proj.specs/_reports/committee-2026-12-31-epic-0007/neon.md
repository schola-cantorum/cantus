我投 **C**。

**最強支持理由**：A 讓加上 hook 就破壞正常 Tool，違背教學直覺；B 在 HTTP 仍傳 `dict`，未真正統一，反而帶來檢查靜默失效與 `exclude=True` 外洩。把連三輪出嚴重問題的旁支移出 Epic 0007，能守住本地、hook、`allow_tool` 與 HTTP 一致。

**最強反對理由**：提案方忽略型別工具衝突——`book: Book` 實收 `dict` 會讓 IDE 與 `mypy` 顯示錯誤，也背離 FastAPI 等慣例；錯過 1.0 前無人使用的窗口，日後改以 `@tool(objects=True)` 恐留雙模式債。

**文件必留一句話**：Tool 參數標註為 `Book` 時仍傳入已驗證的 `dict`（本地、hook 與 HTTP 一致）；要操作物件請先呼叫 `book = Book.model_validate(book)`，含 alias 時模型須設 `populate_by_name=True`。

```json
{"choice":"C","sentence":"Tool 參數標註為 `Book` 時仍傳入已驗證的 `dict`（本地、hook 與 HTTP 一致）；要操作物件請先呼叫 `book = Book.model_validate(book)`，含 alias 時模型須設 `populate_by_name=True`。"}
```
