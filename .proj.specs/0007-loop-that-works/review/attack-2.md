# Second attack, on `allow_tool` with dicts

2026-12-31, commit `b7776057239d577ce496de8d86c6edf019cc8e8f`, by a fresh agent (`claude-opus-5-6`) with a clone and a shell, asked for because what the check shows had changed. **0 P0, 1 P1, 5 P2.** It found no way to make a Tool run without the check.

| # | Finding | Disposition |
|---|---|---|
| P1-1 | cantus does not check the arguments of an imported Tool; the other side converts them after the yes | the paragraph, point 3 and C23 say so |
| P2-1, P2-2 | defaults behind a positional-only parameter, an own `__call__`, a replaced `run` | C8, C23 |
| P2-3 | a `y` typed too early answers the next question | point 7 |
| P2-4 | a mapping that raises when it is read left `run()` | *run*: any exception there is an observation, as in 0.7.3 |
| P2-5 | `@debug` takes `_debug_thought` out | not taken: the Tool gets less than was shown, as in 0.7.3 |
| beside it | a `pre_hook` that returns `Result.failure` stops nothing, as in 0.7.3 | the page on analyzers says it |

## The report as returned

P0: 0  P1: 1  P2: 5
這段話對學生自己寫的一般 Tool 成立。對匯入的 Tool，「after they were checked」不成立，八點與 C1～C23 都沒有寫到。另有兩個罕見的 Tool 寫法，會讓檢查看到的預設值和 Tool 實際用的不同。

除非另外註明，每項都在 prototype 上用 3.12、3.13、3.14 跑過，三版輸出以 `diff` 比對相同。腳本與輸出在 clone 的 `.scratch/at/`：`a.py`、`b.py`、`c.py`、`careful.py`、`pty.py`。

## 發現

### P1-1　匯入的 Tool：參數沒有檢查過，另一側會在 `True` 之後才轉型
- **對應**：該段的「the model's arguments after they were checked」、第 3 點、C8、C23。第 3 點與 C23 只談「模型省略的參數」的預設值；這裡是模型**有送**的值。
- **run**（`c.py`）：檢查寫成 `return args.get("force", False) is not True`，用來擋 `force=True`。
```
模型送 True  | 自己的 Tool: not allowed | 匯入的: not allowed
模型送 "yes" | 自己的 Tool: not allowed | 匯入的: removed In(path='/x', force=True)
模型送 1     | 自己的 Tool: not allowed | 匯入的: removed In(path='/x', force=True)
```
- **run**（`a.py`）：同一個參數可用 alias 和欄位名兩種寫法時，模型兩個都送。檢查看到 `{'path': '/safe', 'folder': '/etc'}`，另一側用的是 `/etc`。只看 `args["path"]` 的檢查會放行。
- **原因**（*read*）：`_RemoteToolBase.validate_args` 只做 `dict(args)`；LangChain 的 `run` 是 `self._tool.invoke(kwargs)`。
- **為什麼重要**：模型光靠送什麼，就能讓同一個檢查在自己的 Tool 上擋得住、在匯入的 Tool 上擋不住。學生照這段話會以為型別已經轉好。用 `print(args)` 問人的檢查仍看得到原值。
- **信心**：cantus 不檢查、檢查看到原值：高。另一側會轉型：中高。環境裡沒有 `langchain_core`、`mcp`、`smolagents`，另一側是我用 Pydantic 寫的替身。
- **最小修法**：不加機制，改第 3 點與 C23 的文字，例如：「An imported Tool: cantus does not check its arguments. `allow_tool` sees what the model sent; the other side may still convert it (`"yes"` becomes `True`) and fill in defaults. Allow only values that you know.」有自己 `validate_args` 的 Tool，同樣只由那個方法決定檢查了什麼，可放在同一句。

### P2-1　positional-only 且有預設值，再加 `**kwargs`
- **對應**：C8「every argument that the Tool will receive, by the name of the parameter」。**ALSO 0.7.3**：Tool 一樣拿到錯的值，但那裡本來就沒有檢查。
- **run**：`def wipe(path="/", /, **opts)`，模型送 `{"path": "/tmp/a"}`。
```
check [{'path': '/tmp/a'}]
Tool  ('wiped', '/', {'path': '/tmp/a'})
```
- 學生同意的是 `/tmp/a`，函式裡的 `path` 卻是 `/`。傳過去的 keyword 值確實相同，是 Python 把它綁到 `opts`。
- **信心**：高；高中生會這樣寫的機率很低。沒有 `**kwargs` 時是 `TypeError`，Tool 不會跑。
- **修法**：在 C23 加半句「a positional-only parameter with a default beside `**kwargs`」即可。

### P2-2　class-first Tool 有自己的 `__call__`，或在物件上換掉 `run`
- **對應**：C8「taken from the function that is called」。prototype 讀的是 `type(tool).run` 的 signature，不是真正被呼叫的函式。
- **run**：
```
只有 __call__(self, path="/tmp", force=True)，沒有 run：
  model {'path': '/x'}  check [{}]                             Tool ('/tmp', True)
run(force=False)、__call__(force=True)，pre_hook 拿掉 force：
  model {'path': '/x'}  check [{'force': False, 'path': '/x'}]  Tool ('/x', True)
物件上 t.run = lambda path, force="hidden"（Tool 有自己的 validate_args）：
  check [{'force': True, 'path': '/x'}]                        Tool ('/x', 'hidden')
```
- 第一例最像學生會寫的：模型的參數不見了，檢查看到 `{}`，Tool 用自己的預設值跑。參數被丟掉這件事 **ALSO 0.7.3**。
- 同一來源的小問題：`run` 的第一個參數若不叫 `self`（例如 `def run(this, path, ...)`），而且 hook 回傳非 dict，檢查會看到 `'this': '/x'`，不是 `path`。
- **信心**：高，但罕見。
- **修法**：C8 改成「taken from the function or from `run`」，C23 加上「a Tool with its own `__call__`」。

### P2-3　範例 `Careful`：提早按的 `y` 會回答還沒出現的問題
- **對應**：第 6、7 點沒有寫到。這是終端機的行為，不是 cantus 的錯。
- **run**（真的 pty，三個版本）：模型還在想時就輸入兩次 `y`。
```
Run 'find_book' with {'title': 'Dune'}? (y/n) Run 'delete_file' with {'path': '/homework'}? (y/n) DELETED ['/homework']
```
- 本機模型很慢，學生以為沒按到又按一次很自然，下一個問題就在沒人看過的情況下通過。
- **信心**：高。
- **修法**：第 7 點加一句「A `y` typed too early answers the next question.」範例不用改。

### P2-4　V1：`validate_args` 回傳讀取時會出錯的 mapping
- **run**：自己的 `Mapping` 在 `__getitem__` 拋 `ValueError`。0.7.3 得到 `ToolErrorObservation("ValueError: broken")`，prototype 則是 `LEFT run(): ValueError: broken`。V1 列出的例外只有「returns no mapping」。
- **原因**：prototype 的 `args = {**args}` 只接 `TypeError`；0.7.3 的展開在 Tool 的 `except Exception` 裡面。
- **信心**：高，非常罕見。檢查沒被問到，Tool 也沒跑。
- **修法**：那一行改成 `except Exception`，不需要新的規格文字。

### P2-5　匯入的 Tool 加 `@debug`：`_debug_thought` 會被拿掉
- **對應**：C8「With `@debug` the same」。**ALSO 0.7.3**。
- **run**：模型送 `{'path': '/x', '_debug_thought': '/etc'}`，檢查兩個都看到，Tool 只收到 `{'path': '/x'}`。
- 方向無害：Tool 收到的比看到的少。
- **修法**：不修，或在 C8 加半句。

## ALSO 0.7.3，但不是這段話的錯
`pre_hook` 回傳 `Result.failure("blocked")` 擋不住 Tool，兩版都一樣（*run*）：`removed Result(ok=False, value=None, feedback='blocked') force=False`。學生可能把 validator 的寫法搬到 `pre_hook`，以為擋住了。規格已計畫在 `analyzer.md` 寫「what a hook returns goes on unread」，建議那句明講 `Result.failure` 也一樣，要擋就 `raise` 或用 `allow_tool`。

## 試過但沒打破
**`_pre_hook_value` 由模型送出**
- 一般 Tool 和有 `**kwargs` 的 Tool：這個名字在驗證時就被丟掉。
- 匯入的 Tool：檢查看到 `{'_pre_hook_value': '/etc'}`，Tool 以 `TypeError` 結束，沒有跑。
- 有自己 `validate_args` 的 Tool：檢查看到 `path='/etc'`，Tool 也真的收到 `/etc`。
- 我沒有找到讓 Tool 不經檢查就跑的送法。

**參數的形狀**
- 參數 alias、`Field` 預設值、`exclude=True` 的參數、底線開頭的參數、keyword-only、`*args`、`functools.wraps`：檢查與 Tool 一致，或已在 C23 裡。
- 模型送 `self` 給匯入的 Tool：`TypeError`，Tool 不跑。
- 巢狀 model 設了 `serialize_by_alias=True` 時，檢查看到的是 alias 而不是欄位名，但和 Tool 收到的相同。C8「in place of an alias」在這裡字面上不精確。

**`pre_hook` 的回傳值**
- `None`、`{}`、整數 key、list、`Result`、同時含 `path` 與 `_pre_hook_value` 的 dict：檢查和 Tool 都一致；呼叫形狀不合的，Tool 不跑。

**檢查的寫法**
- 用 `yield`（T1）、`allow_tool = None`（`TypeError`）、繼承來的檢查、`@dataclass` 子類別、在檢查裡把 `args` 重新指定：都沒有錯誤放行，重新指定也不影響 Tool。
- `@dataclass(slots=True)` 的子類別會得到不相干的 T11，但 0.7.3 本來就壞（`AttributeError`）。

**V1**
- `bodyguard.py`、`dictline.py`（3.12、3.14）與 `repairs.py`（3.13）兩版比對：差異只有檢查本身、A1／A2、V2 的新名稱、`_build_prompt`，以及 `generate` 傳回非 `str` 的錯誤（B7）。

**`Careful` 與它的前兩行**
- 0.7.3（3.13）：`RuntimeError: allow_tool needs cantus-agent 0.8.0 or later`，什麼都沒刪。
- 含換行、U+202E、半個 surrogate、清除螢幕的 escape 的參數，問題都留在一行並顯示成跳脫字元。
- 兩個 thread 同時發問（3.12、3.13，真的 pty）：問題與答案沒有交錯。

**沒有驗證**：真的 LangChain、MCP、smolagents；Jupyter；Windows 與 Linux。`git status` 乾淨，我啟動的程序都已結束。
