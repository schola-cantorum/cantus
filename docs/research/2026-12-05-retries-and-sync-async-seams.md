# 研究：tool 引數驗證重試預算、sync/async tool、可替換策略物件、模型 provider 介面

- 查證日期：2026-12-05
- 用途：epic `0002-async-core` 的 stage 1（OQ-010 的 `max_retries`；ADR-0016／ADR-0015 的 sync／async seam 形狀）
- 執行者：`harness-researcher` subagent；本檔是它的回報，由主 session 存檔，內容未改寫

## 來源版本與方法

- Pydantic AI：程式碼取自 tag `v2.79.0`，文件取自 pydantic.dev 現行版；2.79.0 是查證當天 PyPI `pydantic-ai-slim` 的最新版。
- OpenAI Agents SDK：程式碼取自 `main`。PyPI `openai-agents` 當時是 0.26.2，未核對 `main` 是否就是 0.26.2。
- LangChain v1、langchain-core、LangGraph prebuilt：`main`/`master`，未確認 PyPI 版號。
- Google ADK、Claude Agent SDK：`main`，未確認版號。

以 WebFetch 讀 raw.githubusercontent.com 原始檔。引文是摘要工具回傳的逐字片段；工具不提供行號，因此以「檔案 + 函式／類別名」定位，**沒有行號**。只有 Pydantic AI 鎖在 tag；其他是 `main` 的當日狀態，沒有 commit SHA。若要作為正式證據，需另外補 SHA 和行號。

標記：【觀察】直接讀到的原始碼或型別；【文件】官方文件或 docstring；【推論】推論，未在原始碼直接證實。

## Q1：tool 引數驗證失敗與輸出解析失敗的重試預算

| 框架 | 名稱／預設 | 計數單位 | 成功後歸零？ | 用盡時 |
|---|---|---|---|---|
| Pydantic AI | tool：`retries`（tool、toolset、run、Agent 各層可設，細的覆蓋粗的），`ToolManager.default_max_retries: int = 1`【觀察】；輸出：`max_output_retries`／`output_retries_used`【觀察】 | tool：每個 tool 名稱一個計數器（`ctx.retries.get(name, 0)`）【觀察】，文件："Tool retries are tracked per tool"【文件】；輸出：整個 run 累計 | tool：會；`for_run_step` 換到下一步時，丟掉本步成功的 tool 的計數，本步失敗的 +1【觀察，摘要】，實際上近似以 run step 為單位的「連續失敗」；輸出：只遞增【觀察】 | 拋例外：tool 為 `UnexpectedModelBehavior(f'Tool {name!r} exceeded max retries count of {max_retries}. ...')`，輸出為 `UnexpectedModelBehavior(f'Exceeded maximum output retries ({max_retries})')`【觀察】；未用盡時 `ValidationError`／`ModelRetry` 轉成 `ToolRetryError`，以 `outcome='retried'` 的 `ToolReturnPart` 回給模型【觀察】 |
| OpenAI Agents SDK | 沒有引數驗證的重試預算【觀察：tool.py 無計數器】；唯一上限是 `max_turns` | 不適用 | 不適用 | JSON 解析或 pydantic 驗證失敗拋 `ModelBehaviorError("Invalid JSON input for tool {tool_name}: ...")`，由 `_FailureHandlingFunctionToolInvoker` 的 `except Exception` 交給 `failure_error_function`，以字串回給模型，預設 "An error occurred while running the tool."【觀察】；`failure_error_function=None` 時重新拋出【觀察】。超過 `max_turns` 拋 `MaxTurnsExceeded`，可用 `error_kind="max_turns"` 的 error handler 合成 `final_output` 正常結束【觀察】。結構化輸出失敗拋 `ModelBehaviorError`，不重試【觀察】 |
| LangGraph `ToolNode`／LangChain `create_agent` | 沒有內建計數器【觀察】；docstring 的 `for attempt in range(3)` 只是使用者自寫 `wrap_tool_call` 的範例 | 不適用 | 不適用 | `handle_tool_errors` 預設 `_default_handle_tool_errors`：只處理 `ToolInvocationError`（無效引數），以 `TOOL_INVOCATION_ERROR_TEMPLATE` 回給模型，其他錯誤重新拋出【觀察】。ToolStrategy 由 `handle_errors` 決定回 ToolMessage 或 raise，無次數上限；ProviderStrategy 直接拋 `StructuredOutputValidationError`【觀察】。迴圈只靠 `recursion_limit`，`create_agent` 設 `9_999`【觀察】 |
| Google ADK | 核心沒有；選用插件 `ReflectAndRetryToolPlugin(max_retries=3)`，docstring "Maximum consecutive failures"【觀察】 | 插件：每個 tool，預設單次 invocation 範圍（`TrackingScope.INVOCATION`），可設 global【觀察】 | 插件：會，"A success with one tool resets its counter without affecting others"【觀察】 | 核心：缺必填引數或型別驗證失敗（需開 `FUNCTION_TOOL_ARG_VALIDATION`）回 `{"error": ...}` 請模型重試【觀察】。插件：`throw_exception_if_retry_exceeded=True`（預設）時重新拋出，False 時回結構化失敗訊息【觀察】；插件預設只對例外起作用【觀察】。整體上限 `RunConfig.max_llm_calls` 預設 500【觀察】，超過時行為未查證 |
| Claude Agent SDK | 沒有重試選項【觀察】；只有 `max_turns`（預設 None） | 不適用 | 不適用 | SDK MCP tool 先跑 `jsonschema.validate`，失敗回 "Input validation error..." 給模型【觀察】；迴圈在 CLI 端，重試行為未查證 |

【推論】五套裡只有 Pydantic AI 內建並強制執行引數驗證預算：每個 tool 名稱一個計數器、成功歸零、用盡拋例外。ADK 插件語意相同，但可改回訊息給模型。「用盡後以終止 observation 結束 run」最接近 OpenAI 的 max_turns error handler；沒有框架對引數驗證預設這樣做。

## Q2：使用者 tool 能否 `def` 與 `async def` 並存；sync tool 怎麼執行

| 框架 | 兩種都可？ | sync tool 的執行方式 |
|---|---|---|
| Pydantic AI | 可以【文件】 | 預設 `anyio.to_thread.run_sync`；可改 `loop.run_in_executor`；`_disable_threads` 時 inline【觀察：`_utils.run_in_executor`】；文件提醒 sync tool 可能被並行呼叫，須 thread-safe【文件】 |
| OpenAI Agents SDK | 可以 | `not inspect.iscoroutinefunction(the_func)` 時 `await asyncio.to_thread(the_func, ...)`【觀察】 |
| LangChain／LangGraph | 可以 | `BaseTool._arun` 預設 `await run_in_executor(None, self._run, ...)`【觀察】；`ToolNode` async 路徑 `asyncio.gather`，sync 路徑 executor.map【觀察】 |
| Google ADK | 可以 | 預設直接在 event loop 上呼叫（會阻塞）；設 `RunConfig.tool_thread_pool_config` 才進 ThreadPoolExecutor【觀察："When None (default), tools run in the main event loop."】 |
| Claude Agent SDK | 只能 async（`Callable[[Any], Awaitable[dict]]`）【觀察】，docstring "must be async"【文件】 | 不適用 |

## Q3：可替換策略物件／callback 要 sync、async，還是皆可

| 框架 | 項目 | 規定 | 偵測方式 |
|---|---|---|---|
| Pydantic AI | system prompt／instructions 函式 | 皆可 | `_utils.is_async_callable(fn)`（`iscoroutinefunction(obj)` 或 `obj.__call__`）；sync 走 thread，再對回傳值 `await_maybe`【觀察】 |
| Pydantic AI | history processor | 皆可（sync／async × 帶不帶 ctx 四種 union）【觀察】 | 呼叫端偵測方式未查證 |
| OpenAI Agents SDK | `instructions` callable | 皆可（`MaybeAwaitable[str]`） | 呼叫後 `if inspect.isawaitable(result): await`；sync 直接呼叫不開 thread；註解說明不用 `iscoroutinefunction` 是為了支援 async `__call__`【觀察】 |
| OpenAI Agents SDK | input／output guardrail | 皆可 | 同上【觀察】 |
| OpenAI Agents SDK | `needs_approval` | `bool` 或回傳 `Awaitable[bool]` 的 callable【觀察型別】 | 執行期處理未查證 |
| LangChain v1 middleware | `before_model`、`wrap_model_call`、`wrap_tool_call` 等 | 各 hook 有 sync／async 兩個方法；只實作一邊卻在另一情境執行時，預設方法拋 `NotImplementedError`【觀察】 | 類別比對方法是否被覆寫；裝飾器用 `iscoroutinefunction`【觀察】 |
| Google ADK | `instruction` provider、before／after model／tool callback | 皆可（`Awaitable[X] \| X`） | `inspect.isawaitable(result)`【觀察】 |
| Claude Agent SDK | `can_use_tool`、hook callback | 只能 async【觀察】 | 不適用 |

## Q4：模型 provider 介面

| 框架 | 規定 |
|---|---|
| Pydantic AI | `Model.request` 為 abstract `async def`，無 sync 請求方法【觀察】；`run_sync` 經 `_utils.run_until_complete`【觀察 helper；`Agent.run_sync` 本體未查證】 |
| OpenAI Agents SDK | `Model.get_response` 為 `async def`【觀察】；`Runner.run_sync` 文件說已有 event loop 時不能用【文件】 |
| LangChain | `BaseChatModel` 同時有 sync／async；未實作 `_agenerate` 時以 `run_in_executor` 包 sync client【觀察】 |
| Google ADK | `BaseLlm.generate_content_async` 為 abstract `async def`，無 sync 版【觀察】 |
| Claude Agent SDK | 模型由 CLI 子程序呼叫，SDK 只負責 async 傳輸【推論】 |

## 對 cantus 的參考（推論）

1. async 核心配 sync `run()`：Pydantic AI、OpenAI Agents SDK、ADK 皆是。
2. sync tool 預設丟 thread：Pydantic AI、OpenAI Agents SDK；ADK 預設阻塞是反例。
3. seam「sync 或 async 皆可」有兩種偵測：事前 `is_async_callable`（Pydantic AI）；事後 `isawaitable(result)`（OpenAI、ADK），可涵蓋 async `__call__`。

## 未解問題

1. 引文無行號，Pydantic AI 以外無 commit SHA。
2. Pydantic AI `for_run_step` 對「本步未被呼叫的 tool」的計數處理只讀到摘要。
3. OpenAI `default_tool_error_function` 字串未對照 release；`ModelBehaviorError` 一定被 failure handler 吃掉是從 `except Exception` 推得。
4. 未查證：ADK 超過 `max_llm_calls` 的例外；LangGraph async 路徑配 sync `wrap_tool_call`；`needs_approval` 執行期；Pydantic AI history processor 偵測；Claude Agent SDK CLI 端重試。
5. LangChain `ToolRetryMiddleware`、`ToolCallLimitMiddleware` 未查。

## 來源

- https://raw.githubusercontent.com/pydantic/pydantic-ai/v2.79.0/pydantic_ai_slim/pydantic_ai/tool_manager.py
- https://raw.githubusercontent.com/pydantic/pydantic-ai/main/pydantic_ai_slim/pydantic_ai/_tool_execution.py
- https://raw.githubusercontent.com/pydantic/pydantic-ai/v2.79.0/pydantic_ai_slim/pydantic_ai/_system_prompt.py
- https://raw.githubusercontent.com/pydantic/pydantic-ai/v2.79.0/pydantic_ai_slim/pydantic_ai/_history_processor.py
- https://raw.githubusercontent.com/pydantic/pydantic-ai/v2.79.0/pydantic_ai_slim/pydantic_ai/_utils.py
- https://raw.githubusercontent.com/pydantic/pydantic-ai/v2.79.0/pydantic_ai_slim/pydantic_ai/models/__init__.py
- https://pydantic.dev/docs/ai/tools-toolsets/tools-advanced/
- https://pypi.org/pypi/pydantic-ai-slim/json
- https://raw.githubusercontent.com/openai/openai-agents-python/main/src/agents/tool.py
- https://raw.githubusercontent.com/openai/openai-agents-python/main/src/agents/agent.py
- https://raw.githubusercontent.com/openai/openai-agents-python/main/src/agents/guardrail.py
- https://raw.githubusercontent.com/openai/openai-agents-python/main/src/agents/agent_output.py
- https://raw.githubusercontent.com/openai/openai-agents-python/main/src/agents/run.py
- https://raw.githubusercontent.com/openai/openai-agents-python/main/src/agents/models/interface.py
- https://pypi.org/pypi/openai-agents/json
- https://raw.githubusercontent.com/langchain-ai/langgraph/main/libs/prebuilt/langgraph/prebuilt/tool_node.py
- https://raw.githubusercontent.com/langchain-ai/langchain/master/libs/langchain_v1/langchain/agents/factory.py
- https://raw.githubusercontent.com/langchain-ai/langchain/master/libs/langchain_v1/langchain/agents/middleware/types.py
- https://raw.githubusercontent.com/langchain-ai/langchain/master/libs/core/langchain_core/tools/base.py
- https://raw.githubusercontent.com/langchain-ai/langchain/master/libs/core/langchain_core/language_models/chat_models.py
- https://raw.githubusercontent.com/google/adk-python/main/src/google/adk/tools/function_tool.py
- https://raw.githubusercontent.com/google/adk-python/main/src/google/adk/utils/_sync_runner.py
- https://raw.githubusercontent.com/google/adk-python/main/src/google/adk/plugins/reflect_retry_tool_plugin.py
- https://raw.githubusercontent.com/google/adk-python/main/src/google/adk/agents/llm_agent.py
- https://raw.githubusercontent.com/google/adk-python/main/src/google/adk/agents/run_config.py
- https://raw.githubusercontent.com/google/adk-python/main/src/google/adk/models/base_llm.py
- https://raw.githubusercontent.com/anthropics/claude-agent-sdk-python/main/src/claude_agent_sdk/__init__.py
- https://raw.githubusercontent.com/anthropics/claude-agent-sdk-python/main/src/claude_agent_sdk/types.py
