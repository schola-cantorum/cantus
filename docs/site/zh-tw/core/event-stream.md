# EventStream：一次執行的單一紀錄

`EventStream` 記錄 agent 在一次執行裡做過的每一件事。它 **append-only（只能往後加）**、嚴格按時間先後排序，而且在你的程式結束之前都可以重播。OpenHands 管這叫 event stream；LangGraph 叫它 trace。在 cantus 裡，它就是包在 list 外面薄薄一層 wrapper，如此而已。

## 介面

<!-- vv:skip: interface sketch with abbreviated signatures, not valid Python -->
```python
@dataclass
class EventStream:
    events: list[Event] = field(default_factory=list)

    def append(event)        # 只接受 Action / Observation；其他型別會 raise TypeError
    def __iter__()           # for event in stream
    def __len__()            # len(stream)
    def __getitem__(i)       # stream[0] / stream[-1]
    def replay() -> str      # 回傳人類可讀的多行字串（不會印任何東西）
```

`Event = Action | Observation`。注意 `replay()` 只「回傳」字串，要不要印出來是 caller 自己決定的事。正是這個分工，讓 `Inspector` 可以把同一個 stream 送到任何 IO 目標（stdout、檔案，或一個 `StringIO`）。

不跑 agent 也可以手動組一個 stream，直接看契約長什麼樣：

```python
from cantus import EventStream, CallToolAction, ToolObservation

stream = EventStream()
stream.append(CallToolAction(thought="add them", tool_name="add", args={"a": 1, "b": 2}))
stream.append(ToolObservation(tool_name="add", result=3))
print(len(stream))
print(stream.replay())

try:
    stream.append("not an event")
except TypeError as exc:
    print(exc)
```

你應該看到長度、兩行 replay（每個事件一行，從 `[0]` 開始編號）與 `TypeError` 訊息：

```text
2
[0] Action :: CallToolAction :: CallToolAction(thought='add them', tool_name='add', args={'a': 1, 'b': 2})
[1] Observation :: ToolObservation :: ToolObservation(tool_name='add', result=3)
EventStream only accepts Action or Observation, got str
```

## Action 階層

每個 `Action` 都是 `frozen` 的 dataclass：欄位不能重新指定。stream 的用途是記下「發生過什麼」，不是一張可以隨手塗改的草稿紙。

```
Action (base, thought: str)
├── CallToolAction(tool_name: str, args: dict)
└── FinalAnswerAction(answer: str)
```

- `CallToolAction`：LLM 決定要「呼叫某個 tool」。
- `FinalAnswerAction`：LLM 決定「夠了，回答使用者吧」，順手結束整個 loop。

## Observation 階層

```
Observation (base, frozen)
├── ToolObservation(tool_name, result)                # 成功
├── ToolErrorObservation(tool_name, message)          # tool、hook 或引數驗證失敗
├── ValidationErrorObservation(validator_name, feedback)  # 給模型下一輪看的 feedback
└── MaxIterationsObservation(iterations, last_action_summary, partial_state)  # loop 跑到上限了
```

每一個 Observation 都帶著足夠的上下文，讓 LLM 在下一輪 prompt 裡看得懂剛剛發生了什麼事。舉個例子，agent 有 tool、模型卻點了一個不在其中的名稱時，`ValidationErrorObservation.feedback` 會把可用的 tool 名稱列出來，這樣模型就能自己修掉打錯的字。

## 為什麼要 frozen

frozen 的事件建立之後，欄位就不能再重新指定；`EventStream` 也沒有任何方法能更改或移除事件。這樣可以擋掉一些不小心的修改，但不是全部：事件裡的 list 或 dict，內容仍然改得動。最常見的是 tool 的回傳值，因為 stream 裡放的就是 tool 回傳的那個物件。如果你的程式之後改了它，`Inspector(stream).replay()` 顯示的會是改過的值。想避免這種情況，請讓 tool 回傳一份複本（裡面還有其他 list 或 dict 時，用 `copy.deepcopy`）。

stream 只存在記憶體裡：程式結束或 notebook 重新啟動之後就沒了。想改天再看，請照[實務小技巧第 6 節](../cookbook/tips.md)的做法，把 trace 存成檔案。
