# Agent：核心迴圈

`Agent` 是整個框架各部件交會的地方：它把 model 的決策、registry 的 dispatch、以及 EventStream 的記錄，全部串成一個有邊界的迴圈來驅動。Agent 本身不持有任何 conversation state——所有狀態都活在 `AgentState.stream` 裡，所以每次呼叫 `run` 都是從一張白紙開始。

## Class signature

<!-- vv:skip: class signature excerpt, method bodies omitted -->
```python
@dataclass(init=False)
class Agent:
    model: ModelHandle                    # 任何具備 .generate(prompt) -> str 的物件
    soul: "Soul | None"                   # 選用：接在 prompt 前面的身分

    def __init__(self, model, tools=None, *, soul=None): ...   # tools：一個 tool 的 list，或一個 Registry

    @property
    def registry(self) -> Registry: ...   # agent 的 tool，以 Registry 的形式
```

建構子是 `Agent(model, tools=None, *, soul=None)`。`tools=` 可以給一個 tool 的 list，agent 會把它們複製進一個新的 `Registry`；也可以給一個 `Registry`，agent 就直接使用它，之後加進那個 `Registry` 的 tool 也會傳到 agent；`agent.registry` 回傳的就是它。建立 agent 時沒有給 `tools=`，它會退回使用全域 registry：舊版程式碼（可能在你用的函式庫裡）會把 tool 放進那裡，之後放進去的 tool 它也看得到；詳見 Tool 頁的[遷移說明](../protocols/tool.md#migrating-from-skill)。

`ModelHandle` 是一個 `Protocol`，最小介面只要求 `generate(prompt: str, **kwargs) -> str`。Gemma 4 loader 回傳的物件天生就符合這個介面；測試時則可以塞一個同樣符合這份 protocol 的 `MockModel` 進來。

## `step(state) -> Action | Observation`

`step` 是那個正規的「單步決策函式」。它收下一個 `AgentState`，組出 prompt，丟給 model，再把 model 的回覆解析成 `CallToolAction` 或 `FinalAnswerAction`。

當回覆不是合法 JSON——或是雖然解析得出來，卻沒通過檢查——`step` **不會**默默退回成 `FinalAnswerAction(answer=raw)`。它改為回傳一筆 `ValidationErrorObservation`，這樣迴圈就絕不會從一段無法解析的文字裡硬掰出一個答案。解析這條路徑會嚴格區分以下幾種情況：

- JSON 格式錯誤 → `validator_name="action_parse"`、`error_type: json_syntax`
- `action` 物件裡 `tool_name` 與 `final_answer` 兩者都缺 → `validator_name="action_parse"`、`error_type: missing_field`
- 有給 `tool_name`，但它不在目前（非空）的 registry 裡 → `validator_name="action_parse"`、`error_type: unknown_tool`
- 有給 `final_answer`，但經過 `str.strip()` 後是空字串 → `validator_name="non_empty_final_answer"`

正因為 `step` 可能回傳兩種分支，呼叫端必須同時處理 `Action` 與 `Observation`。run 迴圈不管拿到哪一種，都會直接把它 append 到 EventStream 上。

## `run(workflow_or_query, query=None, max_iterations=8, max_retries=3)`

```python
from cantus import Agent, ChatModelAsHandle, load_chat_model

model = ChatModelAsHandle(load_chat_model("openai/gpt-4o-mini"))  # under docs tests: cantus_docs_model()
agent = Agent(model=model)
state = agent.run("What's the weather in Taipei on 8/15?")
print(type(state.stream[-1]).__name__)
```

沒有給任何 tool 時，模型無事可叫，只能直接作答，所以 stream 的最後一個事件就是 final answer。你應該看到：

```text
FinalAnswerAction
```

第一個位置參數叫 `workflow_or_query` 只是為了向前相容，迴圈並不會使用 workflow 物件：直接把 query 字串傳進去（或用 `query=`）即可。`cantus.workflows` 的 building block 各自透過 `.run(input)` 執行，不會經過 `Agent.run`。

`run` 回傳一個 `AgentState`，裡面帶著 `query` 與 `stream`。迴圈的運作方式如下：

1. 呼叫 `step()` 取得一筆 `Action`（或 `Observation`），append 進 stream。
2. 如果它是 `FinalAnswerAction` → 立刻 return。
3. 如果它是 `CallToolAction` → 透過 registry 把它 dispatch 出去，把回傳值包成一筆 `Observation`，再 append 進 stream。
4. 如果結果是 `ValidationErrorObservation` → 不會自動重跑任何東西；這個 observation 留在 stream 上，下一輪會把 feedback 攤給 LLM 看，讓它自己修正。
5. 如果跑滿 `max_iterations` 都還沒收到 `FinalAnswerAction` → append 一筆 `MaxIterationsObservation` 後 return。

預設額度是 `max_iterations=8` 與 `max_retries=3`。目前真正限制迴圈的只有 `max_iterations`：`max_retries` 會被接受，但每次驗證失敗都只是用掉一次 iteration，所以改它不會改變一次 run 的結果。確實有輸出的小模型，可能會短路成一個空的 `final_answer`；遇到這種模型，呼叫端可以傳 `max_iterations=12`，給迴圈多一點空間收斂。這是呼叫端自行覆寫的設定，不是框架的預設值。不過它對 Colab 上 4-bit Gemma 的已知限制預期沒有幫助：在那裡，每一次有紀錄的 E2B 執行，預設的 prompt 路徑都沒有輸出（E4B 未驗證），詳見[常見錯誤 → 已知限制（OQ-015）](../cookbook/errors.md#已知限制-預設-prompt-路徑沒有任何輸出-oq-015)。

## 三種錯誤閉環

| Observation                    | 觸發時機                          | LLM 會看到的訊息                                  |
| ------------------------------ | --------------------------------------- | ----------------------------------------------------- |
| `ToolErrorObservation`         | 某個 tool 或它的 hook 拋出例外；引數驗證失敗；agent 沒有任何 tool，模型卻要呼叫 tool | 例外的型別與訊息，或是說明這個 tool 沒有註冊 |
| `ValidationErrorObservation`   | 某個 validator 回傳 `Result(ok=False)`，或模型的回覆解析失敗（agent 有 tool 時，也包含模型寫了這個 agent 沒有的 tool 名稱） | 那段 `feedback` 字串；下一輪由模型自己決定怎麼做 |
| `MaxIterationsObservation`     | 跑滿 `max_iterations`             | `iterations`、`last_action_summary`，以及一份深拷貝的 `partial_state`；迴圈到此結束 |

tool 或 hook 拋出的例外、沒通過驗證的引數，以及解析失敗的模型回覆，都會進到 stream，這次執行會繼續下去。少數情況下，`agent.run` 自己還是會拋出例外。舉兩個例子：模型的回覆裡有一個好幾千位數的數字；或是某個 tool 回傳了 Python 無法複製的物件（例如 `threading.Lock`），這次執行後來又跑滿 `max_iterations`。模型本身拋出的例外會讓執行中斷：如果 `model.generate` 拋出例外，例如網路斷線或 API key 錯誤，`agent.run` 會拋出同一個例外，你也拿不到 `AgentState`。模型出錯時想讓程式繼續跑，請用 `try` / `except` 包住 `agent.run`。沒有給 query 時，`run` 也會拋出例外。
