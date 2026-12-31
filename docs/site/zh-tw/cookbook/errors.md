# Cookbook：常見錯誤與修法（Errors）

這份文件收集學生在 cantus 上最容易踩的雷，每條都配一段觸發它的程式碼，外加一個剛好夠用的修法。出狀況時直接對號入座即可。

## 1. 呼叫不存在的 tool

LLM 拼錯 tool 名稱時，agent loop 不會 raise。`step` 會回一個 `validator_name="action_parse"` 的 `ValidationErrorObservation`，feedback 裡寫著錯誤類型並列出 agent 擁有的 tool，迴圈再把它餵回模型。本頁的範例都用一個「腳本模型」驅動 agent，讓每個錯誤都能重現：

```python
from cantus import Agent, ValidationErrorObservation, tool


class ScriptedModel:
    """代替 LLM：回覆依序來自固定清單。"""

    def __init__(self, replies: list[str]) -> None:
        self.replies = list(replies)

    def generate(self, prompt: str, **kwargs) -> str:
        if len(self.replies) > 1:
            return self.replies.pop(0)
        return self.replies[0]  # 用完之後一直重複最後一句


@tool
def search_book(topic: str) -> str:
    """搜尋目錄。"""
    return f"books about {topic}"


# LLM 產生 {"action": {"tool_name": "serch_book", ...}}  # 拼錯
agent = Agent(model=ScriptedModel([
    '{"thought": "look it up", "action": {"tool_name": "serch_book", "args": {"topic": "sci-fi"}}}',
    '{"thought": "give up", "action": {"final_answer": "no books found"}}',
]), tools=[search_book])
state = agent.run("find a science fiction novel")

# 觀察 stream：feedback 的前兩行是錯誤類型與細節
for ev in state.stream:
    if isinstance(ev, ValidationErrorObservation):
        print(ev.validator_name)
        for line in ev.feedback.splitlines()[:2]:
            print(line)
# -> action_parse
# -> error_type: unknown_tool
# -> detail: tool_name 'serch_book' not in current tool registry; available: ['search_book']
```

修法：通常不用處理。LLM 會看到那份清單，下一輪就能改用正確的名稱。如果它一直寫錯，請替 tool 取一個更簡單的名稱，或調高 `max_iterations`，讓它多幾輪機會。

## 2. Pydantic args 驗證失敗

tool 的 args schema 由 function signature 推導。如果 LLM 傳了型別錯誤的值，會被 Pydantic 擋下：

```python
from cantus import tool

@tool
def search_book(topic: str, n: int = 5) -> str:
    """搜尋目錄。"""
    return f"{n} books about {topic}"

# 觀察：傳 n="abc"
# -> ToolErrorObservation(message="args validation failed: ValidationError: ...")
```

修法：對著 `search_book.spec_for_llm()` 印出來的 `args_schema` 看 LLM 哪個欄位給錯型別。可以加 `Optional[int]` 或預設值放鬆條件。

```python
print(search_book.spec_for_llm()["args_schema"])
# -> {"properties": {"topic": {"title": "Topic", "type": "string"}, "n": {"default": 5, "title": "N", "type": "integer"}}, "required": ["topic"], ...}
```

## 3. Validator 沒回 Result

Validator 的 contract 是 **必須回 `Result`**，否則 `__call__` 會直接 raise `TypeError`。（`validator` 和 `analyzer` 是 tool 的 hook helper，不是 protocol kind——把它們掛到某個 tool 上，dispatch 時才會跑。）

```python
from cantus.hooks import validator
from pydantic import BaseModel

class Book(BaseModel):
    isbn: str

def checksum_ok(isbn: str) -> bool:
    return len(isbn) == 13  # 代替真正的 checksum

@validator
def ensure_isbn(book: Book):
    """錯誤示範：回 bool。"""
    return checksum_ok(book.isbn)  # TypeError!

try:
    ensure_isbn(Book(isbn="9780441013593"))
except TypeError as exc:
    print(exc)
# TypeError: Validator ensure_isbn must return Result, got bool
```

修法：

```python
from cantus import Result

@validator
def ensure_isbn(book: Book) -> Result:
    """驗證 ISBN checksum。"""
    if checksum_ok(book.isbn):
        return Result.success(book)
    return Result.failure("ISBN checksum 不對，請重檢數字。")
```

`Result.failure` 的字串會以 `ValidationErrorObservation` 餵回 LLM，所以要寫成「LLM 看得懂、能改」的回饋。

## 4. `@debug` 與 `@tool` 順序顛倒

`@debug` 必須在 **最外層**，因為它要 wrap 一個已經建立好的 protocol instance：

```python
from cantus import debug, tool

# 錯誤
try:
    @tool
    @debug
    def f(x: int) -> int:
        """把 x 乘以 2。"""
        return 2 * x
except TypeError as exc:
    print(type(exc).__name__)
# TypeError: @debug can only wrap a Tool or hook helper (Tool, Analyzer, Validator); got function. Make sure @debug is on top: `@debug` then `@tool`.

# 正確
@debug
@tool
def f(x: int) -> int:
    """把 x 乘以 2。"""
    return 2 * x
```

修法：永遠把 `@debug` 放最上面。Python decorator 由下往上套，`@tool` 要先把 function 變成 `Tool` instance，`@debug` 才能接到這個 instance。`@debug` 同樣可以 wrap `Analyzer` 和 `Validator` 這兩個 hook helper。

## 5. Memory 用 decorator → ImportError

Memory 是唯一 class-only 的 protocol，刻意沒有 decorator 入口：

```python
try:
    from cantus import memory
except ImportError:
    print("no @memory decorator")

try:
    from cantus import register_memory
except ImportError:
    print("no register_memory either")
```

修法：永遠繼承 `Memory` 寫 class：

```python
from cantus import Memory
from cantus.protocols.memory import Turn

class TopicMemory(Memory):
    def __init__(self):
        self.turns: list[Turn] = []
    def remember(self, turn): self.turns.append(turn)
    def recall(self, query): return [t for t in self.turns if query in t.user]
```

理由：state 沒辦法用單一 function call 表達，硬塞 decorator 反而誤導學生。

## 6. Agent loop 停不下來

LLM 如果一直回 `CallToolAction`、不回 `FinalAnswerAction`，loop 會一直跑直到 `max_iterations`。框架會在最後塞一個 `MaxIterationsObservation`：

```python
from cantus import MaxIterationsObservation

# 一個永遠不回 final_answer 的模型：
agent = Agent(model=ScriptedModel([
    '{"thought": "search again", "action": {"tool_name": "search_book", "args": {"topic": "sci-fi"}}}',
]), tools=[search_book])
state = agent.run("query", max_iterations=8)
if isinstance(state.stream[-1], MaxIterationsObservation):
    print("Hit the cap after", state.stream[-1].iterations, "iterations")
    print("Last event:", state.stream[-1].last_action_summary)
```

修法兩條路：

1. 兜底：把 `max_iterations` 設定在合理範圍（通常 5-10）。
2. 改 prompt：明確告訴模型「拿到 N 本書就回 final_answer」。

## 7. Tool-call grammar parse 失敗

LLM 沒回合法 JSON、或 thought / action 結構錯誤，`parse_tool_call` 會 raise `GrammarError`：

```python
from cantus.grammar.tool_call import parse_tool_call, GrammarError

raw = '{"thought": "ok"}'  # 缺 action
try:
    parse_tool_call(raw)
except GrammarError as e:
    print(e)  # -> missing required keys 'thought' or 'action'
```

你應該看到，第 1 到 7 節可執行的範例合起來：

```text
action_parse
error_type: unknown_tool
detail: tool_name 'serch_book' not in current tool registry; available: ['search_book']
Validator ensure_isbn must return Result, got bool
TypeError
no @memory decorator
no register_memory either
Hit the cap after 8 iterations
missing required keys 'thought' or 'action'
```

常見原因：

- LLM 把 `thought` 寫成 list / dict（必須是字串）。
- `tool_name` 不是 registry 裡任何 tool 的名稱（或不在 `build_schema(registry)` 的 enum 裡）。
- `args` 寫成 string 而非 object。

修法：用 `outlines` / `xgrammar` 套上 `build_schema(registry)` 的 schema 強制約束 decoding；或在 prompt 給 few-shot 範例。

## 8. 空 FinalAnswer 與小模型 robustness

### 已知限制：預設 prompt 路徑沒有任何輸出（OQ-015）

用 `mount_drive_and_load` 載入的 4-bit Gemma 4 E2B，在 Colab 上每一次有紀錄的執行裡，預設的 prompt 路徑都完全沒有輸出。每一次模型輸出都是空字串，每一輪都變成 `error_type` 為 `json_syntax` 的 `action_parse` 錯誤，`agent.run` 最後以 `MaxIterationsObservation` 結束，沒有呼叫任何 tool，也沒有最終答案。這和下面防護機制處理的「空的 `final_answer`」是不同的問題：這裡是模型的整段輸出都是空的，所以什麼都解析不出來。cantus 0.6.0 與測過的改名 build 都有這個問題。cantus 0.7.0 帶著這個已知限制發佈：從 T4 上測過的那個 build 之後，prompt 組裝（`cantus/core/agent.py`，以及它用到的 `cantus/core/registry.py` tool 規格）、grammar（`cantus/grammar/`）與 loader（`cantus/model/`）都沒有變動（以 `git diff fdf6359..0427e97` 驗證），所以 0.7.0 的行為相同（推論；0.7.0 本身沒有在 Colab 上跑過）。cantus 0.7.1 也有這個問題（同樣是推論，沒有在 Colab 上跑過）：從 0.7.0 之後，這些檔案只有 `cantus/model/` 改了安裝提示、docstring 和一處型別標註，其他都沒有變動。

- **已驗證**：在 Colab 的 L4 與 T4 上（transformers 5.22.1、torch 2.14.1、greedy decoding、五個 query、`max_iterations=12`），每次執行的 120 個輸出全部是空的；`cantus-agent==0.6.0` 與測過的改名 build（L4 用 `c7a4888`，T4 用 `fdf6359`）都一樣。
- **在 L4 上、針對一個 prompt 驗證過**：生成的第一個 token 有 0.94 的機率是 end-of-turn token，所以 greedy decoding 什麼都不會回；用模型預設的 sampling 跑五次，也都沒有輸出。同一個 prompt 套上 tokenizer 的 chat template 後，模型會用它自己的 tool-call 格式回答，cantus 的 parser 不接受這個格式；不套 chat template、只在後面加一行指示時，模型會回一個 JSON 物件。
- **在 T4 上驗證過**：模型與 loader 在 agent loop 之外是正常的；載入模型後，用一個寫明想要什麼輸出的純文字 prompt 生成，會得到文字。
- **未驗證**：notebook 預設的 E4B（從來沒有在這條路徑上跑過）；T4 上的原因（T4 沒有做診斷）；T4 上的預設 sampling；其他套件版本（學生 notebook 安裝 `transformers` 時沒有固定版本）。
- **在程式中驗證過**：除非 `Soul` 有提供，`Agent` 送出的是一個沒有套 chat template、也沒有說明輸出格式的純 JSON 字串，`ModelHandle.generate` 照原樣 tokenize，沒有任何 grammar 約束。
- **推論，沒有實際執行**：原因和 variant 無關。所以預期 E4B 不會不同，多 retry 或調高 `max_iterations` 也預期沒有幫助。
- Colab 以外的 4-bit 路徑用的是同一個 loader，但沒有跑過。這裡也不對「用 `load_chat_model` 載入、再包進 `ChatModelAsHandle` 的模型」做任何主張；它們同樣沒有為這個問題跑過。

修正預計在之後的版本推出，追蹤編號是 repository 裡 `.proj.specs/OPEN-QUESTIONS.md` 的 OQ-015。

### 給確實有輸出的模型的防護機制

本節其餘內容說明這些防護機制，不能當作 E2B 或 E4B 在預設路徑上可以運作的證據。

如果小模型確實有輸出（例如 prompt 路徑可以正常運作時的 Gemma 4 E2B，2B 參數量），可能會踩到這個雷：`agent.run` 第一輪就回 `FinalAnswerAction(answer="")`，loop 當場結束，一個 tool 都沒呼叫過。表面上看，agent 什麼事都沒做就交卷了。

一種解釋是小模型的偷懶習性：呼叫端如果接上了 grammar-constrained decoder，sub-3B 模型在這種解碼下特別愛走捷徑（預設的 prompt 路徑沒有接上，見上面的已知限制）——`final_answer` 既然吃任意字串，那最省 token 的合法輸出，當然就是空字串。v0.1.2 把這條捷徑分兩層堵掉，外加兩條給呼叫端的實用配套。

先講堵漏的兩層。第一層在 schema：`cantus/grammar/tool_call.py` 的 `build_schema()` 給 `final_answer` 欄位加上 `{"type": "string", "minLength": 1}`，`outlines` / `xgrammar` 這類 grammar-constrained decoder 在生成階段就不會吐出空字串。預設的 `ModelHandle` 沒有用這類 decoder，這一層只在呼叫端自己接上時才有作用。第二層是 runtime 檢查。預設的 `agent.run` 本來就沒有接 grammar-constrained decoder，所以實際作用的是這一層（自己直接呼叫 `agent.step()`、或測試時塞了 mock model 也是）：`_parse_action()` 解析完會做一次 `final_answer.strip() != ""` 檢查，沒過就 append 一筆 `ValidationErrorObservation(validator_name="non_empty_final_answer", feedback="FinalAnswerAction.answer must be non-empty after str.strip(); call a tool or write a substantive answer")` 進 `state.stream`，下一輪會把這段 feedback 給模型看，直到 `max_iterations` 見底。

`cantus/grammar/tool_call.py` 的 `parse_tool_call` 遇到空的 `final_answer` 時（檢查的是長度，不是 `strip()`），會丟出 `GrammarError`，不帶這個 `validator_name`。

接著是兩條配套。第一條（適用於確實有輸出的模型）：sub-3B 模型建議把 `max_iterations` 開到 `12`。`Agent.run` 預設 `max_iterations=8`，對 4B 以上的模型綽綽有餘；但 sub-3B 那一票（Gemma 4 E2B、其他 2B 級的 instruct 變體）可能前 8 次 retry 全砸在空答上，根本來不及生出像樣的回覆。caller 顯式傳 `max_iterations=12` 就是多留幾次機會給它收斂：

```python
state = agent.run("找一本科幻小說", max_iterations=12)
```

這是呼叫端自己覆寫的設定，不是框架 default——4B 以上的模型，`8` 就夠了，別動。不過在 Colab 上用 4-bit E2B 走預設 prompt 路徑時，這招沒有用：上面已知限制裡的那幾次執行，用的就是 `max_iterations=12`，一樣沒有輸出（E4B 未驗證）。

第二條配套是觀測用的：拿 `state.stream.replay()` 把整段 retry 攤開來看。在生出非空答之前，stream 會夾進一筆或多筆 `ValidationErrorObservation(validator_name="non_empty_final_answer", ...)`，replay 出來就是一條清楚的軌跡。下面的 replay 是示意，不是實際執行的紀錄；在預設路徑上，Colab 的 4-bit Gemma 目前預期不會產生這樣的軌跡（見上面的已知限制）：

<!-- vv:skip: needs Colab and Google Drive -->
```python
from cantus import Agent, mount_drive_and_load

handle = mount_drive_and_load(variant="E4B")
agent = Agent(model=handle, tools=[search_book])
state = agent.run("找一本詩集", max_iterations=12)
print(state.stream.replay())
# [0] Action :: CallToolAction :: CallToolAction(thought='...', tool_name='search_book', args={'topic': '詩集'})
# [1] Observation :: ToolObservation :: ToolObservation(tool_name='search_book', result='5 books about 詩集')
# [2] Observation :: ValidationErrorObservation :: ValidationErrorObservation(validator_name='non_empty_final_answer', feedback='FinalAnswerAction.answer must be non-empty ...')
# [3] Action :: FinalAnswerAction :: FinalAnswerAction(thought='...', answer='找到 5 本詩集。')
```

最後提醒一點：stream 裡冒出 `ValidationErrorObservation(validator_name="non_empty_final_answer", ...)` 表示下一輪會把 feedback 給模型看；框架不會自動重跑（見 Agent 頁）。但如果每一輪都是 `json_syntax` 的 `action_parse`，原始輸出又是空的，那就是上面的已知限制，換 E4B 或加 retry 預期都不會好轉（推論）。對確實有輸出的模型來說，要是同一個 `agent.run` 內 `non_empty_final_answer` 條目連續出現三次以上，與其再往上加 retry，不如換一個確實有輸出、大一點的模型，通常更省事。在已知限制修好之前，透過 `mount_drive_and_load` 載入的 E4B 不算在內（推論）。
