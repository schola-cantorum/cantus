# 對抗式審查：軸 1 Completeness，round 2，packet `ad1fe33e`

本報告沒有執行任何程式，關於程式行為的陳述全部是 *read*。host 載入了專案記憶與 CLAUDE.md，沒有任何 finding 以那些內容為依據。我只從檔名清單得知 `review/round-*` 存在，沒有打開過。我也沒有工具能自行核對 HEAD，commit 以 dispatch 所述為準。

路徑簡寫：
- `T` = `.proj.specs/0003-async-core/traceability.md`
- `S` = `.proj.specs/0003-async-core/spec.en.md`
- `R` = `.proj.specs/0003-async-core/requirement.md`

## 1. Inputs read

| # | 狀態 |
|---|---|
| 1 `spec.en.md` | read |
| 2 `traceability.md` | read |
| 3 ADR-0016、ADR-0015（含 amendments） | read |
| 4 `requirement.md` | read |
| 5 `user-questions.md` | read |
| 6 prototype-loop 的 README、`runner.py`、`results-caller.txt`、`results-kernel.txt` | read |
| 7 prompt-trial README | read |
| 8 windows-ctrl-c-probe README | read |
| 9 `AGENTS.md`、`CONTEXT.md` | read |
| 10 ADR-0013、0017、0018、0019 | read |
| 11 `review.md`、`workflow.md` | read |
| 12 OQ-010、011、013、015、019、022 | read |
| 13 `agent.py`、`observation.py`、`registry.py`、`tool.py`、`debug.py`、`_common.py` | read |
| 14 `bridge.py`、`chat.py`、`loader.py`、`mlx.py` | read |
| 15 `serve/app.py`、`introspection.py`、`adapters/`（全部檔案） | read |
| 16 三個測試檔 | read |
| 17 `agent.md`、`identity.md`、`analyzer.md`、`pyproject.toml`、`test.yml` | read |

額外讀過：
- `cantus/`：`__init__.py`、`core/event_stream.py`、`core/event_stream_persistence.py`、`core/_legacy_events.py`、`grammar/tool_call.py`、`inspect.py`、`identity/soul.py`、`protocols/{analyzer,validator,memory_auto,skill}.py`、`workflows/{parallel,orchestrator_worker}.py`（其餘 workflows 只看 grep 結果）
- `docs/site/`：`cookbook/errors.md`、`core/event-stream.md`；`quickstart-agent.md`、`model-providers.md`、`protocols/serve.md`、`protocols/workflows.md` 的片段
- `docs/agents/runtime.md` 前 80 行
- prototype-loop 的 `runner2.py`、`child3.py`、`values.py`、`locks.py`、`results-repairs.txt`；reading-rule 的 README 與 `compare.py`
- 對 `docs/`、`notebooks/`、`.github/workflows/`、`tests/`、兩份 README 的 grep

## 2. Completion status

`complete`。沒有缺少的必要輸入。

## 3. Findings

沒有 P0。P1 共 7 項（F1 到 F7），P2 共 15 項（F8 到 F22）。

### P1

**F1. 自訂 SIGINT handler 會 raise 的情況沒有 row**
- 位置：`T:109`（I4）；`S:161`（B16）；`S:121`（AC-04）。
- 違反：{interrupt × handler 種類 × handler 的結束方式} 要有期望行為。
- 證據（*read*）：
  - I4 只寫「handler 被呼叫一次，`run()` raises `KeyboardInterrupt`」。
  - B16 的標題是「a SIGINT handler of one's own **that returns**」，表示規格知道另有不 return 的情況，但矩陣沒有。
  - 常見寫法 `signal.signal(SIGINT, lambda s, f: sys.exit(0))` 會在 handler 內 raise `SystemExit`。0.7.3 的 `run()` 完全同步，這個例外會直接離開 `run()`（`cantus/core/agent.py:501,512,525,537` 只接 `Exception`）。
  - `runner2.py:119` 的 wrapper 是 `(cancel(), prev(a, b))`。`prev` 一 raise，例外就在正在跑的同步碼中拋出，與 I4 的「synchronous code ends first」和「raises `KeyboardInterrupt`」都不同。
- 影響：實作者照 I4 做會把 `SystemExit` 換成 `KeyboardInterrupt`，違反 ADR-0002 的精神；照 prototype 做則違反 I4。AC-04 判不出哪個對，B16 也沒告訴使用者。
- Confidence：high。Grade：**P1**

**F2. 等待中的 `run()` 收到 `KeyboardInterrupt` 以外的 `BaseException` 或例外，沒有 row**
- 位置：`T:15`（Interrupt 只定義為 SIGINT）；`T:104-127`（3.3 節）。
- 違反：
  - `R:80-82` 要求「cancel-then-bounded-wait on any `BaseException`」，並說規格涵蓋 ADR-0016 的每一項。
  - `docs/adr/0016-async-core-with-sync-run-wrapper.md:30` 寫「On any `BaseException` while waiting, cancel the task, wait a bounded time … then re-raise」。
- 證據（*read*）：3.3 節的觸發條件只有 SIGINT、task cancel、`CancelledError`、`sys.exit()`、model 或 seam raise。SIGALRM 或 SIGTERM handler raise 例外（`signal.alarm` 逾時的標準寫法、收到 SIGTERM 就 `sys.exit`）落在 caller 的輪詢等待中，沒有任何 row 或 AC。
- 影響：asynchronous code 正在跑時，可能「例外離開了 `run()`，但工作繼續跑」，也可能沒有 2 秒清理。ADR 的一項要求沒有驗收出口。
- Confidence：high。Grade：**P1**

**F3. 既有子類別自己定義的 `arun` 會被 `run()` 呼叫，可能無限遞迴，沒有 row 也沒有 breaking change**
- 位置：`T:31`（`run` calls `self.arun`）；`T:200`（O6）；`S:142-164`。
- 違反：breaking changes 所隱含的組合 {新公開名稱 × 0.7.3 子類別已有同名成員}。
- 證據（*read*）：
  - 0.7.3 的 `Agent` 沒有 `arun`。現行 channel cookbook 教的橋接法是 `await asyncio.to_thread(answer, ...)`（`docs/site/channels/line.md:72`、`discord.md:82`、`telegram.md:74`）。
  - 把它包成方法的自然寫法是 `async def arun(self, q): return await asyncio.to_thread(self.run, q)`。到了 0.8.0，`run()` 呼叫 `self.arun`，它又呼叫 `self.run`，沒有終點，每層還多佔一條 thread。
  - O6 只說 overridden 的 `arun` 會被使用。B1 到 B17、T3、T4 都沒提這個衝突。
- 附帶缺口：
  - `arun` 以 `def` 覆寫，或參數比 section 2 的簽章少。
  - 子類別已有名為 `prompt_assembler` 的成員。
  - `step` 是非函式屬性，例如 dataclass 欄位 `step: int = 0`；O3 只列 `def` 與 `async def`。
- 影響：在 0.7.3 能跑的程式升級後掛死，沒有錯誤也沒有指引，違反 user story 9。
- Confidence：衝突本身 high；學生實際這樣寫的頻率 medium。Grade：**P1**

**F4. 覆寫 `validate_args` 的 Tool，在 `pre_hook` 之後怎麼再驗證沒有 row**
- 位置：`T:187`（V4）；`T:191`（V8，只講 imported Tool）；`T:13`（`validate_args` 列為學生可替換的 synchronous code）。
- 違反：{Tool 種類：預設／子類別覆寫 `validate_args`／imported／沒有 `validate_args`} × {`pre_hook` 改了值} 不完整。`R:139-142` 要求「validated again」。
- 證據（*read*）：
  - `Tool.validate_args(args)` 收整份 dict（`cantus/protocols/tool.py:103-113`），是公開方法。`cantus/core/agent.py:496-500` 還用 `hasattr` 支援沒有它的物件。
  - V4 規定只驗「變動的那個值」，prototype 直接用 args model 的 `validate_assignment`（`values.py:17`），不會經過子類別的覆寫。
  - V8 只說 imported Tool 用「its own `validate_args`」，沒說 hook 之後是否再呼叫。
- 影響：學生在 `validate_args` 覆寫裡做的檢查（例如 `start < end`、允許清單）在第一次驗證有效，被 `pre_hook` 改過之後可能靜默略過，兩種實作都符合 V4。改成整份重跑，又會撞上規格要避免的二次轉換（`S:96`）。
- Confidence：high。Grade：**P1**

**F5. 「每個 model object 一把鎖」沒有涵蓋不可雜湊或相等的 model object，而出貨的 `ModelHandle` 正是這種**
- 位置：`T:17`、`T:88`（W3）、`T:90`（W5）；`S:91`、`S:126`（AC-09）。
- 違反：{in-process model object × 物件特性：不可雜湊、`==` 相等、`__slots__`、可被 `deepcopy`} 沒有 row。
- 證據（*read*）：
  - loader 的 `ModelHandle` 是一般的 `@dataclass`（`cantus/model/loader.py:44-51`）。eq 預設開啟且未設 frozen，所以 `__hash__` 是 `None`，不能當 dict 或 `WeakKeyDictionary` 的鍵，相等也依欄位判斷。
  - prototype 的替身特地補了 `__eq__` 和 `__hash__`（`locks.py:22-23`），鎖也直接放在物件上（`locks.py:21`），所以沒碰到這個問題。
  - 若鎖放在物件上，既有的 `copy.deepcopy(Agent(...))` 用法（`tests/test_agent_tools.py:151`、`tests/legacy/test_w10_w11_agent.py:258`）會受影響，因為鎖不能 deepcopy。
  - AC-09 對出貨 adapter 只測 `in_process` 的值；Hugging Face 路徑列為未驗證（`S:207`）。
- 影響：Charter 點名的 4-bit Gemma 路徑，可能一呼叫就 `TypeError: unhashable type`，而所有 AC 仍然綠燈。
- Confidence：物件特性 high；實作會踩到 medium。Grade：**P1**

**F6. `arun()` 執行中按 Ctrl-C 或 Jupyter 停止鈕，沒有 row**
- 位置：`T:15`（Interrupt 只限「main thread 是 caller 時」）；`T:114-115`（I9、I10 只講 task 被 cancel）；`S:172`。
- 違反：{SIGINT} × {`asyncio.run(agent.arun())` 的 script／kernel 頂層 `await`} × {同步／非同步碼} 沒有期望行為，也沒有 AC。
- 證據（*read*）：
  - `S:172` 要 `core/agent.md` 寫「停止鈕在執行中的 Tool 結束時生效（macOS 實測 2.7 s）」，但矩陣沒有對應 row，K6 只是確認句子存在。
  - 那個 2.7 s 的數字來自 `results-kernel.txt` 中標為 `caller`、`daemon`、`thread` 的舊 prototype `runner.py`。`caller` 模式在 `arun()` 下用的是 `asyncio.to_thread`（`runner.py:70`），不是規格定案的 daemon thread。`k-v3.13-daemon-0` 也是 2.7 s。
  - I10 說 cancel 後 `CancelledError` 在「the same turn of the loop」出現，和頁面這句話要如何並存，沒有 row 說明。
  - script 端的 `daemon-arun_cancel`（1.01 s `KeyboardInterrupt`）量過，沒有進矩陣。AC-21 (a)(c) 列的 I rows 都不含 `arun()`。
- 影響：User story 3 和 5 的交集沒有驗收，頁面寫的數字也沒有測試守住。
- Confidence：high。Grade：**P1**

**F7. `MLXChatModel` 的截斷規則只有一個惡意案例，公開行為的改變沒有列出**
- 位置：`T:167`；`T:174`（P4 的 shape 7）；`S:142-164`。
- 違反：{`chat`／`stream`} × {標記在物件後／在 JSON 字串內／在 `<think>` 內／在最前面／沒有標記} 沒有 row；breaking changes 沒有這一項。
- 證據（*read*）：
  - 規則說「cuts a reply at the first of the texts `<end_of_turn>` and `<|im_end|>`」。`MLXChatModel` 有 `chat`（`cantus/model/providers/mlx.py:74-88`）和 `stream`（`:90-113`）兩個輸出口，沒說 `stream` 是否也截；標記還可能跨 chunk。
  - 不經 agent 直接呼叫 `chat()` 是文件教的用法（`docs/site/model-providers.md:56-69`），它的回傳文字會變短。B14 只談 agent 怎麼讀回覆。
  - 答案本身含這些字時，例如學生問「`<|im_end|>` 是什麼」，JSON 會被切斷成 `json_syntax`，沒有 row 說這是預期。
- 影響：同一個 adapter 的兩個方法可能行為不一；一般回覆的截斷沒有正向驗收。
- Confidence：high。Grade：**P1**

### P2

**F8. `pre_hook` 的 dict 少了「有預設值」的參數**
- 位置：`T:188`（V5 只講 required）。
- 證據（*read*）：
  - 0.7.3 由 Python 用函式自己的預設值（`tests/test_tool.py:467-479`，`{}` 得到 7）。
  - prototype 卻把 schema 預設值再送去 validate（`values.py:18-19`）。Pydantic 首次驗證預設不檢查預設值，所以像 `c: F = 100.0` 這種帶轉換器的參數，模型沒給時和 hook 拿掉時會得到不同值。
- 影響：這正是 `S:96` 想避免的二次轉換。
- Confidence：medium。Grade：**P2**

**F9. V1／V2 的型別清單不完整**
- 位置：`T:184-185`。
- 證據（*read*）：沒有 `TypedDict`、`NamedTuple`、`Annotated`（尤其帶 serializer 的）、`datetime`、`Path`、`UUID`、`SecretStr`，也沒有內含 `Book` 的 `TypedDict`。`validate_args` 從 `model_dump()`（`tool.py:112`）改為取屬性（`T:42`），帶 serializer 的 `Annotated` 會得到不同的值，而 B2 只列 model 與 dataclass。
- 影響：型別不在兩列中的參數，沒有「變」或「不變」的判準。
- Confidence：high（清單缺口）；medium（實際差異）。Grade：**P2**

**F10. `cantus.workflows` 收到非 `Tool` 的 async callable**
- 位置：`T:139`（A7 只說「a Tool whose call returns an awaitable」）；T8 的字面是「the async Tool」。
- 證據（*read*）：五個類別收「or any callable」（`cantus/workflows/__init__.py:5`），文件範例傳的就是普通函式（`docs/site/protocols/workflows.md:99-105`）。
- 影響：普通 `async def` 會不會被擋、訊息的 `<name>` 填什麼，都沒定。
- Confidence：high。Grade：**P2**

**F11. A7 造成的破壞沒有列進 breaking changes**
- 位置：`S:142-164`。
- 證據（*read*）：0.7.3 的 `Parallel([async_a, async_b]).run(x)` 回傳 coroutine 的 list（`parallel.py:24`），使用者可以 `await asyncio.gather(*...)`。頁面還說「wrap it in your own host code with `asyncio.gather`」（`workflows.md:113`）。0.8.0 對 async Tool 改成 T8。
- 影響：能跑的程式變成 `TypeError`，K5 的清單不會要求 guide 寫它。
- Confidence：medium。Grade：**P2**

**F12. 其他標了「0.7.3: …」但不在 breaking table 的改變**
- 位置：`T:122`（I17）、`T:177`（P8）、`T:42`（`validate_args`）。
- 證據（*read*）：
  - model 的 `generate` raise `StopIteration` 時（scripted model 用 `next()` 用完就會），0.7.3 原樣離開 `run()`，0.8.0 變成 `RuntimeError`。
  - 巨大數字的回覆在 0.7.3 讓 `run()` raise，0.8.0 成為 observation。`docs/site/core/agent.md:74` 正以此當「仍會 raise」的例子，而 `S:172` 對該頁的要求沒提 P8。
  - 公開方法 `Tool.validate_args` 的回傳內容改變，B2、B3 只講 Tool 本體與 hook。
- 影響：K5 只要求「B 表各行」與「新名稱」，所以這些不會進 CHANGELOG 與 guide，agent.md 也會留下錯誤句子。
- Confidence：high。Grade：**P2**

**F13. B13 沒有對應的矩陣 row**
- 位置：`S:158`；`T` 第 4 節第 5 列。
- 證據（*read*）：「Tool 回傳它收到的 instance，模型看到的是 instance 的文字」只在 breaking table。V rows 沒有「回傳 instance」的組合，stream 中 `result` 的型別、`max_iterations` 時的 deepcopy（`agent.py:302`）都沒寫。
- Confidence：high。Grade：**P2**

**F14. 從程式碼內部離開的 `BaseException` 只涵蓋部分來源**
- 位置：`T:116`（I11）、`T:118`（I13）、`T:126`（I21）；`S:88`。
- 證據（*read*）：
  - I13 列 Tool、hook、seam，漏了 `generate`、`_parse_action`、validator、`_dispatch_tool`。I21 只列 Tool。
  - `S:88` 說 `KeyboardInterrupt` 也同樣處理，但程式自己 `raise KeyboardInterrupt`（async 碼，或 `arun()` 的 daemon thread）沒有 row。
  - 自訂的 `BaseException` 子類別，以及**同步碼** raise 的 `CancelledError`（I11 只講 asynchronous code），也沒有 row。
- 影響：同步 Tool raise `CancelledError` 時，是原樣離開（0.7.3）還是變成 T2，無法判定。
- Confidence：high。Grade：**P2**

**F15. `Message` 的內容與欄位組合**
- 位置：`T:150`（M4）、`T:162`（D7）、`T:157`（D2）。
- 證據（*read*）：
  - M4 只檢查 list、空 list、元素型別。`Message` 是不檢查型別的 dataclass（`chat.py:38-50`），規格自己的範例 `Message("system", row[0])`（`S:63`）在欄位為 NULL 時 `content` 是 `None`，D2 與 D7 的字串合併會得到沒有上下文的 `TypeError`。
  - D7 合併時 `name` 或 `tool_call_id` 不同該怎麼辦，也沒寫。
  - `role` 不是四種之一，沒有 row。
- Confidence：high。Grade：**P2**

**F16. D4 沒說 system 訊息不在最前面，或 D7 之後仍有兩個以上時怎麼辦**
- 位置：`T:159`。
- 證據（*read*）：D4 說收到「one `system` message」。assembler 若回傳 `[user, system]`，或在尾端再加一則 system 提醒，D7 不會合併它們。是移到最前、全部併成一則，還是只處理第一則，沒有定。
- 影響：訊息順序不確定；有些 provider 只收一則或只收最前面的 system。
- Confidence：high。Grade：**P2**

**F17. `async def` 的子類別呼叫同步的 `super().assemble()`**
- 位置：`T:149`（M3 限定 `def`）；`R:105-109`。
- 證據（*read*）：requirement 要文件說明「覆寫同步預設方法就保持同步」。M3 只寫 `def`，`async def assemble` 內 `super().assemble(context)` 不可 `await` 這件事沒有 row，頁面清單（`S:173`）也沒列。這和 `_dispatch_tool` 必須 `await super()` 剛好相反，學生容易弄混。
- Confidence：medium。Grade：**P2**

**F18. 新的 observation 在 introspection、TUI、頁面的呈現沒有 row**
- 位置：packet 第 15 項把 `introspection.py` 列為會變的現況，`T` 只有 A6 觸及 serve。
- 證據（*read*）：
  - `_summarize_event`（`cantus/serve/introspection.py:379-383`）用 `isinstance`，所以 `ToolArgumentsErrorObservation` 的 `type` 是新名稱，`summary` 卻寫 `ToolErrorObservation tool=…`。
  - `MaxRetriesObservation` 只剩型別名稱，沒有 `tool_name`。
  - `docs/site/protocols/serve.md:487-492` 是逐型別的合約表，`S:177` 只要求該頁寫 A6。
- 限制：`cantus serve` 自己不產生這兩種事件，只有 host 把 agent 的 stream 交給 tracker 時才出現。
- Confidence：high。Grade：**P2**

**F19. 頁面清單漏掉會變成錯誤的句子**
- 位置：`S:166-183`；`T:223`（K1）；`T:228`（K6）。
- 證據（*read*）：
  - `docs/site/quickstart-agent.md:9` 寫「3.10 or newer works」。它不在 `S:181` 的 Python 3.12 群組，`S:179` 對它只要求 `max_retries`、`pre_hook`、dict。
  - `docs/site/cookbook/errors.md:242` 寫 agent 送出「one bare JSON string … no instruction about the output format」，`:246` 寫「A fix is planned for a later release」。`S:178` 對該頁只要求兩個新 observation 與回覆規則。
  - `README.md:61` 與 `README.zhTW.md:61` 說 runtime extras 因 `outlines-core` 在 3.14、3.15 裝不起來。K3 把 `outlines` 移出後，這個理由不再成立，沒有 row 要求重測與改寫。
  - `docs/site/protocols/tool.md:7` 寫經由 `cantus serve` 會「直接執行」，`workflows.md:215` 寫「no async interface」，兩者與 A6、A7 的關係也沒被要求。
- 影響：K6 只驗清單內的句子，這些會原樣留下。
- Confidence：high。Grade：**P2**

**F20. `Agent.run` docstring 的 `max_iterations=12` 建議沒有處置**
- 位置：`R:31`、`R:126-127`；`T` 沒有 row。
- 證據（*read*）：requirement 說它保持不變，「unless the probe result changes the default」；probe 已取消，default 卻確實改了。OQ-015 把它列為「left for the fix」的殘留。`tests/test_failure_handling.py:280-286` 斷言它存在。
- 影響：保留或移除都說得通，沒有依據可判。
- Confidence：high。Grade：**P2**

**F21. `run()` 在直譯器收尾時被呼叫（`atexit`、`__del__`）**
- 位置：`T:66-81`（3.1 節，「where they are called」）。
- 證據（*read*，未驗證）：0.7.3 是純同步呼叫，不需要 thread。0.8.0 第一次呼叫要起一條 loop thread，依我對 CPython 3.12 以後的理解，收尾期間起新 thread 會 raise `RuntimeError`。矩陣沒有這個呼叫位置。
- 影響：結束時才跑 agent（例如寫摘要）的 script 會壞掉。
- Confidence：low。Grade：**P2**

**F22. Tool 在 run 期間自己安裝 SIGINT handler**
- 位置：`T:109`（I4：「the handler is installed again afterwards」）。
- 證據（*read*）：`runner2.py:146` 在 `finally` 無條件還原舊 handler。Tool 內 `signal.signal(...)` 裝的新 handler 會被靜默蓋掉，0.7.3 則會留著。沒有 row，也不在 breaking table。
- Confidence：medium。Grade：**P2**

## 已核對、沒有發現缺口的部分

- 除 F13 的 B13 與 F7、F11、F12 指出的未列項目外，每個 `T` row 都對到存在的 AC，AC 表的反向引用也一致。
- `max_retries` 的 N1 到 N8 涵蓋 `R:149-164` 的整張表。
- `arun`、`step`、`run` 的呼叫位置 R1 到 R12，除 F6 與 F21 外完整。
- T1 到 T11 每一條都有觸發它的 row。
