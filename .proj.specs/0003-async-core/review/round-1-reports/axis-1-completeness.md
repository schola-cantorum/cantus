# Stage 3 對抗式審查：Epic 0003 async core，Axis 1 Completeness，Round 1

Packet commit：`c52989a3426e22f474ca6f6f4de354191efc1403`（由 dispatch 給定。我只有讀檔工具，沒有自行用 Git 核對 hash，讀的是 checkout 現有內容）。
所有關於程式行為的敘述都是 *read*，我沒有執行任何東西。推論另標「推論」。路徑相對於 repository 根目錄。

## 1. Inputs read

| # | 項目 | 狀態 |
|---|---|---|
| 1 | `spec.en.md` | read |
| 2 | `traceability.md` | read |
| 3 | ADR-0016、ADR-0015（含 amendments） | read |
| 4 | `requirement.md` | read |
| 5 | `reports/user-questions.md` | read |
| 6 | `reports/prototype-loop/`：`README.md`、`runner.py`、`results-caller.txt`、`results-kernel.txt` | read |
| 7 | `reports/prompt-trial/README.md` | read |
| 8 | `reports/windows-ctrl-c-probe/README.md` | read |
| 9 | `AGENTS.md`、`CONTEXT.md` | read |
| 10 | ADR-0013、0017、0018、0019 | read |
| 11 | `docs/agents/review.md`；`workflow.md` stage 2、3、5、8 | read |
| 12 | `OPEN-QUESTIONS.md`：OQ-010、011、013、015、019、022 | read |
| 13 | `cantus/core/agent.py`、`observation.py`、`registry.py`；`cantus/protocols/tool.py`、`debug.py`、`_common.py` | read |
| 14 | `cantus/model/bridge.py`、`chat.py`、`loader.py`、`providers/mlx.py` | read |
| 15 | `cantus/serve/app.py`（200–468 行，含 `_register_tool_endpoint`）、`introspection.py`；`cantus/adapters/` 全部檔案（`__init__.py` 除外） | read |
| 16 | `tests/test_agent_tools.py`、`tests/legacy/test_dispatch_override_guard.py`、`tests/test_tool.py` | read |
| 17 | `docs/site/core/agent.md`、`protocols/identity.md`、`protocols/analyzer.md`；`pyproject.toml`；`.github/workflows/test.yml` | read |

**額外讀的檔案**
- 全文：`docs/agents/runtime.md`、`docs/research/2026-12-05-retries-and-sync-async-seams.md`、`docs/site/protocols/workflows.md`、`tests/agent_helpers.py`、`tests/test_debug.py`。
- 全文（`cantus/`）：`__init__.py`、`inspect.py`、`core/{action,event_stream,event_stream_persistence,_legacy_events}.py`、`grammar/tool_call.py`、`identity/soul.py`、`protocols/{analyzer,validator,skill,memory_auto}.py`、`workflows/*.py`（`__init__` 除外）、`model/providers/{anthropic,_translate}.py`。
- 只看 grep 結果：`docs/site/` 其他頁、README、`notebooks/`、其他 workflows、`tests/`、`results-mlx-seed.txt`。

沒有開啟任何 `review/round-*`。Host 自動載入了使用者的 memory 索引與全域指示，沒有任何 finding 以它為依據。

## 2. Completion status

`complete`。必要輸入全部讀到。

## 3. Findings

P0：0 件。P1：18 件。P2：13 件。

### P1

**1. `_dispatch_tool` override 的本體在哪條執行緒跑、會擋住什麼、拋例外時怎樣，沒有任何列**
- 位置：`traceability.md` 第 1 節第 14 行、W4（80）、O1（175）、N7（193）；`spec.en.md` 84 行、B5（148）。
- 違反：每個 {type × field × boundary} 要到 AC；`spec.en.md` 84 行的「One rule for students' code」。
- 證據（read）：
  - 「Asynchronous code」的定義只列 `async def` 的 Tool、hook、seam method，沒有 `_dispatch_tool`。
  - 它被強制改成 `async def`（T5），所以本體在 loop 的執行緒上跑。0.7.3 在呼叫者執行緒上跑（`cantus/core/agent.py:286`）。
  - OQ-013 說這個 override「可能是學生唯一的權限檢查」。常見寫法是 `input("允許嗎？")`、查 `sqlite3`、或呼叫另一個 `agent.run()`。
  - 照 T5 改成 `async def` 後，`input()` 會占住整個 process 共用的 loop，notebook 的 `sqlite3` 連線會得到 `ProgrammingError`，`agent.run()` 會得到 T1。
  - override 拋例外，或回傳不是 Observation 的東西，也沒有列。0.7.3 的行為是例外離開 `run()`，或由 `EventStream.append` 拋 `TypeError`（`event_stream.py:26`）。
- 影響：遷移指南只教改 `async def`，照做後 `sqlite3` 檢查會失敗，互動式確認會卡住其他 run。B5 和「Not breaking, but named」都沒有提到。
- 信心：high。建議：**P1**

**2. `validate_args`（含學生的 Pydantic validator）、`_parse_action` override 在哪裡跑，沒有列**
- 位置：第 1 節第 13 行；W1–W4；V1–V9；O6（180）。
- 證據（read）：
  - 「Synchronous code」只列 Tool 本體、hook、seam method、`generate`／`generate_messages`。
  - `validate_args` 會執行學生寫的程式碼：`Book` 的 `field_validator`，或 class-first Tool 覆寫的 `validate_args`（`tool.py:103`、`agent.py:497`）。
  - O6 允許覆寫 `_parse_action`，但不說它在哪條執行緒，也不說 `async def _parse_action` 會怎樣。
- 影響：實作者很可能直接在 loop 上呼叫。這樣 validator 裡的慢查詢會擋住所有 run、Ctrl-C 到不了、thread-bound 物件失敗，與 84 行的規則相反，也沒有測試會發現。
- 信心：high。建議：**P1**

**3. 「同一個 in-process model」沒有定義：兩個 handle 包同一個 chat model**
- 位置：第 1 節第 16 行；W3（79）、W5（81）、W11（83）；AC-09。
- 證據（read）：
  - 矩陣只說「of one in-process model」。屬性可以在 handle 或裡面的 chat model 上，但鎖和專屬執行緒以哪個物件為鍵沒有寫。
  - 文件的寫法是每個 agent 各包一次 `ChatModelAsHandle(chat)`。兩個 agent 共用一個 `MLXChatModel` 時，以 handle 為鍵就會有兩把鎖、兩條執行緒、一份權重。
  - 學生自己包 `ModelHandle` 的 logging wrapper，和直接使用原 handle 並存時，情況相同。
  - 專屬執行緒「kept for that model」留到何時也沒寫。每個 request 新建 handle 的 server 會累積執行緒。
- 影響：正是 `spec.en.md` 87–88 行要避免的「two generations could use one set of weights at once」。
- 信心：high。建議：**P1**

**4. 從 `generate` 裡面再呼叫 `run()`、或再用同一個 model：沒有列**
- 位置：R5（66）只列「synchronous Tool, hook or seam method」；W5「waits without a limit」。
- 證據（read＋推論）：第 1 節把 `model.generate` 也算 synchronous code，R5 卻沒有。學生的 model wrapper（先問另一個 agent，再回答）若和內層 agent 共用同一個 in-process model，持鎖的執行緒會等自己。W5 沒有說鎖是否可重入。
- 影響：永久等待，只有一次 T9 提示，而 T9 說「另一個 generation 還在跑」，會誤導。
- 信心：medium。建議：**P1**

**5. 巢狀呼叫的矩陣少了幾格：`arun` 在 `run` 裡、`run` 在 `arun` 的同步 Tool 裡、取消外層 `arun`**
- 位置：R5–R7（66–68）；W1–W4 的兩欄；I5（100）、I10（105）。
- 證據（read）：
  - T1 建議在 async code 裡改用 `await agent.arun()`。照做就是 `run()` 底下的巢狀 `arun()`。內層的同步 Tool 該回到外層呼叫者的執行緒，還是用 daemon thread，兩欄都不適用。`runner.py` 用 contextvar 繼承 caller，但規格沒有承諾。
  - 在 `arun()` 的同步 Tool（daemon thread）裡呼叫另一個 agent 的 `run()`：R5 只寫「under `run()`」，R7 只寫 async code。原型跑過 20 層（`results-caller.txt` 的 arun_pool），矩陣卻沒有。
  - 取消外層 `arun()` 時，I10 說同步 Tool 會跑到結束。若那個 Tool 正在跑內層 `run()`，內層 agent 會繼續呼叫 model 和有副作用的 Tool。I5 只涵蓋 `run()` 加 interrupt。
- 影響：agent 呼叫 agent 是這個 epic 點名的情境，取消語意卻沒有定義。
- 信心：high。建議：**P1**

**6. `sys.exit()` 在 `arun()` 之下沒有列**
- 位置：I13（108）、I14（109）只寫 `run()`；AC-06。
- 證據（read＋推論）：Trust boundaries（`spec.en.md` 74 行）說學生的程式「cannot end」的 loop 是 cantus 自己的。`arun()` 跑在使用者的 loop，例如 server。asyncio 對 task 裡的 `SystemExit` 會往 `run_forever` 外拋，所以一個 Tool 的 `sys.exit()` 可能結束整個 server。0.7.3 沒有 `arun`，也沒有「as in 0.7.3」可以依循。
- 影響：實作者要自己決定傳出、轉成 Observation 或轉成別的例外。
- 信心：high（缺列）／medium（後果）。建議：**P1**

**7. 等待清理時第二次 Ctrl-C：沒有列**
- 位置：I2（97）、I3（98）。
- 證據（read）：清理最長 2.2 秒，使用者再按一次很常見。`runner.py:136-143` 在 `except BaseException` 裡等 `stopped.wait(GRACE)`。第二個 `KeyboardInterrupt` 會跳過後面的 `abandon(loop)`，已卡死的 loop 就留給下一次 `run()`。
- 影響：I3 承諾「the next `run()` works」，在這個邊界不成立時沒有列會抓到。
- 信心：high（缺列）／medium（最終實作的後果）。建議：**P1**

**8. `cantus.workflows` 五個類別遇到 `async def` Tool：沒有列，也不在頁面清單**
- 位置：A5–A7（122–124）；`spec.en.md` 101 行、163 行。
- 證據（read）：
  - 五個類別都直接呼叫 Tool 並使用回傳值。
  - `PromptChain` 把 coroutine 當下一步的輸入（`prompt_chain.py:24-25`）；`Parallel` 回傳一串 coroutine（`parallel.py:24`）。
  - 最嚴重的是 `EvaluatorOptimizer`：非 `Result` 的真值就算通過（`evaluator_optimizer.py:47-48`）。`async def` evaluator 的 coroutine 恆為真，第一個候選會無聲通過。
  - 101 行說 serve 和 adapters 要處理，是因為「Otherwise a new kind of Tool would return a coroutine there」，同樣的理由適用這裡。
  - `docs/site/protocols/workflows.md` 說 constructor takes Tool instances，但不在會改的頁面清單。
- 影響：檢查步驟被無聲略過。
- 信心：high。建議：**P1**

**9. `@validator` 用在 `async def`，和 `@debug` 用在 async hook helper：沒有列**
- 位置：A2（119）、A4（121）；AC-10。
- 證據（read）：
  - `Validator.__call__` 立即檢查回傳值是不是 `Result`（`validator.py:66-72`）。`async def` validator 會得到 `TypeError: ... must return Result, got coroutine`。A2 只寫「`async def` `post_hook`」，用一般函式測試就會過。
  - `@debug` 也接受 `Analyzer` 與 `Validator`（`debug.py:23`），A4 只寫 Tool。
- 影響：教材主推的 hook 寫法（`docs/site/protocols/validator.md`）在 async 下失敗，AC-10 仍可通過。
- 信心：high。建議：**P1**

**10. A7／T8 的偵測條件比 A1 允許的 async Tool 窄**
- 位置：A7（124）「when the Tool's function or `run` is `async def`」；A1（118）。
- 證據（read）：
  - A1 還允許「a callable object that returns an awaitable」，第 1 節也允許 `def` 回傳 awaitable。這兩種在 A7 沒有結果，adapter 會把 coroutine 交給外部框架。
  - 裝飾器建的 Tool，`run` 是同步的 `_run`（`tool.py:130`）。經 `@debug` 後，instance 的 `run` 是同步的 `traced`（`debug.py:50,67`）。class-first 的 `async def run` 加上 `@debug`，若只看 `tool.run`，就會被當成同步。
- 影響：101 行要防的情況仍會發生。
- 信心：high。建議：**P1**

**11. A1 的「callable object」在現有的 `tool()` 做不出來**
- 位置：A1（118）；AC-10。
- 證據（read）：`_from_function` 第一行是 `fn.__name__`（`tool.py:126`）。一般 class 的 instance 和 `functools.partial` 沒有 `__name__`，會先得到 `AttributeError`。沒有列說 name 和 description 從哪裡來。
- 影響：A1 照寫不能成立，除非另外新增一個沒寫出來的行為。
- 信心：high。建議：**P1**

**12. 綁定 loop 的物件（async client、lock、queue）× async Tool：沒有列**
- 位置：3.2 節；`spec.en.md` 159 行。
- 證據（read＋推論）：
  - ADR-0016 Consequences（64–66 行）明說「Loop-bound objects from the caller's loop ... cannot be used inside the agent」。矩陣對 `sqlite3` 有 W7，對這一類沒有。
  - 情境：在 cell 建 `httpx.AsyncClient`，先用 `agent.run()`（cantus 的 loop），再用 `await agent.arun()`（kernel 的 loop）。
  - I3 之後換了新 loop，Tool 快取的 client 仍綁在舊 loop，但 I3 承諾下一次 `run()` 可用。
- 影響：這是 `async def` Tool 最常見的用法，失敗訊息難懂，規格和頁面都沒提。
- 信心：high。建議：**P1**

**13. 避開 mlx 0.32.0、專用執行緒的 seed：requirement 有，矩陣沒有，spec 也沒說取消**
- 位置：3.8 節 K 列、W3（79）；`requirement.md` 84–85 行；ADR-0016 39–44 行。
- 證據（read）：
  - requirement：「avoiding mlx 0.32.0 (a dependency-bound change, so stage 7 applies)」；ADR：「which the epic must avoid」。
  - `pyproject.toml:241` 是 `mlx-lm>=0.31,<1`，沒有排除。2026-12-31 的 amendment 沒有撤銷這一點。
  - requirement 說專用執行緒「loads the model **and seeds its state**」，W3 只有 load。
  - 原型顯示 `mx.random.seed(1)` 在 main thread 對 worker 無效，且 0.31.2 與 0.32.1 的新執行緒都抽出相同的數。沒有列說 `arun()` 之下 seed 怎麼設、結果怎樣。
- 影響：一項必要的依賴變更會漏掉，也不會觸發 stage 7。
- 信心：high。建議：**P1**

**14. `ChatModelAsHandle(chat, system=...)` 加上預設 assembler：兩則連續的 `system`，沒有列**
- 位置：D4（142）；第 4 節第 222 行；`spec.en.md` 187 行。
- 證據（read＋推論）：
  - D4 的結果是 `[system x, system 規則與 Tools, user ...]`。第 4 節自己說同角色要合併，因為「some chat templates demand that the roles alternate」，但合併發生在 assembler 內，D4 在它之後加。
  - 0.7.3 是 system 加一則 user（`bridge.py:45-48`）。
  - `README.md` 110、122、136、150、162 行和 `model-providers.md:51` 都教 `system="You are terse."`。
  - `MLXChatModel` 直接套 chat template（`mlx.py:68-72`）。會不會拋錯我沒有執行；trial 只測單一 system。
  - 187 行只提到「拒絕 `system`」的 template，不是「不接受第二則 `system`」。
- 影響：README 的標準寫法配本機模型時，可能第一次呼叫就失敗。
- 信心：medium-high。建議：**P1**

**15. `prompt_assembler` × dataclass 子類別、不呼叫 `super().__init__` 的子類別：沒有列**
- 位置：第 2 節第 25 行；M1（131）、M6（136）、M8（138）；AC-12。
- 證據（read）：
  - `tests/test_agent_tools.py:32-34, 294-307` 固定了 `@dataclass class _ExtraAgent(Agent)` 可以用。產生的 `__init__` 不會執行 `Agent.__init__`。
  - `tools` 靠 descriptor 處理這種情況（`agent.py:86-107`）。`prompt_assembler` 若是 `field(default=None)`，這類子類別會得到 `None`，迴圈第一步就壞。
  - 指定 `agent.prompt_assembler = None` 的結果也沒寫：是預設，還是 M6 的 `TypeError`。
- 影響：現在支援的子類別寫法可能壞掉，M1 的測試看不出來。
- 信心：high。建議：**P1**

**16. V1／V2 漏掉 dataclass、`Union`、`tuple`／`set` 等參數，和 instance 預設值**
- 位置：V1（166）、V2（167）；B2（145）。
- 證據（read＋Pydantic 知識，未執行）：
  - `validate_args` 用 `model_dump()`（`tool.py:112`），它把標準 dataclass 也轉成 dict。改讀屬性後，`point: Point`（dataclass）會從 dict 變成 instance。這不在 V1，V2 的「same values」也不包括它，B2 只說 Pydantic 的 `Book`。
  - `book: Book | str`、`tuple[Book, ...]`、`set[...]`、巢狀容器沒有列。
  - V2 說 defaults「the same values as in 0.7.3」。但 `def f(book: Book = Book(...))` 在 0.7.3 省略參數時得到 dict，新版得到 instance，與 V2 相反。
- 影響：一個 breaking change 沒進 CHANGELOG 和指南，V2 有反例。
- 信心：medium-high。建議：**P1**

**17. `async def generate`／`generate_messages` 沒有列，且兩處說法不一**
- 位置：第 1 節第 13 行；W2、W3；2 節第 33 行。
- 證據（read）：
  - 第 13 行把 `model.generate` 列為 synchronous code，並說「when it returns something awaitable, that is then awaited on the loop」；`spec.en.md` 84 行說規則 holds for「the model」。
  - 194 行又把「asynchronous model providers」放在 out of scope。
  - 沒有列寫 async handle 的結果。對 in-process model，await 的部分是否仍在鎖內也沒寫，而「沒寫 `in_process` 就算 in-process」是預設。
- 影響：學生寫 `async def generate` 時，行為由實作者碰巧決定，W5 也可能失效。
- 信心：medium-high。建議：**P1**

**18. 有些列雖然標了 AC，該 AC 的條文卻沒有檢查它**
- 位置：`spec.en.md` AC-03（117）、AC-06（120）、AC-08（122）、AC-09（123）。
- 違反：每列要到達一個 AC。其他 AC 寫「Each row holds」，這幾條改列具體條件。
- 證據（read），以下期望值不在條文裡：
  - W7 在 `arun()` 的結果（`ToolErrorObservation` 加 `ProgrammingError`）：AC-08 沒有。
  - W13「依順序、絕不同時兩個」：AC-03 只看執行緒，AC-08 沒提。
  - W12「interrupt／cancel 結束下一次呼叫的等待，其他的繼續等」：AC-09 沒提。
  - I9「async code 被取消並得到 `CancelledError`」：AC-08 只說之後沒有進一步的步驟。
  - I13「`SystemExit` 從 `run()` 出來」與 I14「the run goes on」：AC-06 只檢查第二次 `run()`。
- 影響：這些行為可以錯而 AC 全過。W12 是請使用者確認的設計，卻沒有驗收出口。
- 信心：high。建議：**P1**

### P2

**19. `step()` 只有 R10 一列**
- 位置：R10（71）；T1（43）。
- 證據（read）：T1 有 `step()` 版本，但 AC-02 只談 `run()`。`step()` 遇到 interrupt、`async def` assembler、T6 或 in-process 鎖時都沒有列。
- 影響：公開方法的邊界沒有驗收。
- 信心：high。建議：**P2**

**20. I17「同一個例外物件」在 `StopIteration` 不成立**
- 位置：I17（112）。
- 證據（read＋Python 知識）：`StopIteration` 不能放進 Future，也會被 coroutine 改成 `RuntimeError`。`runner.py` 的 `_set` 直接用 `set_exception`。`generate` 裡寫 `next(replies)` 的 scripted model 用完時就會遇到。同步 Tool 或 hook 自己拋 `asyncio.CancelledError`（例如內部用 `asyncio.run`）也沒有列，I11 只寫 async code。
- 影響：需要特別處理的邊界沒被點名。
- 信心：medium。建議：**P2**

**21. `max_retries` 的邊界與計數範圍**
- 位置：N1–N8、T7。
- 證據（read）：`None`（常見的「不限」寫法）、`"3"`、`True`、`2.5` 沒有列，T7 只管小於 0。沒有列說計數在每次 `run()` 重新開始，以及同一個 agent 同時跑兩個 run 時各自計數。
- 影響：把計數放在 agent 上的實作也會通過現有的列。
- 信心：high。建議：**P2**

**22. Agent 的 dataclass 介面改變沒有列**
- 位置：第 2 節第 25 行；M8（138）；breaking changes 表。
- 證據（read）：M8 要求 `dataclasses.replace` 保留 assembler，所以它多半會是 field。這會改變 `fields(Agent)`（`tests/test_agent_tools.py:186` 固定為三個）、`repr`、`==`。0.7.3 中 model、Registry、soul 相同的兩個 agent 相等；若各有一個 `DefaultPromptAssembler()`，就不再相等。`replace(agent, prompt_assembler=...)` 和 `soul=`、`registry=` 的組合也沒有列。
- 影響：可觀察的變更沒有記錄。
- 信心：medium。建議：**P2**

**23. 第 2 節的公開介面沒有 AC，且漏了 `in_process`**
- 位置：第 2 節（23–37）。
- 證據（read）：整張表沒有 AC 欄。沒有列檢查六個新名稱可以從 `cantus` import、`PromptContext` 是 frozen、錯誤類別的繼承關係。`in_process` 是 handle 和 chat model 上的新公開屬性，只出現在第 1 節。handle 和裡面的 chat model 說法不同時誰優先，`None`、`0` 等值怎麼算（字面上不是 `False`）也沒有列。
- 影響：Charter 把 public symbols 列為 contract surface，這裡缺驗收。
- 信心：high。建議：**P2**

**24. 覆寫 guard 的邊界不完整**
- 位置：O2–O4、O7（176–181）。
- 證據（read）：
  - OQ-013 列了三個已知缺口，O7 只寫兩個，少了「中間類別的 `__init_subclass__` 不呼叫 `super()`」。
  - `async def _dispatch_tool` 外面套了同步 wrapper 的裝飾器時，會不會被 T5 誤擋，沒有列。
  - **呼叫**（不是覆寫）`agent._build_prompt()` 沒有列，而 `identity.md:115` 教這個寫法，B7 也提到「called」。
  - 覆寫 `run` 加檢查的子類別，被 `await agent.arun()` 直接略過；`def arun` 的覆寫也沒有列。
- 影響：User Story 9 的「wherever my code would be skipped」有例外沒寫出來。
- 信心：medium-high。建議：**P2**

**25. 第二次驗證的副作用與訊息**
- 位置：V4（169）、V5（170）。
- 證據（read＋推論）：`pre_hook` 回傳 dict 後，已轉換的值再跑一次學生的 validator。不冪等的 validator（加前綴、`mode="before"` 解析字串）會執行兩次或失敗，並計入 `max_retries`。V5 沒寫訊息文字，V9 有。
- 影響：hook 的錯誤看起來像 model 的錯誤。
- 信心：medium。建議：**P2**

**26. SIGINT handler 的其他狀態**
- 位置：I1（96）、I4（99）。
- 證據（read）：I1 是 Python 自己的 handler，I4 是另一個 callable handler。`SIG_IGN`、`SIG_DFL`、`None`（非 Python 安裝）沒有列。spec 170 行自己提到背景 job 的 SIGINT 是 ignored。
- 影響：邊界行為未定。
- 信心：high。建議：**P2**

**27. `fork` 之後的 model 鎖與專用執行緒**
- 位置：R8（69）只談 loop。
- 證據（read）：W3 的專用執行緒不會存在於子行程。fork 當下若鎖被持有，子行程會永遠等。
- 影響：R8 說「works」，但只對 loop 成立。
- 信心：medium。建議：**P2**

**28. 會改的頁面清單不完整**
- 位置：`spec.en.md` 161–165 行；K6（206）。
- 證據（read／grep），以下內容會過時但不在清單：
  - `docs/site/core/event-stream.md:64-68`：Observation 階層，會少兩個新類別。
  - `docs/site/protocols/validator.md`：`Result(ok=False)` 現在會計數並結束 run。
  - `docs/site/protocols/debug.md:52`：驗證失敗的類別名稱。
  - `docs/site/protocols/workflows.md`：見 finding 8。
  - `docs/site/channels/*.md`：教 `agent.run(text)`。cookbook 屬 OQ-011，但 spec 沒說明這幾頁刻意不改。
  - `AGENTS.md:185`（「Python 3.10+」）只能靠 K1 間接涵蓋。
- 影響：AC-20 以清單為準，漏頁不會被發現。
- 信心：high。建議：**P2**

**29. 打包列的缺口**
- 位置：K1–K4；`spec.en.md` 102、172 行；AC-19。
- 證據（read）：
  - `main` 改為 `0.8.0.dev0`，以及 `dev` extra 新增 `jupyter_client`、`ipykernel`，都沒有列。`all` 包含 `dev`（`pyproject.toml:261`），所以 `cantus-agent[all]` 會開始安裝 kernel。
  - ADR-0016 amendment 說測試涵蓋 3.12 到 3.15，AC-19 只到 3.14。
- 影響：依賴面改變沒有被點名。
- 信心：high。建議：**P2**

**30. async Tool 占住 loop 時，其他 run 的等待沒有列**
- 位置：3.2 節；`spec.en.md` 74 行。
- 證據（read）：74 行說學生的 async code「can hold that loop up」，但引用的 I3、I13、I14 都不描述它。原型量過（`results-caller.txt`：「async Tool that blocks: another run() waited 0.9 s」）。R4 只談同步程式碼。
- 影響：有意接受的限制沒有列，也沒有保證寫進頁面。
- 信心：high。建議：**P2**

**31. 其他小缺口（合併記錄）**
- 位置與證據（read）：
  - M4／D2：`assemble` 回傳 tuple、`content` 不是字串、角色為 `tool` 的 `Message`，結果未寫。
  - `generate` 回傳不是字串（`None`）：P 列全部假設是文字。0.7.3 的 `json.loads(None)` 會讓 `TypeError` 離開 `run()`。
  - P9 對 P8：0.7.3 的 `parse_tool_call` 遇到 P8 不會給 `GrammarError`，「as in 0.7.3」對這一格有歧義。
  - A7：`expose_as_openhands_action` 沒在清單裡，它只交出 schema、不呼叫 Tool。是刻意排除還是遺漏沒有寫，而 spec 101 行說「the export adapters refuse one」。
  - 舊名稱：`dataclasses.replace(obs, skill_name=...)` 靠 `accepts_legacy_keyword`。新的 `ToolArgumentsErrorObservation` 是否保留沒有列。
- 信心：medium。建議：**P2**
