**A. 計畫：有條件核准，只改一處。**
第 6 列要加一個案例：照 Gemini 3 實際回應的形狀，在文字 part 和 function call part 帶 `thoughtSignature`，`usageMetadata` 帶 `thoughtsTokenCount`，在 0.3.0 和 0.8.0 上都要得到 `ChatResponse`。
憑記憶：0.x SDK 的回應型別不接受未知欄位（`extra="forbid"`），Gemini 3 即使不用 tool 也可能回 signature。`probe.txt` 裡看不到這種案例。假 server 若沒有它，測試全過，真的回答卻可能丟 `ValidationError`。如果確實失敗，就停下來回報，因為可能得放寬 `<1` 的版本上限。

**B. 預設值：16000。** 我依新事實改掉 4096。
- thinking 算在上限內。上限太低時回答是空的，`Agent` 仍會跑滿最多 8 輪，錢照付卻沒有結果。
- 上限只是天花板，正常的短回答不會因此變貴。
- 最壞情況依計畫估算，每次執行的輸出費用約 $1.28（4096 時約 $0.33）。學生目前無法自己調整，文件要寫明這一點和最壞花費。

**C. Gemini 名稱：這張票就改（yes）。** README 現用的模型依作者查證已停用，修好 adapter 後範例仍跑不起來就沒有意義。前提是上面的案例通過。文件不可宣稱已用真的 key 驗證，並和 T-0091 講好先後順序。

**D. warning：要（yes）。** 現有文字方向正確，但學生看了不知道後果，也不知道能做什麼。建議改成：
> "The model's answer was cut off at the output limit (stop_reason max_tokens), so it may be incomplete or empty. Agent may be unable to read it and ask again, and a hosted provider bills every try. Try a smaller task or ask for a shorter answer."

```json
{"A":{"verdict":"approve with changes","changes":["Row 6: add a Gemini 3 shaped answer (thoughtSignature on a text part and on a functionCall part, thoughtsTokenCount in usageMetadata) and require a ChatResponse on google-genai 0.3.0 and 0.8.0; if the SDK rejects it, stop and report before changing page model names, because the <1 bound may have to move."]},"B":16000,"C":"yes","D":"yes"}
```
