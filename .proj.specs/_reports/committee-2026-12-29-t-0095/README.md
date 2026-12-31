# 委員會：T-0095 的測試計畫與三個選擇（2026-12-29，計畫 `5baf791`）

依據與成員同前。使用者已同意不寫 spec；當時看到的預設值是 4096，改成 16,000 之後由協調 session 告知。各自審查；使用者沒有讀過計畫。

| 題 | 決議 | 票數 |
|---|---|---|
| 計畫 | 附修改核准 | 5：0 |
| 預設輸出上限 | 16,000，取代先前的 4096 | 3：2（Astra、Sol：8192，因為格式錯誤也會重跑，而且沒有實際的截斷率可比較） |
| 頁面上的 Gemini 模型 | 這張票改成 `gemini-3.6-flash`，並寫明沒有用真的 key 試過 | 5：0 |
| 答案被截斷時警告 | 要，適用所有 provider | 5：0 |

**計畫的修改**
1. 第 1、3 列與 stage 8 的假回應用 `{"action":{"final_answer":"ok"}}`，並斷言第一次請求就得到 `FinalAnswerAction`、答案是 `ok`。探測時用的格式少了 `action`，`Agent` 會判為 `missing_field`（Astra、Sol）。
2. 第 5 列對 `chat()` 與 `stream()` 都測 config 的合併、誰優先，以及呼叫端的物件不變（Sol、Neon）。
3. Gemini 的 `stream()` 也測：帶 `thought` 的片段、帶 function call 的片段、最後一段沒有 parts；不當掉，只輸出答案（Astra、Opus）。
4. 第 6 列加上 Gemini 3 的回應形狀：文字與 function call 帶 `thoughtSignature`，`usageMetadata` 帶 `thoughtsTokenCount`，兩個版本的 SDK 都要讀得進來。讀不進來就停下來回報，因為可能要動 `<1` 的上限（Sonnet）。
5. `notebooks/multi_provider_smoke_batch2.ipynb:57` 也用已停用的模型（Opus）。Colab 與 notebook 固定在 0.7.1，所以由協調 session 決定：先不改，記在票裡。
6. 計畫說 bridge 不收 `max_tokens`，不正確：`generate(prompt, max_tokens=…)` 會往下傳。不能調的是 `Agent`（Opus）。

**警告的文字**（取五份建議共有的部分）：`The model's answer was cut off at the output limit (stop_reason: max_tokens). It may be incomplete or empty. Try a smaller task, or ask for a shorter answer.` 頁面說明思考也算在上限內、預設值、最壞的花費，以及直接呼叫 `chat()` 時怎麼改。
