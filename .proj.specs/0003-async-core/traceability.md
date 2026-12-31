# Traceability: the async core

The single source of truth of this epic. `spec.en.md` is derived from it; every row reaches an acceptance criterion (AC). Where the two
disagree, fix this file first. Decisions: `requirement.md` (its first section wins), `reports/user-questions.md`, ADR-0015, ADR-0016.
Facts marked *P* were run in `reports/prototype-loop/`.

## 1. Terms

| Term | Meaning here |
|---|---|
| **The loop's thread** | the one daemon thread per process on which cantus runs its event loop. It starts with the first `run()` or `step()` |
| **The caller** | the thread that called `run()` or `step()` and waits in it |
| **Synchronous code** | a call the agent makes into other code: the body of a Tool, a hook, a seam method, `model.generate` or `generate_messages`. The call is always made off the loop's thread; when it returns something awaitable, that is then awaited on the loop |
| **Asynchronous code** | what is awaited there: the body of an `async def` Tool, hook or seam method |
| **Interrupt** | SIGINT (Ctrl-C, Jupyter's stop button) that arrives in the main thread while it is the caller |
| **In-process model** | every model that does not say otherwise. The handle, or the chat model inside `ChatModelAsHandle`, says it with the attribute `in_process`; only the value `False` makes it a **remote model**. The adapters that cantus ships for models behind HTTP say `False`; `MLXChatModel` and the loader's `ModelHandle` say `True`; a student's own handle that says nothing counts as in-process |
| **Counted failure** | an observation from dispatch that is a `ToolArgumentsErrorObservation` or a `ValidationErrorObservation` |
| **Success** | an observation from dispatch that is a `ToolObservation` |
| **0.7.3** | the behaviour of `6293b0a5` |

## 2. Interface shapes

| Where | Shape | New? |
|---|---|---|
| `Agent(model, tools=None, *, soul=None, prompt_assembler=None, registry=None)` | `prompt_assembler=None` means `DefaultPromptAssembler()`; readable and assignable as `agent.prompt_assembler` | one keyword |
| `async Agent.arun(workflow_or_query, query=None, max_iterations=8, max_retries=3) -> AgentState` | the only implementation of the loop | new |
| `Agent.run(...)` | the same parameters and result | as in 0.7.3 |
| `Agent.step(state) -> Action \| Observation` | callable as in 0.7.3; the loop does not call it | not to be overridden |
| `async Agent._dispatch_tool(action) -> Observation` | the place to override until the permissions epic | was `def` |
| `Agent._build_prompt` | removed | |
| `PromptAssembler` (`Protocol`), `PromptContext`, `DefaultPromptAssembler` | in `cantus`; `assemble(context) -> list[Message]`, `def` or `async def` | new |
| `PromptContext` | frozen dataclass: `state: AgentState`, `tools: Registry`, `soul: Soul \| None` | new |
| `ChatModelAsHandle.generate_messages(messages, **kwargs) -> str` | optional on any model handle | new |
| `AgentRunCancelledError(RuntimeError)` | in `cantus` | new |
| `MaxRetriesObservation(tool_name: str, failures: int, message: str)` | in `cantus`; `message` is the text of the last counted failure | new |
| `ToolArgumentsErrorObservation(ToolErrorObservation)` | in `cantus`; no field of its own | new |
| `Tool.validate_args(args) -> dict` | values are what Pydantic made, not dumped | values differ |

### 2.1 Texts

| Id | Raised as | Text (names in `<>` are filled in) |
|---|---|---|
| T1 | `RuntimeError` | `run() was called from async code on cantus's own event loop, where it would wait for itself. Use "await agent.arun(...)" here.` (`step()` says `step()` and the same advice) |
| T2 | `AgentRunCancelledError` | `The run was cancelled from inside: async code in a Tool, a hook or a seam raised CancelledError.` |
| T3 | `TypeError` | `<Class> overrides step, which cantus 0.8.0 no longer calls from its loop, so your version would be skipped silently. To change the prompt, pass prompt_assembler= to the agent; to change how a Tool is run, override "async def _dispatch_tool(self, action)". See <guide>` |
| T4 | `TypeError` | `<Class> defines _build_prompt, which cantus 0.8.0 no longer calls, so your version would be skipped silently. Write a class with "def assemble(self, context)" that returns a list of Message, and pass it as prompt_assembler=. See <guide>` |
| T5 | `TypeError` | `<Class> defines _dispatch_tool with "def"; since cantus 0.8.0 it has to be "async def _dispatch_tool(self, action)", and to call the original: "obs = await super()._dispatch_tool(action)". See <guide>` |
| T6 | `TypeError` | `<assembler class>.assemble() must return a non-empty list of Message, got <what>` |
| T7 | `ValueError` | `max_retries must be 0 or more, got <value>` |
| T8 | `TypeError` | `<function> cannot expose the async Tool '<name>': <framework> calls it without awaiting it. Write it with "def".` |

| T9 | `RuntimeWarning` | `Waiting for the model: another generation of it is still running. Models that run in this program answer one at a time.` |

The existing message for `_dispatch_skill` shows T5's form of the method. `<guide>` is the address of the migration guide on the tag `v0.8.0`.

## 3. Matrix

### 3.1 `run()`, `arun()`, `step()`: where they are called

| # | Called | Expected | AC |
|---|---|---|---|
| R1 | a script, no loop | result; no new thread per call | 01 |
| R2 | `arun` awaited on the user's own loop | the same stream as `run()` for the same scripted model | 01 |
| R3 | in a cell of a Jupyter kernel; after `nest_asyncio.apply()`; inside `asyncio.run` | works; *P* | 02 |
| R4 | from two threads at once | both run side by side, each one's synchronous code on its own thread; *P* | 02 |
| R5 | from a synchronous Tool, hook or seam method under `run()` | works, also 20 deep; the inner synchronous code runs on the same caller; *P* | 02 |
| R6 | from asynchronous code on the loop's thread | T1, at once; the outer run treats it like any exception of that code; *P* | 02 |
| R7 | from asynchronous code on the user's own loop, under `arun` | works, and holds up that loop until it returns (named in the pages) | 02 |
| R8 | after `fork`, in the child | works, on a loop of the child; *P* | 02 |
| R9 | no query; `max_iterations=0` | `ValueError`; a stream that holds only `MaxIterationsObservation`: both as in 0.7.3 | 01 |
| R10 | `step(state)` in a script, a kernel, a Tool | one Action or Observation, stream unchanged, as in 0.7.3 | 17 |

### 3.2 Where code runs

| # | Code | under `run()` | under `arun()` | AC |
|---|---|---|---|---|
| W1 | synchronous Tool, hook, seam method | the caller, one after the other | a daemon thread of its own for each call | 03, 08 |
| W2 | `generate` of a remote model | the caller | as W1 | 03, 08 |
| W3 | `generate` of an in-process model | the caller | one daemon thread kept for that model, which also loads it when it is not loaded | 03, 09 |
| W4 | asynchronous code | the loop's thread | the user's loop | 10 |
| W5 | two generations of one in-process model at once, `run()` and `arun()` mixed | one after the other. The later one waits without a limit; after 5 s it warns once with T9 | the same | 09 |
| W6 | two generations of a remote model | side by side | side by side | 09 |
| W11 | a handle of a student's own without `in_process`; with `in_process = False` | as W5; as W6 | the same | 09 |
| W12 | a generation is still running after its `arun()` was cancelled | an interrupt ends the wait of the next call | cancelling ends the wait of the next call; the others of that model go on waiting | 09 |
| W13 | seam methods of one run | in the order of the loop steps, never two at once, all on the caller | in that order, never two at once, possibly each on another thread | 03, 08 |
| W14 | one seam object shared by two runs at once | may be called by both at once: its own state is the student's to protect | the same | 12 |
| W7 | `sqlite3` connection of the notebook's main thread in a synchronous Tool | works; *P* | `ToolErrorObservation` with `ProgrammingError`; *P*, named in the pages | 03, 08 |
| W8 | `input()` in a synchronous Tool, in a kernel | works; *P* | works; not run, not promised | 03 |
| W9 | a context variable set by the caller before | seen by all code of the run; *P* | seen | 07 |
| W10 | a context variable set by a Tool | not seen by the caller afterwards (0.7.3: seen) | not seen | 07 |

### 3.3 Ending a run early

| # | What happens | While | Expected | AC |
|---|---|---|---|---|
| I1 | interrupt | synchronous code runs on the caller, SIGINT's handler is Python's own | `KeyboardInterrupt` from `run()`; the code stops where a `KeyboardInterrupt` can be raised, as in 0.7.3; *P* | 04 |
| I2 | interrupt | asynchronous code runs | it is cancelled, may clean up for 2 s, then `KeyboardInterrupt`; *P* | 04 |
| I3 | interrupt | asynchronous code ignores the cancel, or blocks its thread | `KeyboardInterrupt` after 2 s, or 2.2 s when the loop does not answer; the next `run()` works; *P* | 04, 06 |
| I4 | interrupt | another handler is installed (`asyncio.run`, uvicorn) | the run is cancelled, then that handler is called, once; it is installed again afterwards. Synchronous code that is running ends first; *P* | 04 |
| I5 | interrupt | a run nested in a synchronous Tool | both end; no step of either afterwards; *P* | 04 |
| I6 | interrupt | `run()` is not in the main thread | not this run's: as in 0.7.3 | 04 |
| I7 | interrupt | a Tool catches `BaseException` | the run goes on, as in 0.7.3; *P* | 04 |
| I8 | interrupt, then the script ends | | the process ends without waiting for a Tool; *P* | 04 |
| I9 | the task of `arun` is cancelled | asynchronous code | it is cancelled; `CancelledError` | 08 |
| I10 | the task of `arun` is cancelled | synchronous code | `CancelledError` at once; the code goes on to its end, its result is dropped, no further step (named in the pages) | 08 |
| I11 | asynchronous code raises `CancelledError` | `run()` | T2, with the original as `__cause__`; *P* | 05 |
| I12 | the same | `arun()` | `CancelledError` as it is | 05 |
| I13 | `sys.exit()` in a Tool, `def` or `async def` | `run()` | `SystemExit` from `run()`; the next `run()` works; *P* | 06 |
| I14 | `sys.exit()` in a task that a Tool started itself | `run()` | the run goes on, the next `run()` works; *P* | 06 |
| I15 | a Tool never returns | `run()` | `run()` waits, as in 0.7.3; an interrupt ends it (I1) | 04 |
| I16 | a Tool never returns | `arun()`, several at once | the others are not held up; its thread stays until the process ends, and does not keep the process alive | 08 |
| I17 | the model raises | both | the same exception object from `run()` as from the model, as in 0.7.3 | 07 |

### 3.4 `async def` Tools and hooks

| # | Input | Expected | AC |
|---|---|---|---|
| A1 | `@tool` on `async def`; `async def run` in a class; a callable object that returns an awaitable | the awaited value becomes the result; the schema is that of the parameters | 10 |
| A2 | `async def` `pre_hook`, `post_hook`; each of the four mixtures with a `def` or `async def` Tool | the same contract as `def` | 10 |
| A3 | an exception in one | the same observation as from `def` | 10 |
| A4 | `@debug` on an `async def` Tool | the line `result=` holds the awaited value; one line for a raised error | 10 |
| A5 | the Tool called directly, `my_tool(x)` | a coroutine, as for any `async def`; the page says so | 10 |
| A6 | `cantus serve`, `POST /tools/{name}` | the awaited value; errors as for `def` | 11 |
| A7 | `expose_as_langchain_tool`, `expose_as_dspy_tool`, `expose_as_hf_tool`, `export_as_mcp_server`, `McpServer` | T8 when the Tool's function or `run` is `async def` | 11 |
| A8 | a generator or async generator as result | the object itself, as in 0.7.3 | 10 |

### 3.5 Prompt assembly and delivery

| # | Input | Expected | AC |
|---|---|---|---|
| M1 | no `prompt_assembler` | `DefaultPromptAssembler`; messages as in section 4 | 12, 14 |
| M2 | own class, `def` or `async def` | called once for each model call, with the current state, the agent's Registry and Soul | 12 |
| M3 | subclass of `DefaultPromptAssembler` that calls `super().assemble(context)` | works | 12 |
| M4 | returns no list, an empty list, or an item that is no `Message` | T6, out of `run()`; the model is not called | 12 |
| M5 | raises | the exception, out of `run()`, like one of the model | 12 |
| M6 | an object without `assemble`, a class instead of an instance | `TypeError` when the agent is made or the attribute is set | 12 |
| M7 | `soul=` together with an own assembler | the Soul is in `context.soul`; nothing else puts it into the prompt | 12 |
| M8 | `dataclasses.replace(agent, tools=[...])` | keeps the assembler | 12 |
| D1 | the model has `generate_messages` | receives the list with roles | 13 |
| D2 | the model has `generate` only | receives the contents, joined with one empty line, roles dropped | 13 |
| D3 | a subclass overrides `generate` below the class that defines `generate_messages`, or `generate` is set on the instance | `generate` is used, so nothing is skipped | 13 |
| D4 | `ChatModelAsHandle(chat, system="x")` | its system text is the first message, then those of the assembler | 13 |
| D5 | a `Mock`, or a proxy that forwards by `__getattr__` | `generate` is used: the method is looked up on the type | 13 |
| D6 | the answer was cut off at the output limit | the warning of 0.7.3 also from `generate_messages` | 13 |

### 3.5a Reading a reply

What stands in front of the object may only be, in this order: white space, one block `<think>...</think>`, white space, the start of a code fence (three backticks, with or without `json`), white space.

| # | The reply | Expected | AC |
|---|---|---|---|
| P1 | one JSON object | as in 0.7.3 | 22 |
| P2 | an object, then anything: a closing fence, an end marker, one `}` too many, a second object | the first object counts, the rest is ignored | 22 |
| P3 | a thinking block or a fence in front | the object behind it counts | 22 |
| P4 | other text in front of an object | not accepted: `json_syntax`, as in 0.7.3. A reply that quotes an object from a Tool's result does not become a call | 22 |
| P5 | a thinking block that is not closed | not accepted, likewise | 22 |
| P6 | an object that is not complete; a list, a number, a string, no text at all | the observation and text of 0.7.3 | 22 |
| P7 | an object with neither key, an unknown Tool, an empty answer, `final_answer` beside `tool_name` | as in 0.7.3 | 22 |
| P8 | an object that Python's JSON reader refuses with another error (nested too deeply, a number of thousands of digits) | `json_syntax` (0.7.3: the error left `run()`) | 22 |
| P9 | the same replies through `cantus.grammar.tool_call.parse_tool_call` | the same objects count; what does not is a `GrammarError` as in 0.7.3 | 22 |

### 3.6 Dispatch

| # | Input | Expected | AC |
|---|---|---|---|
| V1 | a parameter annotated with a Pydantic model, a list or dict of them, an `Optional` of one | the body receives instances | 15 |
| V2 | plain types, defaults, enums, `Any`, no annotation | the same values as in 0.7.3 | 15 |
| V3 | `pre_hook` | receives the validated values by name | 15 |
| V4 | `pre_hook` returns a dict | it replaces the arguments and is validated; the body receives instances | 15 |
| V5 | that dict lacks a required argument, or holds a wrong type | `ToolArgumentsErrorObservation`; counted (0.7.3: the body was called) | 15, 18 |
| V6 | that dict has a name the Tool does not have | the name is dropped, as in the first validation (0.7.3: `TypeError` in the body) | 15 |
| V7 | `pre_hook` returns no dict | passed as the only positional argument, not validated: as in 0.7.3 | 15 |
| V8 | a Tool imported from another framework | its own `validate_args`; dicts stay dicts | 15 |
| V9 | first validation fails | `ToolArgumentsErrorObservation`, message as in 0.7.3; an `isinstance` test for `ToolErrorObservation` still holds | 15 |
| O1 | `async def _dispatch_tool` in a subclass, with `super()` | called for each Tool call | 16 |
| O2 | `def _dispatch_tool` in a subclass or a mixin | T5 when the class is defined | 16 |
| O3 | `step` overridden, `def` or `async def`, in a subclass or a mixin | T3 when the class is defined | 17 |
| O4 | `_build_prompt` defined, likewise | T4 when the class is defined | 17 |
| O5 | `_dispatch_skill` defined | refused as in 0.7.3, message with the new form | 16 |
| O6 | `run`, `arun`, `_parse_action` overridden | used as in 0.7.3; `run()` calls the subclass's `arun` | 16 |
| O7 | a method set on the instance or on the class afterwards | not noticed (known limit, as in 0.7.3; the guide names it) | 17 |

### 3.7 `max_retries`

| # | Sequence for a Tool `a` | Expected | AC |
|---|---|---|---|
| N1 | `max_retries=3`, four counted failures, other steps between them or not | after the fourth `MaxRetriesObservation(tool_name="a", failures=4, ...)` is appended and the run ends | 18 |
| N2 | `max_retries=0`, one counted failure | ends after the first | 18 |
| N3 | failures of `a`, a success of `a`, failures of `a` | the count starts again at the success | 18 |
| N4 | failures of `a` and `b` in turn | counted apart | 18 |
| N5 | the body or a hook raises; an unknown Tool; a reply that does not parse; an empty final answer | not counted, and the count of `a` stays | 18 |
| N6 | the limit and `max_iterations` are reached in the same turn | only `MaxRetriesObservation` | 18 |
| N7 | an overridden `_dispatch_tool` returns a counted observation | counted | 18 |
| N8 | `max_retries=-1` | T7 before the model is called | 18 |

### 3.8 Packaging and pages

| # | Item | Expected | AC |
|---|---|---|---|
| K1 | `requires-python`, classifiers, tools' target versions, CI, install pages | 3.12 is the minimum; 3.10 and 3.11 are named nowhere as supported | 19 |
| K2 | `pip install` on 3.11 | `pip` takes 0.7.3 | 19 |
| K3 | extra `runtime` | without `outlines` | 19 |
| K4 | extra `outlines` | `outlines>=1.0`; not in `all`; `cantus` imports it nowhere | 19 |
| K5 | each line of the spec's table of breaking changes | in the CHANGELOG and the guide | 20 |
| K6 | each page in the spec's list | changed, with its mirror | 20 |

## 4. The default messages

From the wording `turns_remind` of `reports/prompt-trial/`. `DefaultPromptAssembler` shows the run as a conversation:

| # | From | Role | Content |
|---|---|---|---|
| 1 | Soul, rule, Tools | `system` | the Soul's text and an empty line, if there is a Soul; then the rule below; an empty line; `Tools:`; one line of JSON per Tool, its `spec_for_llm()`, in the order of the Registry, or `none` |
| 2 | the query | `user` | the query as it is |
| 3 | `CallToolAction` | `assistant` | `{"thought": ..., "action": {"tool_name": ..., "args": {...}}}` as JSON, not ASCII-escaped, what JSON does not know as text |
| 4 | `FinalAnswerAction` | `assistant` | `{"thought": ..., "action": {"final_answer": ...}}`, likewise |
| 5 | `ToolObservation` | `user` | `Result of <tool>: <repr of the result>` |
| 6 | `ToolErrorObservation` and its subclass | `user` | `Error from <tool>: <message>` |
| 7 | `ValidationErrorObservation` | `user` | `Your last reply was not accepted. <feedback>` when `validator_name` is `action_parse` or `non_empty_final_answer`; else `The check <validator_name> failed: <feedback>` |
| 8 | any other event | `user` | its `repr` |

A message of the rows 5 to 8 ends with a line of its own, `Reply with one JSON object.` Messages that follow each other with the same role become one, with an empty line between them: some chat templates demand that the roles alternate.
The rule stands behind the Soul, so that it has the last word when the Soul's own output format says something else. The rule, exactly:

```text
Always reply with exactly one JSON object and nothing else.
To use a tool, reply like this:
{"thought": "I need the tool.", "action": {"tool_name": "NAME", "args": {"ARGUMENT": "VALUE"}}}
To answer the user, reply like this:
{"thought": "I know the answer.", "action": {"final_answer": "TEXT"}}
Use a tool only when one fits the question. After a tool result, reply with final_answer.
```
