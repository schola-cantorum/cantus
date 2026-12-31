# Spec: the async core

- Epic: `0003-async-core`
- Status: **paused, not approved for tickets** (2026-12-31, `README.md`). Passed review round 2; the epic was split afterwards, and parts of this spec moved to epic `0007-loop-that-works`
- Source of truth for rows, terms, shapes and texts: `traceability.md`
- Requirement: `requirement.md`; its first section, of 2026-12-31, wins over the rest
- Baseline: `main` `6293b0a5`, whose `cantus/` is that of 0.7.3; changes are described against 0.7.3
- Release: written for v0.8.0; since the split planned as v0.9.0, in a school holiday (user, 2026-12-31), through the gate of ADR-0013

## Problem Statement

A student's agent does not run with a real model: the prompt never says how to answer, and the two models that were tried got 0 of 20 replies right (`reports/prompt-trial/`). The student cannot change the prompt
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
                            # Open the connection inside assemble
```

## Trust boundaries and secrets

| Boundary | What this epic does there |
|---|---|
| The student's Tools, hooks, seam classes → cantus | Same process, same trust. New: their asynchronous code shares one loop with every other `run()` of the process. It can hold that loop up (W16). `sys.exit()` in it ends the loop; `run()` calls that shared it raise T2, later ones get a new loop (I13, I14). Under `arun()` it ends the user's program (I21) |
| The model's reply → Tools | Arguments are validated against the Tool's annotations, as in 0.7.3, and what `pre_hook` changed too. A reply may now have thinking or a code fence around its object. **Two shapes in which a model repeats a page's object become calls that 0.7.3 refused** (P4, shapes 6 and 7); a third, the reply that is only that object, was one before |
| Results and errors of Tools, remote ones included → the prompt | Not trusted, not filtered, as in 0.7.3. They enter as messages of the role `user`, with line breaks escaped |
| Names, descriptions and schemas of Tools, those imported from LangChain, smolagents or MCP included → the prompt | Not trusted, not filtered, as in 0.7.3. New: they stand in the `system` message, where a model may give them more weight. The adapters' page says so |
| HTTP clients, MCP servers | Not touched (epic `0004-async-surfaces`), but for A6. Validation and hooks still do not run over HTTP |

No secret is handled. No text of this epic holds an argument, a prompt or a key, except where 0.7.3 already does (the message of a Tool's error).

## Implementation Decisions

- **One implementation.** `arun` holds the loop steps; `run` and `step` submit to one background loop per process and wait. No `nest_asyncio`.
- **One rule for students' code.** Synchronous code (terms, section 1) never runs on the loop: under `run()` it runs on the thread that waits, under `arun()` on a daemon thread of its own. What is awaitable is awaited on the loop. So a thread-bound object of the notebook works under `run()`, Ctrl-C reaches the code that runs, and an endless `def` cannot
  block the loop. The thread that waits is used only by the loop of its own `run()`; code on any other loop gets threads, or it would wait for a caller that is busy (R12). `asyncio.to_thread` is not used: thirteen Tools that never return stop its pool, and the process waits for its threads.
- **A run that is over begins no loop step,** nor does a run inside it, on whatever thread (I19). Each run knows the one it started in.
- **Signals are never swallowed** (ADR-0002, which stays as it is). `SystemExit` and `KeyboardInterrupt` pass through every handler or are raised again after clean-up. The loop therefore ends when asynchronous code calls `sys.exit()`, and the next `run()` starts a new one. The prototype of this passes the guard test of ADR-0002.
- **The loop steps** run in this order each turn: assemble the prompt, call the model, parse, and for a Tool call: look up, validate, `pre_hook`, validate what it changed, run, `post_hook`. This is the split that ADR-0015 asks for: each step is one method, and later epics put a seam in its place. Public in this epic are `prompt_assembler` and `_dispatch_tool`.
- **`_dispatch_tool` runs on the loop,** because it is `async def` (requirement of 2026-12-05). A check in it that asks with `input()` holds up other runs, and one that uses the notebook's `sqlite3` connection fails. T5 and the guide send such checks to a `def` `pre_hook`, which runs on the caller.
- **In-process models take turns,** by a lock per model object that the generating thread takes and gives back itself, so no loop is needed to free it. **A model counts as in-process unless it says `in_process = False`:** a wrong guess then costs time and never correctness, while the other way round two generations could mix their state in one set of weights without an
  error. Not seen: a wrapper of a student's own around another handle, and `model.generate` called by a Tool or a seam directly; the page says so. *Changes the requirement of 2026-12-05 and the amendment of ADR-0016 of that day ("each model handle has one lock"): a lock on every handle would let a server answer one user at a time. For the user to confirm.*
- **No cooperative stop for Hugging Face generation.** Under `run()` the interrupt reaches `generate` itself. After a cancelled `arun()` that one generation runs to its end and the next call of the model waits. **One generation that never ends therefore holds up every user of that model in a server** until the process is restarted. *Changes the same two texts, whose reason
  was mostly gone with the change of threads. Not verified with a real Hugging Face model. For the user to confirm.*
- **Seam methods follow the rule for students' code.** A seam may rely on this: within one run its calls come in the order of the loop steps and never two at once. It may not rely on the same thread under `arun()`, nor on being alone when one object serves several runs. *Replaces "with no thread hop" of the requirement of 2026-12-05. For the user to confirm.*
- **After `pre_hook` only what it changed is validated.** The requirement says "validated again"; done for every value, that converts twice (100 °C to 212 to 413.6) or refuses a value that was right (`Json`, `Base64Str`). A changed value is read like one from the model.
- **A reply may have thinking, a fence or stray brackets around its object,** and nothing else. `MLXChatModel` cuts at the model's end marker. *Not in the requirement. In whole runs Qwen3 1.7B ended 11 of 12 as wanted under an earlier, looser rule and none under that of 0.7.3; this rule has only been tried on single replies (`reports/reading-rule/`). For the user to decide.*
- **The model receives messages where it can.** `generate_messages` is looked up on the type, and `generate` wins when it was overridden later in the class chain, so a student's own wrapper is never passed by. Messages of one role in a row are joined just before delivery, for every assembler. The agent uses the type `Message` of Tier 2; the sentences in `bridge.py` and `chat.py` that
  say it knows nothing of Tier 2 change. The bridge hands on `in_process`, so the agent has no branch on types.
- **Overrides that would be skipped raise when the class is defined,** looked up through the whole class, mixins included. A `_dispatch_tool` that returns a coroutine or `None` raises T10 at the first call.
- **A failed validation gets a class of its own,** a subclass of `ToolErrorObservation`, so that counting needs no reading of texts.
- **An async Tool is refused where nobody awaits it:** by one helper, at the call, in the export adapters and in `cantus.workflows`. `cantus serve` awaits it; this takes that one line of the endpoint out of epic `0004-async-surfaces`, to which ADR-0016 gives the rest.
- **`_action_name` stays** in the grammar module and private (OQ-022 is closed by this).
- **Packaging:** ADR-0019, and rows K1 to K8.

## The default messages

`traceability.md`, section 4. The wording and the layout come from a trial with two small models (`reports/prompt-trial/`): 20 fixed single replies for each of eight wordings, then whole runs on questions that no wording was tuned on. The last line of the rule was changed afterwards, because the tried one told the model to stop after a single result. Two results shape it. A rule with filled-in examples beats one with placeholders. The run as a
conversation with a reminder beats one JSON text on Gemma, and equals it on Qwen.

## Acceptance Criteria

Each row that an AC names holds as written in `traceability.md`, for `run()` and for `arun()` where the row does not say otherwise; the column "Criterion" adds only what a row leaves open. "As in 0.7.3" is checked by running the same test on 0.7.3.
Limits of time are for the computer named in the record; a runner of CI may take twice as long, except where a control is named. A test measures from the moment the child has printed that the code in question began.

| AC | Criterion | Rows |
|---|---|---|
| 01 | Equal streams for one scripted model on each Tool path of 0.7.3 (answer, call, unknown Tool, failed validation, raising body and hooks, `Result(ok=False)`, `max_iterations`), for 0.7.3, `run()` and `arun()`; for a failed validation 0.7.3's class is compared by `isinstance`. After 500 calls of `run()` at most two threads more than before the first | R1, R2, R9 |
| 02 | "At once" is within 1 s; no row takes longer than 5 s | R3 to R8, R11, R12 |
| 03 | The thread is told by `threading.get_ident()` in a Tool, both hooks, an assembler, a Pydantic validator, `_parse_action` and `generate` | W1, W3, W7, W8, W13 |
| 04 | The interrupt is sent 1 s after the code began, by the parent process or a timer thread. `KeyboardInterrupt` leaves `run()` within 1 s in I1, I5, I18, within 3 s in I2, I3; clean-up that takes 1.5 s has finished in I2; in I8 the process has ended 1 s later although its Tool takes 10 s. After it, a list that each step writes to grows by at most one. **Control:** the same child without a signal still runs after 3 s; these limits are not stretched. **Vacuous** when the parent has no record of having sent the signal; a child that got it and shows nothing has failed | I1 to I8, I15, I18 to I20, I22 |
| 05 | | I11, I12 |
| 06 | The second `run()` in the same process returns its result within 1 s | I3, I13, I14, I18, I21 |
| 07 | "The same exception object" is `is` | W9, W10, I17 |
| 08 | With N = `min(32, os.cpu_count() + 4) + 1` Tools of 1 s started together, all end within 2 s, and each reports a thread that did not exist before; with N Tools that never return, one more agent answers within 1 s and the process ends within 1 s of the end of its main code. **Control:** with `asyncio.to_thread` instead, the second half does not answer | W1, W7, W13, I9, I10, I16, I19 |
| 09 | Generations count themselves in a scripted model; the most at once is 1 or 2. Two `ChatModelAsHandle` around one chat model are tried. T9 comes between 5 and 6 s of waiting. The value of `in_process` of each shipped adapter is tested. Models that are made and dropped 100 times leave no thread behind | W3, W5, W6, W11, W12 |
| 10 | | A1 to A5, A8, W4, W16 |
| 11 | | A6, A7 |
| 12 | T6 comes without a call of the model. `fields(Agent)` are `model`, `tools`, `soul`, `prompt_assembler`; two agents with the same model, Registry and Soul are equal | M1 to M8 |
| 13 | The list that reaches the chat model is compared as a whole | D1 to D7, W15 |
| 14 | (a) The fixed stream and fixtures of section 4, character by character. (b) With the finished code, `Agent.run` with its defaults, `MLXChatModel` as shipped and `mlx-community/Qwen3-1.7B-4bit` at `3b1b1768`, on the twelve questions of `reports/prompt-trial/loop.py` and four that need two Tools one after the other: at least as many end as wanted as the last trial before the tickets recorded, minus two. "As wanted" is that script's test. **Control and vacuity:** 0.7.3, whole, on the same questions; void when it ends more than two as wanted. The user is asked before the model is downloaded; without it, or without that last trial, (b) is not verified. Full replies are kept | M1 |
| 15 | V1 is tested by `type(...) is` in the body | V1 to V10 |
| 16 | T5's lines, typed as they stand, work | O1, O2, O5, O6, O8 |
| 17 | | O3, O4, O7, R10 |
| 18 | | N1 to N8, V5 |
| 19 | Read from the built wheel's metadata (K2 to K4, K7, K8), by a search over the files that K1 names, and from CI: suite, smoke on three systems and audit pass on 3.12 and 3.13, the suite on 3.14; 3.15 is run and may fail (ADR-0019) | K1 to K4, K7, K8 |
| 20 | For each line and name: found in both texts, with old and new code where code changes. For each page: a reviewer confirms the sentence that the list below asks for (kind P); the page's code is in the list that CI runs | K5, K6, K9, A9, M9, V11 |
| 21 | **Real surfaces** (ADR-0018), on the wheel built from the ticket's last commit that changes `cantus/`, installed outside the checkout; each record names that commit, `cantus.__file__`, Python and system. (a) Script, macOS and Linux (a runner of CI): R1, R4, W7, I1 to I5, I8, I13, I18. (b) `windows-latest`: I1, I2, I8 with their control, on 3.12 and 3.13. (c) A Jupyter kernel on macOS, with and without `nest_asyncio`: R3, W7, W8, I1. (d) `cantus serve` under uvicorn: A6. (e) AC-14 (b) once more through `arun()`, one question with a Tool: the answer holds the Tool's fact. **Before the ticket of (a) and (b) starts,** its protocol runs once on 0.7.3's build there, where I1 passes and the `arun` half cannot run | the rows named |
| 22 | | P1 to P4, P6 to P9 |
| 23 | Each new name can be imported from `cantus`; base classes, frozen and field names as in section 2 | section 2 |

## Breaking changes

| # | 0.7.3 | 0.8.0 | What to do |
|---|---|---|---|
| B1 | Python 3.10, 3.11 | 3.12 or later | install a newer Python, or stay on 0.7.3 |
| B2 | a parameter `book: Book`, a dataclass or a container of them, and its default, receive dicts | instances | `book.title` for `book["title"]` |
| B3 | hooks receive dicts for such parameters | instances | the same |
| B4 | what `pre_hook` returns goes to the body unchecked | what it changed is validated; a missing argument is an error; unknown names are dropped, unless the Tool takes `**kwargs` | return all required arguments; change a value into what the model would send |
| B5 | `def _dispatch_tool`, called directly too | `async def`, else an error; it runs on another thread than the caller | T5; `input()`, `sqlite3` and `agent.run()` go to a `def` `pre_hook` |
| B6 | `step` may be overridden | error | T3 |
| B7 | `_build_prompt` can be overridden and called | removed; overriding it is an error | T4; to see the prompt, `agent.prompt_assembler.assemble(PromptContext(...))` |
| B8 | the prompt is one JSON text | messages with roles, other wording, Tools in the `system` message | an own assembler, if code depends on the text |
| B9 | `max_retries` has no effect; any value is accepted | the fourth counted failure of one Tool in a row ends the run; a value that is no whole number from 0 on is an error | raise it, or handle `MaxRetriesObservation` as the last event |
| B10 | a failed validation is a `ToolErrorObservation` | a subclass of it | nothing for `isinstance`; `type(x) is` needs the new name |
| B11 | the extras `runtime` and `all` install `outlines` | the extra `outlines` does | install `cantus-agent[outlines]` |
| B12 | a context variable that a Tool sets is seen after `run()` | it is not | return the value |
| B13 | a Tool that returns what it received shows the model a dict | the instance's text | return a dict or text |
| B14 | a reply with thinking, a fence or stray brackets around its object is an error | the object counts | nothing |
| B15 | two threads generate with one handle of a student's own at once | one after the other | `in_process = False` on the handle, if the model is on a server |
| B16 | a SIGINT handler of one's own that returns lets the run go on | the run ends with `KeyboardInterrupt` after the running Tool | ask the handler's flag in a hook, or run the agent in another thread |
| B17 | `fields(Agent)` has three names | four; `dataclasses.replace` hands `prompt_assembler` to an own `__init__` | accept that keyword |

Not breaking, but in the guide: all new names; seams and hooks may be `async def`; a check in an overridden `run` is passed by when code moves to `arun()`, so it belongs into `arun`; and the limits of `arun()`: thread-bound objects fail, a cancelled run leaves its Tool running, threads are not limited, `sys.exit()` ends the program.

## Pages that change

In `docs/site/`, each with its mirror in `zh-tw/`. A page says at least what stands behind it.

| Page | Says |
|---|---|
| `core/agent.md` | `arun`; what `max_retries` does; Ctrl-C; W5, W16, I10, I15, I16, I21, R7; Jupyter's stop button during `await arun()` takes effect when the running Tool ends (measured on macOS: 2.7 s for a Tool of 2.5 s); O7 |
| a new page on the prompt assembler | M2, M7, M9, D1 to D7, the example `Pirate`, an assembler for models that refuse the role `system` |
| `protocols/tool.md`, `protocols/analyzer.md`, `protocols/validator.md`, `protocols/debug.md` | `async def`; instances; V4, V11, A9; what is counted |
| `protocols/identity.md` | the assembler in place of `_build_prompt`; the Soul is the start of the `system` message |
| `protocols/adapters.md`, `protocols/workflows.md` | T8; Tools' descriptions stand in the `system` message |
| `protocols/serve.md` | A6 |
| `core/event-stream.md`, `cookbook/errors.md` | the two new observations; what a reply may hold (P2, P3) |
| `cookbook/patterns.md`, `overview.md`, `quickstart.md`, `quickstart-agent.md` | `max_retries`, `pre_hook` and dicts where they are named |
| `model-providers.md` | `in_process`; the format instruction is in the prompt; thinking models; `mx.random.seed` does not reach `arun()` |
| `quickstart-desktop.md`, `quickstart-providers.md`, `tui.md` | Python 3.12 |

Further `README.md`, `README.zhTW.md`, `docs/quickstart-desktop.md`, `AGENTS.md` and the generated `docs/api/`. Every page that names Colab as a place to run cantus says that this version was not verified there. The channel pages stay (OQ-011).

## Testing Decisions

- Tests look at streams, threads, exceptions and messages, not at private helpers. They call `Agent.run`, `arun` and `step` and pass Tools, hooks, assemblers and scripted models in; no test reaches into the runner.
- Interrupt tests start a child process that restores SIGINT's handler (a background job of a shell has it ignored; the first prototype run was empty for that reason) and always run the control.
- Jupyter tests drive a kernel with `jupyter_client`, on which nbclient is built and which can also send an interrupt and answer `input()`. Colab's own ipykernel version is not tried (OQ-015).
- Prior art: `tests/test_agent_run.py`, `tests/test_agent_tools.py`, `tests/legacy/test_dispatch_override_guard.py`, the interrupt tests of T-0083, `reports/prototype-loop/`, `reports/windows-ctrl-c-probe/`.

## Budgets

| What | Limit | Measured | Checked by |
|---|---|---|---|
| `run()` over the work itself | 2 ms per call | 0.1 ms on 3.13, up to 0.9 ms on 3.14 (`results-script.txt`) | the 500 calls of AC-01 |
| the wait looks for a signal at least every | 0.1 s | as built | AC-04 |
| clean-up after an interrupt | 2 s | as built | AC-04 |

## Not verified by this epic

- Colab, on any version, and Gemma 4 with 4 bits there (OQ-015). ADR-0015's aim stays deferred.
- That Gemma works: Gemma 3 1B ended 3 of 12 runs as wanted.
- How often a model repeats a page's object in the shapes 6 and 7 of the reading rule.
- The default prompt with a model behind HTTP (Ollama, OpenAI, Anthropic, Google) or with any model but the two of the trial. A chat template that refuses the role `system` makes the model raise; the guide shows an assembler without it.
- Jupyter's stop button on Windows and Linux; Ctrl-C in an interactive Python on Windows; uvicorn's handler with `run()` inside a request.
- Hugging Face generation under `run()` and `arun()`, what an interrupt does inside it, and how long a cancelled one goes on.
- A GUI toolkit (`turtle`, `tkinter`) in a Tool under `arun()`: such toolkits want the main thread (*read*).

## Out of Scope

MCP adapters, validation and hooks over HTTP (epic `0004-async-surfaces`); the bot interface and the channel cookbooks (OQ-011); native tool calling (OQ-004); asynchronous model providers; several Tool calls in one turn; streaming; a codemod (OQ-014); removal of the aliases of 0.7.
