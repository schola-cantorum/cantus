# Traceability: the loop that works

The single source of truth of this epic. `spec.en.md` is derived from it; every row reaches an acceptance criterion (AC). Where the two disagree, fix this file first.
*P* marks what was run on the prototype (`reports/prototype/`, Python 3.12, 3.13 and 3.14, macOS); a text of section 2.1 may have differed in its words. "0.7.3" is the behaviour of `main` at `6293b0a5`. "As in 0.7.3" is checked by a script without new names that runs on both and prints the same; the ticket keeps both outputs.

## 1. Terms

| Term | Meaning here |
|---|---|
| **The check** | the method `allow_tool` of an agent |
| **Dispatch** | `Agent._dispatch_tool`: look up, refuse `async def` (A1), validate, `pre_hook`, the check, run the Tool, `post_hook`. In `CONTEXT.md` these are several loop steps |
| **Plain data** | the arguments as 0.7.3 hands them to hooks: `model_dump()` of the validated arguments, so a dict for a `Book`, the encoded text for a `Base64Str` |
| **Object** | the attribute of the validated model: a `Book` for `book: Book` |
| **Counted failure** | an observation from dispatch that is a `ToolArgumentsErrorObservation` or a `ValidationErrorObservation` |
| **Success** | an observation from dispatch that is a `ToolObservation` |
| **Line break** | `\n`, `\r`, `\r\n`, and U+000B, U+000C, U+001C to U+001E, U+0085, U+2028, U+2029: what `str.splitlines` splits at |
| **On one line** | every line break is shown as the two characters `\n`, and half of a surrogate pair as its escape, `\ud83d` |
| `<Class>`, `<type>` in a text | `__name__` |

## 2. Interface shapes

New names can be imported from `cantus`.

| Where | Shape | New? |
|---|---|---|
| `Agent(model, tools=None, *, soul=None, prompt_assembler=None, registry=None)` | `None`, also when assigned later, means a `DefaultPromptAssembler()`. The fourth dataclass field, left out of `==` and `repr` | one field |
| `Agent.allow_tool(self, tool_name: str, args: dict[str, Any]) -> bool` | the default returns `True`; meant to be overridden, with `def` | new |
| `Agent.run`, `Agent.step`, `Agent._dispatch_tool` | signatures of 0.7.3 | |
| `Agent._build_prompt` | raises T5b when it is called | |
| `PromptAssembler` (`Protocol`), `DefaultPromptAssembler` | `assemble(context: PromptContext) -> list[Message]` | new |
| `PromptContext` | frozen dataclass: `state: AgentState`, `tools: Registry`, `soul: Soul \| None` | new |
| `generate_messages(messages: list[Message], **kwargs) -> str` | optional on a model handle; `ChatModelAsHandle` has it | new |
| `MaxRetriesObservation(tool_name: str, failures: int, message: str)` | an `Observation`; `message` is the text of the last counted failure | new |
| `ToolArgumentsErrorObservation(ToolErrorObservation)` | no field of its own | new |
| `Tool.validate_args(args) -> dict` | as in 0.7.3, plain data. A Tool that defines its own receives what that returns | |
| `MLXChatModel(model_id, *, max_tokens=1024, **kwargs)` | also through `load_chat_model("mlx/...", max_tokens=...)` | one keyword |

### 2.1 Texts

The rows are checked for the whole text. `<guide>` is `https://github.com/schola-cantorum/cantus/blob/v0.8.0/docs/migrations/MIGRATION_v0.7.3_to_v0.8.0.md`. `<type>` is the name of a type.

| Id | Raised as | Text |
|---|---|---|
| T1 | `TypeError` | `<Class>.allow_tool() must return True or False, got <type>. Did you forget "return"?` `<Class>` is the class whose method gave the answer; for one that was set on an object, the agent's class |
| T2 | `TypeError` | `<Class>.allow_tool has to be a plain method: "def allow_tool(self, tool_name, args)"` |
| T3 | `TypeError` | `<Mixin>.allow_tool would never be asked, because <Mixin> stands behind the agent class. Write class <Class>(<Mixin>, ...) with <Mixin> first` |
| T4 | `TypeError` | `<Class>.allow_tool() must not change args. To change what a Tool receives, use a pre_hook` |
| T5 | `TypeError` | `<Class> replaces _build_prompt, which cantus 0.8.0 no longer calls, so your version would be skipped silently. Write a class with "def assemble(self, context)" that returns a list of Message, and pass it as prompt_assembler=. See <guide>` |
| T5b | `TypeError` | `cantus 0.8.0 has no _build_prompt. To see the prompt, call agent.prompt_assembler.assemble(PromptContext(state, agent.registry, agent.soul)). See <guide>` |
| T6 | `TypeError` | `<assembler class>.assemble() must return a non-empty list of Message, got <type\|an empty list\|a list with a <type>\|a Message whose content is no str\|a Message whose role is not system, user, assistant or tool>` |
| T7 | `ValueError` | `max_retries must be a whole number, 0 or more, got <repr>` |
| T8 | `TypeError`, inside an observation | `<the Tool '<name>'\|the pre_hook of '<name>'\|the post_hook of '<name>'> <is "async def"\|returned a coroutine>, which cantus does not run yet. Write it with "def".` |
| T9 | `ValueError` | `max_tokens must be a whole number, 1 or more, got <repr>` |
| T10 | `UserWarning` | the text of 0.7.3 for a cut-off answer, and behind it ` With MLX you can raise the limit: load_chat_model("mlx/...", max_tokens=...).` |
| T11 | `TypeError` | `<Class> defines prompt_assembler. Pass the assembler to the agent instead: Agent(model, prompt_assembler=...)` |
| T12 | `TypeError` | `<model class>.<generate\|generate_messages>() must return a str, got <type>` |

## 3. Matrix

### 3.1 The check before each Tool

| # | Case | Expected | AC |
|---|---|---|---|
| C1 | the check returns `True` | the Tool runs, and **receives the very objects that the check was given** (`is`, tried with fresh lists and instances); *P* | 01, 14 |
| C2 | returns `False` | `ToolErrorObservation(message="not allowed")`; Tool and `post_hook` do not run; it is no counted failure and no success. A model that repeats the call is asked about again, until `max_iterations`; *P* | 01, 14 |
| C3 | returns anything else: `None`, `1`, `"n"`, `""`, a coroutine, another awaitable | T1 out of `run()`; the Tool does not run; *P* | 01 |
| C4 | raises: any exception, `KeyboardInterrupt` and `SystemExit` included; does not take `(tool_name, args)`; calls `self.run()` without an end | that exception out of `run()`, the same object; the Tool does not run; *P* | 01 |
| C5 | in a class that the agent's class consists of, `allow_tool` is an `async def`, or no function (a `staticmethod`, `classmethod`, `property`, `partial`, a value) | T2 when the class is defined; *P* | 02 |
| C6 | a class that defines `allow_tool` stands behind `Agent` in the class line, with or without an own `allow_tool` in front | T3 when the class is defined, also where C5 would hold; *P* | 02 |
| C7 | a check calls `super().allow_tool(...)`, whose answer is one of C3, an `async def` behind a `def` decorator included | T1, naming the class above; nothing lets it count as yes; *P*. For this the method of a mixin is wrapped in place, so it answers with T1 outside an agent too | 01 |
| C8 | what `args` holds | a `dict` with every argument that the Tool will receive, by the name of the parameter, as objects: after `pre_hook`, defaults included. One that a `pre_hook` left out: what a call without it would give. A `pre_hook` that returns no `dict`: that value under the name of the first parameter. `**kwargs`: each name for itself. No parameter: `{}`. With `@debug` the same. An imported Tool, or one with its own `validate_args`: what that method returned, so without defaults of the function; *P* | 01 |
| C9 | the Tool is not in the Registry, validation fails, `pre_hook` raises, A1 | the check is not asked; *P* but for the first. Arguments that the Tool then refuses, because a `pre_hook` left out a required one or added an unknown one, are shown to it; the Tool does not run | 01 |
| C10 | the check gives a key of `args` another object, adds or deletes one | T4 out of `run()`, whether it answers `True` or `False`; T1 when it answers neither; the Tool does not run; *P* | 01 |
| C11 | the check changes the inside of an argument | the Tool receives the changed object, because it is the same one; *P* | 01 |
| C12 | an argument that came from the model | the check and the Tool hold it, and nobody else but what ran on it before (C19): not the stream, not another call. Imported Tools: the stream shares it, as in 0.7.3; *P* | 01 |
| C13 | the check is asked by code that is not dispatch | never. Tried: `cantus serve`; `expose_as_langchain_tool`, `expose_as_dspy_tool`, `expose_as_hf_tool` and the MCP export with a stand-in for the SDK (the export is broken with the real one, ADR-0016); each class of `cantus.workflows` that calls a Tool; a direct call; a Tool that calls a Tool; an override of `_dispatch_tool` without `super()` | 03 |
| C14 | *lets through:* another thread changes an object that the student's own code shares, by a `pre_hook`, a default value or a validator, while the check waits | the Tool receives the changed object; *P* | 03 |
| C15 | *lets through:* a parameter annotated `Iterable[...]` | the check sees an iterator, not the values. What it reads, the Tool does not get; an element that is wrong raises in the check (C4); *P* but for the last | 03 |
| C16 | *lets through:* the check calls an `async def` of its own and forgets `await`: `if not self.ask(...): return False` | the coroutine counts as yes, the Tool runs; Python warns "never awaited"; *P* | 03 |
| C17 | *lets through:* of two mixins in front of `Agent` the first does not call `super()` | only the first is asked; *P* | 03 |
| C18 | *lets through:* `allow_tool` is set on the class or the object after the definition, or a class in between has an `__init_subclass__` that does not call `super()` | C1 to C4 hold for what is called; C5 to C7 are not checked. `dataclasses.replace` makes an agent without a check that was set on the object; *P* | 03 |
| C19 | *lets through:* what runs before the check: Pydantic validators and the `pre_hook` of the Tool | they have run when the answer is no, and may have kept an object | 03 |
| C20 | *lets through:* a method with another name, `allow_tools` | an ordinary method, never asked; *P* | 03 |
| C21 | *lets through:* the check prints its arguments: `SecretStr`, a field with `repr=False`, an iterator | the text hides what is in them, and the student says yes to it; *P* | 03 |
| C22 | an agent in a Tool asks its own check, and that raises | the exception leaves the inner `run()` and becomes the `ToolErrorObservation` of the outer Tool, text included, so the outer model reads it | 03 |

### 3.2 Reading a reply

In front of the object only this may stand, in this order: white space, one block from `<think>` to the first `</think>`, white space, three backticks with or without `json`, white space. Behind it only white space and the characters `}` and `]`, then three backticks, then white space. White space is what `str.isspace` says. Decided by the user on 2026-12-31 (`reports/user-questions.md`); an end marker as text is refused here. `MLXChatModel` ends the reply at the marker instead of handing it on (L3), which is what "the model's end marker" of the committee's N+ comes to; the trial used this form.

| # | The reply | Expected | AC |
|---|---|---|---|
| P1 | one JSON object | as in 0.7.3; *P* | 04, 13 |
| P2 | an object with only the above in front and behind | the object counts (0.7.3: `json_syntax`); *P* | 04, 13 |
| P3 | other text in front or behind; a second object; a second `<think>` or `</think>` outside the object; a block that is not closed; only `</think>`; `<thinking>`, `<THINK>`; a fence in front of the block; `` ```JSON ``; an end marker as text; something behind the closing fence | `json_syntax`, with the text of 0.7.3; *P* | 04 |
| P4 | *lets through:* a student asks "show me the JSON on that page", and the model answers with the page's object in a code fence | a call, as for any reply that holds nothing but one object with P2 around it, whoever wrote the object. 0.7.3 took it only without the fence; *P* | 04, 14 |
| P5 | the thinking quotes the page's `</think>` and object, and the reply ends there, by itself or at the end token (L3) | a call; *P*. When more text follows: `json_syntax`; *P* | 04 |
| P6 | the page's object inside closed thinking, then the model's own object | the model's own counts; *P* | 04 |
| P7 | an object that is not complete; a list, a number, a string, no text | the observation and text of 0.7.3; *P* | 04 |
| P8 | neither key, unknown Tool, empty answer, `final_answer` beside `tool_name`, the legacy key | as in 0.7.3 | 04 |
| P9 | a number of more than 4,300 digits; 200,000 opening brackets; each also inside a fence | `json_syntax`, `detail: expected JSON object, got <type of the error>` (0.7.3: the error left `run()`); *P* | 04 |
| P10 | P1 to P7 and P9 through `cantus.grammar.tool_call.parse_tool_call` | the same object is taken out of the same wrapping, or `GrammarError`; *P*. What is inside the object each of the two judges as in 0.7.3, where they differ | 04 |
| P11 | an object with 200,000 characters of white space or brackets behind it, and then a letter; 50,000 times `<think>` | refused within 1 s, on Linux and macOS, on each Python that CI tests; *P* on macOS | 04 |
| P12 | the preview of the reply in the feedback | on one line (0.7.3: only `\n` was shown so); *P* | 04 |

### 3.3 The prompt: assembler and delivery

| # | Input | Expected | AC |
|---|---|---|---|
| M1 | no `prompt_assembler`; `None`; a `@dataclass` subclass that does not call `Agent.__init__` | `DefaultPromptAssembler`; messages as in section 4; *P* | 05, 13 |
| M2 | an own class | called once for each model call, with the current state, the agent's Registry and Soul | 05 |
| M3 | a subclass of `DefaultPromptAssembler` that calls `super().assemble(context)` | works; *P* | 05 |
| M4 | returns no `list` (a coroutine from an `async def` too), an empty list, an item that is no `Message`, a `Message` whose `content` is no `str` or whose role is none of the four | T6 out of `run()`; the model is not called; *P* | 05 |
| M5 | raises | the same exception out of `run()` | 05 |
| M6 | an object without a callable `assemble`; a class instead of an object; `prompt_assembler` defined in the body of a subclass or a mixin | `TypeError` that names `prompt_assembler`, when the agent is made or the attribute is set; T11 when the class is defined; *P* | 05 |
| M7 | `soul=` together with an own assembler | the Soul is in `context.soul`; nothing else puts it into the prompt | 05 |
| M8 | `dataclasses.replace(agent, soul=...)`, `replace(agent, prompt_assembler=...)`, `copy.deepcopy(agent)`; a subclass with its own `__init__` | keeps, or replaces, the assembler; `replace` hands `prompt_assembler` to that `__init__`; *P* but for the last | 05 |
| M9 | `_build_prompt` defined in a subclass or a mixin | T5 when the class is defined; *P* | 05 |
| M10 | `_build_prompt` set later on the object, the class or `Agent` | T5 at the next `step()` or `run()`, before the model is called; *P* | 05 |
| M11 | `_build_prompt` called, by a copied `step` too | T5b; *P* | 05 |
| D1 | the model has `generate_messages` | receives the list with roles, after D6; *P* | 06 |
| D2 | the model has `generate` only | receives the contents, joined with one empty line, roles dropped | 06 |
| D3 | `generate` was changed and `generate_messages` was not: a class further down overrides it, it is set on the object, or it is replaced on `ChatModelAsHandle` itself, by `mock.patch.object` too | `generate` is used, so nothing is skipped; *P*. A handle of the student's own that has both in one class: `generate_messages` | 06 |
| D4 | `ChatModelAsHandle(chat, system=...)` | `"x"`: one `system` message in front, `x`, an empty line, the assembler's first message if that is a `system` message; else `x` alone. Other `system` messages stay where they are; *P*. `None` or `""`: nothing is added | 06 |
| D5 | a `Mock`, or a proxy that forwards by `__getattr__` | `generate` is used: the method is looked up on the type; *P* | 06 |
| D6 | neighbouring messages with the same role, from any assembler | become one, with an empty line between them, unless one has `tool_calls` or the role `tool`; the assembler's objects are not changed | 06 |
| D7 | the answer was cut off at the output limit | T10, from `generate` and from `generate_messages`; *P* but for the added sentence | 06, 09 |
| D8 | the handle returns no `str`: `None`, `bytes`, a coroutine | T12 out of `run()`; a coroutine is closed (0.7.3: another `TypeError`; `bytes` were read); *P* | 06 |
| D9 | `generate(prompt)` called directly | as in 0.7.3; further keywords go to the chat model | 06 |

### 3.4 Arguments and results

**The Tool and the check receive objects. Hooks go on receiving plain data,** so that an old guard in a `pre_hook` or `post_hook` still sees what it was written for. With objects in hooks, six of eight usual ways to write such a guard let the call through without a word (`review/round-1-reports/axis-4-red-team.md`, F1).

| # | Input | Expected | AC |
|---|---|---|---|
| V1 | a parameter annotated with a Pydantic model or a dataclass, alone, in a `Union`, `Optional`, list, tuple, set or dict; the default of such a parameter | the Tool receives objects (0.7.3: dicts); *P* | 07 |
| V2 | `str`, `int`, `float`, `bool`, enums, `Literal`, `Any`, no annotation, containers of these; parameters called `copy`, `json`, `schema` | the values of 0.7.3; *P* | 07 |
| V3 | a type that Pydantic writes differently than it reads, such as `Base64Str` | the Tool receives the value that was read, `"hi"` for `"aGk="` (0.7.3: encoded again); *P* | 07 |
| V4 | what a `pre_hook` receives | plain data, exactly as in 0.7.3; the eight guards of the red team stop the call; *P* | 07 |
| V5 | a `pre_hook` returns a `dict` | it replaces the arguments. A value that is unchanged, compared with what the hook was given before it ran: the object. A changed one, in place too: read like one from the model, so a dict becomes a `Book`; when reading changes nothing, the hook's own object goes on, the same one; *P* | 07 |
| V6 | a changed value does not fit the parameter | `ToolArgumentsErrorObservation`, `args validation failed after pre_hook: <type>: <text>`, counted (0.7.3: the Tool received it); *P* | 07, 08 |
| V7 | that `dict` lacks a required argument or has an unknown name; the Tool takes `**kwargs` | `ToolErrorObservation` with Python's own `TypeError`, not counted, as in 0.7.3; with `**kwargs` the name goes there; *P* | 07 |
| V8 | a `pre_hook` returns no `dict` | passed as the only positional argument, not validated, as in 0.7.3; *P*. The other parameters that have a default are passed by name, so one that is positional only fails | 07 |
| V9 | a Tool with a `validate_args` of its own, an imported one, an object in the Registry that is no `Tool` | as in 0.7.3 in all points: no objects, nothing is read again; *P* | 07 |
| V10 | validation fails | `ToolArgumentsErrorObservation` with the message of 0.7.3; `isinstance(x, ToolErrorObservation)` holds, and the legacy keyword works | 07 |
| V11 | a hook, the check or a Tool changes its arguments in place | the arguments in the stream stay as the model sent them, but for V9; *P* | 07 |
| V12 | a live object that a hook, or an override of `step` or `_dispatch_tool`, puts into the arguments: a connection, an object or list that the Tool fills | the Tool receives that very object. A `dict` or `list` in the arguments of an action is copied, as in 0.7.3; *P* | 07 |
| V13 | a Tool returns an object that it received | `post_hook`, the stream and the model get it as plain data, as in 0.7.3; *P*. *Lets through:* one inside something else (`[book]`, `book.author`, an f-string) stays an object, or its text | 07 |
| V14 | the same Tool over HTTP, through an export, in `cantus.workflows`, called directly | receives what the caller sends, so dicts over HTTP, as in 0.7.3. `book = Book.model_validate(book)` as the first line serves both; *P* for a direct call | 07 |
| V15 | *lets through:* a guard inside the Tool that was written for a dict: `if book in BANNED`, `book == {...}`, `isinstance(book, dict) and ...`, a search in `str(book)`, `"path" in book`, `hasattr(book, "get")` | does not stop the call any more, and says nothing. `book["path"]` and `book.values()` raise. The first line `book = Book.model_validate(book).model_dump()` makes all eight stop it, on 0.7.3 too; *P* | 07 |
| V16 | arguments nested 300 deep | the Tool runs, as in 0.7.3; *P*. Far deeper ones are a failed validation | 07 |
| A1 | the Tool, its `pre_hook` or its `post_hook` is an `async def`, with `yield` or without, also under `@validator` or `@analyzer` | `ToolErrorObservation`, `TypeError: ` and T8, before validation, hooks and check: nothing has run (0.7.3: a coroutine counted as success); *P* | 08 |
| A2 | one that cannot be recognised before, such as a `def` that returns a coroutine | T8 with "returned a coroutine", after it ran; after a `pre_hook` the Tool does not run; *P* | 08 |
| A3 | an `async def` Tool that the student's own code calls and awaits | as in 0.7.3; *P* | 08 |
| E1 | `GET /introspection/workflows/{run_id}` and the TUI, for a stream with the two new observations | `type` is the new name, and the summary begins with it: `ToolArgumentsErrorObservation tool='x'`, `MaxRetriesObservation tool='x' failures=4`; no message | 08 |

### 3.5 `max_retries`

The count belongs to one run and one Tool name.

| # | Sequence for a Tool `a` | Expected | AC |
|---|---|---|---|
| N1 | `max_retries=3`, four counted failures of either kind, other steps between them or not | after the fourth `MaxRetriesObservation(tool_name="a", failures=4, ...)` is appended and the run ends; `message` is the message or the feedback of the fourth; *P* | 08 |
| N1b | the validator behind `a` says `Result.failure` four times, each time for other, correct arguments | the same: the Tool ran four times (0.7.3: until `max_iterations`); *P* | 08 |
| N2 | `max_retries=0`, one counted failure | ends after the first; *P* | 08 |
| N3 | failures of `a`, a success of `a`, failures of `a` | the count starts again at the success; *P* | 08 |
| N4 | failures of `a` and `b` in turn; two runs of one agent | counted apart; *P* for the first | 08 |
| N5 | the Tool or a hook raises; C2; an unknown Tool; a reply that does not parse; an empty final answer | not counted, and the count of `a` stays; *P* for the reply | 08 |
| N6 | the limit and `max_iterations` are reached in the same turn | only `MaxRetriesObservation`; *P* | 08 |
| N7 | an overridden `_dispatch_tool` returns a counted observation, a `ValidationErrorObservation` of its own for "no" included | counted; *P* | 08 |
| N8 | `max_retries` is negative, `None`, a `bool`, a `float`, a `str` | T7 before the model is called (0.7.3: accepted, or a late error); *P* | 08 |

### 3.6 `MLXChatModel`

Run with `mlx-lm` 0.32.2, the tokenizer of Qwen3 and a scripted model (`reports/prototype/mlxcheck.py`).

| # | Case | Expected | AC |
|---|---|---|---|
| L1 | a reply uses up the limit | `stop_reason` of `chat` is `max_tokens` (0.7.3: `end_turn`), so the agent warns with T10; *P*. `stream` gives text only and no sign, as with every provider | 09, 13 |
| L2 | the limit | 1,024 new tokens (0.7.3: 256), counted as `mlx-lm` counts `generation_tokens`; `max_tokens=` when the model is made; `max_tokens=` in a call of `chat` or `stream` wins and goes to `mlx-lm` as it is; *P* | 09, 13 |
| L3 | the model says the token that its chat template puts behind an assistant's text, that token is one of the tokenizer's added ones, and the model's own list of end tokens lacks it | the reply ends there, in `chat` and `stream`, without the token (0.7.3: the model goes on); *P* | 09 |
| L4 | the template raises, puts nothing behind the text, changes the text, or puts an ordinary token such as a line break there | the list of the model stays as it is; *P* | 09 |
| L5 | the end token is itself the last token that the limit allows; the text fills the limit and the end token would be the next | `end_turn`; *P*. `max_tokens`, with the warning although nothing is missing | 09 |
| L6 | `max_tokens=` of the constructor is 0, negative, `None`, a `bool`, a `float`, a `str` | T9 | 09 |
| L7 | a call with `verbose=` | `TypeError` from `mlx-lm` (0.7.3: it printed) | 09 |

### 3.7 As in 0.7.3, because no other thread exists

Each with a control that shows that the test would notice a change. All are *P* on 0.7.3 and on the prototype with the same result, but for what 0.7.3 lacks: there no check is asked, and there is no assembler (`reports/prototype/surface.py`).

| # | What | Expected | Control | AC |
|---|---|---|---|---|
| S1 | Ctrl-C in a script while a Tool runs | `KeyboardInterrupt` out of `run()` within 1 s, no step of the Tool after it, the next `run()` works | the same script without a signal runs to its end | 10 |
| S2 | the stop button of a Jupyter kernel while a Tool runs | as S1 | the same cell without it runs to its end | 10 |
| S3 | a `sqlite3` connection of another cell, in a Tool, a hook, the check and an assembler | works | the same Tool called from another thread: `ProgrammingError` | 10 |
| S4 | `input()` in a Tool and in the check, in a kernel | the question appears; the answer decides | answer `n`: the Tool does not run. An agent without a check: no question | 10 |
| S5 | a `def _dispatch_tool` in a subclass, with and without `super()` | used for every Tool call; its question appears, and with the answer `n` its own observation is in the stream | the same agent without it: no question, the Tool runs | 10 |
| S6 | `step` overridden; `_parse_action` overridden; `step(state)` called | the override is used once for each turn of `run()`; `step` returns an `Action` or an `Observation` | the same agent without it: the list that the override writes to stays empty | 10 |
| S7 | an agent in a Tool of an agent; `run()` from two threads | the inner result; each Tool runs on the thread of its own `run()` | the names of the threads differ | 10 |

### 3.8 Packaging, pages, records

| # | Item | Expected | AC |
|---|---|---|---|
| K1 | `requires-python`, classifiers, mypy's version, the jobs of CI and the tests that name them, `AGENTS.md`, `llms.txt`, the notebooks' metadata, `README.md`, `README.zhTW.md`, `docs/quickstart-desktop.md`, and in `docs/site/` `quickstart.md`, `quickstart-agent.md`, `quickstart-desktop.md`, `quickstart-providers.md`, `tui.md` | 3.12 is the minimum, 3.13 stays recommended (ADR-0019). 3.14 is not declared; the README's sentence on 3.14 follows one `pip install` of `runtime` without `outlines`. History stays | 11 |
| K2 | `pip install cantus-agent` from a local index with the wheels of 0.7.3 and of this code, built as `0.8.0`, not as a `dev` version, which `pip` passes over | on 3.11 `pip` takes 0.7.3. **Control:** on 3.12 it takes 0.8.0 | 11 |
| K3 | extras `runtime` and `all` | without `outlines` | 11 |
| K4 | extra `outlines` | `outlines>=1.0`; `cantus/` imports it nowhere; the dependency audit covers it | 11 |
| K5 | the version on `main` | `0.8.0.dev0` from the first merge of this epic on | 11 |
| K6 | each line of the spec's table of breaking changes, each new name of section 2 | in the CHANGELOG and the guide | 12 |
| K7 | each page in the spec's list | says what the list names, with its mirror; code that is new on a page runs in CI | 12 |
| K8 | the Charter's two sentences on Gemma and Colab (`AGENTS.md`, "What it must do", 1 and 2) | say that Colab and 4-bit Gemma there are deferred, OQ-015; through `/grill-with-docs` | 12 |
| K9 | OQ-010, OQ-013, OQ-015, OQ-022; ADR-0015 | the first two say what this epic settled: hooks get plain data, a changed value is read again, the guard against `_dispatch_skill` stays with its text. OQ-015's leftover goes: the advice `max_iterations=12` in the docstring of `run`, and its test. ADR-0015 is accepted with the first seam, with its `## Enforcement` | 12 |

## 4. The default messages

The wording was tried with two small models (`reports/trial-2026-12-31/`; in the first trial it won against seven others, epic 0003, `reports/prompt-trial/`). The prototype builds the same prompts as the trial, letter by letter, in all 119 of its turns (`reports/prototype/results-carry.txt`). It had no Soul and no validator.

| # | From | Role | Content |
|---|---|---|---|
| 1 | Soul, rule, Tools | `system` | `soul.to_system_prompt()` and an empty line, if there is a Soul; then the rule below; an empty line; `Tools:`; one line per Tool in the order of `registry.spec_for_llm()["tool"]`, or `none` |
| 2 | the query | `user` | the query as it is |
| 3 | `CallToolAction` | `assistant` | `{"thought": ..., "action": {"tool_name": ..., "args": {...}}}` |
| 4 | `FinalAnswerAction` | `assistant` | `{"thought": ..., "action": {"final_answer": ...}}` |
| 5 | `ToolObservation` | `user` | `Result of <tool>: <repr of the result>`, the result as V13 hands it on |
| 6 | `ToolErrorObservation` and its subclass | `user` | `Error from <tool>: <repr of the message>` |
| 7 | `ValidationErrorObservation` | `user` | from the parser, which means that no `CallToolAction` stands directly before it, and named `action_parse` or `non_empty_final_answer`: `Your last reply was not accepted. <feedback>`. Else: `The validator <validator_name> rejected the result: <repr of the feedback>` |
| 8 | any other event | `user` | its `repr` |

JSON is always `json.dumps(..., ensure_ascii=False, default=str)`. Each JSON text, each `repr`, and each `<tool>` and `<validator_name>` stands on one line, so that nothing in a Tool's text or name opens a new one; the parser's feedback keeps its three lines, and its preview of the reply stands on one. A message of the rows 5 to 8 ends with a line of its own, `Reply with one JSON object.`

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

The JSON of a Tool is what Pydantic writes; where an older Pydantic orders it differently, the test compares the parsed JSON.

Fixtures written by hand from the table hold the same query with a Soul, without Tools, with each other kind of event, with an argument, a reply, a feedback, a Tool's name and a validator's name that hold `\n`, U+2028 and U+0085, with half a surrogate pair in an argument, with a hook that is called `action_parse`, and with a result whose `repr` has four lines.
