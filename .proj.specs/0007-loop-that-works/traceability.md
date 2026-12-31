# Traceability: the loop that works

The single source of truth of this epic. `spec.en.md` is derived from it; every row reaches an acceptance criterion (AC). Where the two disagree, fix this file first.
*P* marks what was run on the prototype (`reports/prototype/`, Python 3.12, 3.13 and 3.14, macOS). "0.7.3" is the behaviour of `main` at `6293b0a5`; "as in 0.7.3" is always checked by the same test on 0.7.3.

## 1. Terms

| Term | Meaning here |
|---|---|
| **The check** | the method `allow_tool` of an agent |
| **Dispatch** | `Agent._dispatch_tool`: look up, validate, `pre_hook`, the check, run the Tool, `post_hook` |
| **Counted failure** | an observation from dispatch that is a `ToolArgumentsErrorObservation` or a `ValidationErrorObservation` |
| **Success** | an observation from dispatch that is a `ToolObservation` |
| **Line break** | `\n`, `\r`, `\r\n`, and U+000B, U+000C, U+001C to U+001E, U+0085, U+2028, U+2029: what `str.splitlines` splits at |
| **On one line** | every line break is shown as the two characters `\n` |

## 2. Interface shapes

New names can be imported from `cantus`.

| Where | Shape | New? |
|---|---|---|
| `Agent(model, tools=None, *, soul=None, prompt_assembler=None, registry=None)` | `None`, also when assigned later, means a `DefaultPromptAssembler()`. The fourth dataclass field, left out of `==` and `repr` | one field |
| `Agent.allow_tool(self, tool_name: str, args: dict[str, Any]) -> bool` | the default returns `True`; meant to be overridden, with `def` | new |
| `Agent.run`, `Agent.step`, `Agent._dispatch_tool` | signatures of 0.7.3 | |
| `Agent._build_prompt` | removed | |
| `PromptAssembler` (`Protocol`), `DefaultPromptAssembler` | `assemble(context: PromptContext) -> list[Message]` | new |
| `PromptContext` | frozen dataclass: `state: AgentState`, `tools: Registry`, `soul: Soul \| None` | new |
| `generate_messages(messages: list[Message], **kwargs) -> str` | optional on a model handle; `ChatModelAsHandle` has it | new |
| `MaxRetriesObservation(tool_name: str, failures: int, message: str)` | an `Observation`; `message` is the text of the last counted failure | new |
| `ToolArgumentsErrorObservation(ToolErrorObservation)` | no field of its own | new |
| `Tool.validate_args(args) -> dict` | values are the attributes of the validated model, not a dump | values differ |
| `MLXChatModel(model_id, *, max_tokens=1024, **kwargs)` | also through `load_chat_model("mlx/...", max_tokens=...)` | one keyword |

### 2.1 Texts

`<guide>` is `https://github.com/schola-cantorum/cantus/blob/v0.8.0/docs/migrations/MIGRATION_v0.7.3_to_v0.8.0.md`. `<type>` is the name of a type.

| Id | Raised as | Text |
|---|---|---|
| T1 | `TypeError` | `<Class>.allow_tool() must return True or False, got <type>. Did you forget "return"?` `<Class>` is the class whose method gave the answer |
| T2 | `TypeError` | `<Class>.allow_tool has to be a plain method: "def allow_tool(self, tool_name, args)"` |
| T3 | `TypeError` | `<Mixin>.allow_tool would never be asked, because <Mixin> stands behind the agent class. Write class <Class>(<Mixin>, ...) with <Mixin> first` |
| T4 | `TypeError` | `<Class>.allow_tool() must not change args. To change what a Tool receives, use a pre_hook` |
| T5 | `TypeError` | `<Class> defines _build_prompt, which cantus 0.8.0 no longer calls, so your version would be skipped silently. Write a class with "def assemble(self, context)" that returns a list of Message, and pass it as prompt_assembler=. See <guide>` |
| T6 | `TypeError` | `<assembler class>.assemble() must return a non-empty list of Message, got <type\|an empty list\|a list with a <type>\|a Message with role <repr> and content of type <type>>` |
| T7 | `ValueError` | `max_retries must be a whole number, 0 or more, got <repr>` |
| T8 | `TypeError`, inside an observation | `<the Tool '<name>'\|the pre_hook\|the post_hook> is "async def", which cantus does not run yet. Write it with "def".` |
| T9 | `ValueError` | `max_tokens must be a whole number, 1 or more, got <repr>` |
| T10 | `UserWarning` | the text of 0.7.3 for a cut-off answer, and behind it ` With MLX you can raise the limit: load_chat_model("mlx/...", max_tokens=...).` |

## 3. Matrix

### 3.1 The check before each Tool

| # | Case | Expected | AC |
|---|---|---|---|
| C1 | the check returns `True` | the Tool runs, and **receives the very objects that the check was given** (`is`); *P* | 01 |
| C2 | returns `False` | `ToolErrorObservation(message="not allowed")`; Tool and `post_hook` do not run; it is no counted failure and no success; *P* | 01 |
| C3 | returns anything else: `None`, `1`, `"n"`, `""`, a coroutine, another awaitable | T1 out of `run()`; the Tool does not run; *P* | 01 |
| C4 | raises: any exception, `KeyboardInterrupt` and `SystemExit` included; does not take `(tool_name, args)`; calls `self.run()` without an end | that exception out of `run()`, the same object; the Tool does not run; *P* | 01 |
| C5 | in a class that the agent's class consists of, `allow_tool` is an `async def`, or no function (a `staticmethod`, `classmethod`, `property`, `partial`, a value) | T2 when the class is defined; *P* | 02 |
| C6 | a class that defines `allow_tool` stands behind `Agent` in the class line, with or without an own `allow_tool` in front | T3 when the class is defined; *P* | 02 |
| C7 | a check calls `super().allow_tool(...)`, whose answer is one of C3, an `async def` behind a `def` decorator included | T1, naming the class above; nothing lets it count as yes; *P* | 01 |
| C8 | what `args` holds | a `dict` with every argument that the Tool will receive, by the name of the parameter: after `pre_hook`, defaults included. A `pre_hook` that leaves out a default: the Tool's default. One that returns no `dict`: that value under the name of the first parameter. `**kwargs`: each name for itself. No parameter: `{}`. An imported Tool: what the model sent; *P* | 01 |
| C9 | unknown Tool, failed validation, `pre_hook` raises, arguments that do not fit the Tool's parameters | the check is not asked; the observation is a `ToolErrorObservation`; *P* | 01 |
| C10 | the check sets, adds or deletes a key of `args` | T4 out of `run()`; the Tool does not run; *P* | 01 |
| C11 | the check changes the inside of an argument | the Tool receives the changed object, because it is the same one; *P* | 01 |
| C12 | an argument that came from the model | nobody else holds it: neither the stream nor another call; *P* | 01 |
| C13 | the check is asked by code that is not dispatch | never. So not for: `cantus serve`, Tools exported to MCP or another framework, `cantus.workflows`, a Tool called directly or by another Tool, an override of `_dispatch_tool` that does not call `super()`. An agent inside a Tool asks its own check | 03 |
| C14 | *lets through:* another thread changes an object that a `pre_hook` put into the arguments, while the check waits | the Tool receives the changed object; *P* | 03 |
| C15 | *lets through:* the check reads an iterator (a parameter annotated `Iterable[...]`) | the Tool receives what is left of it; *P* | 03 |
| C16 | *lets through:* the check calls an `async def` of its own and forgets `await`: `if not self.ask(...): return False` | the coroutine counts as yes, the Tool runs; Python warns "never awaited"; *P* | 03 |
| C17 | *lets through:* of two mixins in front of `Agent` the first does not call `super()` | only the first is asked; *P* | 03 |
| C18 | *lets through:* `allow_tool` is set on the class or the object after the definition, or a class in between has an `__init_subclass__` that does not call `super()` | C1 to C4 hold for what is called; C5 to C7 are not checked; *P* | 03 |
| C19 | *lets through:* what runs before the check: Pydantic validators and the `pre_hook` of the Tool | they have run when the answer is no | 03 |

### 3.2 Reading a reply

In front of the object only this may stand, in this order: white space, one block from `<think>` to the first `</think>`, white space, three backticks with or without `json`, white space. Behind it only white space and the characters `}` and `]`, then three backticks, then white space. White space is what `str.isspace` says. Decided by the user on 2026-12-31 (`reports/user-questions.md`); the end marker of a model never reaches this rule, because the model stops there (L3).

| # | The reply | Expected | AC |
|---|---|---|---|
| P1 | one JSON object | as in 0.7.3; *P* | 04 |
| P2 | an object with only the above in front and behind | the object counts (0.7.3: `json_syntax`); *P* | 04 |
| P3 | other text in front or behind; a second object; a second `<think>` or `</think>` outside the object; a block that is not closed; only `</think>`; `<thinking>`, `<THINK>`; a fence in front of the block; `` ```JSON ``; an end marker as text; something behind the closing fence | `json_syntax`, with the text of 0.7.3; *P* | 04 |
| P4 | *lets through:* a student asks "show me the JSON on that page", and the model answers with the page's object in a code fence | a call, as for any reply that holds nothing but one object with P2 around it, whoever wrote the object. 0.7.3 took it only without the fence; *P* | 04, 14 |
| P5 | the thinking quotes the page's `</think>` and object, and the reply ends there | a call; *P*. When more text follows: `json_syntax`; *P* | 04 |
| P6 | the page's object inside closed thinking, then the model's own object | the model's own counts; *P* | 04 |
| P7 | an object that is not complete; a list, a number, a string, no text | the observation and text of 0.7.3; *P* | 04 |
| P8 | neither key, unknown Tool, empty answer, `final_answer` beside `tool_name`, the legacy key | as in 0.7.3 | 04 |
| P9 | a reply that is no `str`; a number of thousands of digits; nesting that Python's reader refuses | `json_syntax`, `detail: expected JSON object, got <type>` (0.7.3: the error left `run()`, or `bytes` were read); *P* | 04 |
| P10 | P1 to P9 through `cantus.grammar.tool_call.parse_tool_call` | the same objects count; everything else is a `GrammarError`; *P* | 04 |
| P11 | an object with 200,000 characters of white space or brackets behind it, and then a letter | refused within 1 s; *P* | 04 |

### 3.3 The prompt: assembler and delivery

| # | Input | Expected | AC |
|---|---|---|---|
| M1 | no `prompt_assembler`; `None`; a `@dataclass` subclass that does not call `Agent.__init__` | `DefaultPromptAssembler`; messages as in section 4; *P* | 05 |
| M2 | an own class | called once for each model call, with the current state, the agent's Registry and Soul | 05 |
| M3 | a subclass of `DefaultPromptAssembler` that calls `super().assemble(context)` | works; *P* | 05 |
| M4 | returns no `list` (a coroutine from an `async def` too), an empty list, an item that is no `Message`, a `Message` whose `content` is no `str` or whose role is none of the four | T6 out of `run()`; the model is not called; *P* | 05 |
| M5 | raises | the same exception out of `run()` | 05 |
| M6 | an object without a callable `assemble`; a class instead of an object | `TypeError` that names `prompt_assembler`, when the agent is made or the attribute is set; *P* | 05 |
| M7 | `soul=` together with an own assembler | the Soul is in `context.soul`; nothing else puts it into the prompt | 05 |
| M8 | `dataclasses.replace(agent, soul=...)`, `replace(agent, prompt_assembler=...)`, `copy.deepcopy(agent)` | keeps, or replaces, the assembler; *P* | 05 |
| M9 | `_build_prompt` defined in a subclass or a mixin; called | T5 when the class is defined; `AttributeError`; *P* | 05 |
| D1 | the model has `generate_messages` | receives the list with roles, after D6; *P* | 06 |
| D2 | the model has `generate` only | receives the contents, joined with one empty line, roles dropped | 06 |
| D3 | a class further down in the model's class line overrides `generate`, or `generate` is set on the object | `generate` is used, so nothing is skipped; *P* | 06 |
| D4 | `ChatModelAsHandle(chat, system="x")` | one `system` message in front: `x`, an empty line, the assembler's first message if that is a `system` message; else `x` alone. Other `system` messages stay where they are; *P* | 06 |
| D5 | a `Mock`, or a proxy that forwards by `__getattr__` | `generate` is used: the method is looked up on the type; *P* | 06 |
| D6 | neighbouring messages with the same role, from any assembler | become one, with an empty line between them, unless one has `tool_calls` or the role `tool`; the assembler's objects are not changed | 06 |
| D7 | the answer was cut off at the output limit | T10, from `generate` and from `generate_messages`; *P* but for the added sentence | 06, 09 |

### 3.4 Arguments and results

| # | Input | Expected | AC |
|---|---|---|---|
| V1 | a parameter annotated with a Pydantic model or a dataclass, alone, in a `Union`, `Optional`, list, tuple, set or dict; the default of such a parameter | the Tool receives instances (0.7.3: dicts); *P* | 07 |
| V2 | `str`, `int`, `float`, `bool`, enums, `Literal`, `Any`, no annotation, containers of these | the values of 0.7.3; *P* | 07 |
| V3 | a type that Pydantic writes differently than it reads, such as `Base64Str` | the value that was read, `"hi"` for `"aGk="` (0.7.3: encoded again); *P* | 07 |
| V4 | parameters that are called `copy`, `json` or `schema` | their values; *P* | 07 |
| V5 | `pre_hook` | receives the validated values by name | 07 |
| V6 | `pre_hook` returns a `dict` | it replaces the arguments and is **not** validated, as in 0.7.3; *P* | 07 |
| V7 | that `dict` lacks a required argument or has an unknown name; the Tool takes `**kwargs` | `ToolErrorObservation`, `TypeError: ...`, not counted, as in 0.7.3 but for the words; with `**kwargs` the name goes there; *P* | 07 |
| V8 | `pre_hook` returns no `dict` | passed as the only positional argument, as in 0.7.3; *P* | 07 |
| V9 | a Tool with a `validate_args` of its own, an imported one included | that method decides; dicts of an imported Tool stay dicts; *P* | 07 |
| V10 | validation fails | `ToolArgumentsErrorObservation` with the message of 0.7.3; `isinstance(x, ToolErrorObservation)` holds, and the legacy keyword works | 07 |
| V11 | a hook, the check or a Tool changes its arguments in place | the arguments in the stream stay as the model sent them (0.7.3: not so for imported Tools); *P* | 07 |
| V12 | arguments nested 600 deep | V10 with `RecursionError` (0.7.3: the Tool ran); 300 deep: the Tool runs; *P* | 07 |
| A1 | the Tool, its `pre_hook` or its `post_hook` is an `async def` | `ToolErrorObservation` with T8, a hook's with `pre_hook ` or `post_hook ` in front. Nothing of it has run, and after an `async def` `pre_hook` the Tool does not run (0.7.3: a coroutine counted as success); *P* | 08 |
| A2 | an `async def` Tool that the student's own code calls and awaits | as in 0.7.3; *P* | 08 |

### 3.5 `max_retries`

The count belongs to one run and one Tool name.

| # | Sequence for a Tool `a` | Expected | AC |
|---|---|---|---|
| N1 | `max_retries=3`, four counted failures, other steps between them or not | after the fourth `MaxRetriesObservation(tool_name="a", failures=4, ...)` is appended and the run ends; *P* | 08 |
| N2 | `max_retries=0`, one counted failure | ends after the first; *P* | 08 |
| N3 | failures of `a`, a success of `a`, failures of `a` | the count starts again at the success; *P* | 08 |
| N4 | failures of `a` and `b` in turn; two runs of one agent | counted apart; *P* | 08 |
| N5 | the Tool or a hook raises; C2; an unknown Tool; a reply that does not parse; an empty final answer | not counted, and the count of `a` stays; *P* | 08 |
| N6 | the limit and `max_iterations` are reached in the same turn | only `MaxRetriesObservation`; *P* | 08 |
| N7 | an overridden `_dispatch_tool` returns a counted observation | counted | 08 |
| N8 | `max_retries` is negative, `None`, a `bool`, a `float`, a `str` | T7 before the model is called (0.7.3: accepted, or a late error); *P* | 08 |

### 3.6 `MLXChatModel`

Run with `mlx-lm` 0.32.2, the tokenizer of Qwen3 and a scripted model (`reports/prototype/mlxcheck.py`).

| # | Case | Expected | AC |
|---|---|---|---|
| L1 | a reply uses up the limit | `stop_reason` is `max_tokens` (0.7.3: `end_turn`), so the agent warns with T10; *P* | 09 |
| L2 | the limit | 1,024 new tokens (0.7.3: 256); `max_tokens=` when the model is made; `max_tokens=` in a call of `chat` or `stream` wins; *P* | 09 |
| L3 | the model says the token that its chat template puts behind an assistant's text, and its own list of end tokens lacks it | the reply ends there, in `chat` and `stream`, without the token (0.7.3: the model goes on); *P* | 09 |
| L4 | the template raises, puts nothing behind the text, changes the text, or puts an ordinary token such as a line break there | the list of the model stays as it is; *P* | 09 |
| L5 | the reply ends with the last token that is allowed, the end token behind it | `end_turn`; *P* | 09 |
| L6 | `max_tokens=` of the constructor is 0, negative, `None`, a `bool`, a `float`, a `str` | T9 | 09 |
| L7 | a call with `verbose=` | `TypeError` from `mlx-lm` (0.7.3: it printed) | 09 |

### 3.7 As in 0.7.3, because no other thread exists

Each with a control that shows that the test would notice a change. S1 to S5 are *P* and the same on 0.7.3 (`reports/prototype/surface.py`), S6 is *P* for the override.

| # | What | Expected | Control | AC |
|---|---|---|---|---|
| S1 | Ctrl-C in a script while a Tool runs | `KeyboardInterrupt` out of `run()` within 1 s, no step of the Tool after it, the next `run()` works | the same script without a signal runs to its end | 10 |
| S2 | the stop button of a Jupyter kernel while a Tool runs | as S1 | the same cell without it runs to its end | 10 |
| S3 | a `sqlite3` connection of another cell, in a Tool, a hook, the check and an assembler | works | the same Tool called from another thread: `ProgrammingError` | 10 |
| S4 | `input()` in a Tool and in the check, in a kernel | the question appears; the answer decides | answer `n`: the Tool does not run. An agent without a check: no question | 10 |
| S5 | a `def _dispatch_tool` in a subclass, with and without `super()` | used for every Tool call | the same agent without it: the Tool runs | 10 |
| S6 | `step` overridden; `step(state)` called | used by `run()`; the result of 0.7.3's kinds | the same agent without it | 10 |
| S7 | an agent in a Tool of an agent; `run()` from two threads | the results of 0.7.3 | | 10 |

### 3.8 Packaging, pages, records

| # | Item | Expected | AC |
|---|---|---|---|
| K1 | `requires-python`, classifiers, ruff's and mypy's versions, the jobs of CI, `AGENTS.md`, the install pages and the two READMEs | 3.12 is the minimum, 3.13 stays recommended (ADR-0019). History stays | 11 |
| K2 | `pip install` on 3.11 from an index with the wheels of 0.7.3 and 0.8.0 | `pip` takes 0.7.3 | 11 |
| K3 | extras `runtime` and `all` | without `outlines` | 11 |
| K4 | extra `outlines` | `outlines>=1.0`; `cantus/` imports it nowhere; the dependency audit covers it | 11 |
| K5 | the version on `main` | `0.8.0.dev0` from the first merge of this epic on | 11 |
| K6 | each line of the spec's table of breaking changes, each new name of section 2 | in the CHANGELOG and the guide | 12 |
| K7 | each page in the spec's list | says what the list names, with its mirror; code that is new on a page runs in CI | 12 |
| K8 | the Charter's two sentences on Gemma and Colab | marked as deferred, through `/grill-with-docs` | 12 |

## 4. The default messages

The wording was tried with two small models (`reports/trial-2026-12-31/`; in the first trial it won against seven others, epic 0003, `reports/prompt-trial/`). The prototype builds the same prompts as the trial, letter by letter, in all 119 of its turns (`reports/prototype/results-carry.txt`).

| # | From | Role | Content |
|---|---|---|---|
| 1 | Soul, rule, Tools | `system` | `soul.to_system_prompt()` and an empty line, if there is a Soul; then the rule below; an empty line; `Tools:`; one line per Tool in the order of `registry.spec_for_llm()["tool"]`, or `none` |
| 2 | the query | `user` | the query as it is |
| 3 | `CallToolAction` | `assistant` | `{"thought": ..., "action": {"tool_name": ..., "args": {...}}}` |
| 4 | `FinalAnswerAction` | `assistant` | `{"thought": ..., "action": {"final_answer": ...}}` |
| 5 | `ToolObservation` | `user` | `Result of <tool>: <repr of the result>` |
| 6 | `ToolErrorObservation` and its subclass | `user` | `Error from <tool>: <repr of the message>` |
| 7 | `ValidationErrorObservation` | `user` | `Your last reply was not accepted. <feedback>` when `validator_name` is `action_parse` or `non_empty_final_answer`; else `The check <validator_name> failed: <repr of the feedback>` |
| 8 | any other event | `user` | its `repr` |

JSON is always `json.dumps(..., ensure_ascii=False, default=str)`. Each JSON text and each `repr` stands on one line, so that nothing in a Tool's text or name opens a new one; the feedback of row 7 keeps its three lines, and its preview of the reply stands on one. A message of the rows 5 to 8 ends with a line of its own, `Reply with one JSON object.`

The rule, exactly:

```text
Always reply with exactly one JSON object and nothing else.
To use a tool, reply like this:
{"thought": "I need the tool.", "action": {"tool_name": "NAME", "args": {"ARGUMENT": "VALUE"}}}
To answer the user, reply like this:
{"thought": "I know the answer.", "action": {"final_answer": "TEXT"}}
Use a tool only when one fits the question. When the results are enough, reply with final_answer; if not, use the next tool.
```

**Fixed stream.** `query="Where is Dune?"`, no Soul, one Tool `find_book(title: str)` with the description `書架查詢`, events `CallToolAction(thought="t", tool_name="find_book", args={"title": "Dune"})`, `ToolErrorObservation(tool_name="find_book", message="a\nb")`. The messages after D6 are

1. `system`: the rule, an empty line, `Tools:`, `{"name": "find_book", "description": "書架查詢", "args_schema": {"properties": {"title": {"title": "Title", "type": "string"}}, "required": ["title"], "title": "FindBookArgs", "type": "object"}}`
2. `user`: `Where is Dune?`
3. `assistant`: `{"thought": "t", "action": {"tool_name": "find_book", "args": {"title": "Dune"}}}`
4. `user`: `Error from find_book: 'a\nb'`, a line break, `Reply with one JSON object.`

Fixtures written by hand from the table hold the same query with a Soul, without Tools, with each other kind of event, with an argument, a reply and a feedback that hold U+2028 and U+0085, and with a result whose `repr` has four lines.
