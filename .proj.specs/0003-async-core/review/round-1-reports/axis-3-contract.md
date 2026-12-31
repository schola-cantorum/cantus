# Stage 3 對抗式規格審查：軸 3（Contract conflict），Round 1

封包 commit：`c52989a3426e22f474ca6f6f4de354191efc1403`（由 dispatch 指定。我只有讀檔工具，無法自行以 Git 核對 HEAD）。
本次沒有指派 clone，所有關於程式行為的敘述都是 *read*；引用原型結果時標明「*run*，封包紀錄」。

## 1. Inputs read

| # | 狀態 | 項目 |
|---|---|---|
| 1 | read | `spec.en.md` |
| 2 | read | `traceability.md` |
| 3 | read | ADR-0016、ADR-0015（含全部 amendment） |
| 4 | read | `requirement.md` |
| 5 | read | `reports/user-questions.md` |
| 6 | read | prototype-loop 的 `README.md`、`runner.py`、`results-caller.txt`、`results-kernel.txt` |
| 7 | read | prompt-trial `README.md` |
| 8 | read | windows-ctrl-c-probe `README.md` |
| 9 | read | `AGENTS.md`、`CONTEXT.md` |
| 10 | read | ADR-0013、0017、0018、0019 |
| 11 | read | `docs/agents/review.md`；`workflow.md` 全文 |
| 12 | read | OQ-010、011、013、015、019、022 |
| 13 | read | `core/agent.py`、`observation.py`、`registry.py`、`protocols/tool.py`、`debug.py`、`_common.py` |
| 14 | read | `model/bridge.py`、`chat.py`、`loader.py`、`providers/mlx.py` |
| 15 | read | `serve/app.py`、`serve/introspection.py`、`cantus/adapters/` 全部檔案 |
| 16 | read | `tests/test_agent_tools.py`、`tests/legacy/test_dispatch_override_guard.py`、`tests/test_tool.py` |
| 17 | read | `core/agent.md`、`protocols/identity.md`、`protocols/analyzer.md`；`pyproject.toml`；`test.yml` |

**額外讀的檔案**
- 全文：ADR-0002、0003、0004；`docs/agents/runtime.md`；`docs/DOCS_RELEASE_SIGNOFF.md`；`tests/serve/channels/test_exception_policy.py`
- 全文（`cantus/`）：`__init__.py`、`grammar/tool_call.py`、`workflows/` 的 parallel、orchestrator_worker、prompt_chain、evaluator_optimizer、`protocols/analyzer.py`、`inspect.py`、`core/event_stream.py`、`core/event_stream_persistence.py`、`model/providers/_translate.py`
- 片段或 grep：`docs/site/protocols/workflows.md`、`docs/site/channels/line.md`、`tests/docs/pages.py`、`tests/test_guardrail_config.py`、`notebooks/`、`results-mlx-seed.txt`、`trial.py`

host 自動載入了專案指示與記憶索引；沒有任何 finding 以記憶內容為依據。沒有開啟 `review/round-*`。

## 2. Completion status

`complete`

## 3. Findings

共 26 項：P0 一項、P1 十項、P2 十五項。

### P0

**1. I13／I14 與 ADR-0002（accepted）互斥，spec 與 ADR-0016 都沒提到 ADR-0002**
- 位置：`traceability.md:108-109`（I13、I14）、`spec.en.md:74`、`docs/adr/0016-…md:111-113`；對上 `docs/adr/0002-base-exception-guard-scope.md:7-17, 48-50`
- 違反：既有 accepted ADR。可以推翻，但必須明講。
- 證據（*read*）：
  - ADR-0002 規定 production code 不得吞掉 base-tier signal，「permits exactly two forms」：cleanup 後 re-raise，或窄範圍吸收「自己剛取消的 child task」的取消。它也明文不設豁免清單。
  - 控制測試 `test_exception_policy.py:277-302` 掃描整個 `cantus/`。凡 handler 接 `BaseException`、`SystemExit`、`KeyboardInterrupt` 或 `CancelledError`，而 body 內沒有 `raise`，測試就失敗。
  - ADR-0016 的 2026-12-31 amendment 要求這些例外「carried to the caller as values, and the loop's thread goes on」。I14 要求 Tool 自己開的 task 裡 `sys.exit()` 之後 run 照常進行，等於把 `SystemExit` 吞掉，不屬於兩種允許形式的任何一種。
  - 原型的做法正是 guard 會抓的形式：`runner.py:32` 的 `except BaseException: pass`，以及 `:65`、`:89-90` 的 `except BaseException as e: … return False, e`。
- 影響：照 I13／I14 實作，CI 的 guard 就紅，且違反 ADR-0002。要讓它綠，實作者只能自行改 ADR 或 guard，或改用 `contextlib.suppress(BaseException)`、自訂 context manager 鑽 AST 漏洞。後者正好掏空 ADR-0002 的理由（兩種形式在結構上可辨認）。
- 建議方向：spec 明說推翻或擴充 ADR-0002 的哪一部分，並納入 ADR amendment 與 guard 測試的改法。
- 信心：high。請求等級：**P0**。若裁決者認為「推翻一份 accepted ADR」可以在 ticket 內決定，可降為 P1。

### P1

**2. Charter 的 Colab／Gemma 條款仍是現行義務，spec 只說延後 ADR-0015 的目標**
- 位置：`spec.en.md:185`；對上 `AGENTS.md:50, 52-54`
- 違反：Charter「What it must do」第 1、2 項。
- 證據（*read*）：
  - Charter 寫「Each seam ships a default implementation that … runs the full agent loop with 4-bit Gemma E2B on a Colab T4」，沒有任何延後標記。本 epic 交付第一個 seam 與它的 default。
  - `OPEN-QUESTIONS.md:712-723` 記錄：使用者被告知 Charter 那行「stays and is marked as deferred」，而且「the edits to the Charter … are made when epic 0003 is taken up again」。epic 已重啟，Charter 未改，spec 與 traceability 也沒有任何一行承接這個修改。
  - `requirement.md:72-73` 的「no Charter exception is taken」已被同檔首節取代，但首節同樣沒提 Charter。
- 影響：v0.8.0 會帶著一條與 Charter 牴觸的 default 發佈，既定要做的 Charter 標記也會漏掉。
- 信心：high。請求等級：P1

**3. 推翻 ADR-0016 的「one lock」與「cooperative stop」，但只說改了 requirement**
- 位置：`spec.en.md:87-91`、`traceability.md:16, 81-84`；對上 `docs/adr/0016-…md:88-89`
- 違反：spec 推翻 ADR 時必須明講。
- 證據（*read*）：
  - ADR-0016 的 2026-12-05 amendment：「Each model handle has one lock, and Hugging Face generation stops cooperatively on cancel」。
  - spec 改成 remote model 沒有 lock、HF 沒有 cooperative stop，文字卻只說「Changes the requirement of 2026-12-05」。
  - ADR-0016 的 2026-12-31 amendment 聲明它只取代「the parts of this ADR that it names」，而它沒有點名這一條，所以該條仍有效。
- 影響：受審的兩份文件互相矛盾；日後 ADR 轉為 accepted 會帶著兩條未實作的決定。
- 信心：high。請求等級：P1

**4. ADR-0016 要求避開 mlx 0.32.0，spec 沒有承接也沒有說放棄**
- 位置：`spec.en.md:102`（Packaging）、`traceability.md:198-205`（K1～K6）；對上 `docs/adr/0016-…md:40-44`、`requirement.md:83-85`
- 違反：ADR-0016 的 required behaviour。
- 證據（*read*）：
  - ADR：「mlx 0.32.0 has a regression where even a persistent worker samples identically … which the epic must avoid」。requirement 也列為 scope（「a dependency-bound change, so stage 7 applies」），首節的「What no longer holds」沒有劃掉它。
  - 現況是 `pyproject.toml:241` 的 `mlx-lm>=0.31,<1`，原型 README:64-65 說「allows all of them」。
  - 2026-12-31 amendment 的 MLX 段只談 fresh thread，沒有撤回 0.32.0 這條。`results-mlx-seed.txt` 只測 0.31.2、0.32.1、0.33.0（*run*，封包紀錄），沒有 0.32.0。
  - W3 在 `arun()` 下採用的「one daemon thread kept for that model」正是 0.32.0 會壞的 persistent worker。
  - ADR:40 還要求該執行緒 seeds the random state，W3（`traceability.md:79`）只寫載入模型。
- 影響：裝到 0.32.0 時，`arun()` 每次抽樣相同；相依界限的變更不會進入任何 ticket 或 stage 7。
- 信心：high。請求等級：P1

**5. 交給模型的 system 訊息會出現兩則，與第 4 節自己的不變式矛盾**
- 位置：`traceability.md:142`（D4）、`:133`（M3）、`spec.en.md:42-45, 60-63`；對上 `traceability.md:222`
- 違反：受審檔案之間互相矛盾。
- 證據（*read*）：
  - 第 4 節規定連續同角色的訊息要合併，理由是「some chat templates demand that the roles alternate」。
  - D4 規定 `ChatModelAsHandle(chat, system="x")` 把自己的 system 放第一則，後面接 assembler 的訊息，而 default 的第一則就是 `system`，結果是 `[system, system, user, …]`。
  - spec 的兩個示範（`Pirate`、`Notes`）也回傳 `[Message("system", …), *super().assemble(context)]`，形成同樣序列。
  - 合併只發生在 `DefaultPromptAssembler` 內部，沒有規則說 `generate_messages` 或 agent 會再合併。
  - Anthropic 與 Google 的 translator 會串接多則 system（`_translate.py:128-130, 164, 234-236, 265`）；`MLXChatModel._build_prompt`（`mlx.py:68-72`）與 OpenAI 路徑則原樣送出。
  - `ChatModelAsHandle(chat, system=…)` 是 0.7.3 的公開用法（`bridge.py:30-34`）。
  - 未驗證：哪個 chat template 會實際拋錯。trial 只測單一 system（`trial.py:47`）。
- 影響：規格教學生的第一個自訂 assembler，就產生規格自己認定有些 template 不接受的排列，而且正落在本機模型這條路徑。
- 信心：矛盾本身 high，實際拋錯 medium。請求等級：P1

**6. `in_process` 是新的公開契約，卻不在介面表與破壞性變更表，並與 R4 衝突**
- 位置：`traceability.md:16, 81, 83`（W5、W11）、第 2 節 `:23-37`、`:65`（R4）；`spec.en.md:87-89, 138-159`
- 違反：Charter 的 contract surface 規則（`AGENTS.md:54-56`）；既有 `ModelHandle` Protocol；受審檔案內部一致性。
- 證據（*read*）：
  - 第 2 節 Interface shapes 沒有 `in_process` 這一列，它只出現在名詞表。
  - `core/agent.py:65-75` 的 `ModelHandle` 只要求 `generate`。0.7.3 沒有任何 lock，兩個 thread 用同一個學生自寫的遠端 handle 會並行。0.8.0 對沒有宣告的 handle 改成一個接一個（W11 同 W5），`run()` 也一樣。B1～B14 沒有這一項。
  - R4 說兩個 thread 同時呼叫時「both run side by side」，沒有限定模型種類。依 W5／W11，若共用一個預設（未宣告）模型，生成就不能並行。
  - `ChatModel` 是 `runtime_checkable` Protocol（`chat.py:68-82`）。spec 沒說 `in_process` 是否列入其成員；若列入，現有的第三方 adapter 會不再通過 `isinstance`。
- 影響：伺服器上既有的自寫 handle 會無聲變慢，遷移指南卻沒有這條；AC-02 與 AC-09 對同一情境可能給出相反期待。
- 信心：high。請求等級：P1

**7. AC-20 沒有要求把新增的公開符號寫進 CHANGELOG 與指南**
- 位置：`spec.en.md:134`、`:140-159`、`traceability.md:204`（K5）；對上 `AGENTS.md:54-56`、`docs/adr/0015-…md:85-86`
- 違反：Charter 第 2 項。
- 證據（*read*）：
  - Charter 要求 public symbols 與 seam interfaces 的變更都有 CHANGELOG entry 與 migration guide。
  - 第 2 節新增了 `arun`、`prompt_assembler`、`PromptAssembler`、`PromptContext`、`DefaultPromptAssembler`、`generate_messages`、`AgentRunCancelledError`、`MaxRetriesObservation`、`ToolArgumentsErrorObservation`，外加 `in_process`。
  - AC-20 只驗「Each line of the next table」。表下的「Not breaking, but named in the guide」只有四件行為，不含這些符號，也不受 AC 約束。
- 影響：驗收可以全綠而 Charter 的要求沒有達成。
- 信心：high。請求等級：P1

**8. `async def` Tool 與 `cantus.workflows` 的公開契約衝突，spec 沒提**
- 位置：`spec.en.md:101`、`traceability.md:114-125`（A1～A8）、頁面清單 `spec.en.md:161-165`；對上 `cantus/workflows/*.py`、`docs/site/protocols/workflows.md:3, 215`
- 違反：既有公開介面；spec 自己給的理由。
- 證據（*read*）：
  - spec 讓 serve 改成 await、讓 adapter 拒絕，理由是「Otherwise a new kind of Tool would return a coroutine there」。同樣直接呼叫 Tool 的 workflows 沒有處理。
  - workflows 頁說「The constructor takes Tool instances (or any callable)」，且五個類別「no async interface」。
  - `PromptChain.run`（`prompt_chain.py:22-26`）會把 coroutine 當成下一步的輸入。`Parallel.run`（`parallel.py:23-24`）會回傳一串 coroutine。
  - `EvaluatorOptimizer.run`（`evaluator_optimizer.py:42-49`）遇到 `async def` evaluator 時，verdict 是 coroutine 物件，為 truthy 又不是 `Result`，於是**每個候選都算通過**，檢查被無聲跳過。
  - 頁面清單沒有 `protocols/workflows.md`。
- 影響：出貨的公開類別接受新的 Tool 後給出錯誤結果而不報錯。
- 信心：high。請求等級：P1

**9. 「One rule for students' code」沒有涵蓋 `validate_args`、Pydantic validator 與被覆寫的 `_parse_action`**
- 位置：`spec.en.md:84-85`、`traceability.md:13`、第 3.2 節、`:180`（O6）；對上 `cantus/protocols/tool.py:103-113`、`cantus/adapters/_remote_tool.py:58-64`
- 違反：既有公開介面的執行位置；受審檔案內部一致性。
- 證據（*read*）：
  - 0.7.3 的 `run()` 全程在呼叫者的 thread 上執行，包含 `instance.validate_args(...)`（`agent.py:495-500`）與 `_parse_action`。
  - `Tool.validate_args` 是可覆寫的公開方法，出貨的 `_RemoteToolBase` 就覆寫了它。學生的 `Book` 模型也可以帶自己的 validator。
  - 名詞表的 synchronous code 只列 Tool body、hook、seam method 與 model call。O6 又保證 `_parse_action` 的覆寫「used as in 0.7.3」。W1～W14 沒有一列說這些程式碼跑在哪個 thread。
  - 若照字面留在 loop 上，就牴觸 spec 的「a class with a slow or endless `def` method cannot block the loop」，也牴觸 O6 的「as in 0.7.3」。
- 影響：實作者會各自解讀；選 loop thread 時，validator 用到 notebook 的 `sqlite3` 就會壞，且沒有列為破壞性變更。
- 信心：high（未定義）／medium（後果）。請求等級：P1

**10. AC-21 的真實表面少了 `cantus serve`，也沒交代 ADR-0018 要求的 build 身分**
- 位置：`spec.en.md:125`（AC-11）、`:135`（AC-21）、`:111`、`traceability.md:123`（A6）；對上 `docs/adr/0018-…md:24, 44-46, 55, 74-78`
- 違反：ADR-0018（accepted，通則）。
- 證據（*read*）：
  - ADR-0018 規定凡 criterion 點名表中表面者都要跑 stage 8，`cantus serve` 是「a real `cantus serve` process under uvicorn」。A6 正是 `cantus serve`、`POST /tools/{name}`，但 AC-21 的清單沒有它。
  - ADR-0018:75-78 要求「each spec names its own build (ticket build or branch build), its baseline, and how a run proves which cantus ran」。spec 只說「an installed build」「the installed wheel」，沒選 ticket build 或 branch build，也沒說如何證明跑的是哪個 cantus。
  - `spec.en.md:102` 讓 `main` 從第一次合入起都是 `0.8.0.dev0`，所以版本號無法區分各 build。
- 影響：A6 可能只用 in-process 測試就結案；stage-8 紀錄缺共同的身分規則。
- 信心：high。請求等級：P1

**11. 帶 `**kwargs` 的 Tool：V6 對 0.7.3 的描述不正確，實際破壞沒列出**
- 位置：`traceability.md:171`（V6）、`spec.en.md:147`（B4）；對上 `cantus/core/agent.py:518-524`、`cantus/protocols/_common.py:59-63`
- 違反：既有公開行為；Charter 的遷移指南要求。
- 證據（*read*）：
  - V6 說未知名稱在 0.7.3 是「`TypeError` in the body」。但 `build_args_model_from_callable` 跳過 `VAR_KEYWORD`，而 0.7.3 直接呼叫 `instance(**args)`，所以宣告了 `**kwargs` 的 Tool 會**收到** `pre_hook` 加進去的名稱。
  - 0.8.0 會丟掉它們。B4 說了「unknown names are dropped」，但「What to do」只寫「return all required arguments」，對這種 Tool 沒有幫助。
- 影響：用 `pre_hook` 注入額外值（例如連線、使用者 id）的 Tool 會無聲少收參數。
- 信心：high。請求等級：P1（使用者少時可降 P2）

### P2

**12. ADR-0016 說使用者已決定，spec 說待使用者確認**
- 位置：`docs/adr/0016-…md:99-105` 對 `spec.en.md:92-94`；`reports/user-questions.md:7`
- 證據（*read*）：ADR 的 amendment 以「The user decided this on 2026-12-31」涵蓋「Tools, hooks, seam methods and the model call」。實際問使用者的只有工具、`sqlite3` 與巢狀 agent。spec 對 seam methods 標「For the user to confirm」。
- 影響：ADR 把尚未確認的部分記成使用者決定。
- 信心：high。請求等級：P2

**13. Python 3.15 的測試承諾不一致**
- 位置：`spec.en.md:133`（AC-19）、`traceability.md:200`（K1）；對上 `docs/adr/0016-…md:116`、`docs/adr/0019-…md:34-36`、`requirement.md:28, 33`
- 證據（*read*）：ADR-0016 說「Tests cover Python 3.12 to 3.15」。ADR-0019 說 3.15 會測但不擋，`test.yml:58-62` 也有這個 job。AC-19 只談 3.12、3.13、3.14。
- 影響：可以拿掉 3.15 而仍通過 AC。
- 信心：high。請求等級：P2

**14. A6 把 HTTP dispatch 的一部分提前到本 epic，沒說改了 ADR**
- 位置：`spec.en.md:77, 101`、`traceability.md:123`；對上 `docs/adr/0016-…md:90-92`、`docs/adr/0017-…md:87`、`requirement.md:190`
- 證據（*read*）：ADR-0016 寫「The `app.py` endpoint fix goes with HTTP dispatch in `0004-async-surfaces`」，requirement 把 HTTP dispatch 列為 out of scope。spec 在此改同一個 endpoint，只在信任邊界表寫了例外，沒點名 ADR 或 requirement。
- 另外：同一 endpoint 對同步 Tool 仍在 server 的 loop 上直接執行（`app.py:406-415`），也就是 ADR-0016:67-69 指出的缺陷，仍留給 0004。
- 影響：0004 接手時邊界不清。
- 信心：medium。請求等級：P2

**15. ADR-0015 要求 loop 拆成 replaceable stages，spec 說 steps 不公開**
- 位置：`spec.en.md:86` 對 `docs/adr/0015-…md:83-84, 94-95`；另對 `traceability.md:180`（O6）
- 證據（*read*）：ADR 寫「must be split into replaceable stages before any seam lands; this belongs to the async-core epic」。spec 寫「The steps are not public; `prompt_assembler` and `_dispatch_tool` are the two places to change something」。O6 又保證 `run`、`arun`、`_parse_action` 的覆寫有效，也就是不只兩處。
- 影響：ADR 的 Consequence 沒被滿足也沒被改寫；兩份受審檔案對「可以改哪裡」說法不同。
- 信心：medium。請求等級：P2

**16. spec 說所有 export adapter 都拒絕 async Tool，A7 只列一部分**
- 位置：`spec.en.md:101` 對 `traceability.md:124`；`cantus/adapters/openhands.py:32-62`
- 證據（*read*）：`expose_as_openhands_action` 是公開 export adapter，不在 A7。它只輸出 metadata，不呼叫 Tool，因此可能是刻意排除，但沒有寫出來。
- 影響：實作者不知道該拒絕還是放行。
- 信心：high。請求等級：P2

**17. 非 Pydantic model 但會被 `model_dump()` 轉換的型別也會改變，V1／V2／B2 沒涵蓋**
- 位置：`traceability.md:166-167`、`spec.en.md:96, 145`；對上 `cantus/protocols/tool.py:112`
- 證據（*read*，且 Pydantic 行為出自一般知識，未執行）：標註為標準 `dataclass` 的參數，或帶自訂 serializer 的 `Annotated` 型別，經 `model_dump()` 得到的值與直接取屬性不同。V1 只列 Pydantic model，V2 說「plain types … the same values as in 0.7.3」，B2 只舉 `Book`。
- 影響：用 `@dataclass` 當參數的舊 Tool 也會壞，指南沒說。
- 信心：medium。請求等級：P2

**18. `Agent` 作為 dataclass 的公開形狀會變，沒有列出**
- 位置：`traceability.md:25, 136, 138`（M6、M8）；對上 `tests/test_agent_tools.py:186-191`、`cantus/core/agent.py:126-137`
- 證據（*read*）：
  - M8 要求 `dataclasses.replace` 保留 assembler，因此 `prompt_assembler` 得成為欄位。現有測試固定 `fields(Agent) == ["model", "tools", "soul"]`。
  - 子類別若自訂 `__init__(self, model, tools=None, *, soul=None)`，0.7.3 可以 `replace`，之後 `replace` 會多傳 `prompt_assembler` 而得到 `TypeError`。
  - 兩個相同 `model`、`tools`（同一個 `Registry`）與 `soul` 的 agent 目前 `==` 成立。各自產生一個 `DefaultPromptAssembler()` 後，除非排除比較或定義相等，就不再相等。
  - 第 2 節說 `prompt_assembler=None` 代表 default 且屬性可指派；M6 說指派「an object without `assemble`」要 `TypeError`。指派 `None` 兩條規則衝突。
- 影響：未公告的小破壞，以及一個實作歧義。
- 信心：medium。請求等級：P2

**19. extra `all` 也會失去 `outlines`，B11 只提 `runtime`**
- 位置：`spec.en.md:154`（B11）、`traceability.md:202-203`（K3、K4）；對上 `pyproject.toml:45-51, 261`
- 證據（*read*）：`all = ["cantus-agent[runtime,memory,providers,dev]"]`，所以今天裝 `all` 會得到 `outlines`。K4 說之後不會。
- 影響：裝 `[all]` 的人從 CHANGELOG 看不出自己受影響。
- 信心：high。請求等級：P2

**20. 另外兩個未列出的行為變化**
- 位置：`traceability.md:27, 194`（N8）、`:29`；`spec.en.md:148, 152`（B5、B9）
- 證據（*read*）：
  - 0.7.3 接受 `max_retries=-1` 並照常執行（`agent.py:270-296`）；0.8.0 拋 T7。第 2 節卻說 `Agent.run` 是「the same parameters and result」，B9 也沒提。
  - 直接呼叫 `agent._dispatch_tool(action)` 會改成得到 coroutine，現有測試就這樣用（`tests/test_agent_tools.py:443`、`tests/legacy/test_dispatch_override_guard.py:109`）。B5 只談覆寫，而 B7 對 `_build_prompt` 同時談了覆寫與呼叫。
- 影響：指南缺兩行。
- 信心：high。請求等級：P2

**21. kernel 測試工具與 ADR-0016 不同，沒說明**
- 位置：`spec.en.md:172` 對 `docs/adr/0016-…md:74-75`、`docs/adr/0018-…md:23`
- 證據（*read*）：ADR-0016 指定「a real Jupyter kernel through nbclient (including the ipykernel version Colab pins)」，ADR-0018 寫「by hand or through nbclient」。spec 改用 `jupyter_client`，也沒提 Colab 釘選的 ipykernel 版本。ADR-0016 的 2026-12-31 amendment 只改了 Colab 與 Python 版本。
- 影響：小；一句話即可解決。
- 信心：high。請求等級：P2

**22. 「seam」一詞用法違反 glossary**
- 位置：`spec.en.md:169` 對 `CONTEXT.md:28-33`
- 證據（*read*）：glossary 定義 seam 是讓學生「replace one behaviour of the harness」的命名位置。spec 的 Testing 段說「The seams are `Agent.run`, `Agent.arun`, `Agent.step`, `assemble`, `generate_messages`, `_dispatch_tool`」，其中 `step` 依 T3 根本禁止覆寫。這裡指的是測試介面。
- 影響：同一文件一詞兩義；票與指南可能誤把 `step` 當 seam。
- 信心：high。請求等級：P2

**23. 範例建議在子類別寫 `async def assemble`，與 requirement 的規則相反**
- 位置：`spec.en.md:60, 66-67` 對 `requirement.md:107-109`
- 證據（*read*）：requirement 要文件說明「a subclass overriding a sync default method keeps it sync (implement the Protocol directly for an async seam)」。範例的類別繼承 `DefaultPromptAssembler`，註解卻建議改寫成 `async def assemble`。spec 只宣告取代了「with no thread hop」那句。M3（`traceability.md:133`）也沒說子類別可不可以改成 async。
- 影響：頁面會教出規則禁止的寫法；型別檢查上也是不相容覆寫。
- 信心：medium。請求等級：P2

**24. ADR-0015／0016 何時轉為 accepted，沒有交付項**
- 位置：spec 全文；對上 `docs/adr/0017-…md:77-78`、兩份 ADR 的 `status: proposed`
- 證據（*read*）：ADR-0017 說兩者「stay proposed until `0003-async-core` lands」。依 ADR-0003，accepted 的 ADR 要引用控制檔，或宣告 `enforcement: manual` 並寫 `## Enforcement`（`docs/adr/0003-…md:76-91`）。spec 與 traceability 都沒有列出這項工作。
- 影響：epic 結束時容易漏掉。
- 信心：medium。請求等級：P2

**25. Agent 開始依賴 Tier 2 型別，與兩層設計的既有說明相反**
- 位置：`spec.en.md:94`、`traceability.md:16, 31, 33`；對上 `cantus/model/bridge.py:9-12`、`cantus/model/chat.py:11-14`
- 證據（*read*）：bridge 說「Agent code stays unaware that Tier 2 even exists (… "no isinstance branches in Agent")」，chat.py 說 bridge 保留 Agent 端的「prompt-in / string-out」。0.8.0 起 `assemble` 回傳 Tier 2 的 `Message`，agent 還要從「the chat model inside `ChatModelAsHandle`」得知 `in_process`。spec 沒說這個前提被取代，也沒說由 bridge 轉出屬性還是由 agent 向內查看。
- 影響：docstring 會變成錯的；實作可能出現被明文排除的型別分支。
- 信心：medium。請求等級：P2

**26. 新的 prompt assembler 頁沒有要求在 CI 執行**
- 位置：`spec.en.md:134, 165`；對上 `AGENTS.md:59`、ADR-0003:10-24、`tests/docs/pages.py:28-40`
- 證據（*read*）：Charter 第 4 項要求學生讀的程式碼在 CI 執行，但頁面要列進 `IN_SCOPE_PAGES` 才會被執行。AC-20／K6 只要求頁面「changed, with its mirror」。
- 影響：新 seam 的教學程式碼可能沒有測試。
- 信心：medium。請求等級：P2

## 檢查過、沒有發現衝突的項目

- **OQ-010、OQ-013、OQ-022** 的決議與 N1～N7、O1～O5、spec 第 100 行一致。OQ-011 與 out of scope 一致。
- **OQ-019**：spec 維持 HTTP 不跑 validation 與 hooks，符合「由 0004 承接」。
- **ADR-0015 的 `prompt_assembler` 形狀**與 `RunEnd` 的結束條件，和 traceability 一致。
- **ADR-0016 的 SIGINT chaining、context copy、T1 與 T2** 和 R6、W9、W10、I4、I11 一致。
- **ADR-0019 的 3.12 下限與 `outlines` extra** 和 K1～K4 一致（3.15 見第 13 項）。
- **ADR-0013、ADR-0017 的別名期與 v0.8.0 版號**沒有衝突。

相關檔案都在 `<checkout>/` 底下；依凍結 prompt 的規定，把這份報告存進 repo 時請移除這行絕對路徑。
