**立場：計畫的方向與測試做法正確，附兩項修改後核准。** 我只讀了檔案，沒有執行任何東西。

**A. approve with changes**

已核對：`Agent.step` 只呼叫 `generate(prompt)`；兩個 adapter 的錯誤位置、Gemini reader 對 `None` 的處理，都與 probe 相符。

1. **第 6 列只測 `chat()`，要補 `stream()`。** 修好後，`stream(tools=…)` 第一次送得出去，但 adapter 讀的是 `chunk.text`。憑記憶，0.x SDK 的 `.text` 遇到 `function_call` 會丟 `ValueError`，舊版也可能把 thought 併入文字；probe 只試過純文字的串流。不補的話，請求端全綠，讀回答時仍可能當掉。
2. **`notebooks/multi_provider_smoke_batch2.ipynb:57` 也用已停用的 `gemini-2.0-flash`，** 計畫漏列。

另有一處事實要更正，不算修改要求：計畫說 bridge 不收 `max_tokens`，其實 `ChatModelAsHandle.generate(prompt, max_tokens=42)` 會往下傳（`tests/test_bridge.py:83`）。不能調的是 `Agent`。

**B. 16000**

- 上限不是固定費用，正常回答用多少付多少。4096 省到的，主要是失控時的錢。
- 上限太低時，thinking 可能先用完額度，學生付了錢卻拿到空字串。`Agent` 又會重試，最多 8 輪都可能白付，而且無法從 `Agent` 調高。
- 最壞情況依計畫的單價約 1.28 美元，4096 約 0.33 美元，8192 約 0.66 美元。差額可以接受，何況第一次截斷就有 warning，學生能中途停下。
- 16000 低於 SDK 非串流的門檻 21,333。憑記憶，SDK 對少數舊的 Opus 4 另有 8,192 的非串流限制；實作時請查 0.125.0 的表，若仍有供應中的 model 受限，寫進 docstring。
- 文件要寫明預設值、thinking 也算在內，以及直接呼叫 `chat()` 時如何改小。

**C. yes**

在本票改成 `gemini-3.6-flash`：兩份 README、provider quickstart 與 zh-tw 鏡像，加上那本 notebook。舊名稱不改，README 的 Gemini 範例修好 adapter 後仍得不到回答。測試裡的舊名稱只是字串，不必動。沒有用真的 key 試過，CHANGELOG 要照實說。T-0091 列出的頁面與這些檔案不重疊，它不必等本票；T-0092 若改到同一頁，本票先合入。

**D. yes，但文字要改**

對所有 provider 都警告是對的，否則學生只看到 `json_syntax`，會以為是自己的 prompt 寫錯。原文沒提到「可能是空的」，也沒說能做什麼。建議：

> The model's answer was cut off at the output limit (stop_reason: max_tokens). It may be incomplete or empty. Try a smaller task, or ask for a shorter answer.

Python 預設的 filter 會讓同一個 notebook kernel 的第二次 `run` 不再顯示，文件請寫一句。第 8 列要明確設定 `default` filter 或用子行程測，因為 pytest 會改掉 filter。

```json
{"A":{"verdict":"approve with changes","changes":["Row 6: also cover GoogleChatModel.stream() with the real SDK, lowest and newest: a chunk with a function_call part, a chunk with a thought part, and a last chunk without parts. No crash, only answer text is yielded, and thoughts are not in it; fix the reader of stream() where a case is red.","Row 10 and question 2: add notebooks/multi_provider_smoke_batch2.ipynb (line 57, google/gemini-2.0-flash) to the files whose Gemini model name changes to gemini-3.6-flash."]},"B":16000,"C":"yes","D":"yes; text: \"The model's answer was cut off at the output limit (stop_reason: max_tokens). It may be incomplete or empty. Try a smaller task, or ask for a shorter answer.\""}
```
