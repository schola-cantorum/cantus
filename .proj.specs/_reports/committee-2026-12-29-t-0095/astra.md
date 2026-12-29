**A．approve with changes**

保留真 SDK、本機 HTTP server、兩組版本與舊版失敗驗證。只改兩處。

1. 第 1、3 列與 stage 8 的伺服器回覆改用 `{"action":{"final_answer":"ok"}}`，驗證第一次請求就得到 `FinalAnswerAction`，答案為 `ok`。探測紀錄用的 `{"final_answer":"ok"}` 缺少 `action`，已實際觸發 `missing_field`，無法當作成功案例。
2. 第 9 列加一個 Gemini 串流案例，先送 `thought=true` 的文字，再送答案，驗證串接結果只含答案。第 6 列只測 `chat()`，而 `stream()` 直接讀 `chunk.text`，兩條路徑可能出現不同結果。

**B．8192**

Claude 3 退役後，我撤回以相容性支持 4096 的理由。思考會耗用額度，`Agent` 又無法調高上限，太低可能讓學生付了八次費用仍看不到答案。

但探測只證明 16000 能送出，沒有量到教學題目在各額度下的成功率。依計畫的單價，八輪都用滿時，4096、8192、16000 的輸出費用分別約為 US$0.33、0.66、1.28。預設 prompt 又沒要求 JSON，格式錯誤也會重跑。考量學生與學校負擔，我選 8192，給思考多一倍空間，同時保留較低的單次失敗成本。

**C．yes**

本票同步更新兩份 README 與中英文 quickstart 的表格、範例。舊模型已停用，保留它會讓學生照著修好的範例操作仍然失敗。T-0092 已合入，建議 T-0095 先改，T-0091 接續。明說尚未以真正的 API key 驗證 0.x SDK 與新模型的相容性。

**D．yes**

所有供應商回報 `max_tokens` 時都警告，保留原回傳值與 Python 預設的重複警告篩選。原文漏了學生最困惑的空白回答，建議改成：

> The model reached its output limit (max_tokens). The answer may be incomplete or empty because thinking also counts toward the limit on some models.

```json
{"A":{"verdict":"approve with changes","changes":["第 1、3 列與 stage 8 使用含 action.final_answer 的回覆，驗證一次請求即取得正確的 FinalAnswerAction。","第 9 列加入 Gemini 串流的 thought=true 文字，驗證輸出只含答案。"]},"B":8192,"C":"yes","D":"yes"}
```