# Spec: the loop that works

- Epic: `0007-loop-that-works`
- Status: stage 3 passed at `226d3ef3` with 0 P0 (`review/round-2.md`). What was changed after that round, above all the rule for hooks, was read by no reviewer of stage 3; one fresh agent attacked it (`review/attack.md`)
- Source of truth for rows, shapes and texts: `traceability.md`
- Requirement and decisions: `requirement.md`
- Baseline: `main` `6293b0a5`, whose `cantus/` is that of 0.7.3; changes are described against 0.7.3
- Release: v0.8.0, published in a school holiday, through the gate of ADR-0013

## Problem Statement

A student's agent does not run with a local model. The prompt never says how to answer; a model that thinks first is refused; a reply that is cut off looks like a wrong one. With Qwen3 1.7B 0.7.3 ended 0 of 16 questions as wanted (`reports/trial-2026-12-31/`). The student cannot change the
prompt except through a private method. A Tool that asks for a `Book` receives a dict. `max_retries` is accepted and does nothing. There is no simple place for the question "may this Tool run?".

## Solution

The loop stays the synchronous one of 0.7.3. The default prompt states the answer format, and thinking or a code fence around the answer no longer counts as an error. The prompt is put together by a part that a student can replace. Tools receive the objects that their annotations name; a Tool with a hook works as before. `max_retries` ends a run that repeats
the same mistake. A student writes one method, `allow_tool`, and is asked before each Tool.

## User Stories

1. As a student with a local model, I want the agent to answer without my writing a format instruction, so that my first agent runs.
2. As a student, I want to be asked before a Tool deletes or sends something, for all Tools in one place.
3. As a student who learns how agents work, I want to replace the way the prompt is put together with a class of my own.
4. As a student, I want a Tool with a parameter `book: Book` to receive a `Book`.
5. As a student whose model keeps sending wrong arguments, I want the run to end and say so.
6. As a student whose model's answer was cut off, I want to be told, and to be able to raise the limit.
7. As a student with a notebook for 0.7, I want Ctrl-C, `input()`, my `sqlite3` connection and my own `_dispatch_tool` to work as before, and an error with the new way of writing it wherever my code would be skipped. Two cases give no error: a guard for a dict inside a Tool without a hook (V11), and a guard for an object after a hook was added (V6).

## Examples

```python
if not hasattr(Agent, "allow_tool"):
    raise RuntimeError("allow_tool needs cantus-agent 0.8.0 or later")

class Careful(Agent):
    def allow_tool(self, tool_name, args):
        return input(f"Run {tool_name!r} with {args}? (y/n) ") == "y"

agent = Careful(model, tools=[find_book, delete_file])
agent.run("...")            # asks before each Tool; anything but y: the model reads "not allowed"
```

The first two lines belong to the example on every page, and so do its imports. 0.7.3 never asks `allow_tool` and says nothing, and `pip` gives 0.7.3 to a student with Python 3.10 or 3.11, so without them the file is deleted unasked (*run*, both). `!r` keeps a Tool's name on one line of the question.

```python
@tool
def shelf(book: Book) -> str:
    if isinstance(book, dict): book = Book.model_validate(book)      # over HTTP it is a dict
    return book.title
```

```python
class Pirate(DefaultPromptAssembler):
    def assemble(self, context):
        return [Message("system", "Talk like a pirate."), *super().assemble(context)]

agent = Agent(model, tools=[shelf], prompt_assembler=Pirate())
```

## The check

What the pages say about `allow_tool`, and what the user is asked to confirm in place of the sentence that was false:

> `allow_tool` is asked before each Tool that the agent runs. The Tool runs only if it returns `True`, and it receives exactly the objects that `allow_tool` was shown. cantus changes nothing in between. Only code of your own can still change one of them: `allow_tool` itself, or another thread that holds the same object.

Why the very objects and not a copy: a copy closes the case of the other thread, but a Tool that is to fill a list from its `pre_hook` would fill the copy, without a word, and a connection cannot be copied at all (`reports/README.md`). A check that sets a key of `args` in order to change what the Tool receives gets an error, because it would be without effect.

**What it does not cover.** The rule: it is asked by `Agent._dispatch_tool` and by nothing else.

1. Tools that something else runs: `cantus serve` over HTTP, an MCP server, another framework, `cantus.workflows`, your own code, another Tool, an override of `_dispatch_tool` without `super()`. An agent inside a Tool asks its own `allow_tool`.
2. What runs before it: Pydantic validators and the `pre_hook` of that Tool.
3. A default that the other side of an imported Tool uses: when the model leaves an argument out, `allow_tool` does not see it. Ask for it with `args.get("path") is None`.
4. A check that is not written as a method of the class: a method with a misspelt name is never asked; one that is set on an object is lost with `dataclasses.replace`; of two mixins that do not call `super()` only the first is asked; a base class whose `__init_subclass__` does not call `super()` switches off the errors for the wrong order.
5. A yes that your own code gives by mistake: an `async def` helper without `await` counts as yes in an `if`. For a Tool without a hook `args["book"]` is a `Book`, not a dict: a comparison with a dict is never true, and for a Tool with a hook it is the other way round; `TypeAdapter(Book).dump_python(args["book"], warnings=False)` gives a dict in both.
6. What you cannot see: `print(args)` hides a `SecretStr` and fields with `repr=False`, and shows an iterator instead of its values; a very long argument pushes the Tool's name off the screen, and one can end like the question itself. Annotate `list[...]`, not `Iterable[...]`; what the check reads from an iterator, the Tool no longer gets.
7. Asking again: after "not allowed" the model may ask for the same call until `max_iterations`. One `y` is enough.
8. 0.7.3 and older: they never ask the method, and say nothing.

An error in the check ends the run without an `AgentState`: what earlier Tools did has happened, and a second run does it again. The page says so.

It is meant to work unchanged under `run()` when epic `0003-async-core` comes, which adds `async def` as a second way to write it. That rests on the user's decision of 2026-12-31 that synchronous code goes on running on the thread that called `run()` (`reports/user-questions.md`); ADR-0016 on `main` still says otherwise. It is no seam in the sense of ADR-0015, which passes an object to `Agent(...)` and allows subclassing on top of that: it is one method, because that is what a student can write in the first week. The permission seam comes with its own epic, which has to say in which order the two are
asked; calling `allow_tool` from its default is the proposal.

## Trust boundaries and secrets

| Boundary | What this epic does there |
|---|---|
| The student's Tools, hooks, checks, assemblers → cantus | Same process, same trust, same thread as in 0.7.3. A Tool with a hook works as before; a guard for a dict inside a Tool without one stops working (V11) |
| The model's reply → Tools | Arguments are validated against the Tool's annotations, as in 0.7.3; what a `pre_hook` returns is not, as in 0.7.3. **More replies become calls than before:** every reply that holds nothing but one object, with closed thinking, a code fence or stray brackets around it, whoever wrote the object. A student asks "show me the JSON on that page", the model answers with the page's object in a fence, and the Tool runs (P4, P5). 0.7.3 took it only without the fence. Reading a reply is no check of permission; the pages say so and send Tools that write, send, delete or pay to `allow_tool` |
| Results and errors of Tools, imported ones included → the prompt | Not trusted, not filtered, as in 0.7.3. Each stands on one line, the name of the Tool too |
| Names, descriptions and schemas of Tools, imported ones included → the prompt | Not trusted, not filtered, as in 0.7.3. New: they stand in the `system` message, where a model may give them more weight. The adapters' page says so |
| HTTP clients, MCP servers | The endpoints do not change: no validation, no hooks and no `allow_tool`, and a Tool gets dicts there (V12). A stream that host code gives to the introspection shows the new event names (E1) |

No secret is handled. An exception of the check leaves `run()` and does not reach that agent's model; in an agent inside a Tool an ordinary exception reaches the outer agent's model as that Tool's error (C22). The texts of section 2.1 hold no argument, prompt or key; the message of a failed validation does, as in 0.7.3.

## Implementation Decisions

- **No thread, no event loop.** `run()` calls everything on the thread it was called on.
- **`allow_tool` sits in `Agent._dispatch_tool`,** after the `pre_hook` and directly before the Tool: between the answer and the Tool no other code of cantus or of the student runs on that thread.
- **An answer is judged where it is given.** When a class is defined, each `allow_tool` in its class line is wrapped, so that `super().allow_tool(...)` too can only give `True` or `False`. A class behind `Agent` in the class line raises, because its check would never be asked.
- **A check that fails ends the run.** Its exception leaves `run()`, as one from an overridden `_dispatch_tool` does today: the model cannot repair the student's check. *The user was asked about `False` and a forgotten `return` only (U7).*
- **A Tool with a hook works exactly as in 0.7.3; a Tool without one receives objects.** One rule instead of a translation between the two. Both ways to translate were tried, and each lost calls, values or a password without a word (`review/round-1.md`, `review/round-2.md`). What it costs: who adds a hook to a Tool gets dicts in it again; `book.title` then raises, but a guard for an object stops guarding without a word (V6). **Open: whether v0.8.0 gives objects at all** (`reports/objects-three-ways.md`). *Departs from the stage 1 of
2026-12-05, where hooks were to receive the validated values and the Tool objects in every case (U3).*
- **On the way to the Tool, live objects are not copied.** Only the dicts and lists of an action are, as the dump of 0.7.3 did.
- **`step`, `_parse_action` and `_dispatch_tool` stay as they are,** and overrides go on working. `step` and `_dispatch_tool` change in 0.9.0 (epic 0003): an override of `step` is then an error, one of `_dispatch_tool` has to be `async def`. The guide says so, and new code does not need them: `prompt_assembler` and `allow_tool` stay.
- **`_build_prompt` goes,** but its name stays with an error that names the new way, and a replacement that is set later is found when `step` runs.
- **The guard against `_dispatch_skill` stays** (OQ-013); its text sends a check to `allow_tool`, so that who comes from 0.6 does not write a method that changes again in 0.9.0.
- **The agent asks for messages where it can.** `generate_messages` is looked up on the type, and a `generate` that was overridden or replaced wins, so a student's own wrapper is not passed by (D3). The agent uses the type `Message` of Tier 2; the sentences in the model modules that say it knows nothing of Tier 2 change.
- **An `async def` Tool or hook is refused at dispatch, before anything of it runs,** not when it is defined, because the student's own code may await such a Tool today. 0.9.0 runs it.
- **A failed validation gets a class of its own,** a subclass of `ToolErrorObservation`, so that counting needs no reading of texts.
- **`MLXChatModel` ends a reply at the token that the model's chat template puts there,** if it is one of the tokenizer's added tokens, and cuts no text. An ordinary token must not count: with a template that puts a line break behind the text, each reply would end at its first line.
- **`_action_name` stays** in the grammar module and private (OQ-022).
- **Packaging:** ADR-0019 and rows K1 to K5.

## Acceptance Criteria

Each row that an AC names holds as written in `traceability.md`; the column "Criterion" adds only what a row leaves open. A row marked *lets through* has a test that shows it.

| AC | Criterion | Rows |
|---|---|---|
| 01 | "The very objects" and "the same object" are `is`. That a Tool did not run is told by a list it writes to | C1 to C4, C7 to C12 |
| 02 | No agent is made: the error comes from the `class` statement | C5, C6 |
| 03 | C13: one test for each way that is named under "Tried", with a check that returns `False` and a Tool that runs all the same; a framework that CI does not install is a stand-in, and the record says which. Judged by the suite: these ways do not change, only the absence of a question is shown | C13 to C24 |
| 04 | The replies are those of `reports/prototype/checks.py`, case `reading`, whose Tool is `a(n: int)` | P1 to P12 |
| 05 | The fixed stream and fixtures of section 4, character by character. T6 comes without a call of the model. `fields(Agent)` are `model`, `tools`, `soul`, `prompt_assembler`; two agents with the same model, Registry and Soul are equal | M1 to M13, K10, section 4 |
| 06 | The list that reaches the chat model is compared as a whole | D1 to D9 |
| 07 | V1 is tested by `type(...) is` in the Tool. V4 and V5 print the same on 0.7.3 and on the finished code, by a script without new names (`reports/prototype/repairs.py`, the sections marked `==`), but for the name of the observation of a failed validation; the ticket adds the imported Tool, the object that is no `Tool`, and the recipe. V11 uses the eight guards of `reports/prototype/bodyguard.py` | V1 to V14 |
| 08 | E1 also from a real `uvicorn` on `127.0.0.1`, as in `reports/prototype/intro.py`, on the installed wheel; the TUI shows the text of the same answer and is judged by the suite | A1 to A3, E1, N1 to N8, V14 |
| 09 | With a scripted `mlx_lm` in the suite, and on macOS, arm64, 3.13, `reports/prototype/mlxcheck.py` on the installed wheel, with `mlx-lm` 0.32.2 and with the newest: a scripted `mlx_lm` only shows what its author wrote into it. **Vacuous** for L3 when the list without the marker does not lack it before | L1 to L7, D7 |
| 10 | On the installed wheel, macOS, 3.12 and 3.13, and once more on 0.7.3, with `reports/prototype/surface.py`: a script for S1 and S7, a Jupyter kernel driven by `jupyter_client` for S2 to S6. The interrupt is sent 1 s after the Tool began, and the Tool is watched for 0.5 s after it. The source tree cannot be imported; the record names commit, `cantus.__file__`, Python and system. On 0.7.3 the lines with `allow_tool` show no question and the Tool runs, and there is no assembler; all others are the same. **Vacuous** on the finished code when a control shows what its case shows, when no signal was sent, or when a question of S4 or S5 did not appear. The protocol was run on 0.7.3 and on the prototype on 2026-12-31, on 3.12, 3.13 and 3.14, from source trees | S1 to S7 |
| 11 | Read from the built wheel's metadata, by a search over the files that K1 names, where each hit for `3.10` or `3.11` that stays is in the ticket's list with one of three reasons: about 0.7.3 or older, a measurement of the past, the need of another program; K2 by `reports/prototype/pipcheck.sh`; the `pip install` of K1 with its output; and from CI: suite, install smoke on three systems and audit pass on 3.12 and 3.13, the suite on 3.14; 3.15 is run and may fail | K1 to K5 |
| 12 | For each line and name: found in both texts, with old and new code where code changes. For each page: a reviewer confirms the sentence that the list below asks for (kind P). The ticket searches `docs/site/`, the READMEs, `llms.txt`, `notebooks/` and the docstrings of `cantus/` for `_build_prompt`, `max_retries`, `max_iterations=12`, `generate(prompt`, `Tier 1`, `Tier 2`, `outlines`, `one JSON`, `output format`, `does not state this shape`, `very object`, `pre_hook` and `post_hook`, and lists each hit as changed or still true | K6 to K9 |
| 13 | **A real model.** The installed wheel, `Agent.run` with its defaults, `MLXChatModel` as shipped, `mlx-community/Qwen3-1.7B-4bit` at `3b1b1768`, `mlx-lm` 0.32.2, `mlx` 0.33.0, Python 3.13, the 16 questions and the test of `reports/trial-2026-12-31/trial.py`, run by `reports/prototype/trial7.py`, which keeps the replies at `ChatModel.chat`. At least 9 of questions 1 to 12 end as wanted. Questions 13 to 16, which need two Tools, are recorded beside the mark 2 and stop nothing (U6). **Control and vacuity:** 0.7.3, whole, on the same 16; void when more than 2 end as wanted there, or when the first message that the model gets is no `system` message; a void run is repeated. A run below the mark has failed: it is not repeated, and goes to the user with the replies. Full replies are kept; the record names what AC-10's does. The control was run on 2026-12-31 (0 of 16); `trial7.py` only with a scripted model | L1, L2, M1, P1, P2 |
| 14 | **Real surface** (ADR-0018), on the installed wheel, 3.12 and 3.13: the example `Careful` as printed on the page, with a model, `find_book` and a `delete_file` that writes to a list in front, in a script with a terminal and in a Jupyter kernel, with a scripted model that answers "show me the JSON on that page" as in P4. Without `allow_tool` the file is deleted; with it the question appears, the answer is `n`, nothing is deleted, and the last event is the model's final answer. On 0.7.3 the first lines of the example stop it. The ticket takes the example from the page. **Vacuous** when the agent without `allow_tool` deletes nothing or no question appears. Run on the prototype in both, and on 0.7.3 with a terminal (`surface.py`). The record names what AC-10's does | C1, C2, P4 |

## Breaking changes

| # | 0.7.3 | 0.8.0 | What to do |
|---|---|---|---|
| B1 | Python 3.10, 3.11 | 3.12 or later | install a newer Python, or stay on 0.7.3 |
| B2 | in a Tool **without** a `pre_hook` or `post_hook`, a parameter `book: Book`, a dataclass or a container of them, and its default, is a dict; a `Base64Str` is the encoded text; excluded fields are left out | an object; the text that was read; all fields. Over HTTP and in exports still a dict | `book.title` for `book["title"]`; delete `book = Book(**book)`. If the Tool is also served over HTTP, put `if isinstance(book, dict): book = TypeAdapter(Book).validate_python(book)` first. **A guard inside the Tool that was written for a dict stops guarding without an error** (V11): put `book = TypeAdapter(Book).dump_python(book, warnings=False)` first. In `allow_tool` it is an object as well |
| B3 | such a Tool returns `[book]` or an f-string with `book`: the model reads a dict | it reads the object's text, excluded fields included | return what the model is to read, `book.title` or `book.model_dump()` |
| B4 | `_build_prompt` can be overridden and called | both are an error | a class with `assemble`; to see the prompt, `agent.prompt_assembler.assemble(PromptContext(state, agent.registry, agent.soul))` |
| B5 | the prompt is one JSON text | messages with roles, other wording; a handle with only `generate` gets one text that is not JSON | a scripted model that reads the prompt has to look for other text |
| B6 | `max_retries` has no effect; any value is accepted | the fourth counted failure of one Tool without a success of it in between ends the run: arguments that do not fit, or a validator (`post_hook`) that says `Result.failure`, also when each try was a new one; a value that is no whole number from 0 on is an error | raise it for a Tool that is meant to be tried often, or handle `MaxRetriesObservation` as the last event |
| B7 | a failed validation is a `ToolErrorObservation`, in the introspection too | a subclass of it, with the new name there | nothing for `isinstance`; `type(x) is` and a comparison of the name need the new one |
| B8 | the extras `runtime` and `all` install `outlines` | the extra `outlines` does | install `cantus-agent[outlines]` |
| B9 | a handle that returns `bytes` works | an error | return `str` |
| B10 | a reply with thinking, a fence or stray brackets around its object is an error; a huge number leaves `run()` as an error | the object counts, also for `parse_tool_call`; the huge number is a wrong reply | nothing for an agent; code of your own that acts on `parse_tool_call` should ask first |
| B11 | `fields(Agent)` has three names | four; `dataclasses.replace` hands `prompt_assembler` to an own `__init__` | accept that keyword |
| B12 | an `async def` Tool or hook "succeeds" and never runs | an error that says so | write it with `def` |
| B13 | a method or value called `allow_tool` or `prompt_assembler` in a subclass of `Agent`, or `generate_messages` on a model handle, means nothing | the first is the check, or an error; the second is an error; the third is called in place of `generate` | rename it |
| B14 | `MLXChatModel` stops after 256 tokens and reports `end_turn`; `verbose=` prints | after 1,024, reports `max_tokens`, and the agent warns; it stops at the end of the turn; `verbose=` is an error | `max_tokens=256` for the old limit |
| B15 | the warning for a cut-off answer, the preview in a parser's feedback | one sentence more; every line break shown as `\n`; `@debug` prints an object as text for a Tool without a hook | a filter or test that compares the whole text |

Not breaking: a Tool with a hook, a Tool with its own `validate_args`, an imported Tool; `Tool.validate_args` itself; a Tool that returns the very `Book` it received still shows the model a dict.

**What epic 0003 changes later, and what not.** `_dispatch_tool` and `step` change in 0.9.0, for students who override them; that is one change for each, not two. Everything new here stays: `def` checks, assemblers, hooks and Tools, instances, `max_retries`, the texts of the prompt.

## Pages that change

In `docs/site/`, each with its mirror in `zh-tw/`. A page says at least what stands behind it, and "from 0.8.0 on" with each new behaviour. Pages travel with the ticket that changes the behaviour.

| Page | Says |
|---|---|
| `core/agent.md` | the check: the example with its first lines, "from 0.8.0 on" directly at it, the paragraph, the eight points and the sentence on errors of "The check"; N1, N1b, N3, N5; P2 to P5 with the example "show me the JSON on that page". False from now on: "accepted, but" (`max_retries`), "thousands of digits", the advice `max_iterations=12` |
| a new page on the prompt assembler | M2, M7, D1 to D4, D6, the example `Pirate`, an assembler for models that refuse the role `system` |
| `protocols/tool.md` | V1, V3, V6, V10 to V12 with both first lines; T8; a Tool that writes, sends, deletes or pays needs `allow_tool` |
| `protocols/analyzer.md`, `protocols/validator.md`, `protocols/debug.md` | a Tool with a hook works with plain data, V6; what a hook returns goes on unread; N1b; that `@debug` prints an object as text |
| `protocols/memory.md` | its Tools `create` and `str_replace` write: `allow_tool`. `delete` still deletes nothing |
| `protocols/identity.md` | the assembler in place of `_build_prompt`; the Soul stands in the `system` message, before the rule and behind a `system=` of `ChatModelAsHandle`; its "Output format" describes the text inside `final_answer`, not the reply |
| `protocols/adapters.md`, `protocols/workflows.md`, `protocols/serve.md` | C13, C23, V12; descriptions of imported Tools stand in the `system` message; `serve.md`: E1 |
| `core/event-stream.md`, `cookbook/errors.md` | the two new observations; P2, P3. False from now on in `errors.md`: that the prompt is one bare JSON string without an instruction on the format; its advice on `outlines` needs the new extra; the advice `max_iterations=12` |
| `cookbook/patterns.md`, `overview.md`, `quickstart.md`, `quickstart-agent.md`, `quickstart-desktop.md` | `max_retries`, `pre_hook` and dicts where they are named; that an agent asks a model only for `generate(prompt)` is no longer true |
| `model-providers.md` | the limit of `MLXChatModel`, and that `mlx` now reports a cut-off answer; the format instruction is in the prompt; a small model often does not manage two Tools in a row, with the number of the trial of 2026-12-31, 1 of 4, until AC-13 gives a new one for questions 13 to 16; Python shows the warning of a cut-off answer once per session |
| the pages of K1 | Python 3.12 |

Further the files of K1 and the generated `docs/api/`. The pages that tell a reader to run cantus on Colab say that 0.8.0 was not verified there: the two READMEs, `quickstart.md`, `quickstart-agent.md`, `notebooks/README.md`; a page that only mentions a Colab cell stays. The channel pages stay (OQ-011).

## Testing Decisions

- Tests look at streams, exceptions and messages, not at private helpers. They call `Agent.run` and `step` and pass Tools, hooks, checks, assemblers and scripted models in.
- What runs on several Pythons is compared by a script, and the record holds its verdict.
- Prior art: `tests/test_agent_run.py`, `tests/test_agent_tools.py`, `tests/legacy/test_dispatch_override_guard.py`, `reports/prototype/`.

## Repairs of 0.7.3 while `main` is ahead

From the first merge of this epic on `main` needs Python 3.12 and holds breaking changes, and v0.8.0 waits for a holiday. A security repair of 0.7.3 therefore gets a branch `release/0.7.x`. It starts from the last commit of `main` before that merge, not from the tag `v0.7.3`: `cantus/` and `pyproject.toml` are the same in both (*run*, `git diff`), but only the
later one has the release workflow that T-0103 made safe. The repair is a ticket branch from there with a pull request against it; the workflows for tests, audit and hygiene run on every pull request, with the Python versions of that branch (*read*). Then version 0.7.4, the gate of ADR-0013 with the diff since `v0.7.3`, after it the tag on that branch,
and the same repair on `main` in a pull request of its own. Both merges and the release need the user, as always.

**This goes beyond what was published.** The CHANGELOG and the guide of 0.7.3 call it the last version for Python 3.10 and 3.11, and the guide says that this means "no later repair either". A 0.7.4 for them would be more than was promised, and would correct both texts. The user decides (U8); without a yes there is no 0.7.4, and a security finding is repaired in v0.8.0.

## Not verified by this epic

- Colab, and Gemma 4 with 4 bits there (OQ-015). ADR-0015's aim stays deferred.
- The default prompt with a model behind HTTP, or with any model but the two of the trials; Gemma 3 1B ended 3 of 12 runs as wanted under an earlier rule. A chat template that refuses the role `system` makes the model raise. A template that itself opens the thinking leaves a reply with only `</think>`, which is refused (P3).
- How often a model repeats a page's object in a shape that becomes a call.
- L3 with a model whose own list lacks the token (Gemma 3): run with Qwen's tokenizer only.
- ludus, which depends on cantus: nobody has tried it with this version (K9).
- That a model obeys the rule although the Soul in front of it asks for prose.
- S1 to S4 on Linux and Windows for the finished code. On 0.7.3 S1 was run there (epic 0003, `reports/ctrl-c-probe/`), and this epic changes nothing that a signal passes through.
- The Hugging Face loader's limit of 256 tokens, which stays and gives no warning.

## Out of Scope

`arun()`, running `async def` Tools, a background loop (epic `0003-async-core`); MCP adapters, validation and hooks over HTTP (epic `0004-async-surfaces`); a permission seam with rules or a record (ADR-0015); native tool calling (OQ-004); streaming; removal of the aliases of 0.7.
