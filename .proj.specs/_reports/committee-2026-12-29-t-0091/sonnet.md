## 委員意見（T-0091）

下列結論來自讀 code，沒有執行任何東西；標「記憶」或「推論」者未經驗證。

**Q1：選 A（deprecate），排在 epic 0004。** 回傳的 dict 與官方形狀不符（`cantus/adapters/anthropic_memory.py:99-104`），B、C 都保留誤導的名稱。0.7.3 只改文件。deprecation 不急，也不值得為它擴大本版。

**Q2：選 A，進 0.7.3；B 交給 session epic 評估。**
- 說明要寫明「只計數，什麼都沒刪，資料仍在」（`cantus/protocols/memory_auto.py:98-106`）。
- 同類問題一起改：`str_replace` 說 replace，但原紀錄仍在（`:65-75`），說明沒告訴模型。

**Q3：選 A，預設 4096；B 不急。**
- `chat` 與 `stream` 都補，呼叫者給的值優先。
- 理由：夠放 JSON action 和多數長回答；Claude 3 之後的模型都接受（記憶）；費用按實際輸出計，上限本身不收錢。1024 對中文長回答偏小。
- 目前被截斷時讀者看不出原因：`bridge.py:44-45` 丟掉 `stop_reason`，截斷的 JSON 變成 `json_syntax`（`agent.py:360-369`），重試到最後印出 `MaxIterationsObservation`。每次重試都再付一次費用。
- 建議同票在 `ChatModelAsHandle` 遇到 `max_tokens` 時記一行 warning。

**Q4：進 0.7.3，與 Q3 同一張票。**
- `system_instruction`、`tools` 和其他 kwargs 都要放進 `config=`（`google.py:55-90`）。現在連 `temperature` 也會 TypeError（推論）。
- 同類錯誤在回應端（推論）：真 SDK 的 `model_dump` 會帶值為 `None` 的欄位。
  - `_translate.py:311` 可能出現 `int(None)`。
  - `:292-296` 遇到非文字、非呼叫的 part 會讀 `None["name"]`。
- `role: "function"`（`:242`）是否被 API 接受，未驗證。

**測試寫法**
- 使用真 SDK 的 client，只在 HTTP 傳輸層攔截，斷言送出的 body，並回傳真實形狀的 JSON。Anthropic 可經 `http_client=` 注入；google-genai 0.x 的攔截點要實作者確認。
- CI 跑兩組版本：最低（`anthropic==0.40.0`、`google-genai==0.3.0`）與可解析的最新版。
- 記憶：舊版 anthropic、openai 搭 httpx 0.28 會在建立 client 時失敗。若屬實要提高下限，那是相依變更，需過 stage 7。
- 現有 `test_google_adapter.py:127-141` 固定了錯的形狀，要改，列入 test plan。

**重要提醒：修完 Q3、Q4 只代表不再 TypeError，不代表 README 範例能得到答案。** `Agent` 的 prompt 沒有要求 JSON 輸出格式（`agent.py:312-328`），真實雲端模型很可能回一般文字或加 code fence，因而解析失敗（推論，各 provider 都一樣）。發版前請用真 key 跑一次；跑不了，頁面就不要寫「可運作」。根本修法屬於 0003。

**Q5：建議可以不寫 spec，保留 review。** 條件如下：
- 公開 signature 不變。
- CHANGELOG 寫明「不再不注入 `max_tokens` 預設值」這個反轉。
- 相依版本有動就做 security review。
- 這是 runtime 變更，不能走 lightweight path，要使用者明確同意。

```json
{"Q1":{"option":"A","when":"epic 0004-async-surfaces；0.7.3 只改文件"},"Q2":{"option":"A","when":"0.7.3（連同 str_replace 說明）；B 交給 session epic"},"Q3":{"option":"A","default":4096},"Q4":{"in_0_7_3":"yes","one_ticket_with_Q3":"yes","test":"真 SDK client、只攔 HTTP 傳輸層並斷言 request body、回傳真實形狀 JSON；CI 跑 extras 最低與最新版 SDK"},"Q5":"yes"}
```
