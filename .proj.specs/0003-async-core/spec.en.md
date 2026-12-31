# Spec: the async core

- Epic: `0003-async-core`
- Status: draft for review round 1
- Source of truth for rows, terms, shapes and texts: `traceability.md`
- Requirement: `requirement.md`; its first section, of 2026-12-31, wins over the rest
- Baseline: `main` `6293b0a5`, whose `cantus/` is that of 0.7.3; changes are described against 0.7.3
- Release: v0.8.0, published in a school holiday (user, 2026-12-31), through the gate of ADR-0013

## Problem Statement

A student's agent does not run with a real model: the prompt never says how to answer, and a model that was tried got 0 of 20 replies right (`reports/prompt-trial/`). The student cannot change the prompt
except through a private method. A Tool cannot be `async def`, and a server cannot run agents side by side, because the loop is synchronous. A Tool that asks for a
`Book` object receives a dict. `max_retries` is accepted and does nothing.

## Solution

The loop becomes asynchronous inside; `agent.run()` stays the first thing a student writes and behaves as before in a script, in a notebook and on Ctrl-C. `await agent.arun()` is there for servers. The prompt
is put together by a part that a student can replace, and its default tells the model how to answer. Tools may be `def` or `async def` and receive the objects that their annotations name. `max_retries` ends a run
that repeats the same mistake.

## User Stories

1. As a student with a local model, I want the agent to answer without my writing a format instruction, so that my first agent runs.
2. As a student in a notebook, I want `agent.run()` to work in a cell without `await` or `nest_asyncio`.
3. As a student, I want Ctrl-C or the stop button to stop the run and the Tool in it.
4. As a student whose Tool uses the `sqlite3` connection from the cell above, I want it to go on working.
5. As a student who builds a bot, I want `await agent.arun()`, so that one slow answer does not hold up the others.
6. As a student who learns how agents work, I want to replace the way the prompt is put together with a class of my own.
7. As a student, I want a Tool with a parameter `book: Book` to receive a `Book`.
8. As a student whose model keeps sending wrong arguments, I want the run to end and say so.
9. As somebody with code for 0.7, I want an error with the new way of writing it wherever my code would be skipped, and a guide for the rest.

## Examples

```python
# 0.7.3                                        # 0.8.0
@tool                                          @tool
def shelf(book: Book) -> str:                  def shelf(book: Book) -> str:      # or async def
    return book["title"]                           return book.title

class MyAgent(Agent):                          class Pirate(DefaultPromptAssembler):
    def _build_prompt(self, state):                def assemble(self, context):
        return "Talk like a pirate." + ...             messages = super().assemble(context)
                                                       return [Message("system", "Talk like a pirate."), *messages]
agent = MyAgent(model, tools=[shelf])          agent = Agent(model, tools=[shelf], prompt_assembler=Pirate())

class Careful(Agent):                          class Careful(Agent):
    def _dispatch_tool(self, action):              async def _dispatch_tool(self, action):
        ...                                            ...
        return super()._dispatch_tool(action)          return await super()._dispatch_tool(action)

state = agent.run("Where is Dune?")            state = agent.run("Where is Dune?")          # script, notebook
                                               state = await agent.arun("Where is Dune?")   # server
```

A seam whose method uses something of the notebook's thread:

```python
class Notes(DefaultPromptAssembler):
    def assemble(self, context):                       # db was opened in the cell above
        row = db.execute("select text from notes").fetchone()
        return [Message("system", row[0]), *super().assemble(context)]

agent.run("...")            # works: assemble runs on the thread that waits, the one that opened db
await agent.arun("...")     # sqlite3.ProgrammingError out of arun: assemble runs on another thread.
                            # Open the connection inside assemble, or write "async def assemble" with an async client
```

## Trust boundaries and secrets

| Boundary | What this epic does there |
|---|---|
| The student's Tools, hooks, seam classes → cantus | Same process, same trust. New: asynchronous code of theirs shares one loop with every other `run()` of the process. It can hold that loop up; it cannot end it (rows I3, I13, I14) |
| The model's reply → Tools | As in 0.7.3: arguments are validated against the Tool's annotations. New: arguments from `pre_hook` too |
| Results of Tools, remote ones included → the prompt | As in 0.7.3: not trusted, not filtered. They enter as messages of the role `user`, never `system` |
| HTTP clients, MCP servers | Not touched (epic `0004-async-surfaces`), except that an `async def` Tool is awaited (row A6). Validation and hooks still do not run over HTTP |

No secret is handled. No text of an error of this epic holds an argument, a prompt or a key, except where 0.7.3 already does (`message` of a Tool's error).

## Implementation Decisions

- **One implementation.** `arun` holds the loop; `run` and `step` submit to one background loop per process and wait. No `nest_asyncio`.
- **One rule for students' code** (terms, section 1): a call is made on the thread that waits in `run()`; what is awaitable is then awaited on the loop. It holds for Tools, hooks, seam methods and the model. So a thread-bound object
  of the notebook works, Ctrl-C reaches the code that runs, and a class with a slow or endless `def` method cannot block the loop. Under `arun` nobody waits, so each such call gets a daemon thread of its own (ADR-0016, amendment of 2026-12-31).
- **The loop steps** run in this order each turn: assemble the prompt, call the model, parse, and for a Tool call: look up, validate, `pre_hook`, validate again, run, `post_hook`. The steps are not public; `prompt_assembler` and `_dispatch_tool` are the two places to change something. Later epics add seams.
- **In-process models take turns** by a lock and, under `arun`, one thread per model, because MLX keeps its random state per thread. **A model counts as in-process unless it says `in_process = False`.** So a wrong guess costs time and never correctness: a remote model of a student's own that says nothing answers
  one call at a time, while the other way round two generations could use one set of weights at once and mix their state without an error. The page about models tells who writes a handle for a server to say `False`.
  *Changes the requirement of 2026-12-05 ("one lock per model handle"): a lock on every handle would let a server answer one user at a time. For the user to confirm.*
- **No cooperative stop for Hugging Face generation.** Under `run()` the interrupt reaches `generate` itself. After a cancelled `arun()` that one generation runs to its end. The next call of the same model waits for it, without a limit, with a warning after 5 s, and can itself be cancelled. **One generation that never ends
  therefore holds up every user of that model in a server** until the process is restarted; calls of other models and Tools go on. *Changes the requirement of 2026-12-05, whose reason was mostly gone with the change of threads. Not verified with a real Hugging Face model. For the user to confirm.*
- **Seam methods follow the same rule as Tools.** A `def` method runs on the thread that waits in `run()`, and under `arun()` on a daemon thread of its own per call, never on the loop. A seam may rely on this: within one run its calls come in the order of the loop steps and never two at once. It may not rely on
  the same thread under `arun()`, nor on being alone when one object serves several runs. *Replaces "with no thread hop" of the requirement of 2026-12-05: on the loop, one endless `def` method would block every run of the process. For the user to confirm.*
- **The model receives messages where it can.** `generate_messages` is looked up on the type, and `generate` wins when it was overridden later in the class chain, so a student's own wrapper is never passed by.
- **Overrides that would be skipped raise when the class is defined,** looked up through the whole class, mixins included.
- **Validated values come from the model's attributes,** not from a dump. The arguments stored in the stream stay the raw ones of the model's reply.
- **A failed validation gets a class of its own,** a subclass of `ToolErrorObservation`, so that counting needs no reading of texts and old `isinstance` tests hold.
- **A reply may have something behind its JSON object.** Both models of the trial name the right Tool and then add a `}`, a second object or an end marker, and today's parser throws the reply away. The object at the start of the reply counts from now on; text in front of it is still refused, because a reply that quotes a Tool's result
  could otherwise become a call. *Not in the requirement. In whole runs Qwen3 1.7B ends 11 of 12 as wanted with it and none without. For the user to confirm.*
- **`_action_name` stays** in the grammar module and private (OQ-022 is closed by this).
- **`cantus serve` awaits an `async def` Tool; the export adapters refuse one.** Otherwise a new kind of Tool would return a coroutine there.
- **Packaging** (ADR-0019): Python 3.12 and later. `outlines>=1.0` in an extra of the same name, outside `all`; no code of cantus imports it. `main` carries `0.8.0.dev0` from the first merge on.

## The default messages

`traceability.md`, section 4. The wording and the layout come from a trial with two small models (`reports/prompt-trial/`): 20 fixed single replies for each of eight wordings, then whole runs on questions that no wording was tuned on. Two results shape it. A rule with filled-in examples beats one with placeholders. The run as a
conversation with a reminder beats one JSON text on Gemma, and equals it on Qwen.

## Acceptance Criteria

"The rows" are those of `traceability.md`. "Run" names a real process on an installed build (ADR-0018).

| AC | Criterion | Rows |
|---|---|---|
| 01 | `run()` and `arun()` give equal streams for the same scripted model, on each Tool path of 0.7.3 (answer, call, unknown Tool, failed validation, raising body and hooks, `Result(ok=False)`, `max_iterations`). 500 calls of `run()` leave at most two threads more than before the first | R1, R2, R9 |
| 02 | `run()` returns the same result in each place of the rows; where a row says T1, that text is raised within 1 s | R3 to R8 |
| 03 | Under `run()` a Tool, both hooks, an assembler and `generate` each report the caller as their thread; the `sqlite3` Tool returns its value; `input()` in a Tool gets the answer in a Jupyter kernel | W1 to W3, W7, W8, W13 |
| 04 | With an interrupt sent 1 s after the start, each row's outcome holds; `KeyboardInterrupt` arrives within 1 s of the signal in I1 and I5, within 3 s in I2 and I3; in I8 the process has ended 1 s after the interrupt although the Tool would take 10 s. **Vacuous** unless a control without a signal is still running after 3 s and the child reports that the signal arrived | I1 to I8, I15 |
| 05 | The rows hold; the cause is the original object | I11, I12 |
| 06 | After each row's event, a second `run()` in the same process returns its result within 1 s | I3, I13, I14 |
| 07 | The rows hold for `run()` and `arun()` | W9, W10, I17 |
| 08 | Under `arun()`: forty Tools of 0.5 s started together end within 2 s; with thirteen Tools that never return, a fourteenth call of another agent answers within 1 s, and the process ends within 1 s of the end of its main code; after a cancel no further step runs | W1, W2, W7, W13, I9, I10, I16 |
| 09 | A model with `in_process` set to `True` or missing never has two generations at once, for two `arun()` and for `run()` beside `arun()`; one with `False` has two at once. Under `arun()` all calls of one in-process model report one thread. T9 comes once, between 5 and 6 s of waiting; the value of the attribute of each shipped adapter is tested | W3, W5, W6, W11, W12 |
| 10 | Each row holds under `run()` and `arun()` | A1 to A5, A8, W4 |
| 11 | Each row holds; T8 names the Tool | A6, A7 |
| 12 | Each row holds; T6 is raised without a call of the model | M1 to M8, W14 |
| 13 | Each row holds; the messages that reach the chat model are compared as a list | D1 to D6 |
| 14 | The default messages equal section 4's for its fixed streams, character by character. With the finished code and Qwen3 1.7B, `reports/prompt-trial/loop.py`'s twelve questions end as wanted in at least 9 runs; the same with Gemma 3 1B is recorded, without a limit. The user is asked again before the models are downloaded; without them this half is not verified. **Vacuous** when the control on 0.7.3 ends any run as wanted | M1 |
| 15 | Each row holds; V1 is tested by `type(...) is` in the body | V1 to V9 |
| 16 | Each row holds; T5's advice, typed as written, works | O1, O2, O5, O6 |
| 17 | Each row holds; T3 and T4 are raised for a mixin too | O3, O4, O7, R10 |
| 18 | Each row holds, for `run()` and `arun()` | N1 to N8, V5 |
| 19 | Metadata of the built wheel shows each row; the suite, the smoke on three systems and the audit pass on 3.12 and 3.13; on 3.14 the suite passes | K1 to K4 |
| 20 | Each line of the next table is in the CHANGELOG and in the guide, with old and new code; each page of the list is changed, and its mirror | K5, K6 |
| 21 | **Real surfaces**, on the installed wheel: AC-02, 03 and 04 in a script on macOS and on Linux; a CI job on `windows-latest` for I1, I2 and I8 with its control; a Jupyter kernel on this computer, with and without `nest_asyncio`, for R3, W7, W8 and I1; one complete run with a real model through `run()` and one through `arun()` | the rows named |
| 22 | Each row holds, for `Agent` and `parse_tool_call` | P1 to P9 |

## Breaking changes

Each is a line of the CHANGELOG and a section of the guide.

| # | 0.7.3 | 0.8.0 | What to do |
|---|---|---|---|
| B1 | Python 3.10, 3.11 | 3.12 or later | install a newer Python, or stay on 0.7.3 |
| B2 | a parameter `book: Book` receives a dict | a `Book` | `book.title` for `book["title"]` |
| B3 | hooks receive dicts for such parameters | instances | the same |
| B4 | what `pre_hook` returns goes to the body unchecked | a dict is validated: missing or wrong values are an error, unknown names are dropped | return all required arguments |
| B5 | `def _dispatch_tool` | `async def`, else an error | T5 |
| B6 | `step` may be overridden | error | T3 |
| B7 | `_build_prompt` can be overridden and called | removed; overriding it is an error | T4; to see the prompt, `agent.prompt_assembler.assemble(PromptContext(...))` |
| B8 | the prompt is one JSON text | messages with roles, other wording | an own assembler, if code depends on the text |
| B9 | `max_retries` has no effect | the fourth counted failure of one Tool in a row ends the run | raise it, or handle `MaxRetriesObservation` as the last event |
| B10 | a failed validation is a `ToolErrorObservation` | a subclass of it | nothing for `isinstance`; `type(x) is` needs the new name |
| B11 | the extra `runtime` installs `outlines` | the extra `outlines` does | install `cantus-agent[outlines]` |
| B12 | a context variable that a Tool sets is seen after `run()` | it is not | return the value |
| B13 | a Tool's object whose text enters the prompt: a dict | the instance, if the Tool returns what it received | return a dict or text |
| B14 | a reply with something behind its JSON object is an error | the object counts, the rest is ignored | nothing |

Not breaking, but named in the guide: seams and hooks may be `async def`; `run()` on the loop's own thread raises T1; under `arun()` a synchronous Tool runs on another thread, so thread-bound objects fail there and a cancelled run leaves it running.

## Pages that change

In `docs/site/`, each with its mirror in `zh-tw/`: `core/agent.md`, `protocols/tool.md`, `protocols/analyzer.md`, `protocols/identity.md` (it teaches `_build_prompt`), `protocols/adapters.md`, `protocols/serve.md`, `cookbook/errors.md`,
`cookbook/patterns.md`, `model-providers.md`, `overview.md`, `quickstart.md`, `quickstart-agent.md`, `quickstart-desktop.md`, `quickstart-providers.md`, `tui.md`. Further `README.md`, `README.zhTW.md`, `docs/quickstart-desktop.md` and the generated `docs/api/`.
A page about the prompt assembler is new. Pages that name Colab say that it was not verified with this version.

## Testing Decisions

- Tests look at streams, threads, exceptions and messages, not at private helpers. The seams are `Agent.run`, `Agent.arun`, `Agent.step`, `assemble`, `generate_messages`, `_dispatch_tool`; no test reaches into the runner.
- Interrupt tests start a child process that restores SIGINT's handler (a background job of a shell has it ignored; the first prototype run was empty for that reason) and always run the control.
- Times are budgets for an idle computer. A test may allow three times as much, never less than the control needs to tell the two apart.
- Jupyter tests drive a kernel with `jupyter_client`; it and `ipykernel` join the extra `dev`.
- Prior art: `tests/test_agent_run.py`, `tests/test_agent_tools.py`, `tests/legacy/test_dispatch_override_guard.py`, the interrupt tests of T-0083, `reports/prototype-loop/`, `reports/windows-ctrl-c-probe/`.

## Budgets

| What | Limit | Measured |
|---|---|---|
| `run()` over the work itself | 1 ms per call | 0.1 to 0.3 ms |
| the wait looks for a signal at least every | 0.1 s | as built |
| clean-up after an interrupt | 2 s, then 0.2 s for a sign of life | as built |

## Not verified by this epic

- Colab, on any version, and Gemma 4 with 4 bits there (OQ-015). ADR-0015's aim stays deferred.
- That Gemma works: Gemma 3 1B ended 3 of 12 runs as wanted.
- The default prompt with a model behind HTTP (Ollama, OpenAI, Anthropic, Google) or with any model but the two of the trial. A chat template that refuses the role `system` makes the model raise; the guide shows an assembler without it.
- Jupyter's stop button on Windows and Linux; Ctrl-C in an interactive Python on Windows.
- Hugging Face generation under `run()` and `arun()`, what an interrupt does inside it, and how long a cancelled one goes on.
- A GUI toolkit (`turtle`, `tkinter`) in a Tool under `arun()`: such toolkits want the main thread (*read*).

## Out of Scope

MCP adapters, validation and hooks over HTTP (epic `0004-async-surfaces`); the bot interface and the channel cookbooks (OQ-011); native tool calling (OQ-004); asynchronous model providers; several Tool calls in one turn; streaming; a codemod (OQ-014); removal of the aliases of 0.7.
