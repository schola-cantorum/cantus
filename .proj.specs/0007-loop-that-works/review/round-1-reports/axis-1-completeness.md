# Stage 3 規格審查報告：epic 0007，軸 1（Completeness），第 1 輪

Packet commit `da2cfa28`。以下全部是 **read**：我只有讀檔工具，沒有執行任何東西。標成 *run* 的內容，都是引用 packet 裡已存的 prototype 輸出，不是我跑的。

## 1. Inputs read

| # | 項目 | 狀態 |
|---|---|---|
| 1 | `spec.en.md` | read |
| 2 | `traceability.md` | read |
| 3 | `requirement.md` | read |
| 4 | `reports/user-questions.md` | read |
| 5 | `reports/README.md`、`prototype/patch.py`、`checks.py`、`results-checks.txt`、`surface.py`、`results-surface-prototype.txt`、`results-mlx.txt` | read |
| 6 | `reports/trial-2026-12-31/README.md`、`reports/reading-rule/README.md` | read |
| 7 | `AGENTS.md`（由此 checkout 載入 context 的全文）、`CONTEXT.md` | read |
| 8 | ADR 0002、0013、0015、0017、0018、0019，含 amendment | read |
| 9 | `docs/agents/review.md`、`docs/agents/workflow.md` | read |
| 10 | `OPEN-QUESTIONS.md` 的 OQ-010、013、015、022 | read（只讀這幾則和相鄰條目） |
| 11 | `cantus/core/agent.py`、`observation.py`、`registry.py`，`protocols/tool.py`、`debug.py`、`_common.py`，`grammar/tool_call.py` | read |
| 12 | `cantus/model/bridge.py`、`chat.py`、`loader.py`、`providers/mlx.py` | read |
| 13 | `cantus/adapters/_remote_tool.py`、`cantus/serve/introspection.py` | read |
| 14 | `tests/test_agent_tools.py`、`tests/legacy/test_dispatch_override_guard.py`、`tests/test_tool.py` | read |
| 15 | `docs/site/core/agent.md`、`protocols/identity.md`、`protocols/analyzer.md`、`pyproject.toml`、`.github/workflows/test.yml` | read |

**另外讀的檔案**
- 規則：`docs/agents/runtime.md`、`docs/agents/language.md`（只搜尋）
- prototype：`patch_mlx.py`、`mlxcheck.py`
- `cantus/`：`__init__.py`、`core/_legacy_events.py`、`core/event_stream.py`、`core/event_stream_persistence.py`、`inspect.py`、`protocols/analyzer.py`、`validator.py`、`skill.py`、`model/factory.py`、`model/chat_template.py`、`model/providers/openai.py`、`serve/app.py`、`serve/dashboard.py`、`adapters/_arguments.py`、`langchain.py`、`mcp_server.py`
- 測試（部分）：`tests/test_registry.py`、`tests/test_failure_handling.py`
- `docs/site/`：`protocols/tool.md`、`debug.md`、`memory.md`、`serve.md`、`validator.md`，`cookbook/patterns.md`、`errors.md`、`tips.md`，`core/inspector.md`、`model-providers.md`、`quickstart-agent.md`
- `docs/migrations/MIGRATION_v0.6.0_to_v0.7.0.md`（約 1475–1554 行）
- 只搜尋：`supply-chain.yml`、`cross-platform-install.yml`、兩份 README、`notebooks/`

**版本證據：** 此 worktree 的 `HEAD` 指向 `specs/0007-loop-that-works`，reflog 有一筆到 `da2cfa28…` 的 commit。我沒有 shell，沒有用 `git status` 確認工作目錄乾淨。沒有開 `review/round-*`，也沒有讀 `.scratch/`。

## 2. Completion status

**complete**。必讀項目沒有缺。

## 3. Findings

沒有要求 P0。P1 共 8 項（1–8），P2 共 17 項（9–25）。

### P1

**1. 同一個 Tool 經 Agent 收到 `Book`，經 HTTP、MCP、其他 framework 或 `cantus.workflows` 收到 dict；沒有任何列，也沒列入 breaking change**
- 位置：`traceability.md` 3.4 V1、3.1 C13；`spec.en.md` B2、B3（表格 122–124 行）、Trust boundaries「HTTP clients, MCP servers: Not touched」、頁面表 `protocols/serve.md` 等列。
- 違反：{型別 × 欄位 × 邊界} 要到達 AC；breaking change 要列全。
- 證據（read）：
  - `serve/app.py:415` 直接呼叫 `tool_instance.run(**body)`，`body` 是 JSON dict，不經 `validate_args`。
  - `adapters/langchain.py:102` 是 `backing(**kwargs)`；`adapters/dspy.py:98`、`adapters/huggingface.py:97` 同類。
  - 0.7.3 的 `validate_args` 回傳 `model_dump()`（`protocols/tool.py:112`），所以 Agent 路徑也是 dict，兩條路徑寫 `book["title"]` 都能用。
  - B2 的「What to do」要學生改成 `book.title`。照做後，HTTP 呼叫會是 `AttributeError`，也就是 500。
  - C13 只說「檢查不會被問」，沒說參數型別不同。頁面表給 `serve.md`、`adapters.md`、`workflows.md` 的內容只有 C13 和 description。
- 影響：Charter 的學生最後要把 Tool 接上 serve 或 gateway。照 migration guide 改，會弄壞原本能用的 HTTP 呼叫，而 guide 不會提。
- 信心：high。等級：**P1**

**2. 「誰還能改到參數」的句子漏掉其他共用物件，C 列也沒有對應的 lets-through**
- 位置：`spec.en.md`「The check」引言（53–54 行）；`requirement.md` U1；`traceability.md` C8、C12、C14、C19。
- 違反：這句要請使用者確認，用來取代先前那句錯的話；C 列應涵蓋它宣稱的窮舉。
- 證據（read）：句子說只有兩種來源：`allow_tool` 本身，或另一個執行緒共用「your `pre_hook` put in」的物件。至少還有：
  - (a) **函式預設值。** C8 規定 `pre_hook` 漏掉有預設值的參數時，Tool 收到「the Tool's default」，那就是函式的預設物件本身，跨呼叫共用（`patch.py:255-256` 用 `apply_defaults`）。另一個執行緒能改它，`pre_hook` 並沒有放進任何東西。C11 允許檢查改內容，所以改動還會留到下一次呼叫。
  - (b) **Pydantic validator** 回傳快取的共用物件。C19 只說它先執行。
  - (c) **自訂 `validate_args`**（V9「that method decides」）回傳共用物件。C12「nobody else holds it」在 (b)、(c) 也不成立。
  - prototype 的「a default object is shared by two calls: False」只測了沒有 `pre_hook` 的 Pydantic 路徑。
- 影響：使用者會第二次確認一句不完整的保證，說明頁也會照寫。
- 信心：(a) high；(b)(c) medium。等級：**P1**

**3. 類別定義之後才換上的 `_build_prompt`、以及學生改寫的 `_parse_action`：沒有列，會默默被跳過或沒有承諾**
- 位置：`traceability.md` M9、S6、2 節表；`spec.en.md` User Story 7（28 行）與 88 行。
- 違反：User Story 7「an error with the new way of writing it wherever my code would be skipped」。
- 證據（read）：
  - M9 只涵蓋「defined in a subclass or a mixin」和「called」。`Agent._build_prompt = my_fn`、`agent._build_prompt = my_fn`，或中間類別的 `__init_subclass__` 不呼叫 `super()`，都不會報錯，也不會再被呼叫。
  - 同樣的限制，`allow_tool` 有 C18，0.7.0 的 migration guide 對 `_dispatch_skill` 也寫明（約 1478–1480 行），OQ-013 也記錄過。`_build_prompt` 沒有。
  - `_parse_action` 今天由 `step` 呼叫（`agent.py:227`）。用 0.7.3 跑會思考的模型時，改寫它來去掉 `<think>` 是合理的繞法。spec 只承諾 `step` 和 `_dispatch_tool` 照舊，沒說 `_parse_action` 是否仍被呼叫。實作若把解析移走，改寫就會默默失效。
  - 88 行說改寫 `step`「goes on working」，但照抄 0.7.3 內容的 `step` 會呼叫 `self._build_prompt(state)`（`agent.py:225`），依 M9 得到沒有指引的 `AttributeError`。S6 沒有這個情況。
- 影響：正是這個 epic 想避免的「默默被跳過」。
- 信心：high（`_build_prompt`）、medium（`_parse_action`）。等級：**P1**

**4. `@debug` 包過的 Tool 沒有任何列；C8 在 class-first Tool 加 `@debug` 時不成立**
- 位置：`traceability.md` C8、A1、3.4。凍結 prompt 第 11 項把 `cantus/protocols/debug.py` 列為「spec 會改變的現況」，矩陣卻沒有提到它。
- 違反：C8「every argument that the Tool will receive, by the name of the parameter … defaults included … under the name of the first parameter」。
- 證據（read）：
  - `debug.py:50,67` 把 `target.run` 換成 `traced(*args, **kwargs)`，沒有 `functools.wraps`，也沒有 `__wrapped__`。
  - prototype 用 `inspect.signature(type(tool)._fn or tool.run)`（`patch.py:254`）。class-first Tool 沒有 `_fn`，所以讀到的簽章是 `(*args, **kwargs)`。
  - 推導結果：`pre_hook` 回傳非 dict 時，檢查看到 `{"args": ("/only",)}`，不是 `{"path": "/only"}`。`pre_hook` 漏掉預設參數時，檢查看不到該預設值。
  - `debug.py:72-76` 用 `json.dumps(..., default=str)`，印出的參數會從 JSON 物件變成 `"title='A' copies=1"` 這種文字。breaking change 表沒有列。
  - `results-checks.txt` 沒有 `@debug` 的案例。
- 影響：學生除錯時加上 `@debug`，檢查函式看到的參數名稱就變了，以 `args["path"]` 判斷的檢查會壞掉。
- 信心：high（讀碼推導，未執行）。等級：**P1**

**5. A1 沒有涵蓋 `@validator` 的 `async def`、`async` generator、「`def` 回傳 coroutine」的 Tool，也沒定義和檢查的先後**
- 位置：`traceability.md` A1、T8、C1。
- 違反：{Tool、`pre_hook`、`post_hook`} ×「async 的寫法」要各自到達期望行為。
- 證據（read）：
  - A1 要求 `post_hook` 是 `async def` 時得到 T8。但文件教的寫法是 `@validator`，而 `Validator.__call__` 先檢查 `isinstance(out, Result)`（`validator.py:66-72`），會丟出 `Validator <name> must return Result, got coroutine`，不是 T8，coroutine 也沒關閉。prototype 只測了普通函式的 async `post_hook`（`checks.py:299-302`）。
  - `async def` 裡有 `yield` 時得到的是 async generator，`inspect.iscoroutine` 為 False（`patch.py:267`）。它仍會像 0.7.3 一樣「成功」而從未執行。
  - Tool 是 `def` 但回傳 coroutine（例如 `def` decorator 包住 `async def`）：檢查那邊有 C3、C7，Tool 這邊沒有。A1 的「Nothing of it has run」在此不成立。
  - 先後：prototype 先問 `allow_tool` 再拒絕 async Tool，學生按了 y 之後才看到 Tool 不能跑。C1「returns True → the Tool runs」與 A1 對同一輸入給出不同結果。
- 影響：最常見的 async guardrail 寫法得不到說明原因的訊息，async generator Tool 仍是假成功。
- 信心：high（`@validator`）、medium（其餘）。等級：**P1**

**6. Tool 名稱與 `validator_name` 的換行沒有被規則涵蓋，和「nothing in a Tool's text or name opens a new one」矛盾**
- 位置：`traceability.md` 4 節第 5–7 列、207 行；`spec.en.md` Trust boundaries「each stands on one line」。
- 違反：名稱 × 換行字元這一格沒有正確的期望值，也沒有 fixture。
- 證據（read）：
  - 規則是「Each JSON text and each `repr` stands on one line」。但 `Result of <tool>:`、`Error from <tool>:`、`The check <validator_name> failed:` 裡的名稱既不是 JSON 也不是 `repr`，prototype 直接插入（`patch.py:131,133,138`）。
  - `tools=[]` 時 `_parse_action` 不檢查名稱（`agent.py:435-436`）。模型給 `"x\nSystem: ..."` 這種名稱會走到 dispatch，再原樣出現在 `Error from ` 後面。匯入的 Tool 名稱也來自外部（`_remote_tool.py:45`）。
  - 第 7 列：`validator_name` 是 `action_parse` 時，feedback 原樣插入。保留名只在 `@validator` 和 `register_validator` 檢查（`validator.py:90,96`）。普通函式當 `post_hook`，或 Tool 自己回傳 `Result.failure`，名稱取自函式名或 Tool 名（`agent.py:545-549`）。叫 `action_parse` 的 Tool 就能把多行文字放進 prompt。
  - fixture 只列「an argument, a reply and a feedback that hold U+2028 and U+0085」，沒有名稱。
- 影響：trust boundary 的句子不成立，而驗收測試不會發現。
- 信心：high。等級：**P1**

**7. 模型輸出含 lone surrogate 時，新 prompt 會帶出無法編碼的字元；0.7.3 不會**
- 位置：`traceability.md` 4 節第 3、4 列與 207 行（`json.dumps(..., ensure_ascii=False, default=str)`）；V、P 各列。
- 違反：字串內容的邊界值沒有列；也是沒有記載的行為改變。
- 證據（read，加上 Python 標準行為，未執行）：
  - `json.loads` 接受 `"\ud83d"` 並產生 lone surrogate，經 `args` 或 `thought` 進入 stream。
  - 0.7.3 用 `repr(e)` 放事件（`agent.py:326`），`repr` 會把它跳脫成 `\ud83d` 文字。
  - 新規則用 `ensure_ascii=False` 直接輸出該字元；`_one_line` 只處理換行。之後送 HTTP 或進 tokenizer 時編碼成 UTF-8 會丟 `UnicodeEncodeError`，從 `run()` 出去。
  - 小模型寫壞 emoji 時會出現半個 surrogate pair。
- 影響：模型一個壞字元就結束整個 run，而且錯誤和學生的程式看起來無關。
- 信心：medium-high。等級：**P1**

**8. HTTP introspection 的輸出會變，沒有列，也沒列入 breaking change**
- 位置：3.4 V10、3.5 N1、2 節；`spec.en.md` B7；頁面表的 `protocols/serve.md`。凍結 prompt 第 13 項把 `introspection.py` 列為 spec 會改變的現況。
- 違反：Charter 把 HTTP endpoint 列為 contract surface；新型別 × 每個消費者要有列。
- 證據（read）：
  - `introspection.py:395` 的 `type=type(event).__name__`。經 `SessionTracker.finish(stream=...)` 交入 Agent 的 stream 時，參數錯誤的步驟在 `GET /introspection/workflows/{run_id}` 和 TUI 會從 `ToolErrorObservation` 變成 `ToolArgumentsErrorObservation`。
  - 該步驟的 summary 仍寫死 `"ToolErrorObservation tool=…"`（382 行），`type` 和 `summary` 兩欄名稱不一致。
  - `MaxRetriesObservation` 落到 383 行，只剩型別名稱，`tool_name` 不見了。
  - `docs/site/protocols/serve.md:487-492` 逐型別寫出 summary 契約，頁面表沒有要求更新。
  - 限制：內建的 HTTP 呼叫路徑不會產生這兩種型別（`serve/app.py:417-432`），只有 host code 自己交入 stream 才會。
- 影響：依 `type` 字串分類的消費者會壞，而 B7 只談 Python 的 `type(x) is`。
- 信心：high。等級：**P1**

### P2

**9. Registry 收的不一定是 `Tool`，沒有列**
- 位置：C8、C12、V9、V11、S7。
- 證據（read）：`Registry.register("tool", obj)` 接受任何有 `name` 的物件，且有測試保證（`tests/test_registry.py:155-162`）。`agent.py:496-499` 明確支援沒有 `validate_args` 的物件。這時 `args` 就是 stream 裡的 dict，C12、V11 不成立（prototype 只在呼叫 `validate_args` 時 deepcopy，`patch.py:382`）。只有 `__call__` 而沒有 `run` 的物件，會在 `patch.py:254` 以 `AttributeError` 離開 `run()`，0.7.3 能跑。
- 影響：0.7.3 能用的物件可能讓 run 中斷，stream 也可能被改。
- 信心：high。等級：**P2**

**10. 自訂 `validate_args` 回傳非 dict，沒有列**
- 位置：V9、V5、C8。
- 證據（read）：0.7.3 有明確分支 `pre_hook(args)`（`agent.py:512`）；V9 只說「that method decides」。prototype 移除了該分支（`patch.py:352`），行為變成 `pre_hook TypeError`。
- 影響：悄悄的行為改變，檢查看到什麼也沒有定義。
- 信心：high。等級：**P2**

**11. 參數種類的矩陣不完整：positional-only、`*args`、與 `**kwargs` 同名**
- 位置：C8、C9、V7、V8。
- 證據（read）：
  - `def body(a: int, /)` 是現有測試的案例（`tests/test_tool.py:495-508`），C8 沒提。
  - 有 `*rest` 的 Tool，`apply_defaults` 會多出 `rest: ()`，與「No parameter: `{}`」不合。
  - `def t(path="/default", /, **kw)`：模型給 `path="/x"` 時，Tool 收到 `path="/default"` 和 `kw={"path": "/x"}`，而檢查依名稱只看到 `/x`（`patch.py:257-262`）。檢查看到的不是 Tool 實際使用的值。
- 影響：最後一種情況下，檢查會核准錯的值；罕見。
- 信心：high（讀碼）。等級：**P2**

**12. `Iterable[...]` 的錯誤元素會在檢查裡爆出來，讓 run 結束**
- 位置：C4 × C15、V2、V10。
- 證據：C15 和 `results-checks.txt` 的 iterators 案例顯示它是延遲讀取的 iterator（*run*，prototype）。Pydantic 對它的元素也是延遲驗證（read，我對 library 的了解，未驗證）。檢查一讀到壞元素就丟 `ValidationError`，依 C4 直接離開 `run()`。這其實是模型的錯，和 spec 86 行的理由「the model cannot repair the student's check」不合。
- 影響：模型一個錯誤參數就中止程式；也不會計入 `max_retries`。
- 信心：medium。等級：**P2**

**13. 同一輸入同時符合兩列時，沒有定義先後**
- 位置：C2、C3、C10。
- 證據（read）：檢查改了 `args` 的鍵又回傳 `False`，C2 說是 "not allowed"，C10 說是 T4。改了鍵又忘記 `return`，則是 T1 或 T4。另外 C10 說「sets … a key」就報錯，但設回同一個物件時 prototype 不會報（比對用 `is not`，`patch.py:364`）。
- 影響：實作者各自解讀，測試計畫也無法固定。
- 信心：high。等級：**P2**

**14. `generate` 與 `generate_messages` 的優先順序缺幾格**
- 位置：D1、D3、D5。
- 證據（read），沒有列的情況：
  - 直接替換 `ChatModelAsHandle.generate = 自己的函式`。兩個方法在同一類別，`generate_messages` 勝出（`patch.py:177-185`），替換默默失效，與 D3「so nothing is skipped」矛盾。
  - `generate_messages` 只設在物件上，會被忽略。
  - 同一類別同時改寫兩者。
- 影響：在 notebook 裡 patch `generate` 做記錄的學生會被跳過。
- 信心：high。等級：**P2**

**15. `ChatModelAsHandle` 的 `system=None`、`""` 與直接呼叫 `generate(prompt)`，沒有列**
- 位置：D4。
- 證據（read）：`bridge.py:33-34` 明文規定 `None` 或 `""` 會省略 system 訊息。D4 只寫 `system="x"`。
- 影響：小；`""` 可能多出一個空的 system 訊息而沒有測試抓到。
- 信心：high。等級：**P2**

**16. handle 沒有回傳 `str` 的新行為沒有完整記載**
- 位置：P9、B10。
- 證據（read）：0.7.3 的 `generate` 忘記 `return`，或寫成 `async def`，會以 `TypeError` 立刻離開 `run()`。P9 後變成 `json_syntax`，一路重複到 `max_iterations`。B10 只點名 `bytes` 和大數字，沒提 `None` 和 coroutine；coroutine 是否關閉也沒寫。
- 影響：學生自己的 bug 從立即報錯變成「模型答錯八次」。
- 信心：high。等級：**P2**

**17. 解析錯誤的文字：缺組合，也有互相矛盾的要求**
- 位置：P3、P7、P8、P9 對 4 節 207 行。
- 證據（read）：
  - P3、P7、P8 要求 0.7.3 的文字，而 0.7.3 的 preview 只轉換 `\n`（`agent.py:472`）。4 節要求 preview 一行，含 `\r`、U+2028、U+0085。沒寫是 feedback 改變，還是 assembler 顯示時才轉；若是前者，也沒列入 breaking change。
  - P9 沒寫非 `str` 回覆的 `raw_output_preview` 是什麼（0.7.3 的 `raw[:500]` 對 `None` 會失敗；prototype 用 `repr`）。
  - P2 × P9：包在 fence 或思考後的大數字或深巢狀，prototype 給 `JSONDecodeError`（`patch.py:40-46`），不是 P9 寫的 `got <type>`。
- 影響：AC-04 對這些輸入無法一致判定。
- 信心：high。等級：**P2**

**18. MLX：呼叫時的 `max_tokens` 無效值，以及 `stream` 碰到上限，沒有列**
- 位置：L1、L2、L6。
- 證據（read）：L6 只驗證 constructor。`chat(max_tokens=None)`、`0`、`True`、`"8"` 沒有期望值；prototype 用 `setdefault` 直接傳給 `mlx-lm`（`patch_mlx.py:25`）。L1 只涵蓋 `chat`。`stream` 的預設上限從 256 變 1,024，被截斷時只有文字，沒有任何訊號，這點沒列也沒寫明是已知限制。
- 影響：User Story 6「to be told」在 `stream` 不成立而沒有說明。
- 信心：high。等級：**P2**

**19. B9 與 B11 沒有行為列**
- 位置：`spec.en.md` B9、B11；`traceability.md` 3.4 標題「Arguments and results」、M8。
- 證據（read）：
  - 3.4 沒有任何一列談 Tool 的回傳值。B9 只經 K6 驗證「有寫進文件」，沒有行為測試。stream 裡的 `ToolObservation.result` 現在是 `Book` 實例，把它 `json.dumps` 或交給 `JsonLinesPersistence.append`（`event_stream_persistence.py:39`）會丟 `TypeError`，B9 只提到模型看到的文字。
  - B11 說 `dataclasses.replace` 會把 `prompt_assembler` 傳給自訂 `__init__`，M8 只測預設的 `__init__`。
- 影響：兩項 breaking change 可能與實作不符而沒有測試發現。
- 信心：high。等級：**P2**

**20. 2 節的介面形狀有些沒有到達任何 AC**
- 位置：`traceability.md` 2 節、第 3 行「every row reaches an acceptance criterion」。
- 證據（read），沒有 AC 欄，也沒有對應列的有：
  - 「New names can be imported from `cantus`」和 `cantus.__all__`。K6 只查文件。
  - `PromptContext` 是 frozen。
  - 直接呼叫 `Tool.validate_args` 的回傳值；V 列只看 Tool 收到什麼。
  - `generate_messages(messages, **kwargs)` 的 kwargs 轉傳。
- 影響：公開介面可以漏掉而全部 AC 仍通過。
- 信心：high。等級：**P2**

**21. AC-13 沒有任何矩陣列指向它，AC-14 只有 P4 指回去**
- 位置：`spec.en.md` AC 13、14；`traceability.md` 各 AC 欄。
- 證據（read）：AC-13 列出 L1–L3、M1、P2，AC-14 列出 C1、C2、P4。矩陣的 AC 欄裡，13 從未出現，14 只在 P4。真實模型的門檻（1–12 題至少 9 題、控制組至多 2 題、U6 的 13–16 題只記錄）也沒有矩陣列。
- 影響：spec 自稱由矩陣派生，這一條不是。依矩陣分票時可能漏掉真實模型驗收。
- 信心：high。等級：**P2**

**22. N 列沒有直接涵蓋 `post_hook` 驗證失敗**
- 位置：1 節 Counted failure、N1、N5。
- 證據（read）：定義包含 `ValidationErrorObservation`，但沒有一列說明「Tool 已執行、`post_hook` 回傳 `Result.failure` 四次」會結束 run，也沒有兩種 counted failure 混合的情況，或 `message` 此時取 `feedback`。`checks.py` 的 retries 只測參數錯誤。對照：`quickstart-agent.md` 第 5 步正是這種 guardrail。
- 影響：最常見、而且有副作用的情況沒有指定測試。
- 信心：high。等級：**P2**

**23. 頁面清單遺漏會變成錯誤的既有文字**
- 位置：`spec.en.md`「Pages that change」；K7。
- 證據（read）：
  - `cookbook/errors.md:242` 說 Agent 送出「one bare JSON string … no instruction about the output format」，0.8.0 起不成立（整段在 234–246 行）。表格對該頁只要求兩個新 observation 和 P2、P3。
  - `core/agent.md:74` 舉「thousands of digits」會讓 `run` 丟例外，P9 後不成立。
  - `cookbook/errors.md:216,254` 建議用 `outlines`，沒提它搬到獨立的 extra。
  - `quickstart-agent.md:9` 寫 3.10 or newer，但不在 3.12 那一列；只靠 K1 的「install pages」間接涵蓋。
  - `protocols/memory.md` 的 `create`、`str_replace`、`delete` 是會寫入的 Tool，表格沒要求它指向 `allow_tool`。
  - OQ-015 記的殘留：`Agent.run` docstring 的 `max_iterations=12` 建議（`agent.py:238-243`）和它的測試，也沒有處置。
- 影響：頁面會和新行為相反，AC-12 只核對表上寫的句子，不會抓到。
- 信心：high。等級：**P2**

**24. 宣告的 Python 版本沒有定下來**
- 位置：K1、AC-11。
- 證據（read）：K1 只說 3.12 為最低、3.13 為建議，沒說 classifiers 是否加入 3.14。AC-11 的 smoke 和 audit 只有 3.12、3.13，隱含不宣告 3.14。ADR-0019 不宣告 3.14 的理由是 `outlines-core`，K3 正好移除它。README 61 行（兩個語言版本）說 `runtime` 在 3.14、3.15 裝不起來，原因也是它；該段是否更新、以什麼實測為據，沒有列。
- 影響：實作票要自己猜，README 可能留下過期的限制。
- 信心：medium。等級：**P2**

**25. 既有的 `_dispatch_skill` 防護沒有列**
- 位置：M9、S5；OQ-013。
- 證據（read）：同一個 `__init_subclass__` 會加入 T2、T3、T5 和包裝 `allow_tool`，但沒有列說 `_dispatch_skill` 的錯誤要照 0.7.3 保留，也沒有列說同一類別同時觸發多個錯誤時先報哪一個。OQ-013 要求在此時更新或取代那段訊息；spec 沒提這個決定，雖然 87 行已說 `_dispatch_tool` 會在 0.9.0 改變。
- 影響：小，現有測試 `test_dispatch_override_guard.py` 會擋住直接刪除。
- 信心：medium。等級：**P2**

## 已核對、沒有發現缺口的部分

- U1–U6 都有對應的列或 AC（U1 的內容見第 2 項）。
- B1–B8、B10、B12–B15 都有行為列或 K 列，但 B2、B3、B7、B10 有上面指出的缺口。
- 3.7 的 S1–S6 都有控制組；S7 沒寫控制組，雖然該節開頭說「Each with a control」（屬軸 2，只在此提一句）。
