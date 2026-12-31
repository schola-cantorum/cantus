# Stage 3 對抗式審查：axis 1（Completeness），round 2，epic 0007，packet `226d3ef3`

路徑都相對於 repository 根目錄。本報告的程式行為敘述**全部是 *read***；我沒有 shell，沒有執行任何東西。引用 *run* 時，指的是 packet 內已存的輸出檔。

簡寫：`spec` = `.proj.specs/0007-loop-that-works/spec.en.md`，`trace` = 同資料夾的 `traceability.md`，`proto` = 同資料夾的 `reports/prototype/`。

## 1. Inputs read

| # | 狀態 |
|---|---|
| 1、2 | read |
| 3、4 | read |
| 5 | read（`README.md`、`patch.py`、`checks.py`、`results-checks.txt`、`surface.py`、`results-surface-prototype.txt`、`results-mlx.txt`） |
| 6 | read（兩份 README） |
| 7 | read |
| 8 | read（六份 ADR，含 amendment） |
| 9 | read（`review.md`、`workflow.md` 全文） |
| 10 | read（OQ-010、013、015、022） |
| 11、12、13 | read |
| 14、15 | read |

**額外讀的檔案**
- `docs/agents/runtime.md`、`docs/site/protocols/tool.md`
- `proto` 的 `repairs.py`、`results-repairs-prototype.txt`、`bodyguard.py`、`v2.py`、`patch_mlx.py`、`mlxcheck.py`
- `cantus/__init__.py`、`cantus/inspect.py`、`cantus/protocols/skill.py`、`cantus/protocols/memory_auto.py`、`cantus/model/providers/_translate.py`
- `cantus/core/` 的 `event_stream.py`、`event_stream_persistence.py`、`_legacy_events.py`
- 另以 grep 查了 `docs/site/`、`notebooks/`、`tests/`、`cantus/`、`.github/`

**揭露**
- 列目錄時看到 `review/round-1*` 的檔名，沒有開啟內容，也沒有讀 `.scratch/`。
- 執行環境自動附上了專案規則與使用者的 memory 索引；下列 findings 都沒有以 memory 為依據。
- packet 的 commit 由 dispatch 指定，我無法自己用 Git 確認。

## 2. Completion status

`complete`

## 3. Findings

共 17 項：P0 0 項、P1 4 項、P2 13 項。

### P1

**1. V5 與 V12 對「hook 換上一個內容相等的 live object」互相矛盾，矩陣沒有這個組合**
- **位置：** `trace:141`（V5）、`trace:148`（V12）；`spec:103`；AC-07。
- **違反：** `{list/dict 參數 × pre_hook 換成自己的物件 × 目前內容恰好相等}` 沒有唯一的期望行為。
- **證據（*read*）：**
  - V5：「A value that is unchanged, compared with what the hook was given before it ran: the object」，也就是交給 Tool 的是驗證後的那一份。
  - V12：hook 放進來的「an object or list that the Tool fills」要「the Tool receives that very object」。
  - 具體例子：`def add(x: str, log: list = [])`，加上 `pre_hook=lambda x, log: {"x": x, "log": LOG}`，而 `LOG = []`。hook 拿到 `[]`，換上 `LOG`，兩者相等。依 V5，Tool 填的是驗證後的那份 list；依 V12 應該填 `LOG`。
  - `proto/patch.py:278-282, 304-305` 就是照 V5 做：`type` 相同且 `==` 就回傳 `self.objects[k]`。
  - 0.7.3 直接把 hook 的 dict 交給 Tool（`cantus/core/agent.py:518-524`），所以會填到 `LOG`。
  - `proto/repairs.py:52` 只試了預設值為 `None` 的情形，因此沒有碰到。
- **影響：** 共用的空 `dict` cache 或空 `list` 記錄永遠填不進去，每次呼叫都一樣，而且沒有錯誤。`spec:67` 放棄「複製」設計的理由正是要避免這種結果。B3 也沒有提到。
- **同源的第二個洞：** 巢狀值 `[1]` 改成 `[True]`、`{"force": 1}` 改成 `{"force": True}` 也算「相等」，hook 的修改會被悄悄丟掉。V5 沒有說「unchanged」怎麼判定。
- **confidence：** high。**grade：** P1（兩列照字面不能同時成立，但可以在 ticket 內選定規則並補一列）。

**2. hook 只改了 model 裡的一個欄位，整個 model 會被重讀；plain data 不能還原的情形沒有列**
- **位置：** `trace:141`（V5）、`trace:142`（V6）；`spec:103`；`spec:143`（B3）。
- **違反：** `{Pydantic model 參數 × 有轉換 validator／alias／exclude 的欄位 × hook 改另一個欄位}` 沒有列，也沒有 *lets through*。
- **證據（*read*）：**
  - `spec:103` 宣稱「What a `pre_hook` changed is read again, what it left alone is not. Reading everything again would convert twice, 100 °C to 212 to 413.6」。但 V5 的單位是**參數**，不是欄位。
  - hook 依常見寫法執行 `t["path"] = "/safe"; return {"t": t}`（`proto/repairs.py:55` 的 `tidy`）時，整個 `t` 重讀，沒被動過的欄位也再驗證一次。
  - (a) `t` 裡若有 `Annotated[float, AfterValidator(C→F)]`，212 會變 413.6，正是 `spec:103` 說要避免的事。
  - (b) `sender: str = Field("me", alias="from")`：`model_dump()` 給的是欄位名 `sender`，重讀時認的是 `from`。有預設值時會悄悄變回 `"me"`，沒有預設值時成為 V6 失敗。
  - (c) `Field(exclude=True)` 的欄位不在 plain data 裡，重讀後悄悄變回預設值。
  - (d) `list[Book]` 只 append 一筆，其他每一筆也都重讀。
  - 0.7.3 不重讀 hook 的結果，(a)、(b)、(d) 的 Tool 拿到的 dict 都帶著原來的值。(c) 的欄位在 0.7.3 也不在 dict 裡，改變只是 Tool 現在會看到預設值。
  - `proto/repairs.py:60-62` 只試了兩個分開的參數，沒有試同一個 model 內的欄位。
- **影響：** Tool 收到錯的數值或被重設的欄位，沒有錯誤。`allow_tool` 顯示的也是錯的值。
- **confidence：** high（(a)、(d)）；medium（(b)、(c) 依 Pydantic 的預設行為推論，未執行）。**grade：** P1。

**3. Tool 回傳「裝著收到物件的容器」是破壞性改變，但不在破壞性改變表；spec 還說 hook 看到的不變**
- **位置：** `trace:149`（V13 的 *lets through*）；`spec:88`；`spec:136-156`；K6（`trace:211`）。
- **違反：** `{Tool 結果 × [book]／{"book": book}／book.author × post_hook 的舊 guard}` 沒有到達 B 表，所以 K6／AC-12 也不會要求 CHANGELOG 與 guide 寫它。
- **證據（*read*）：**
  - 0.7.3 的 Tool 拿到 dict，所以 `return [book]` 給 `post_hook`、stream 與模型的是 dict 的 list。V13 說 0.8.0「stays an object, or its text」。
  - `trace:133` 卻寫「an old guard in a `pre_hook` or `post_hook` still sees what it was written for」；`spec:88` 寫「A guard in a hook sees what it saw」；`spec:156` 只說回傳收到的 `Book` 本身不是破壞性改變。
  - 例子：`post_hook` 寫成 `[{k: v for k, v in r.items() if k != "admin"} if isinstance(r, dict) else r for r in rows]`。0.8.0 不再濾掉 `admin`，物件的 `repr` 會連同該欄位進入 prompt。
- **影響：** 遮蔽或檢查結果的舊 `post_hook` 會悄悄失效，學生從 guide 的表裡看不到。使用者被問的 U9 也只提到 Tool 內的 guard（`requirement.md:36`）。
- **confidence：** high。**grade：** P1。

**4. dataclass、Optional、容器的參數沒有修補寫法；所有修補都只適用於單獨的 Pydantic model**
- **位置：** `trace:137`（V1）、`trace:150-151`（V14、V15）；`spec:141`（B2）；`spec:45-50`。
- **違反：** V1 與 B2 把 dataclass、`Optional`、`Union`、list、dict 都列為改變，但 `{這些型別 × 兩種第一行}` 沒有任何列。
- **證據（*read*）：**
  - 兩種第一行是 `Book.model_validate(book)` 與 `Book.model_validate(book).model_dump()`。
  - `@dataclass class P` 沒有 `model_validate`，會得到 `AttributeError`。`Optional[Book]` 收到 `None` 時 `model_validate(None)` 失敗。`list[Book]` 也不能用這一行。
  - `proto/bodyguard.py` 與 `repairs.py` 只試了單一的 `Target(BaseModel)`。
  - V15 的八種 guard 也沒有 dataclass 或 list 的版本。`spec:127` 又把 AC-07 固定在這八種。
- **影響：** guide 對 B2 所列的一半型別沒有可用的「What to do」。同時經由 HTTP 提供的 dataclass Tool 不知道怎麼寫，舊 guard 的靜默失效也沒有修法。
- **confidence：** high。**grade：** P1。

### P2

**5. pre_hook 回傳非 dict 時，check 看到什麼沒有完整定義**
- **位置：** `trace:71`（C8）、`trace:144`（V8）。
- **證據（*read*）：** C8 說值放在「the name of the first parameter」，又說「No parameter: `{}`」。以下組合沒有定義：
  - 沒有參數的 Tool。
  - 只有 `**kwargs` 的 Tool。
  - 有自己 `validate_args` 的 Tool（V9）。
- `proto/results-checks.txt:48` 顯示的是 `{'_pre_hook_value': None}`，兩句都不符。
- **影響：** `allow_tool` 可能收到內部名稱，或在 Tool 將收到一個值時看到空的 `args`。
- **confidence：** high。**grade：** P2。

**6. V8 造成的退步沒有列入破壞性改變**
- **位置：** `trace:144`；`spec:143`（B3）。
- **證據（*read*）：** 0.7.3 只以 `instance(value)` 呼叫（`agent.py:521-522`），所以 `def f(a, b=1, /)` 可以跑。V8 改為把其他有預設值的參數用名稱傳入，「so one that is positional only fails」。B3 只談回傳 dict 的情形。
- **confidence：** high。**grade：** P2。

**7. 自己的 `validate_args` 回傳非 dict，以及 async 的 Tool：V9 與其他列衝突**
- **位置：** `trace:145`（V9「as in 0.7.3 in all points」）、`trace:153`（A1）、`trace:71`（C8）。
- **證據（*read*）：**
  - V9 涵蓋的 Tool 若是 `async def`，A1 要拒絕，V9 要照 0.7.3「成功」。
  - 0.7.3 對非 dict 的 args 會呼叫 `pre_hook(args)`（`agent.py:512`）。C8 要求 check 收到 dict，沒有說這時怎麼辦。
  - `proto/patch.py:472-473` 自行加了一種新的錯誤，而且會被計入 `max_retries`；矩陣沒有這一列。
- **confidence：** high。**grade：** P2。

**8. 只有開頭或只有結尾的 code fence 沒有列**
- **位置：** `trace:89, 94, 95`（3.2 的規則、P2、P3）。
- **證據（*read*）：** 規則說「only this may stand」，可讀成每一段都可省略，所以 ` ```json\n{…} ` 沒有結尾 fence 時算 call。P3 的「a block that is not closed」又可讀成包含 fence。`proto/checks.py:342-345` 的案例兩種都沒有；`patch.py:39-50` 會接受。
- **影響：** 模型常省略結尾 fence。兩種實作都能通過 AC-04，行為卻相反。
- **confidence：** medium。**grade：** P2。

**9. AC-04 指定的回覆包含 `None` 與 `bytes`，P 列沒有它們的期望值**
- **位置：** `spec:124`；`trace:93-104`；`proto/checks.py:344`。
- **證據（*read*）：** `results-checks.txt:133-134` 顯示 `None` 讓 `TypeError` 離開函式、`bytes` 被接受。P7 的「no text」不清楚是否指 `None`。D8 只涵蓋經由 `run()` 的情形，沒有涵蓋公開的 `parse_tool_call(bytes)`，也沒有「bytes 外面有 fence」。
- **confidence：** high。**grade：** P2。

**10. 模型 handle 上的 `generate_messages`：有兩個未列的邊界**
- **位置：** `trace:123`（D3）、`trace:125`（D5）、`trace:129`（D9）；`spec:153`（B13）。
- **證據（*read*）：**
  - (a) 學生自己的 handle 在 0.7.3 就有一個同名、不同用途的方法時，0.8.0 會改為呼叫它。D3 定義了行為，但 B 表沒有；B13 只列了 `allow_tool` 與 `prompt_assembler`。
  - (b) `generate_messages` 設在**物件**上時，D5「looked up on the type」表示會悄悄不用它；沒有列說明。
  - (c) 直接呼叫 `ChatModelAsHandle.generate_messages(...)` 的 keyword、空 list、傳入的 list 是否被改，都沒有列。D9 只談 `generate`。
- **confidence：** high（a、b），medium（c）。**grade：** P2。

**11. query 的邊界沒有列**
- **位置：** `trace:223`（第 4 節第 2 列「the query as it is」）、`trace:113`（M4）。
- **證據（*read*）：** 0.7.3 用 `json.dumps` 放入 query（`agent.py:322-329`），所以 `agent.run("x", query={"q": 1})` 或數字可以跑。0.8.0 會變成 `Message("user", <非 str>)`，由 T6 報錯，而且錯誤怪罪 `DefaultPromptAssembler`，學生並沒有寫它。空字串 query 會成為 content 為空的 `user` 訊息，也沒有列；provider 是否接受我沒有驗證。
- **confidence：** high（非 str）；low（空字串的後果）。**grade：** P2。

**12. 第 4 節的 JSON 遇到無法序列化的 args 沒有列**
- **位置：** `trace:224, 231`；`trace:148`（V12）。
- **證據（*read*）：** V12 允許 `step` 的 override 把任意物件放進 action 的 args。`default=str` 只處理值，不處理非字串的 key（例如 tuple）與循環參照，兩者會讓 `json.dumps` 的例外離開 `run()`。0.7.3 對 event 用 `repr`（`agent.py:326`），不會這樣。
- **confidence：** high。**grade：** P2。

**13. Tool 自己回傳 `Result` 沒有列**
- **位置：** `trace:149`（V13）、`trace:165`（N1b）、`trace:228`（第 4 節第 7 列）。
- **證據（*read*）：** `agent.py:543-554` 對沒有 `post_hook` 的 Tool 也處理 `Result`。
  - `Result.failure` 會用 Tool 名稱當 `validator_name`，依術語表計入 `max_retries`。N1b 只談 validator，prompt 會寫成「The validator `a` rejected the result」。
  - `Result.success(book)` 裝著收到的物件時，是否轉為 plain data 也沒有說。
- **confidence：** high。**grade：** P2。

**14. V1 有三個型別邊界沒有列，或標了 *P* 但沒有證據**
- **位置：** `trace:137`（V1）、`trace:140`（V4）。
- **證據（*read*）：**
  - (a) `set[Model]`：V1 列了 set 並標 *P*，但 `checks.py:314` 與 `v2.py` 只試 `set[int]`。hook 仍需要 `model_dump()`，set 裡的 model 會變成不能 hash 的 dict，依我對 Pydantic 的理解會失敗。有 `pre_hook` 時的期望值沒有列。
  - (b) 預設值不是該型別的實例，例如 `book: Book = {"title": "x"}` 或 `= None`。Pydantic 預設不驗證 default，Tool 會收到 dict，V1 卻說會收到物件。
  - (c) `Iterable[...]` 與 `pre_hook`：C15 只談 check。hook 讀過之後 Tool 收到什麼沒有列。
- **confidence：** (b) high；(a)、(c) medium。**grade：** P2。

**15. 第 2 節與 Implementation Decisions 有幾項沒有列或 AC**
- **位置：** `trace:22`、`trace:31`；`spec:108`；`spec:169`。
- **證據（*read*）：**
  - (a) 「New names can be imported from `cantus`」沒有任何列。`cantus/__init__.py:58-116` 有明確的 `__all__`，新名稱是否加入也沒說。
  - (b) `spec:108` 要求改掉 model 模組中「knows nothing of Tier 2」的句子（`cantus/model/bridge.py:9-12`、`chat.py:11-14`），沒有列。
  - (c) `@debug` 印出的參數從 dict 的 JSON 變成物件的文字。這只出現在頁面清單，沒有行為列，也不在 B 表。
  - (d) `prompt_assembler` 在類別定義之後才設到 class 上，或中間類別的 `__init_subclass__` 不呼叫 `super()`：M6 與 T11 只談類別本體。對 `_build_prompt` 有 M10，對 `allow_tool` 有 C18，這裡沒有對應列。
- **confidence：** high。**grade：** P2。

**16. 已知會變錯的頁面句子清單有缺**
- **位置：** `spec:132`（AC-12「the list names those known」）、`spec:164-176`；`trace:206`（K1）、`trace:214`（K9）。
- **證據（*read*）：**
  - (a) `docs/site/quickstart-desktop.md:77`：「`Agent` only speaks the Tier 1 `.generate(prompt) -> str` protocol」。D1 之後不成立，但該頁只因 Python 版本列入。
  - (b) `max_iterations=12` 的建議只在 `core/agent.md` 與 docstring 被點名。`docs/site/cookbook/errors.md:258-264, 274` 與 `notebooks/task_template.ipynb` 也有，兩者的條目都沒提。
  - (c) `cantus/serve/channels/` 的 `_ed25519.py:20-23`、`_realtime.py:9`、`discord.py:18`、`googlechat.py:16` 的 docstring 寫著 CPython 3.10、3.11，不在 K1。`tests/serve/channels/test_ed25519.py:186` 還斷言 `"CPython 3.10" in doc`。
- **confidence：** high。**grade：** P2。

**17. 較小的未列組合**
- **位置與證據（*read*）：**
  - (a) A2（`trace:154`）只說 coroutine。`def` 回傳其他 awaitable 或 async generator 時會不會仍算成功，沒有說；C3 對 check 則明列「another awaitable」。
  - (b) D2／M4（`trace:113, 122`）：assembler 可以回傳 role `tool` 或帶 `tool_calls` 的 `Message`。經由只有 `generate` 的 handle，或 `MLXChatModel`（`mlx.py:69` 只取 role 與 content），`tool_calls` 會悄悄消失。
  - (c) V1 遇到字串註記（`from __future__ import annotations`）：`_common.py:54-68` 直接使用 `inspect.signature` 的字串，`Book` 可能無法解析。user story 4 沒有說明這個情形；0.7.3 的行為我沒有驗證。
  - (d) 模型多送了 Tool 沒有的參數：0.7.3 會悄悄丟掉。C8 沒說 check 看不到它。
- **confidence：** (a)、(b)、(d) high；(c) low。**grade：** P2。

## 未發現缺口的部分

- `trace` 第 3 節每一列都有 AC 編號，也都出現在 `spec` 的 AC 表。
- 2.1 節的 T1 到 T12 與 T5b 都有對應的列。
- S1 到 S7、N2 到 N8、L1 到 L7 內沒有找到其他缺口。
