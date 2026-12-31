# Spec: the loop that works

- Epic: `0007-loop-that-works`
- Status: draft for review round 1
- Source of truth for rows, shapes and texts: `traceability.md`
- Requirement and decisions: `requirement.md`
- Baseline: `main` `6293b0a5`, whose `cantus/` is that of 0.7.3; changes are described against 0.7.3
- Release: v0.8.0, published in a school holiday, through the gate of ADR-0013

## Problem Statement

A student's agent does not run with a local model. The prompt never says how to answer; a model that thinks first is refused; a reply that is cut off looks like a wrong one. With Qwen3 1.7B 0.7.3 ended 0 of 16 questions as wanted (`reports/trial-2026-12-31/`). The student cannot change the
prompt except through a private method. A Tool that asks for a `Book` receives a dict. `max_retries` is accepted and does nothing. There is no simple place for the question "may this Tool run?".

## Solution

The loop stays the synchronous one of 0.7.3. The default prompt states the answer format, and thinking or a code fence around the answer no longer counts as an error. The prompt is put together by a part that a student can replace. Tools receive the objects that their annotations name. `max_retries` ends a run that repeats
the same mistake. A student writes one method, `allow_tool`, and is asked before each Tool.

## User Stories

1. As a student with a local model, I want the agent to answer without my writing a format instruction, so that my first agent runs.
2. As a student, I want to be asked before a Tool deletes or sends something, for all Tools in one place.
3. As a student who learns how agents work, I want to replace the way the prompt is put together with a class of my own.
4. As a student, I want a Tool with a parameter `book: Book` to receive a `Book`.
5. As a student whose model keeps sending wrong arguments, I want the run to end and say so.
6. As a student whose model's answer was cut off, I want to be told, and to be able to raise the limit.
7. As a student with a notebook for 0.7, I want Ctrl-C, `input()`, my `sqlite3` connection and my own `_dispatch_tool` to work as before, and an error with the new way of writing it wherever my code would be skipped.

## Examples

```python
class Careful(Agent):
    def allow_tool(self, tool_name, args):
        return input(f"Run {tool_name} with {args}? (y/n) ") == "y"

agent = Careful(model, tools=[find_book, delete_file])
agent.run("...")            # asks before each Tool; anything but y: the model reads "not allowed"
```

```python
class Pirate(DefaultPromptAssembler):
    def assemble(self, context):
        return [Message("system", "Talk like a pirate."), *super().assemble(context)]

agent = Agent(model, tools=[shelf], prompt_assembler=Pirate())
```

## The check

What the pages say about `allow_tool`, and what the user is asked to confirm in place of the sentence that was false:

> `allow_tool` is asked before each Tool that the agent runs. The Tool runs only if it returns `True`, and it receives exactly the objects that `allow_tool` was shown. A value that came from the model is held by nobody else. Only code of your own can still change an object in between: `allow_tool` itself, or another thread
> that shares an object which your `pre_hook` put in.

Why the very objects and not a copy: a copy closes the case of the other thread, but a Tool that is to fill a list from its `pre_hook` would fill the copy, without a word, and a connection cannot be copied at all (`reports/README.md`). A check that sets a key of `args` in order to change what the Tool receives gets an error, because it
would be without effect.

**What it does not cover.** The rule: it is asked by `Agent._dispatch_tool` and by nothing else.

1. Tools that something else runs: `cantus serve` over HTTP, an MCP server, another framework, `cantus.workflows`, your own code, another Tool, an override of `_dispatch_tool` without `super()`. An agent inside a Tool asks its own `allow_tool`.
2. What runs before it: Pydantic validators and the `pre_hook` of that Tool.
3. An answer that your own code gives wrongly: an `async def` helper without `await` counts as yes in an `if`; of two mixins that do not call `super()` only the first is asked.
4. A parameter annotated `Iterable[...]`: what the check reads from it, the Tool no longer gets. Write `list[...]`.
5. 0.7.3 and older: they never ask the method, and say nothing.

It works unchanged when epic `0003-async-core` comes: that epic adds `async def` as a second way to write it, and the permission seam of ADR-0015 can call it as its default.

## Trust boundaries and secrets

| Boundary | What this epic does there |
|---|---|
| The student's Tools, hooks, checks, assemblers → cantus | Same process, same trust, same thread as in 0.7.3 |
| The model's reply → Tools | Arguments are validated against the Tool's annotations, as in 0.7.3; what a `pre_hook` returns is not, as in 0.7.3. **More replies become calls than before:** every reply that holds nothing but one object, with closed thinking, a code fence or stray brackets around it, whoever wrote the object. A student asks "show me the JSON on that page", the model answers with the page's object in a fence, and the Tool runs (P4, P5). 0.7.3 took it only without the fence. Reading a reply is no check of permission; the pages say so and send Tools that write, send, delete or pay to `allow_tool` |
| Results and errors of Tools, imported ones included → the prompt | Not trusted, not filtered, as in 0.7.3. They enter as messages of the role `user`; each stands on one line |
| Names, descriptions and schemas of Tools, imported ones included → the prompt | Not trusted, not filtered, as in 0.7.3. New: they stand in the `system` message, where a model may give them more weight. The adapters' page says so |
| HTTP clients, MCP servers | Not touched: no validation, no hooks and no `allow_tool` over HTTP |

No secret is handled. An exception of the check leaves `run()` and does not reach the model, so its text is not sent to a provider. No text of this epic holds an argument, a prompt or a key, except where 0.7.3 already does.

## Implementation Decisions

- **No thread, no event loop.** `run()` calls everything on the thread it was called on.
- **`allow_tool` sits in `Agent._dispatch_tool`,** after the `pre_hook` and directly before the Tool: between the answer and the Tool no other code of cantus or of the student runs on that thread.
- **An answer is judged where it is given.** When a class is defined, each `allow_tool` in its class line is wrapped, so that `super().allow_tool(...)` too can only give `True` or `False`. A class behind `Agent` in the class line raises, because its check would never be asked.
- **A check that fails ends the run.** Its exception leaves `run()`, as one from an overridden `_dispatch_tool` does today: the model cannot repair the student's check. *The user was asked about `False` and a forgotten `return` only.*
- **`step` and `_dispatch_tool` stay as they are,** and overrides go on working. Both change in 0.9.0 (epic 0003); the guide says so, and new code does not need them: `prompt_assembler` and `allow_tool` stay.
- **`_build_prompt` goes.** Overriding it is an error when the class is defined, or the override would be skipped without a word.
- **The agent asks for messages where it can.** `generate_messages` is looked up on the type, and a `generate` that was overridden later in the class line wins, so a student's own wrapper is never passed by. The agent uses the type `Message` of Tier 2; the sentences in the model modules that say it knows nothing of Tier 2 change.
- **What a `pre_hook` returns is not validated,** as in 0.7.3 (`requirement.md`, U3).
- **An `async def` Tool or hook is refused at dispatch,** not when it is defined, because the student's own code may await such a Tool today. 0.9.0 runs it.
- **A failed validation gets a class of its own,** a subclass of `ToolErrorObservation`, so that counting needs no reading of texts.
- **`MLXChatModel` ends a reply at the token that the model's chat template puts there,** if it is a special token, and cuts no text. An ordinary token must not count: with a template that puts a line break behind the text, each reply would end at its first line.
- **`_action_name` stays** in the grammar module and private (OQ-022).
- **Packaging:** ADR-0019 and rows K1 to K5.

## Acceptance Criteria

Each row that an AC names holds as written in `traceability.md`; the column "Criterion" adds only what a row leaves open. A row marked *lets through* has a test that shows it.

| AC | Criterion | Rows |
|---|---|---|
| 01 | "The very objects" and "the same object" are `is`. That a Tool did not run is told by a list it writes to | C1 to C4, C7 to C12 |
| 02 | No agent is made: the error comes from the `class` statement | C5, C6 |
| 03 | C13: one test for each way that is named, with a check that returns `False` and a Tool that runs all the same | C13 to C19 |
| 04 | P4 to P6 use one Tool that deletes, and the replies of `reports/prototype/checks.py`, case `reading` | P1 to P11 |
| 05 | The fixed stream and fixtures of section 4, character by character. T6 comes without a call of the model. `fields(Agent)` are `model`, `tools`, `soul`, `prompt_assembler`; two agents with the same model, Registry and Soul are equal | M1 to M9, section 4 |
| 06 | The list that reaches the chat model is compared as a whole | D1 to D7 |
| 07 | V1 is tested by `type(...) is` in the Tool | V1 to V12 |
| 08 | | A1, A2, N1 to N8 |
| 09 | With a scripted `mlx_lm` in the suite | L1 to L7, D7 |
| 10 | On the installed wheel, macOS, 3.12 and 3.13, and once more on 0.7.3: a script for S1, a Jupyter kernel driven by `jupyter_client` for S2 to S6, the suite for S7. The interrupt is sent 1 s after the Tool began. **Vacuous** when the control does not differ from the case, or when no signal was sent. The protocol was run on 0.7.3 and on the prototype on 2026-12-31 (`reports/prototype/surface.py`) | S1 to S7 |
| 11 | Read from the built wheel's metadata, by a search over the files that K1 names, where each hit for `3.10` or `3.11` that stays has a reason, and from CI: suite, install smoke on three systems and audit pass on 3.12 and 3.13, the suite on 3.14; 3.15 is run and may fail | K1 to K5 |
| 12 | For each line and name: found in both texts, with old and new code where code changes. For each page: a reviewer confirms the sentence that the list below asks for (kind P). K8: the two sentences carry the mark | K6 to K8 |
| 13 | **A real model.** The finished code as installed, `Agent.run` with its defaults, `MLXChatModel` as shipped, `mlx-community/Qwen3-1.7B-4bit` at `3b1b1768`, the 16 questions of `reports/trial-2026-12-31/trial.py`, judged by that script's test. At least 9 of questions 1 to 12 end as wanted. Questions 13 to 16, which need two Tools, are recorded beside the mark 2 and stop nothing (U6). **Control and vacuity:** 0.7.3, whole, on the same 16; void when more than 2 end as wanted. Full replies are kept | L1 to L3, M1, P2 |
| 14 | **Real surface** (ADR-0018), on the installed wheel: a script in which a scripted model repeats a page's object as in P4. Without `allow_tool` the Tool runs; with the `Careful` of the example and the answer `n` it does not, and the last event is the model's final answer. In a script with a terminal and in a Jupyter kernel. The record names commit, `cantus.__file__`, Python and system | C1, C2, P4 |

## Breaking changes

| # | 0.7.3 | 0.8.0 | What to do |
|---|---|---|---|
| B1 | Python 3.10, 3.11 | 3.12 or later | install a newer Python, or stay on 0.7.3 |
| B2 | a parameter `book: Book`, a dataclass or a container of them, and its default, receive dicts; `Base64Str` and the like the encoded text; `validate_args` returns these | instances, the value that was read | `book.title` for `book["title"]` |
| B3 | hooks receive dicts for such parameters | instances | the same. A hook that returns a `dict` for a `Book` now has to return a `Book` |
| B4 | `_build_prompt` can be overridden and called | removed; overriding it is an error | a class with `assemble`; to see the prompt, `agent.prompt_assembler.assemble(PromptContext(state, agent.registry, agent.soul))` |
| B5 | the prompt is one JSON text | messages with roles, other wording; a handle with only `generate` gets one text that is not JSON | a scripted model that reads the prompt has to look for other text |
| B6 | `max_retries` has no effect; any value is accepted | the fourth counted failure of one Tool without a success of it in between ends the run; a value that is no whole number from 0 on is an error | raise it, or handle `MaxRetriesObservation` as the last event |
| B7 | a failed validation is a `ToolErrorObservation` | a subclass of it | nothing for `isinstance`; `type(x) is` needs the new name |
| B8 | the extras `runtime` and `all` install `outlines` | the extra `outlines` does | install `cantus-agent[outlines]` |
| B9 | a Tool that returns the `Book` it received shows the model a dict | the instance's text | return a dict or text |
| B10 | a reply with thinking, a fence or stray brackets around its object is an error; `bytes` are read; a huge number leaves `run()` as an error | the object counts; `bytes` and the huge number are a wrong reply | nothing; a handle has to return `str` |
| B11 | `fields(Agent)` has three names | four; `dataclasses.replace` hands `prompt_assembler` to an own `__init__` | accept that keyword |
| B12 | an `async def` Tool or hook "succeeds" and never runs | an error that says so | write it with `def` |
| B13 | a method or value called `allow_tool` in a subclass means nothing | it is the check, or an error | rename it |
| B14 | `MLXChatModel` stops after 256 tokens without a word; `verbose=` prints | after 1,024, with a warning, and at the end of the turn; `verbose=` is an error | `max_tokens=256` for the old limit |
| B15 | arguments nested hundreds deep reach the Tool | a failed validation | nothing |

**What epic 0003 changes later, and what not.** `_dispatch_tool` and `step` change in 0.9.0. Everything new here stays: `def` checks, assemblers, hooks and Tools, instances, `max_retries`, the texts of the prompt.

## Pages that change

In `docs/site/`, each with its mirror in `zh-tw/`. A page says at least what stands behind it, and "from 0.8.0 on" with each new behaviour. Pages travel with the ticket that changes the behaviour.

| Page | Says |
|---|---|
| `core/agent.md` | the check: the paragraph and the five points of "The check"; what `max_retries` does; what a reply may hold, with the example "show me the JSON on that page" |
| a new page on the prompt assembler | M2, M7, D1 to D4, D6, the example `Pirate`, an assembler for models that refuse the role `system` |
| `protocols/tool.md`, `protocols/analyzer.md`, `protocols/validator.md`, `protocols/debug.md` | instances; V6 to V8; T8; what is counted; a Tool that writes, sends, deletes or pays needs `allow_tool` |
| `protocols/identity.md` | the assembler in place of `_build_prompt`; the Soul is the start of the `system` message |
| `protocols/adapters.md`, `protocols/workflows.md`, `protocols/serve.md` | C13; descriptions of imported Tools stand in the `system` message |
| `core/event-stream.md`, `cookbook/errors.md` | the two new observations; P2, P3 |
| `cookbook/patterns.md`, `overview.md`, `quickstart.md`, `quickstart-agent.md` | `max_retries`, `pre_hook` and dicts where they are named |
| `model-providers.md` | the limit of `MLXChatModel`; the format instruction is in the prompt; a small model often does not manage two Tools in a row (1 of 4 questions with Qwen3 1.7B); Python shows the warning of a cut-off answer once per session |
| `quickstart-desktop.md`, `quickstart-providers.md`, `tui.md` | Python 3.12 |

Further `README.md`, `README.zhTW.md`, `docs/quickstart-desktop.md`, `AGENTS.md` and the generated `docs/api/`. Every page that names Colab as a place to run cantus says that this version was not verified there. The channel pages stay (OQ-011).

## Testing Decisions

- Tests look at streams, exceptions and messages, not at private helpers. They call `Agent.run` and `step` and pass Tools, hooks, checks, assemblers and scripted models in.
- What runs on several Pythons is compared by a script, and the record holds its verdict.
- Prior art: `tests/test_agent_run.py`, `tests/test_agent_tools.py`, `tests/legacy/test_dispatch_override_guard.py`, `reports/prototype/`.

## Repairs of 0.7.3 while `main` is ahead

From the first merge of this epic on `main` needs Python 3.12 and holds breaking changes, and v0.8.0 waits for a holiday. A security repair of 0.7.3 therefore gets a branch `release/0.7.x`. It starts from the last commit of `main` before that merge, not from the tag `v0.7.3`: `cantus/` and `pyproject.toml` are the same in both, but only the
later one has the release workflow that T-0103 made safe. The repair is a ticket branch from there with a pull request against it; the workflows for tests, audit and hygiene run on every pull request, with the Python versions of that branch (*read*). Then version 0.7.4, the tag on that branch, the gate of ADR-0013 with the diff since `v0.7.3`,
and the same repair on `main` in a pull request of its own. Both merges and the release need the user, as always.

## Not verified by this epic

- Colab, and Gemma 4 with 4 bits there (OQ-015). ADR-0015's aim stays deferred.
- The default prompt with a model behind HTTP, or with any model but the two of the trials; Gemma 3 1B ended 3 of 12 runs as wanted under an earlier rule. A chat template that refuses the role `system` makes the model raise. A template that itself opens the thinking leaves a reply with only `</think>`, which is refused (P3).
- How often a model repeats a page's object in a shape that becomes a call.
- L3 with a model whose own list lacks the token (Gemma 3): run with Qwen's tokenizer only.
- S1 to S4 on Linux and Windows for the finished code. On 0.7.3 S1 was run there (epic 0003, `reports/ctrl-c-probe/`), and this epic changes nothing that a signal passes through.
- The Hugging Face loader's limit of 256 tokens, which stays and gives no warning.

## Out of Scope

`arun()`, running `async def` Tools, a background loop (epic `0003-async-core`); MCP adapters, validation and hooks over HTTP (epic `0004-async-surfaces`); a permission seam with rules or a record (ADR-0015); native tool calling (OQ-004); streaming; removal of the aliases of 0.7.
