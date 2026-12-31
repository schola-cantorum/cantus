# Traceability: the async core

> **2026-12-31: paused, not approved for tickets** (`README.md`). Sections 3.5 to 3.7 and 4 moved to epic `0007-loop-that-works`.

The single source of truth of this epic. `spec.en.md` is derived from it; every row reaches an acceptance criterion (AC). Where the two
disagree, fix this file first. Decisions: `requirement.md` (its first section wins), `reports/user-questions.md`, ADR-0015, ADR-0016.
Facts marked *P* were run in `reports/prototype-loop/` (macOS; Python 3.12 to 3.14 unless its files say otherwise). "As in 0.7.3" is always checked by the same test on 0.7.3.

## 1. Terms

| Term | Meaning here |
|---|---|
| **The loop** | the event loop on which cantus runs `run()` and `step()`, on a daemon thread of its own, one per process. It starts with the first call and is replaced by a new one when it has ended or no longer answers |
| **The caller** | the thread that called `run()` or `step()` and waits in it |
| **Synchronous code** | every call that the agent makes into code a student can write or replace: the body of a Tool, a hook, a seam method, `validate_args` (so also Pydantic validators), `_parse_action`, `generate`, `generate_messages`. It never runs on the loop. When it returns an awaitable, that is awaited on the loop; for the model see W15 |
| **Asynchronous code** | what is awaited there, and `_dispatch_tool`, which is `async def` |
| **Interrupt** | SIGINT (Ctrl-C, Jupyter's stop button) that arrives in the main thread while it is the caller |
| **A run is over** | it returned or raised, or its task was cancelled. A run that started inside another is over with it |
| **The model object** | the chat model inside a `ChatModelAsHandle`; otherwise the handle itself |
| **In-process model** | a model object whose attribute `in_process` is anything but `False`, or is missing. `False` makes it a **remote model** |
| **Counted failure** | an observation from dispatch that is a `ToolArgumentsErrorObservation` or a `ValidationErrorObservation` |
| **Success** | an observation from dispatch that is a `ToolObservation` |
| **0.7.3** | the behaviour of `6293b0a5` |

## 2. Interface shapes

All new names can be imported from `cantus`. AC-12 checks this table for the seam, AC-23 for the rest.

| Where | Shape | New? |
|---|---|---|
| `Agent(model, tools=None, *, soul=None, prompt_assembler=None, registry=None)` | `None`, also when assigned later, means a `DefaultPromptAssembler()`. A dataclass field like `tools`, left out of `==` and `repr` | one field |
| `async Agent.arun(workflow_or_query, query=None, max_iterations=8, max_retries=3) -> AgentState` | the only implementation of the loop steps | new |
| `Agent.run(...)` | the same parameters and result; it calls `self.arun` | as in 0.7.3 |
| `Agent.step(state) -> Action \| Observation` | callable as in 0.7.3; the loop steps do not call it | not to be overridden |
| `async Agent._dispatch_tool(action) -> Observation` | the place to override until the permissions epic | was `def` |
| `Agent._build_prompt` | removed | |
| `PromptAssembler` (`Protocol`), `DefaultPromptAssembler` | `assemble(context) -> list[Message]`, `def` or `async def` | new |
| `PromptContext` | frozen dataclass: `state: AgentState`, `tools: Registry`, `soul: Soul \| None` | new |
| `generate_messages(messages, **kwargs) -> str` | optional on a model handle; `ChatModelAsHandle` has it | new |
| `in_process: bool` | optional on a chat model or a handle, not part of a `Protocol`. `True`: `MLXChatModel`, the loader's `ModelHandle`. `False`: every other adapter that cantus ships | new |
| `AgentRunCancelledError(RuntimeError)` | | new |
| `MaxRetriesObservation(tool_name: str, failures: int, message: str)` | `message` is the text of the last counted failure | new |
| `ToolArgumentsErrorObservation(ToolErrorObservation)` | no field of its own | new |
| `Tool.validate_args(args) -> dict` | values are the attributes of the validated model, not a dump | values differ |

### 2.1 Texts

`<guide>` is `https://github.com/schola-cantorum/cantus/blob/v0.8.0/docs/migrations/MIGRATION_v0.7.3_to_v0.8.0.md`.

| Id | Raised as | Text |
|---|---|---|
| T1 | `RuntimeError` | `<run()\|step()> was called from async code on cantus's own event loop, where it would wait for itself. Use "await agent.arun(...)" here.` |
| T2 | `AgentRunCancelledError` | `The run was cancelled from inside. See the cause of this error.` |
| T3 | `TypeError` | `<Class> overrides step, which cantus 0.8.0 no longer calls from its loop, so your version would be skipped silently. To change the prompt, pass prompt_assembler= to the agent; to change how a Tool is run, override "async def _dispatch_tool(self, action)". See <guide>` |
| T4 | `TypeError` | `<Class> defines _build_prompt, which cantus 0.8.0 no longer calls, so your version would be skipped silently. Write a class with "def assemble(self, context)" that returns a list of Message, and pass it as prompt_assembler=. See <guide>` |
| T5 | `TypeError` | `<Class>._dispatch_tool has to be written with "async def" since cantus 0.8.0:\n\n    async def _dispatch_tool(self, action):\n        return await super()._dispatch_tool(action)\n\nIt runs on cantus's event loop: put input(), a sqlite3 connection or another agent.run() into a "def" pre_hook. See <guide>` |
| T6 | `TypeError` | `<assembler class>.assemble() must return a non-empty list of Message, got <type name\|an empty list\|a list with a <type name>>` |
| T7 | `ValueError` | `max_retries must be a whole number, 0 or more, got <repr>` |
| T8 | `TypeError` | `<framework or class> cannot use the async Tool '<name>': it does not await it. Write the Tool with "def".` |
| T9 | `RuntimeWarning` | `Waiting for the model: another generation of it is still running. Models that run in this program answer one at a time.` |
| T10 | `TypeError` | `<Class>._dispatch_tool() must return an Observation, got <type name>. Did you forget "await" before super()._dispatch_tool(action)?` |
| T11 | `TypeError` | `<handle class>.<method>() returned an awaitable; async models are not supported yet. Write it with "def".` |

The message for `_dispatch_skill` keeps its text of 0.7.3 but for the form of the method, which is T5's.

## 3. Matrix

### 3.1 `run()`, `arun()`, `step()`: where they are called

| # | Called | Expected | AC |
|---|---|---|---|
| R1 | a script, no loop | as in 0.7.3; no new thread per call | 01 |
| R2 | `arun` awaited on the user's own loop | the same stream as `run()` for the same scripted model | 01 |
| R3 | in a cell of a Jupyter kernel; after `nest_asyncio.apply()`; inside `asyncio.run` | the result of R1; *P* | 02 |
| R4 | from two threads at once | the result of R1 for both; synchronous code of each on its own thread. They wait for each other only for an in-process model (W5) or when asynchronous code holds up the loop (W16); *P* | 02 |
| R5 | from synchronous code of any kind, `generate` included, under `run()` or `arun()`, 20 deep | the result of R1; the inner synchronous code runs on the thread that called the inner `run()`; *P* | 02 |
| R6 | from asynchronous code on the loop | T1 at once, treated like any exception of that code: from a Tool a `ToolErrorObservation` that holds T1, from a seam or `_dispatch_tool` out of the outer `run()`; *P* | 02 |
| R7 | from asynchronous code on the user's own loop | the result of R1; that loop stands still until then, also when the model is busy with another call; *P* | 02 |
| R8 | after `fork`, in the child | the result of R1, with a loop, locks and threads of the child; *P* for the loop | 02 |
| R9 | no query; `max_iterations=0` | as in 0.7.3: `ValueError`; a stream with only `MaxIterationsObservation` | 01 |
| R10 | `step(state)` in a script, a kernel, a Tool | as in 0.7.3. Everything said of `run()` about threads, interrupts, models and T6 holds | 17 |
| R11 | `await agent.arun()` in asynchronous code on the loop, side by side too | works; synchronous code goes to the caller of the enclosing `run()`, one call after the other; *P* | 02 |
| R12 | `asyncio.run(agent.arun())` in a synchronous Tool | works; synchronous code runs as under `arun()`; *P* | 02 |

### 3.2 Where code runs

| # | Code | under `run()` | under `arun()` | AC |
|---|---|---|---|---|
| W1 | synchronous code but for W3 | the caller, one after the other | a new daemon thread for each call, without a limit on their number | 03, 08 |
| W3 | `generate` of an in-process model | the caller | one daemon thread per model object, which also loads the model when it is not loaded. It ends when the model object is gone and does not keep it alive | 03, 09 |
| W4 | asynchronous code | the loop | the user's loop | 10 |
| W5 | two generations of one in-process model object, by whatever handles, `run()` and `arun()` mixed | one after the other. The later one waits without a limit and warns after 5 s with T9, once per wait; *P* | the same | 09 |
| W6 | two generations of a remote model | side by side | side by side | 09 |
| W7 | `sqlite3` connection of the notebook's main thread in a synchronous Tool | works; *P* | `ToolErrorObservation` with `ProgrammingError`; *P* | 03, 08 |
| W8 | `input()` in a synchronous Tool, in a kernel | works; *P* | | 03 |
| W9 | a context variable set by the caller before | seen by all code of the run; *P* | seen | 07 |
| W10 | a context variable set by a Tool | not seen by the caller afterwards (0.7.3: seen) | not seen | 07 |
| W11 | a generation of an in-process model asks the same model object again | passes without waiting; *P* | the same | 09 |
| W12 | the run of a waiting call is over | the wait ends without a generation; others go on waiting; *P* | the same | 09 |
| W13 | synchronous code of one run | in the order of the loop steps, never two at once unless asynchronous code asks for it | the same | 03, 08 |
| W15 | `generate` or `generate_messages` returns an awaitable | T11 | T11 | 13 |
| W16 | asynchronous code that does not await | every other `run()` of the process waits as long; *P* | the user's loop waits | 10 |

### 3.3 Ending a run early

| # | What happens | While | Expected | AC |
|---|---|---|---|---|
| I1 | interrupt | synchronous code runs, SIGINT's handler is Python's own | `KeyboardInterrupt` from `run()`; the code stops where one can be raised, as in 0.7.3; *P* | 04 |
| I2 | interrupt | asynchronous code runs | it is cancelled, has 2 s to clean up, then `KeyboardInterrupt`; *P* | 04 |
| I3 | interrupt | asynchronous code ignores the cancel, or does not await | `KeyboardInterrupt` after 2 s; the next `run()` works, on a new loop if the old one does not answer within 0.2 s; *P* | 04, 06 |
| I4 | interrupt | another callable handler is installed (`asyncio.run`, uvicorn, a student's own) | the run is cancelled, synchronous code that is running ends first, the handler is called once, `run()` raises `KeyboardInterrupt`; the handler is installed again afterwards; *P* but for uvicorn | 04 |
| I5 | interrupt | a run inside the run, also in a thread that asynchronous code started | both are over; *P* | 04 |
| I6 | interrupt | `run()` is in another thread than the main one | nothing happens to that run, as in 0.7.3 | 04 |
| I7 | interrupt | a Tool catches `BaseException` | the run goes on, as in 0.7.3; *P* | 04 |
| I8 | interrupt, then the script ends | a synchronous Tool of any length | the process ends without waiting for it; *P* | 04 |
| I9 | the task of `arun` is cancelled | asynchronous code | it is cancelled; `CancelledError` | 08 |
| I10 | the task of `arun` is cancelled | synchronous code | `CancelledError` in the same turn of the loop; the code goes on to its end or to that of the process, its result is dropped | 08 |
| I11 | asynchronous code raises `CancelledError` | `run()` | T2, caused by a `CancelledError`; *P* | 05 |
| I12 | the same | `arun()` | `CancelledError` | 05 |
| I13 | `sys.exit()` in a Tool, a hook or a seam, `def` or `async def` | `run()` | `SystemExit` with its code from `run()`; the next `run()` works; *P* | 06 |
| I14 | `sys.exit()` in a task that a Tool started itself, or in another `run()` that shares the loop | `run()` | T2, caused by that `SystemExit`; the next `run()` works; *P* | 06 |
| I15 | a Tool never returns | `run()` | `run()` waits, as in 0.7.3; `asyncio.wait_for` around it does not end the wait; an interrupt does (I1) | 04 |
| I16 | a Tool never returns | `arun()`, several at once | the others are not held up; its thread stays until the process ends and does not keep it alive; *P* | 08 |
| I17 | the model or a seam raises | both | the same exception object, as in 0.7.3. `StopIteration` becomes a `RuntimeError` caused by it, because Python lets no coroutine raise it; *P* | 07 |
| I18 | a second interrupt | the 2 s of I2 or I3 | `KeyboardInterrupt` at once; the next `run()` works; *P* | 04, 06 |
| I19 | a run is over | anything of it, or of a run inside it, still executes | no loop step of either begins any more; the step that runs may end; *P* | 04, 08 |
| I20 | an interrupt in the first ms of `run()` | | `KeyboardInterrupt`; asynchronous code does not go on to its end; *P* | 04 |
| I21 | `sys.exit()` in a Tool | `arun()` | `SystemExit` out of `arun`, as from any code on that loop: it ends the user's program, a bot too; *P* | 06 |
| I22 | SIGINT is ignored or has the system's own handler | `run()` | as in 0.7.3 | 04 |

### 3.4 `async def` Tools and hooks

| # | Input | Expected | AC |
|---|---|---|---|
| A1 | `@tool` on `async def`; `async def run` in a class; a `def` that returns an awaitable | the awaited value is the result; the schema is that of the parameters | 10 |
| A2 | `async def` `pre_hook`, `post_hook`, bare and under `@analyzer`, `@validator`; each with a `def` and an `async def` Tool | the same contract as `def` | 10 |
| A3 | an exception in one, `StopIteration` included | the same observation as from `def` in 0.7.3 | 10 |
| A4 | `@debug` on an `async def` Tool, analyzer or validator | the line `result=` holds the awaited value; one line for a raised error | 10 |
| A5 | the Tool called directly, `my_tool(x)` | a coroutine, as for any `async def` | 10 |
| A6 | `cantus serve`, `POST /tools/{name}` | the awaited value; errors as for `def` | 11 |
| A7 | a Tool whose call returns an awaitable, in the Tools that `expose_as_langchain_tool`, `expose_as_dspy_tool`, `expose_as_hf_tool` and `export_as_mcp_server` hand out, and in the five classes of `cantus.workflows` | T8 at the call; no result is passed on. `expose_as_openhands_action` calls no Tool | 11 |
| A8 | a generator or async generator as result | the object itself, as in 0.7.3 | 10 |
| A9 | a client, lock or queue made on another loop, used in asynchronous code | what that library raises; not caught or translated. The pages say: make it inside the Tool | 20 |

### 3.5 Prompt assembly and delivery

| # | Input | Expected | AC |
|---|---|---|---|
| M1 | no `prompt_assembler`, `None`, a `@dataclass` subclass that does not call `Agent.__init__` | `DefaultPromptAssembler`; messages as in section 4 | 12, 14 |
| M2 | own class, `def` or `async def` | called once for each model call, with the current state, the agent's Registry and Soul | 12 |
| M3 | subclass of `DefaultPromptAssembler` that calls `super().assemble(context)`, `def` | works | 12 |
| M4 | returns no `list`, an empty list, or an item that is no `Message` | T6, out of `run()`; the model is not called | 12 |
| M5 | raises | the exception, out of `run()` (I17) | 12 |
| M6 | an object without a callable `assemble`, a class instead of an instance | `TypeError` that names `prompt_assembler`, when the agent is made or the attribute is set | 12 |
| M7 | `soul=` together with an own assembler | the Soul is in `context.soul`; nothing else puts it into the prompt | 12 |
| M8 | `dataclasses.replace(agent, tools=[...])`, `replace(agent, prompt_assembler=...)` | keeps, or replaces, the assembler | 12 |
| M9 | one assembler object in two runs at once | may be called by both at once; no lock | 20 |
| D1 | the model has `generate_messages` | receives the list with roles, after D7 | 13 |
| D2 | the model has `generate` only | receives the contents, joined with one empty line, roles dropped | 13 |
| D3 | a subclass overrides `generate` below the class that defines `generate_messages`, or `generate` is set on the instance | `generate` is used, so nothing is skipped | 13 |
| D4 | `ChatModelAsHandle(chat, system="x")` | the chat model receives one `system` message: `x`, an empty line, the assembler's; without one from the assembler, `x` alone | 13 |
| D5 | a `Mock`, or a proxy that forwards by `__getattr__` | `generate` is used: the method is looked up on the type | 13 |
| D6 | the answer was cut off at the output limit | the warning of 0.7.3 also from `generate_messages` | 13 |
| D7 | messages that follow each other with the same role, from any assembler | become one, with an empty line between them, unless one has `tool_calls` or the role `tool` | 13 |

### 3.5a Reading a reply

In front of the object only this may stand, in this order: white space (Python's `\s`), one block from `<think>` to the first `</think>`, white space, three backticks with or without `json`, white space. Behind it only white space and the characters `}` and `]`, then three backticks, then white space.
`MLXChatModel` cuts a reply at the first of the texts `<end_of_turn>` and `<|im_end|>`; no other part of cantus does.

| # | The reply | Expected | AC |
|---|---|---|---|
| P1 | one JSON object | as in 0.7.3 | 22 |
| P2 | an object with only the above in front and behind | the object counts (0.7.3: `json_syntax`) | 22 |
| P3 | any other text in front or behind; a second object; a second `<think>` or `</think>` outside the object; a block that is not closed; `<thinking>`, `<THINK>` | `json_syntax`, as in 0.7.3 | 22 |
| P4 | each of the shapes 1 to 9 of `reports/reading-rule/` in which a reply quotes an object from a Tool's result | shape 5 (the reply is only that object) is a call, as in 0.7.3. Shapes 6 and 7 become calls: the thinking quotes `</think>` with an object and the reply ends there; the object is followed by the end marker, through `MLXChatModel`. The others stay errors, shape 2 counts the reply's own answer | 22 |
| P6 | an object that is not complete; a list, a number, a string, no text | the observation and text of 0.7.3 | 22 |
| P7 | an object with neither key, an unknown Tool, an empty answer, `final_answer` beside `tool_name` | as in 0.7.3 | 22 |
| P8 | a reply that Python's JSON reader refuses with another error than `JSONDecodeError`, or that is no `str` | `json_syntax` with `detail: expected JSON object, got <error type>` (0.7.3: the error left `run()`) | 22 |
| P9 | P1 to P8 through `cantus.grammar.tool_call.parse_tool_call` | the same objects count; everything else is a `GrammarError` | 22 |

### 3.6 Dispatch

| # | Input | Expected | AC |
|---|---|---|---|
| V1 | a parameter annotated with a Pydantic model or a dataclass, alone, in a `Union`, `Optional`, list, tuple, set or dict; the default of such a parameter | the body receives instances | 15 |
| V2 | `str`, `int`, `float`, `bool`, enums, `Literal`, `Any`, no annotation, containers of these | the same values as in 0.7.3 | 15 |
| V3 | `pre_hook` | receives the validated values by name | 15 |
| V4 | `pre_hook` returns a dict | it replaces the arguments. A value that is the object the hook received is taken as it is; every other value is validated like one from the model; *P* | 15 |
| V5 | that dict lacks a required argument, or a changed value is wrong | `ToolArgumentsErrorObservation`, `args validation failed after pre_hook: ...`; counted (0.7.3: the body was called) | 15, 18 |
| V6 | that dict has a name the Tool does not have | dropped, unless the Tool takes `**kwargs`, which receive it as in 0.7.3 | 15 |
| V7 | `pre_hook` returns no dict | passed as the only positional argument, not validated: as in 0.7.3 | 15 |
| V8 | a Tool imported from another framework | its own `validate_args`; dicts stay dicts | 15 |
| V9 | first validation fails | `ToolArgumentsErrorObservation`, message as in 0.7.3; `isinstance(x, ToolErrorObservation)` holds; the legacy keyword too | 15 |
| V10 | a hook or a Tool changes its arguments in place | the arguments in the stream stay as the model sent them, as in 0.7.3; *P* | 15 |
| V11 | a hook changes the inside of an instance | not noticed, not validated | 20 |
| O1 | `async def _dispatch_tool` in a subclass, with `super()` | called for each Tool call, on the loop | 16 |
| O2 | `_dispatch_tool` in a subclass or a mixin for which `inspect.iscoroutinefunction` is false, a `def` decorator around `async def` included | T5 when the class is defined | 16 |
| O3 | `step` overridden, `def` or `async def`, in a subclass or a mixin | T3 when the class is defined | 17 |
| O4 | `_build_prompt` defined, likewise; called | T4 when the class is defined; `AttributeError` | 17 |
| O5 | `_dispatch_skill` defined | refused as in 0.7.3, message with the new form | 16 |
| O6 | `run`, `arun`, `_parse_action` overridden | used; `run()` calls the subclass's `arun`. `arun()` does not pass through an overridden `run` | 16 |
| O7 | a method set on the instance or the class afterwards; a class below one whose `__init_subclass__` does not call `super()` | no error when the class is defined. `step` is then skipped; a `def` `_dispatch_tool` ends in T10 | 17 |
| O8 | `_dispatch_tool` returns something that is no `Observation`; raises | T10 out of `run()`; the exception out of `run()`, as in 0.7.3 | 16 |

### 3.7 `max_retries`

The count belongs to one run and one Tool name.

| # | Sequence for a Tool `a` | Expected | AC |
|---|---|---|---|
| N1 | `max_retries=3`, four counted failures, other steps between them or not | after the fourth `MaxRetriesObservation(tool_name="a", failures=4, ...)` is appended and the run ends | 18 |
| N2 | `max_retries=0`, one counted failure | ends after the first | 18 |
| N3 | failures of `a`, a success of `a`, failures of `a` | the count starts again at the success | 18 |
| N4 | failures of `a` and `b` in turn; two runs of one agent, at once or one after the other | counted apart | 18 |
| N5 | the body or a hook raises; an unknown Tool; a reply that does not parse; an empty final answer | not counted, and the count of `a` stays | 18 |
| N6 | the limit and `max_iterations` are reached in the same turn | only `MaxRetriesObservation` | 18 |
| N7 | an overridden `_dispatch_tool` returns a counted observation | counted | 18 |
| N8 | `max_retries` is negative, `None`, a `bool`, a `float`, a `str` | T7 before the model is called (0.7.3: accepted or a late error) | 18 |

### 3.8 Packaging, pages, records

| # | Item | Expected | AC |
|---|---|---|---|
| K1 | `requires-python`, classifiers, ruff's and mypy's versions, the jobs of CI, `AGENTS.md`, the install pages of `docs/site/` and the two READMEs | 3.12 is the minimum. History (CHANGELOG, old guides, ADRs, `.proj.*`) stays | 19 |
| K2 | `pip install` on 3.11 from an index that holds the wheels of 0.7.3 and of 0.8.0 | `pip` takes 0.7.3 | 19 |
| K3 | extras `runtime` and `all` | without `outlines` | 19 |
| K4 | extra `outlines` | `outlines>=1.0`; `cantus/` imports it nowhere; the dependency audit covers it | 19 |
| K5 | each line of the spec's table of breaking changes, each new name of section 2 | in the CHANGELOG and the guide | 20 |
| K6 | each page in the spec's list | says what the list names, with its mirror; its code runs in CI | 20 |
| K7 | extra `mlx` | leaves out mlx 0.32.0, whose random numbers repeat on a thread that is kept (ADR-0016) | 19 |
| K8 | extra `dev` | gains `ipykernel` and `jupyter_client`; `main` carries `0.8.0.dev0` from the first merge on | 19 |
| K9 | the Charter's two sentences on Gemma and Colab; ADR-0015 and ADR-0016 | marked as deferred, as the user was told on 2026-12-27; accepted when the last ticket lands, with their `## Enforcement` | 20 |

## 4. The default messages

From the wording `turns_remind` of `reports/prompt-trial/`, but for the last line of the rule and the `repr` in row 6, which are new and not yet tried (AC-14). `DefaultPromptAssembler` shows the run as a conversation:

| # | From | Role | Content |
|---|---|---|---|
| 1 | Soul, rule, Tools | `system` | `soul.to_system_prompt()` and an empty line, if there is a Soul; then the rule below; an empty line; `Tools:`; one line per Tool in the order of `registry.spec_for_llm()["tool"]`, or `none` |
| 2 | the query | `user` | the query as it is |
| 3 | `CallToolAction` | `assistant` | `{"thought": ..., "action": {"tool_name": ..., "args": {...}}}` |
| 4 | `FinalAnswerAction` | `assistant` | `{"thought": ..., "action": {"final_answer": ...}}`, likewise |
| 5 | `ToolObservation` | `user` | `Result of <tool>: <repr of the result>` |
| 6 | `ToolErrorObservation` and its subclass | `user` | `Error from <tool>: <repr of the message>` |
| 7 | `ValidationErrorObservation` | `user` | `Your last reply was not accepted. <feedback>` when `validator_name` is `action_parse` or `non_empty_final_answer`; else `The check <validator_name> failed: <repr of the feedback>` |
| 8 | any other event | `user` | its `repr` |

JSON is always `json.dumps(..., ensure_ascii=False, default=str)`. A message of the rows 5 to 8 ends with a line of its own, `Reply with one JSON object.` The `repr` keeps line breaks of a Tool's text from looking like a new message, as in 0.7.3.
D7 joins what follows with the same role. The rule stands behind the Soul, so that it has the last word when the Soul's own output format says something else. The rule, exactly:

```text
Always reply with exactly one JSON object and nothing else.
To use a tool, reply like this:
{"thought": "I need the tool.", "action": {"tool_name": "NAME", "args": {"ARGUMENT": "VALUE"}}}
To answer the user, reply like this:
{"thought": "I know the answer.", "action": {"final_answer": "TEXT"}}
Use a tool only when one fits the question. When the results are enough, reply with final_answer; if not, use the next tool.
```

**Fixed stream.** `query="Where is Dune?"`, no Soul, one Tool `find_book(title: str)` with the description `書架查詢`, events `CallToolAction(thought="t", tool_name="find_book", args={"title": "Dune"})`, `ToolErrorObservation(tool_name="find_book", message="a\nb")`. The messages after D7 are

1. `system`: the rule, an empty line, `Tools:`, `{"name": "find_book", "description": "書架查詢", "args_schema": {"properties": {"title": {"title": "Title", "type": "string"}}, "required": ["title"], "title": "FindBookArgs", "type": "object"}}`
2. `user`: `Where is Dune?`
3. `assistant`: `{"thought": "t", "action": {"tool_name": "find_book", "args": {"title": "Dune"}}}`
4. `user`: `Error from find_book: 'a\nb'`, a line break, `Reply with one JSON object.`

The same query with a Soul, without Tools, and with each other kind of event is held in fixtures that are written by hand from the table above.
