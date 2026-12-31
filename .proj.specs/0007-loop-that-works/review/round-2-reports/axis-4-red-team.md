# Stage 3 對抗式審查：epic 0007，axis 4（Red team），第 2 輪

封包：commit `226d3ef3`（`git log -1` 核對過）。

## 1. Inputs read

| # | 封包項目 | 狀態 |
|---|---|---|
| 1、2 | `spec.en.md`、`traceability.md` | read |
| 3、4 | `requirement.md`、`reports/user-questions.md` | read |
| 5 | `reports/README.md`；`reports/prototype/` 的 `patch.py`、`checks.py`、`results-checks.txt`、`surface.py`、`results-surface-prototype.txt`、`results-mlx.txt` | read（結果檔每行只看前 500 字元） |
| 6 | trial 與 reading-rule 的 README | read |
| 7 | `AGENTS.md`、`CONTEXT.md` | read |
| 8 | ADR 0002、0013、0015、0017、0018、0019 與修訂 | read |
| 9 | `docs/agents/review.md`；`workflow.md` 第 2、3、5、8 階段 | read（`workflow.md` 每行只看前 600 字元） |
| 10 | OQ-010、013、015、022 | read |
| 11、12 | `cantus/core/`、`protocols/`、`grammar/`、`model/` 的指名檔案 | read |
| 13 | `_remote_tool.py`、`serve/introspection.py` | read |
| 14 | 三個測試檔 | read（`tests/test_tool.py` 最後約 100 行只看函式名稱） |
| 15 | 三個文件頁、`pyproject.toml`、`test.yml` | read |

另讀：`reports/prototype/bodyguard.py`、`results-bodyguard.txt`（前 12 行），並用 `grep` 看了 `docs/site/cookbook/patterns.md` 和 `docs/site/protocols/tool.md` 的幾行。沒有開啟 `review/round-*`。

## 2. Completion status

`complete`。

**怎麼跑的（run）**
- 腳本在 clone 的 `.scratch/rt/`：`a.py`、`b.py`、`c.py`、`d.py` 各在 0.7.3（`PYTHONPATH=.`）和原型（`PYTHONPATH=.scratch/proto`）上跑，`e.py` 只跑原型。每支都在 3.12、3.13、3.14 上跑。
- 三個版本的輸出用 `cmp` 或 `diff` 比對，全部相同。下面的輸出取自 3.13。
- 沒有起 server、沒有連網、沒有安裝，Git 工作區乾淨。沒有跑 MLX。

共用 helper：`call(name, **args)` 產生模型的回答；`obs(cls, tools, 回答)` 跑 `Agent.run`，取 stream 的第二個事件。

## 3. Findings

沒有 P0。P1 有 6 項，P2 有 8 項。

### F1. B2 建議「or use `allow_tool`」，但舊的 dict 防護搬進去後，同樣無聲放行

- **位置：** `spec.en.md` Breaking changes B2 最後一句；Pages 表的 `protocols/tool.md`；`traceability.md` C8、V15；User Story 7
- **違反：** 規格把 `allow_tool` 當成 V15 的補救方法。但 C8 說檢查收到的是物件，所以 V15 的失效原因在檢查裡一樣成立，卻沒有任何一列寫出來。User Story 7 還說只有「a guard inside a Tool」這一種情況不報錯。
- **證據（run，`c.py`）：** 把 `bodyguard.py` 的八種防護原樣放進 `allow_tool`：

```python
class A(Agent):
    def allow_tool(self, tool_name, args):
        if bad(args["target"]): return False
        return True
```
```text
  target in BANNED             ToolObservation: 'WIPED'
  target == {...}              ToolObservation: 'WIPED'
  isinstance(t, dict) and ...  ToolObservation: 'WIPED'
  "'path': '/etc'" in str(t)   ToolObservation: 'WIPED'
  'path' in t and ...          ToolObservation: 'WIPED'
  hasattr(t, 'get') and ...    ToolObservation: 'WIPED'
  t['path'] == ...             out of run(): TypeError 'Target' object is not subscriptable
  in t.values()                out of run(): AttributeError 'Target' object has no attribute 'values'
```
  對照：同樣八種防護在 0.7.3 用 `_dispatch_tool` override 配 `validate_args`，八種都擋下。
- **影響：** 學生照升版指南做，把防護搬到「安全的地方」，結果八種有六種照樣執行，而且沒有訊息。匯入的 Tool 和自訂 `validate_args` 的 Tool 卻給檢查 dict（C8），所以同一個檢查看到的型別不一致。
- **建議方向：** 加一列 *lets through*。B2、V15 和檢查那一頁要寫明檢查收到物件，並給出 `args["book"].model_dump()` 這類寫法。
- **信心：** high。**要求等級：P1**

### F2. `pre_hook` 只改一個欄位，整個物件就會重讀：清理過的路徑變成預設值，沒動的鄰居被轉換兩次

- **位置：** V5、V6；B3「a dict becomes a `Book`」；Implementation Decisions「What a `pre_hook` changed is read again, what it left alone is not」；U3
- **違反：** V5 的「改過／沒改」以整個參數為單位，但 hook 拿到的是 `model_dump()`，不一定能原樣讀回：
  1. 有 alias 的欄位，dump 用欄位名稱，重讀時要 alias。
  2. 會轉換的 validator 會跑第二次。規格正是用「100 °C → 212 → 413.6」當作不全部重讀的理由。
  3. `exclude=True` 的欄位不在 dump 裡，重讀後回到預設值。
- **證據（run，`a.py`、`d.py`）：**

```python
class Target(BaseModel):
    path: str = Field(default="/", alias="folder")
def clean(target): return {"target": {**target, "path": "/safe"}}
@tool(pre_hook=clean)
def wipe(target: Target) -> str: ...      # 模型送 {"folder": "/etc"}

class Oven(BaseModel): name: str; temp: float      # validator: C -> F
def rn(oven): return {"oven": {**oven, "name": oven["name"].strip()}}

class T3(BaseModel): path: str; dry_run: bool = Field(default=False, exclude=True)
def g2(target): return {"target": {**target, "path": target["path"].strip()}}
```

| 案例 | 0.7.3 | 原型 |
|---|---|---|
| alias，hook 回傳新 dict | `WIPED /safe` | **`WIPED /`** |
| alias，hook 原地修改 | `WIPED /safe` | **`WIPED /`** |
| `Oven`，只清 `name` 的空白，溫度送 100 | `212.0` | **`413.6`** |
| `Oven`，`name` 本來就乾淨 | `212.0` | `212.0` |
| 模型送 `dry_run=True`，hook 清了 `path` | 欄位不在 dict 裡 | **`T3(path='/x', dry_run=False)`** |
| 同上，但 `path` 本來就乾淨 | 欄位不在 dict 裡 | `T3(path='/x', dry_run=True)` |

  有副作用的 validator 也跑兩次：`ID-7` 變成 `ID-ID-7`，validator 的紀錄是 `['7', 'ID-7']`（`d.py`）。
- **影響：** 保護用的 hook 把 `/safe` 變成 `/`，沒有任何錯誤。結果還會隨「資料剛好有沒有空白」而變，很難查。`allow_tool` 看得到最後的值，但沒有寫檢查的舊程式不會發現。
- **信心：** high。**要求等級：P1**

### F3. `pre_hook` 注入的密碼會隨驗證錯誤送進 prompt，也就是送到模型供應商

- **位置：** V6；Trust boundaries「the message of a failed validation does [hold an argument], as in 0.7.3」和「No secret is handled」
- **違反：** 0.7.3 的驗證錯誤只含模型自己送的參數。V6 讓 hook 的值也被驗證，Pydantic 的訊息帶有 `input_value=...`，所以「as in 0.7.3」不成立。這是新的外洩路徑，方向是學生的程式到供應商。
- **證據（run，`b.py`、`e.py`）：**

```python
class Auth(BaseModel): user: str; password: str; region: str
def login(q, auth): return {"q": q, "auth": {"user": "bot", "password": "hunter2"}}
@tool(pre_hook=login)
def search(q: str, auth: Auth = None) -> str: ...
```
```text
0.7.3:  ToolObservation: 'found, logged in 7'          password in a prompt: False
原型:   ToolArgumentsErrorObservation: "args validation failed after pre_hook: ValidationError: 1 validation error for SearchArgs
        auth.region  Field required [type=missing, input_value={'user': 'bot', 'password': 'hunter2'}, input_type=dict] ..."
        password in a prompt: True
```
  參數 `key: int = 0`、hook 給 `"sk-secret-123"` 時結果相同：0.7.3 正常執行，原型的訊息含 `input_value='sk-secret-123'`。這也算 counted failure：四次之後以 `MaxRetriesObservation` 結束，四個 prompt 裡有三個帶著密碼。
- **影響：** 0.7.3 上能跑的程式，升版後第一次執行就把密碼送出去。模型也修不了 hook 的錯，重試只會重送。
- **建議方向：** `after pre_hook` 的文字只留欄位位置和錯誤類型，不帶輸入值。Trust boundaries 那一句要改。
- **信心：** high。**要求等級：P1**

### F4. V12 說「receives that very object」，照 V5 做卻無聲換成複本：`shelve`、`defaultdict`、list 子類別

- **位置：** V12 對 V5；Implementation Decisions「Live objects are never copied」「so that a list which the Tool is to fill stays that list」
- **違反：** 兩列互相矛盾。V5 只在「讀取後沒有改變」時保留原物件，但 Pydantic 會把 `dict` 或 `list` 的子類別、`Mapping` 讀成新的普通容器。`reports/README.md` 放棄「複製」設計，理由正是「fills the copy, without a word」。
- **證據（run，`b.py`）：** hook 注入 `store=box`，Tool 寫入，再看學生手上的 `box` 有沒有內容：

| 注入的物件 | 註記 | 0.7.3 | 原型 |
|---|---|---|---|
| `[]`、`{}` | `list`、`dict` | 有 | 有 |
| `class Cart(list)` | `list`、`list[str]` | 有 | **沒有** |
| `defaultdict`、`OrderedDict`、`Counter`、`UserDict` | `dict` | 有 | **沒有** |
| `shelve.open(...)` | `dict` | 有 | **沒有** |
| `["1"]` | `list[int]` | 有 | **沒有** |
| `Cart` | `Any` | 有 | 有 |

  每一格 Tool 都回報 `ToolObservation: 'saved'`。
- **影響：** Tool 說已儲存，資料卻不見了。`shelve` 和 `defaultdict` 在學生程式裡很常見。
- **建議方向：** 先決定 V5 和 V12 哪一列優先。若維持 V5，就要有一列 *lets through*，並在 B3 寫明。
- **信心：** high。**要求等級：P1**

### F5. `Field(exclude=True)`：hook 看不到的欄位現在會到 Tool，也會經由結果進 prompt

- **位置：** V1、V4、V13；Trust boundaries「A guard in a hook sees what it saw」
- **違反：** 0.7.3 的 hook 和 Tool 看到同一份 dump。現在 hook 看 dump，Tool 拿原物件，兩者不同。hook 看到的確實和以前一樣，但已經不是 Tool 會收到的全部。規格沒有指出這個差異。
- **證據（run，`a.py`、`d.py`）：**

```python
class T2(BaseModel): path: str; force: bool = Field(default=False, exclude=True)
def g(target):
    if target.get("force") or "force" in str(target): raise PermissionError("no force")
    return {"target": target}
# 模型送 {"path": "/x", "force": true}
```
```text
0.7.3:  hook sees {'path': '/x'}   tool got {'path': '/x'}
原型:   hook sees {'path': '/x'}   tool got T2(path='/x', force=True)
```
  結果那一側，`User` 有一個 `token`，`exclude=True`，值來自 `default_factory`：
```text
                            0.7.3                          原型
return f"hello {user}"      hello {'name': 'a'}            hello name='a' token='tok-SECRET'
return {"user": user}       {'user': {'name': 'a'}}        {'user': User(name='a', token='tok-SECRET')}
token 在 prompt 裡          False                          True
```
- **影響：**
  1. hook 防護有盲點，模型可以自己設定被排除的欄位。
  2. 標了「不要輸出」的欄位會送到供應商。
  
  由推論：`field_serializer` 遮罩過的欄位也有同樣問題（*read*，沒有跑）。
- **信心：** high（行為），medium（在學生程式裡的頻率）。**要求等級：P1**

### F6. `post_hook` 的舊防護也會無聲失效，規格卻說 hook 的防護不受影響

- **位置：** V13 的 *lets through*；User Story 7「One case gives no error」；Trust boundaries 第一列；B2；U3、U9
- **違反：** V13 只說物件「stays an object, or its text」，沒有說出後果。User Story 7 和 Trust boundaries 說只有 Tool 內部的防護會失效。
- **證據（run，`c.py`）：** `guard(r)` 找到 `/etc` 就回傳 `Result.failure("blocked")`：

| Tool 回傳／防護寫法 | 0.7.3 | 原型 |
|---|---|---|
| `[t]`／`B in r` | blocked | **放行** `[Target(path='/etc', force=False)]` |
| `{"done": t}`／`isinstance(r["done"], dict) and ...` | blocked | **放行** |
| `f"did {t}"`／`"'path': '/etc'" in r` | blocked | **放行** |
| `[t]`／`r[0]["path"] == ...` | blocked | `ToolErrorObservation`（有聲） |
| `t` 本身／`r == {...}` | blocked | blocked |

- **影響：** `validator` 是頁面教的檢查方式。包含收到物件的結果會無聲通過，而指南（B2）只提醒 Tool 內部。
- **信心：** high。**要求等級：P1**

### F7. 建議的補救行只適用單一、沒有 alias 的 Pydantic model

- **位置：** B2「What to do」；V14、V15「makes all eight stop it, on 0.7.3 too」；U9
- **證據（run，`a.py`、`d.py`）：**
  - **dataclass：** B2 自己把 dataclass 列為受影響，但 `P.model_validate(p)` 在兩版都是 `AttributeError: type object 'P' has no attribute 'model_validate'`。
  - **dataclass 與容器的防護：** 舊的 dict 防護同樣失效。`isinstance(p, dict) and ...`、`p in [...]` 和 `{"name": "root"} in ps`（`ps: list[User]`）在 0.7.3 是 `PermissionError: blocked`，在原型是 `WIPED`。規格沒有給容器的補救寫法。
  - **alias，0.7.3：** 照建議加上那一行，模型送 `{"folder": "/etc/x"}`，得到 `WIPED /`，因為 dump 的 `path` 讀不回來而落到預設 `/`。原型是 `WIPED /etc/x`。所以「on 0.7.3 too」不是普遍成立。
- **影響：** 指南的那一行在 0.7.3 上可能把範圍擴大到 `/`。
- **信心：** high。**要求等級：P2**

### F8. 公開的 `parse_tool_call` 也接受更多回答，但自己寫迴圈的人沒有 `allow_tool`

- **位置：** P10；B10「What to do: nothing」；Trust boundaries「More replies become calls than before」
- **證據（run，`d.py`）：** 用 `parse_tool_call(r, registry=...)` 讀同一段回答：
```text
0.7.3:  fence -> GrammarError    think -> GrammarError
原型:   fence -> wipe            think -> wipe
```
- **影響：** 用這個函式自己 dispatch 的程式，會無聲地把 P4 那種「頁面上的 JSON」當成呼叫。規格的答案是 `allow_tool`，在那裡不會被問。B10 沒有提到這個函式，還說不用做任何事。
- **信心：** high。**要求等級：P2**

### F9. 模型可以用長參數或仿造的提示，讓學生看不清自己同意了什麼

- **位置：** Examples 的 `Careful`；「What it does not cover」第 5 點；C21
- **違反：** `!r` 只保證工具名稱在一行內。第 5 點只列 `SecretStr`、`repr=False` 和 iterator。
- **證據（run，`e.py`）：** 模型送 `path="/etc"` 和 4,000 字元的 `note`。這是把問題文字切成 80 欄計算，沒有在真的終端機上看畫面：
```text
51 lines; last 24 name the Tool: False | name the path: False
```
  把 `note` 設成 `/tmp/a'}? (y/n) y`：
```text
Run 'wipe2' with {'path': '/etc', 'note': "/tmp/a'}? (y/n) y"}? (y/n) 
```
- **影響：** 24 行的終端機上，學生只看到最後的 `? (y/n)`，看不到工具和路徑。按 `y` 就等於盲目同意。
- **建議方向：** 第 5 點加一句，或讓範例限制每個值顯示的長度。
- **信心：** high（文字本身），medium（實際影響）。**要求等級：P2**

### F10. `allow_tool` 的兩個參數寫反時，拒絕清單永遠不成立，也沒有錯誤

- **位置：** 第 2 節 `allow_tool` 的介面；C4「does not take `(tool_name, args)`」；第 3 點
- **違反：** 規格沒有說是用位置還是用關鍵字呼叫。原型用位置（`self.allow_tool(action.tool_name, shown)`）。
- **證據（run，`e.py` 不含此案例，在 `c.py`）：**
```python
class S(Agent):
    def allow_tool(self, args, tool_name):
        if tool_name == "wipe": return False
        return True
```
```text
ToolObservation: 'WIPED'
```
- **影響：** 這是初學者容易犯的錯，結果是放行。改用關鍵字呼叫可以避免，但參數名稱就會變成契約，要先決定。
- **信心：** high。**要求等級：P2**

### F11. 匯入的 Tool 省略預設參數時，檢查看不到實際會用的值

- **位置：** C8「without defaults of the function」；「The check」引文「receives exactly the objects that `allow_tool` was shown」；C13 到 C21 的 *lets through* 清單
- **證據（run，`e.py`）：** 檢查是 `return not a.get("path", "").startswith("/etc")`，兩個 Tool 的 `path` 預設都是 `"/etc"`，模型沒有送 `path`：
```text
local, default:            ToolErrorObservation: 'not allowed'
imported, default omitted: ToolObservation: {}
```
- **影響：** 模型只要少送一個參數，就能讓遠端用自己的預設值執行，檢查卻放行。C8 有寫「沒有預設值」，但沒有標成 *lets through*，七點說明也沒有提到。
- **信心：** high。**要求等級：P2**

### F12. 0.7.3 最自然的寫法 `book = Book(**book)` 會壞，指南沒有提到

- **位置：** B2、V14；Pages 表的 `protocols/tool.md`
- **證據（run，`d.py`）：** 0.7.3 是 `ToolObservation: 'A'`；原型是 `ToolErrorObservation: 'TypeError: __main__.Book() argument after ** must be a mapping, not Book'`。
- **影響：** 想拿到 `Book` 的學生在 0.7.3 多半這樣寫。錯誤只進 stream 給模型看，學生不一定看得到，也不算 counted failure（N5），所以 run 會繼續到 `max_iterations` 或一個編出來的答案。B2 只舉了 `book["title"]`。
- **信心：** high（行為），medium（頻率）。**要求等級：P2**

### F13. 回傳 `Task` 或其他 awaitable 的 `def` Tool 仍算成功

- **位置：** A2、T8 只說 coroutine；C3 對檢查則寫了「another awaitable」
- **證據（run，`d.py`）：** `return asyncio.ensure_future(send())` 得到 `ToolObservation: <Task pending`；自訂的 `__await__` 物件得到 `ToolObservation: <__main__.Aw`。0.7.3 相同。
- **影響：** U4 想消除的「回報成功但沒有執行」還留著一種。在 Jupyter 裡，學生把 `async def` 改寫成 `def` 時很容易寫成這樣（*read*，推論），而且 `max_retries` 的計數會因為這個「成功」重新開始。
- **信心：** high。**要求等級：P2**

### F14. T1 對 numpy 的布林值會說「must return True or False, got bool」

- **位置：** T1、C3
- **證據（run，`e.py`）：** 用一個 `__name__` 是 `bool` 的類別代替 `np.bool`，環境裡沒有 numpy：
```text
TypeError N.allow_tool() must return True or False, got bool. Did you forget "return"?
```
  numpy 2 的 `np.bool_` 型別名稱就是 `bool`，這點是 *read*，沒有實跑。
- **影響：** 行為是安全的，但訊息自相矛盾。學生用 numpy 或 pandas 查名單時會卡住。訊息裡可以加上「wrap it in `bool(...)`」。
- **信心：** medium。**要求等級：P2**

## 4. 試過、沒有發現問題的（run，原型）

- 子類別覆寫 `generate` 做遮罩時，prompt 不會繞過它。再下一層只加 `generate_messages` 也一樣（`Redact`、`Log` 都是 `phone sent: False`）。
- IPython 的 `%autoreload 2` 改了檢查後，既有的 agent 會用新版的檢查。
- `@dataclass(slots=True)` 的 `Agent` 子類別會報 T11，但它在 0.7.3 本來就不能用（`AttributeError`），所以不算新問題。
- 兩次真實模型試驗的 `final_answer` 裡，沒有出現照抄規則範例的 `"TEXT"`（用 `grep` 看保存的回答）。

## 5. 有意與意外的後果

- **規格已寫明、我視為有意的：** C13 到 C22、P4、P5、V15 本身、`async def` 被拒絕、`max_retries` 結束 run。
- **意外的：** F1 到 F6。它們共用一個來源：hook 看 `model_dump()`，Tool 和檢查看物件，而規格把兩者當成可以互相替換。建議在拆票前用一張表列出「hook／檢查／Tool／結果」四個位置各看到什麼，並涵蓋 alias、`exclude`、會轉換的 validator 和容器子類別。
- **大小訊號：** 這一軸就有 6 項 P1。`workflow.md` 第 3 階段的門檻是第 2 輪帶進票的 P1 超過 5 項。
