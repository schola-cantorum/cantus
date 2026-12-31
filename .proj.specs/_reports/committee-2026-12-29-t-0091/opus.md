**先說結論**

Q1 選 A（在 0004）。Q2 選 A（0.7.3）。Q3 選 A，預設 4096，另加截斷警告（0.7.3）。Q4 在 0.7.3 修，和 Q3 同一張票。Q5 可以免 spec，但有範圍限制。

我只讀了程式碼，沒有執行。標「記憶」的是憑記憶，標「推論」的是由程式碼推得。

**Q1：A，在 epic 0004**

- 回傳的 dict 是 cantus 自訂的格式（`cantus/adapters/anthropic_memory.py:99-104`）。B 和 C 都會留下誤導的名稱。
- 棄用屬於公開介面，要由使用者決定，不必擠進 0.7.3。這段期間由 T-0091 的文字說明實情。
- 替代寫法是 `AutoMemory(backend).tools`，它在 Anthropic 上要等 Q3 修好才能用。先修 Q3，再叫人搬過去。

**Q2：A，在 0.7.3**

- 說明改成「只計算符合的筆數，不會移除任何內容；不要告訴使用者已刪除」。名稱、簽章與回傳型別都不變。
- 同票改 `str_replace`。它對模型說 "replace"、"turns replaced"（`cantus/protocols/memory_auto.py:67-69`），原文其實還在（`:61-62`）。學生要求更正電話時，舊號碼一樣留著。
- `anthropic_memory.py:94` 有同一句話，一起改。
- 真正的刪除（B）留給 session 的 epic。

**Q3：A，預設 4096，`chat()` 和 `stream()` 都要**

- 寫成 `{"max_tokens": 4096, **kwargs}`，呼叫者給的值優先。
- 1024 太小：JSON 動作含 `thought` 和參數，中文長答案容易被截斷。
- 更大有風險：Claude 3 一代的輸出上限是 4096，再大會被拒；非串流請求設得很大時，SDK 也會拒絕（皆為記憶）。
- 費用按實際輸出計算，上限本身不收費（記憶）。預設 8 次迭代，最壞約 3.3 萬個輸出 token。
- B 是新的公開參數，留給有 spec 的 epic。

截斷時，讀者現在看不到真正的原因：
- `ChatResponse.stop_reason` 有 `max_tokens`，但 bridge 只回傳 `content`，把它丟掉了（`cantus/model/bridge.py:45-46`）。
- 半截 JSON 變成 `json_syntax` 錯誤（`cantus/core/agent.py` 的 `_parse_action`），Agent 會一直重試到用完次數。

因此建議同票在 bridge 加一個 `warnings.warn`：`stop_reason == "max_tokens"` 時，說明答案被輸出上限截斷。不丟例外，也不改回傳值。這對所有會回報截斷的供應商都有效。

**Q4：0.7.3 修，與 Q3 同一張票**

兩者的原因相同（fake 接受任何參數），測試工具也共用。修法：
- `system_instruction`、`tools` 和其他生成參數都放進 `config`。
- 呼叫者自己傳的 `config`（dict 或物件）要合併，不能覆蓋；不帶 system 時，這種用法現在應該可行（推論）。
- `google.py:9` 與 `_translate.py:227-228` 的說明也寫錯，一起改。

**回應端也有同類問題（推論）。**真 SDK 的物件經 `model_dump()` 後，沒有值的欄位是 `None`，鍵仍然存在：
- `candidates_token_count` 為 `None` 時，`int(None)` 會丟 TypeError（`_translate.py:309-312`）。輸出為空或被擋下時可能發生。
- 既非文字也非函式呼叫的 part，會走到 `None["name"]`（`:294-300`）。

只修請求端，可能換個地方再壞。

**測試的樣子**
1. 用真的 SDK，不換掉 `sys.modules`，也不換 client 類別。在 127.0.0.1 開標準函式庫的 HTTP server，用 `base_url`（Google 用 `http_options`）指過去。這樣不依賴 SDK 內部用哪個 HTTP 套件。
2. 照 README 執行 `Agent(...).run("hi")`，有無 `system` 各一次，加上 `tools` 和 `stream()`。檢查 server 收到的 JSON，並由 server 回傳真實格式的回應，含截斷與缺欄位。
3. SDK 沒安裝時，CI 必須失敗，不可 skip。
4. 改掉把錯誤寫死的測試：`tests/providers/test_google_adapter.py:127-141`、`:166-173`。其餘 fake 改用真 SDK 的簽章檢查參數。
5. 最低與最新版都跑：anthropic 0.40.0 和 0.125.0，google-genai 0.3.0 和 0.8.0。本票先在隔離環境各跑一次並留紀錄，常設 job 交給 T-0034（`lowest-direct`，現在等 T-0072）。

下限版可能根本跑不起來：anthropic 0.40.0、openai 1.50 遇到 httpx 0.28 以上，建立 client 時會因 `proxies` 失敗（記憶）；lock 裡的 httpx 是 0.29.0。若證實，就提高下限，並做 stage 7。

**其他同類的地方**
- Groq 的測試也換掉整個 SDK 模組；openai、groq 目前只證實連得到網路，回應端沒驗過。建議用同一個 server 補測。
- MLX 一律回報 `end_turn`（`cantus/model/providers/mlx.py:85-88`），而 `mlx_lm` 預設約 256 token（記憶），所以會無聲截斷，上面的警告也抓不到。另開一張票。
- dspy、langchain、openhands 的測試也用假模組，歸 0004。

**Q5：建議可以免 spec，保留審查**

這是把已公布的範例修到能用，不加公開符號或參數。但它改了執行行為，不符合輕量路徑（ADR-0012），所以要使用者明確同意這次例外。條件：
- 分兩張票：Q2 一張，Q3 與 Q4 一張。
- 保留測試計畫核准、`/code-review`、安全審查、真 SDK 驗證與 CHANGELOG。CHANGELOG 要寫明 4096 與新警告。
- 範圍一旦碰到新參數、真正的刪除或棄用，就停下來走 spec。
- 沒有金鑰就不能說「供應商已驗證」，只能說「真 SDK 對本機 server 通過」。發版前最好由使用者用自己的金鑰各跑一次。

```json
{"Q1":{"option":"A","when":"epic 0004-async-surfaces；在此之前由 T-0091 的文字說明"},"Q2":{"option":"A","when":"0.7.3，獨立小票，同時改 str_replace 與 anthropic_memory.py:94 的說明；B 留給 session epic"},"Q3":{"option":"A，另在 bridge 加截斷警告；B 留給有 spec 的 epic","default":4096},"Q4":{"in_0_7_3":"yes","one_ticket_with_Q3":"yes","test":"真 SDK 對 127.0.0.1 的 HTTP server，照 README 執行 Agent.run（有無 system、tools、stream），檢查實際送出的 JSON，並解析真實格式的回應（含截斷與 None 欄位）；extras 允許的最低與最新版 SDK 都跑，缺 SDK 時 CI 失敗而非 skip"},"Q5":"yes"}
```
