# Attack on what changed after round 2

> Later on 2026-12-31 the user took "Tools receive objects" out (「維持 dict」). The rows V1 to V14, C24, B2 and B3, and U3 and U9 that this file names are those of before; section 3.4 has four rows now, and the breaking changes and U10 moved up.

2026-12-31, commit `a8ef6b742de2278c9054862eb80b9030913ad0e9`, by a fresh agent (`claude-opus-5-6`) with a clone and a shell, asked for by the coordinating session. Not a third round of the review. **0 P0, 5 P1, 8 P2.** It found nothing that also threatens users of 0.7.3.

**What it means.** Its first finding is the third fault in a row at the same point: adding any hook to a Tool switches off guards that were written for objects, without a word. Whether Tools receive objects in v0.8.0 at all is now a question of its own (`../reports/objects-three-ways.md`): A as written, B, or C, leaving it out. **Findings 1, 2, 4 and 9 and a part of 6 exist only with A or B.** The others were worked in; they hold for each way.

| # | Finding | Disposition |
|---|---|---|
| 1 | a hook that is added disables guards for objects, in the Tool and in `allow_tool` | V6 says so now; open with the choice of A, B or C |
| 2 | `set[Model]`: handing the result on as plain data raises after the Tool ran | V10: then the object itself goes on. Open with the same choice |
| 3 | `pipcheck.sh` set the bound itself, so a forgotten one passed | *run*: it takes the bound of the code under test, compares, and fails when the bound is missing |
| 4 | the line that makes an object loses an alias behind a hook, and runs an `after` validator twice | V12: only `if isinstance(book, dict)`, and the case of the alias. Open with the same choice |
| 5 | two cases where the check saw another default or name than the Tool | *run*: defaults and the first name come from the function that is called (C8); one that a decorator hides is named in C23 |
| 6 | "exactly as in 0.7.3" had more exceptions | V4 names A2 and section 3.5 |
| 7 | an `async def run` behind an own `__call__` works in 0.7.3 | *run*: not refused before; A1 |
| 8 | places where the prototype left the spec, among them a dict that the hook goes on holding | *run*: the call uses the arguments as they were when the check was asked (C1). The rest goes to the ticket of V4 as tests |
| 9 | more shapes of guards and loops that change without an error | V11. Open with the same choice |
| 10 | `python -O` drops the `assert` of the example | `if not hasattr(...): raise RuntimeError(...)`; *run* |
| 11, 12 | the scripts did not show which cantus a kernel or server ran; the line on `sqlite3` in the check proved nothing | *run*: both print it; the check writes to a list. AC-14: the ticket takes the example from the page |
| 13 | wording of M13 | corrected |

## The report as returned

P0: 0  P1: 5  P2: 8。新規則的主幹成立：有 hook 的 Tool 收到的資料與 0.7.3 相同。但「exactly」說得太滿，而且替 Tool 加上 hook 時，會像 V11 反過來那樣無聲失去 guard；spec 卻寫成「an error says so」。

範圍：行為腳本 `hook.py`、`nohook.py`、`check.py`、`misc.py`、`last.py` 都在 3.12／3.13／3.14 × 0.7.3／prototype 跑過並用 `diff` 比對。各版 Python 之間只差錯誤訊息文字、物件位址和型別的 repr。檔案都在 clone 的 `.scratch/at/`。沒有找到需要標「ALSO 0.7.3」的可利用問題。

## P1

**1. 加上任何 hook，為物件寫的 guard 會無聲失效，在 Tool 裡和 `allow_tool` 裡都一樣**
- 位置：V6、C24、「The check」第 5 點、Implementation Decisions「an error says so (V6)」、User Story 7「One case gives no error」。*run*（`check.py` 第 5 節）
- `class Target(BaseModel): path: str = ""; force: bool = False`，參數是 `/etc`，hook 只是記錄用的 `post_hook=lambda r: r`：

| guard | Tool 內，無 hook | Tool 內，加 post_hook | `allow_tool`，無 hook | `allow_tool`，加 post_hook |
|---|---|---|---|---|
| `t in BANNED`（`Target` 物件） | blocked | **WIPED** | not allowed | **WIPED** |
| `t == Target(...)` | blocked | **WIPED** | not allowed | **WIPED** |
| `isinstance(t, Target) and` | blocked | **WIPED** | not allowed | **WIPED** |
| `getattr(t, "path", "")` | blocked | **WIPED** | not allowed | **WIPED** |
| `hasattr(t, "path") and` | blocked | **WIPED** | not allowed | **WIPED** |
| `"path='/etc'" in str(t)` | blocked | **WIPED** | not allowed | **WIPED** |
| `t.path ==`、`t.model_dump()["path"]` | blocked | AttributeError | not allowed | `run()` 拋錯 |

- 八種有六種放行。`allow_tool` 是「all Tools in one place」，別人替某個 Tool 加一個 log hook，學生的檢查就失效。
- 第 5 點建議的 `args["book"].model_dump()` 不能通用：
  - Tool 有 hook 時：`'dict' object has no attribute 'model_dump'`，run 結束。
  - 參數是 dataclass 時：同樣 AttributeError。
  - `exclude=True` 的欄位不在結果裡，guard 看不到：`WIPED force=True`。
- 信心：高。
- 最小修補，只改文字：
  - V6、User Story 7 和決策段寫明「guard 會無聲失效」，並加一列 *lets through*。
  - 第 5 點改用 `TypeAdapter(Book).dump_python(args["book"], warnings=False)`。在 Tool 內跑過，物件、dict、`Optional`、union、tuple 都可用。寫明它看不到 excluded 欄位。

**2. V10 對 `set[Model]` 做不到，prototype 會在 Tool 已經執行之後讓 `run()` 拋錯**
- 位置：V1（明列 set）加 V10「gets it as plain data」。spec 沒寫 dump 失敗時怎麼辦。*run*（`last.py`、`check.py` 第 1 節）
```
class Fz(BaseModel, frozen=True): x: int = 0
def send(to: set[Fz]): sent.append(len(to)); return to
prototype: RAISED out of run() TypeError: unhashable type: 'dict'   side effects: [1]
```
- 另外兩種也會離開 `run()`：
  - 回傳有環的樹（`n.kids.append(n)`）：`ValueError: Circular reference`
  - Tool 改過欄位後 serializer 拋錯：`PydanticSerializationError`
- 影響：副作用已發生，學生卻拿不到 `AgentState`。0.7.3 對 `set[Fz]` 是在驗證時就給 observation，Tool 沒跑。
- 信心：高。
- 修補：V10 加一句「做不成 plain data 時，原物件照樣交出去」。

**3. K2／AC-11：finished code 忘了改 `requires-python`，`pipcheck.sh` 仍會通過**
- *read*，並單獨跑了它的 `sed`；沒有重跑整支。
- 第 3 行自己把界限寫進受測的 `pyproject.toml`：`s/^requires-python = .*/requires-python = ">=3.12"/`
- prototype 的 `pyproject.toml` 至今是 `>=3.10`，`patch.py` 也不碰它，而 `results-pip.txt` 照樣顯示 3.11 取 0.7.3。所以這份證據證明的是 pip，不是 cantus。
- 影響：若真的漏改，3.10／3.11 的學生會裝到不支援的 0.8.0。
- 信心：高。
- 修補：建 `w` 時只改 `version`，不改 `requires-python`；只有對照組 `no` 才改。讓腳本自己比對六行並回傳 exit code。

**4. 給學生的 `validate_python`／`model_validate` 那一行，會無聲改值**
- 位置：B2、V12「gives an object in each case」、`shelf` 範例。*run*（`check.py` 第 6 節）
- (a) alias 加 hook。學生碰到 V6 的 AttributeError 時，很自然會貼這一行：
```
path: str = Field(default="/", alias="folder")，模型送 {"folder": "/etc", "quiet": true}
無 hook: A(path='/etc', quiet=True)
有 hook: A(path='/', quiet=False)      # 沒有錯誤
```
  - `results-bodyguard.txt` 的 0.7.3 段已有 `alias to an object A(path='/')`，但 spec 沒有提。V11 只替 dump 那行宣稱支援 alias。
- (b) `@model_validator(mode="after")` 會跑兩次。`self.total *= 2`，模型送 1：
  - 不加那行：2.0
  - 加那行，或 `Order.model_validate`：**4.0**
  - 直接呼叫（像 HTTP）：2.0
  - 同一個 Tool 因此依呼叫者給不同結果。
- 信心：高。(a) 較可能遇到，(b) 較少見。
- 修補：改成 `if isinstance(book, dict): book = Book.model_validate(book)`，(b) 就消失（此行未跑，由上面結果推得）。V6／V12 寫明「有 hook 又有 alias 或 excluded 欄位時，不要用這行」。

**5. 請使用者確認的段落有兩個未列出的反例**
- 句子：「it receives exactly the objects that `allow_tool` was shown」，以及 C8「every argument that the Tool will receive, by the name of the parameter」。*run*（`check.py` 第 2、3 節）
- (a) 預設值寫成 `Field(...)`，而 `pre_hook` 沒帶那個參數：
```
def rm(name: str, path: str = Field(default="/tmp/safe"), tags: list[str] = Field(default_factory=list))
check 看到: path='/tmp/safe', tags=PydanticUndefined
Tool 收到: path=FieldInfo(annotation=NoneType, required=False, default='/tmp ...
```
- (b) `def star(*paths, mode="dry-run")`，`pre_hook` 回傳 `"/etc"`：
```
check 看到: {'mode': '/etc'}      Tool 收到: paths=('/etc',) mode=dry-run
```
  - 名字是錯的，真正的 `mode` 沒顯示。C8 說用第一個參數的名字，但第一個參數是 `*paths`。
- 同類但少見：`functools.wraps` 包裝函式的預設值不同時，check 看到 `/safe`，Tool 用 `/etc`。
- 影響：需要特定的 `pre_hook` 才會發生，實際風險低。但使用者第一次確認的句子就是假的，這次不該再有已知反例。
- 信心：高（行為），中（嚴重度）。
- 修補：
  - 顯示的預設值取自「真正被呼叫的函式」的 signature，不取自 `_args_model`。拿不到或 Tool 有 `*args` 時，用 `_pre_hook_value`。
  - 或者在第 3 點加一句，把這兩種列為不涵蓋。

## P2

**6. V4／U3「exactly as in 0.7.3」「in all points」列的例外不完整。** *run*（`hook.py`、`misc.py`）
- 有 hook 或自帶 `validate_args` 的 Tool 還有這些不同：
  - A2：hook 回傳任何有 `__await__` 的物件，現在是錯誤。
  - N1b：validator 失敗 6 次後再回答，0.7.3 得到 `FinalAnswerAction`，現在第四次就 `MaxRetriesObservation`。
- 修補：V4 的例外加上 A2 和 3.5 節；給使用者的 U3 句子也加。

**7. A1 會拒絕在 0.7.3 真的能用的 Tool。** *run*
- `async def run` 加 `def __call__(self, **k): return asyncio.run(self.run(**k))`：0.7.3 得到 `2`，現在是 `"async def", which cantus does not run yet`。同樣寫法的 hook 物件也一樣。
- A1 與 B12 寫的「0.7.3: a coroutine counted as success」對它們不成立。
- 修補：class 自己定義了非 async 的 `__call__` 時不預先拒絕，交給 A2。或把這種寫法列進 B12。

**8. `prototype` 偏離 spec（spec 是對的，實作票要注意）。** *run*
- check 期間若 `pre_hook` 回傳的那個 dict 被改，Tool 收到新值。`args = out` 沒有另存，`instance(**args)` 用的是 hook 的原 dict。
  - 兩個 `run()` 共用一個 hook dict：A 的 check 看到 `/safe`，結果 `deleted /etc`。這違反 C1，而 C14 只談「same object」。
  - 修補：呼叫時用給 check 看的同一份快照。C1 加一個測試：check 期間改掉 hook 的 dict。
- `validate_args` 回傳 `MappingProxyType` 或 `UserDict`：0.7.3 可用，prototype 拒絕。
- `{"_pre_hook_value": 3, "x": 9}`：0.7.3 當位置參數，prototype 當 keyword。
- 以 `Mock` 當 Tool：`run()` 拋 `'Mock' object is not iterable`，0.7.3 能跑。

**9. 沒有 hook 的 Tool 還有無聲變化，V11 沒列。** *run*

| 寫法 | 0.7.3 | prototype |
|---|---|---|
| `match book: case {"path": "/etc"}` 當 guard | blocked | **WIPED** |
| `isinstance(book, Mapping)` 當 guard | blocked | **WIPED** |
| `for k in book`、`list(book)` | 鍵 | `(鍵, 值)` tuple |
| `json.dumps(book, default=str)` | JSON 物件 | 一個字串 |
| `defaultdict` 參數讀不存在的鍵 | KeyError | `0` |
| 預設值是 `@dataclass(eq=False)` 物件 | 每次都是新的 | 第二次呼叫看到上次的內容 |

- 修補：V11 補 `match` 和 `Mapping`，B2 補 `for k in book`。dump 那一行依理可修好前四種，但我沒有對這些寫法實跑。

**10. `Careful` 的第一行在 `python -O` 下消失。** *run*
- 0.7.3 加 `-O`：`DELETED /x`；不加：`AssertionError`。
- 修補：改成 `if not hasattr(...): raise RuntimeError(...)`。

**11. AC-10／AC-14 的 `surface.py kernel` 沒有證明測的是哪一份 cantus。** *run*
- 外層用 3.13 加 prototype，但讓名為 `python3` 的 kernelspec 指到 3.12 加 0.7.3。`identity` 只由外層的 `script` 模式印出，仍寫 prototype 和 3.13.14；kernel 實際跑 0.7.3。
- 這次 `Check` 沒出現問句，所以看得出來。但 kernel 換成另一版 Python 時，什麼都不會顯示。
- 「sqlite3 in the check」在兩份結果檔都是 `result=7`，而 0.7.3 根本沒問，所以那一行不能證明 check 跑過。
- AC-14 說「as printed on the page」，腳本卻用自己內嵌的一份，也沒有 `find_book`。
- 修補：kernel 的 setup cell 印出 `sys.version` 和 `cantus.__file__`；`SqlCheck` 寫入一個 list；範例從頁面擷取。

**12. `intro.py` 沒有印版本或 `cantus.__file__`。** *read*
- AC-08 要求「installed wheel」，而目前的輸出無法證明。修補：加一行 identity。

**13. M13 用字不精確。** *run*
- 「a key that is no text」應給 `repr`，但 `{1: 2}` 會變成 JSON 的 `{"1": 2}`；tuple 當 key 才走 `repr`。
- 走 `repr` 時，整則 assistant 訊息都變成 `{'thought': ...}`，不只參數。spec 沒說是哪一種。
- 參數自己的 `__repr__` 拋錯時會離開 `run()`，但 0.7.3 也一樣。
- 修補：寫「a key that `json.dumps` refuses」和「the whole message as `repr`」。

## 試過但沒打破

- `pre_hook` 回傳 None、int、str、list、tuple、`UserDict`、`OrderedDict`、`Counter`、model、非字串 key、多出的 `**kwargs`：與 0.7.3 相同。
- 有 hook 的 Tool 遇到 validator 沒回傳 `Result`、Tool 回傳 `Result.failure`、`post_hook` 拋 `SystemExit`、`@debug` 疊在 `@analyzer` 上：與 0.7.3 相同。
- 舊名 `@skill`：與 `@tool` 行為一致。註冊進 Registry 的非 `Tool` 物件：與 0.7.3 相同。
- check 用在 `@dataclass` 子類別：有效。參數名不同：離開 `run()`，Tool 不跑。
- dump 那一行對 `Target | str`、`tuple`、`Optional`、`dict[str, Any]`、`Annotated[Target, ...]`、含 `Base64Str` 的 model：有無 hook 都對。例外：
  - `set[Model]` 給錯誤，不是無聲。
  - 裸的 `Base64Str` 有 hook 時會被編碼兩次，0.7.3 也是。
- 預設值是 list、一般 model 或 frozen model：兩次呼叫不共用。
- M12：dict、list、int、class、bytes 當 query 都不出錯。
- P10：六種包裝下，`parse_tool_call` 與 agent 接受和拒絕的回覆相同。
- 巢狀 300 與 900 層照跑；2,000 層如 V13 所寫是 observation，`run()` 沒有拋錯。
- `intro.py`：以讀碼加既有結果檢查，沒看到會洩漏值卻仍通過的情況。
- `trial7.py`：只讀。void 條件沒有算「0.7.3 超過 2 題」，要由紀錄補。

## 沒做的

- `mlxcheck.py`：環境沒有 `mlx_lm`，沒跑；L 列只讀過腳本。
- D3：只讀過程式碼，沒有新的攻擊腳本。K10：在 prototype 上五個新名稱都還不在 `cantus.__all__`，spec 也沒把它標成 *P*。
- 沒有跑 cantus 的整套測試。

守則：只寫 `.scratch/at/`，沒有 commit、push、對外網路或安裝。Jupyter kernel 只在本機跑，已自行結束，沒有留下程序。
