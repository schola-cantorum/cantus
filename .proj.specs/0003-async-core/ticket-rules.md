# Epic 0003: rules for its tickets

Every ticket of this epic reads this file first. Section 2 changes the frozen spec (`ad1fe33e`) and wins over it. **Status 2026-12-31: a record, not to be built from.** A fresh agent attacked section 2 (`review/ticket-rules-attack.md`: 0 P0, 10 P1, 23 P2); its findings are open. The user then split the epic (「拆」). Rules 7, 8, 10 to 13, 15 and 17 to 19 are material for epic `0007-loop-that-works`, rules 1 to 6 and 9 for this one when it resumes (`README.md`). Section 3 has lapsed.

## 1. Decisions of the user

| # | Point | What a yes costs | State |
|---|---|---|---|
| Q1 | A model that does not say `in_process = False` answers one call at a time; remote ones side by side | a student's own handle for a server without that line serves one user at a time; T9 says so | open |
| Q2 | No cooperative stop for Hugging Face generation | a generation that never ends holds up every user of that model until a restart. *Read*, never tried with such a model | open |
| Q3 | Synchronous hooks, seam methods, validation and the model call run like Tools, not on the loop | replaces "no thread hop" of 2026-12-05; under `arun()` a seam cannot use the notebook's connection | open |
| Q4 | What may stand around the JSON object of a reply | rule 11: a reply that only repeats a page's object is a call in more shapes than the bare one | **yes**, 2026-12-31, on a list of consequences that was too short |
| Q5 | `allow_tool` | one more public name that the permissions epic has to keep; stage 3 has not seen it | **yes**, 2026-12-31. The question said that nothing can change the arguments after the check. **That is not true** for shared objects and iterators (attack P1 3), so the user is asked again |
| Q6 | After `pre_hook` only changed values are validated | replaces "validated again"; the inside of an instance is not checked | open |
| Q7 | The Charter's sentences on Gemma and Colab are marked as deferred | none for the program; the way is rule 19 | open |
| Q8 | Qwen3 1.7B on this computer until the epic's last check | 984 MB | **yes**, 2026-12-31 |
| Q9 | One epic with 29 P1 after round 2? | section 4 | **split**, 2026-12-31 |
| Q10 | All breaking changes: B1 to B17 of the spec without B12, and those of rule 13 | old code has to change | open |
| Q11 | The rules marked *deviates* | each says what it lets through | open |
| Q12 | Which holiday, and what happens to 0.7.3 until then | from ticket A on `main` needs Python 3.12. A repair of 0.7.3 then needs a branch from the tag `v0.7.3` | open |
| Q13 | A higher limit of tokens for `MLXChatModel` | rule 12: slower replies when a model does not stop | open |

## 2. Changes to the frozen spec

*Deviates*: the spec says something else. *Clarifies*: it leaves the point open or contradicts itself. "Lets through" is the adverse case that stays.

1. **Over (I19).** *Deviates.* A run ends what it started only when it was interrupted, cancelled or failed. After a normal return, work that a Tool started goes on and may ask agents; its synchronous code then gets threads, because the caller is gone. A call that is still queued when its own run is over does not begin.
   Lets through: a forgotten background task goes on asking the model after `run()` has returned.
2. **Context variables (W10, B12).** *Deviates.* What synchronous code sets is seen by the following steps of the run and, after `run()`, by the caller, as in 0.7.3; B12 falls away. After `arun()` the caller's task does not see it, so that a bot's worker does not carry one user's value to the next. Lets through: a `Token` cannot be reset in another step (new breaking change).
3. **While `run()` waits (I1, I4, I14, B16).** *Deviates.* Any exception raised in the caller's thread, by a handler of SIGINT, SIGALRM or SIGTERM too, cancels the run, gives asynchronous code its 2 s and then leaves `run()` as it is. So a handler that calls `sys.exit()` ends in `SystemExit`; only one that returns ends in `KeyboardInterrupt`. A handler that a Tool installs during the run stays installed.
   The wait for the clean-up comes in pieces of 0.1 s; one piece made Windows on Python 3.12 miss a second Ctrl-C. `sys.exit()` in one run cancels the others on the loop; they have 2 s and get T2. Lets through: while a synchronous Tool runs, an `Exception` from a handler is that Tool's error, as in 0.7.3.
4. **A subclass's own `arun` (O6).** *Deviates.* When it calls `run()` of the same object, `run()` raises `RuntimeError`: `<Class>.arun calls run(), which calls arun() again. Call "await super().arun(...)" instead.` Lets through: `run_in_executor(None, self.run, q)` does not carry the mark and recurses until the program hangs (*run*, attack P1 9).
5. **In-process models (W1, W3, W5, W7, W11, R11).** *Clarifies.* The columns "under `arun()`" hold for an `arun()` that is not inside a `run()` on the loop; inside one, R11 decides: the caller. Locks and threads belong to the identity of the model object, never to `==` or `hash` (the loader's `ModelHandle` has no hash), and are not stored on it, so `deepcopy` of an agent works.
   A call from inside a generation of the same object does not use the kept thread, and its right to pass ends with that generation. **The lock names its owner; it is claimed inside the `try` and freed only by its owner, twice.** Neither `with lock` nor `acquire(timeout=...)` before `try` will do: an interrupt left them taken thousands of times. T9 ends with: `If this model is on a server, set in_process = False on it.`
   Lets through: two handles around one `.model` generate at once; two models that ask each other from two threads wait for ever; an object that cannot be watched is kept until the process ends; Python's filter may show T9 only once.
6. **Ctrl-C under `arun()`.** *Clarifies.* In `asyncio.run(agent.arun(...))`: `KeyboardInterrupt` at once. In a Jupyter cell with `await`, the stop button takes effect when the running synchronous Tool has ended (2.7 s for a Tool of 2.5 s, *run*). R12 holds where the thread has no running loop; in a notebook a Tool uses `other.run()`. Lets through: in both cases a synchronous Tool goes on.
7. **After `pre_hook` (V4, V5, V8).** *Deviates.* A Tool whose class overrides `validate_args`, an imported one included, gets the whole dict through that method again; only the default validates value by value. An argument with a default that the hook leaves out gets the default unconverted. The body receives the attribute of the validated model; for a type in neither V1 nor V2, and for one with a
   serializer, that can differ from 0.7.3 (B2). Lets through: with an overridden `validate_args` a field that converts is converted twice.
8. **`allow_tool` (Q5).** *Deviates: new.* `Agent.allow_tool(self, tool_name: str, args: dict) -> bool`, `def` or `async def`, called for each Tool call after validation and `pre_hook`, before the Tool. The default returns `True`. It is synchronous code in the sense of the terms: under `run()` on the caller, so `input()` and the notebook's `sqlite3` work.
   - `True`: the Tool runs, unless the run is over by then. `False`: `ToolErrorObservation`, `not allowed`, not counted. An `Exception`: `ToolErrorObservation`, `allow_tool <type>: <text>`; the Tool does not run. Anything else: `TypeError` out of `run()`: `<Class>.allow_tool() must return True or False, got <type>. Did you forget "return" or "await"?`
   - `args` are copies; changing them changes nothing for the Tool. When the class is defined, `TypeError` for something that is no method, that does not take `(self, tool_name, args)`, or when more than one class in the chain defines it and one of them is `async def`: a forgotten `await` on `super()` would count as yes.
   - T5 and B5 name it in place of `pre_hook`. The permission seam of ADR-0015 can call it as its default.
   - Lets through: Tools over HTTP, direct calls, an overridden `_dispatch_tool` without `super()`, an agent inside a Tool (it has its own check), a value that cannot be copied and is changed in the check, a method set on the class after its definition.
9. **T10 (O7, O8).** *Clarifies.* It is raised for a result that, once awaited if it can be, is no `Observation`. A `def` that was set later and returns an `Observation` or the coroutine of `super()` works.
10. **Rows 5 and 8 of section 4.** *Deviates.* The text is `"\\n".join(repr(x).splitlines())`, so that no object can open a new line. Fixture: an object whose `repr` has four lines. Lets through: the text itself, on one line.
11. **What becomes a call (P4, trust boundaries).** *Clarifies.* Every reply that holds nothing but one object, with closed thinking, a fence or stray brackets around it, is read, whoever wrote the object. 0.7.3 took only the bare one. Lets through: a student asks "show me the JSON on that page", the model answers with it in a fence, the Tool runs. The pages say that reading a reply is no check of permission, and that
    a Tool that writes, sends, deletes or pays asks first (`allow_tool`).
12. **`MLXChatModel` (3.5a, P4).** *Deviates.* It stops at the end tokens of the model, `chat` and `stream` alike, and cuts no text. The token is the first one that the chat template puts behind an assistant's text; `tokenizer.eos_token_ids` of `mlx-lm` takes it (*run* on Qwen3: with that token alone it stops, with none it runs on; not run on Gemma, whose own list lacks it). Where the template gives none,
    nothing is cut. **It allows 1,024 new tokens by default instead of `mlx-lm`'s 256 and reports `max_tokens` when they are used up,** so that the warning of D6 comes (Q13): with 256 Qwen's thinking was cut in three of eight failed runs, without a word. In the trial 1,024 tokens helped and did not reach the limit of rule 15.
13. **Breaking changes that the table lacks.** *Clarifies.* What `validate_args` returns; rules 2 (`Token`), 4 and 12; `StopIteration` of a model (I17); replies in P8, `bytes` among them; async callables in `cantus.workflows` (A7); a warning on `fork` after the first `run()`; a subclass that already has a method or attribute `allow_tool`. B9: not "in a row" but "without a success of that Tool in between". The page on Tools
    says first that `async def` needs 0.8.0: 0.7.3 reports success and never runs it.
14. **Criteria.** *Clarifies.* Times count from the moment the signal is sent; the limits are those of `reports/ctrl-c-probe/` plus 0.5 s. "Grows by at most one" holds for I1 to I5 and I18 to I20, watched for ten steps. I20: 500 tries, of which at least 100 end in `KeyboardInterrupt`. A thread is told by its object, kept alive, not by its number. T9 is watched for 11 s. A model's thread is gone 1 s after its object. `step()` is
    tested for R3, W1, W3, I1, I2, M4 and T1. AC-08's first half allows 1.5 s. The controls of AC-04 and AC-08 are scripts, not changes of the runner. "Equal streams": the types' names and the fields, for a failed validation without the type. **What ran on several Pythons is compared by a script, and the record holds its verdict.**
15. **AC-14 (b).** *Deviates.* `reports/final-trial/` holds the questions, the needed Tools with their counts, the facts and the replies. Limit, fixed before the first run: at least 9 of questions 1 to 12 and 2 of 13 to 16; 0.7.3 at 2 or fewer of 16. **The trial before the tickets reached 11 and 1: the second half is missed.** The ticket that changes the prompt repeats it on the finished code with the same limit.
16. **Real surfaces (AC-21).** *Clarifies.* (c) the cell without an interrupt runs on for 3 s; `interrupt_kernel` counts as sent when it returns. (d) 0.7.3 answers the same request with an error. (e) the first three questions of the trial, one run each; two must end as wanted. uvicorn's handler is not part of I4. A7 for MCP is tested with a stand-in for the SDK. AC-19 lists each hit for `3.10` and `3.11` that stays, with its reason.
17. **Pages.** *Clarifies.* They travel with the behaviour: each ticket changes the pages of its rows, and a new sentence says "from 0.8.0 on". Its test plan lists the sentences first; the reviewer judges against that list. "Its code runs in CI" holds for pages that are in the CI list today and for the new one; ADR-0003's skips stay. Also to change: `core/agent.md:58` and `:74`, `cookbook/errors.md:216`, `:236-246`, `:254`,
    `README.md:61`, `quickstart-agent.md:9`, `protocols/tool.md:7`, `protocols/workflows.md:113` and `:215`, the table in `protocols/serve.md`. 3.12 is the minimum, 3.13 stays the recommendation (ADR-0019). The advice `max_iterations=12` leaves the docstring and its test (OQ-015). The dashboards name both new observations with their Tool.
18. **Small rules.** *Clarifies.* T8 covers any async callable in `cantus.workflows`. D4: system messages of the assembler that do not stand first stay where they are. `Message` with a `content` that is no `str`, or an unknown role: T6. An `async def assemble` in a subclass calls `super().assemble(context)` without `await`; the page shows it.
19. **Records.** *Clarifies.* ADR-0017 gets a note that the Gemma epic of its list has no trigger while Colab is deferred. The Charter is changed through `/grill-with-docs`; the user's words of 2026-12-27 are the content (Q7). OQ-010's resolution points to rule 7, OQ-022 is closed. Pages and errors say "event loop" for the one of asyncio. The guide says that Pydantic AI raises where cantus ends the run, and that
    `generate(str)` drops roles only for now. ADR-0016 says that no seed is set on MLX's thread.

## 3. Cut of the whole epic (lapsed with the split)

Nine tickets, one above "about 8", so in two batches. Ids from T-0104 on are given when the user has approved. Each brings its pages, its lines of the guide and its stage 8.

| | Ticket | Shows | Rows and rules | Criteria | After |
|---|---|---|---|---|---|
| | **First batch: a model answers, and nothing old breaks unseen** | | | | |
| A | Python 3.12, `outlines` apart, `0.8.0.dev0` | the wheel installs on 3.12 to 3.14 with `pip` | K1 to K4, K7, K8 | 19 | |
| B | Reading a reply; the format rule in today's prompt; `MLXChatModel`'s end and limit | **a local model ends a run, for the first time** | P; rules 11, 12, 15 | 22, first trial of 14 | A |
| C | The loop behind `run()` and `arun()`, synchronous code | Ctrl-C on Linux, macOS and Windows; `sqlite3`; an agent in a Tool. `step` and a `def` `_dispatch_tool` are still called, so no override is skipped | R1 to R5, R8 to R10, R12, W1, W7 to W10, W13, I1, I4 to I8, I10, I15 to I20, I22; rules 1 to 4, 6 | 01 to 04, 07, 08, 21 a, b | A |
| D | Asynchronous code: `async def` Tools and hooks, `_dispatch_tool`, the errors for old overrides | an async Tool; a loop that survives it | A1 to A5, A8, O1 to O3, O5 to O8, R6, R7, R11, W4, W16, I2, I3, I9, I11 to I14, I21; rule 9 | 05, 06, 10, 16, 17 | C |
| | **Second batch** | | | | |
| E | `allow_tool`; async Tools over HTTP, in adapters and workflows | a Tool that asks before it deletes | rule 8; A6, A7 | 11, 21 d | D |
| F | Models take turns | two agents on one MLX model; a server with a remote one | W3, W5, W6, W11, W12, W15; rule 5 | 09 | C |
| G | The prompt assembler and the conversation layout | a pirate; the trial again | M, D, O4, section 4; rules 10, 18 | 12 to 14 | D, F |
| H | Validated values, `max_retries` | a `Book` in a Tool; a run that ends after four mistakes | V, N; rule 7 | 15, 18 | D |
| I | Guide and CHANGELOG as a whole, records, Jupyter, the last run | the epic's last check | K5, K6, K9; A9, M9, V11; rules 13, 16, 17, 19 | 20, 21 c, e, 23 | all |

Every P2 of round 2 goes by its id into the ticket that has its row; the ticket files list them.

## 4. One epic? (Q9): the advice was to split; the user did

Before the attack this section said: one epic, unless a fresh agent finds several new faults of behaviour in the rules of the runner; then the runner becomes an epic of its own. It found five P1 there (rules 1 to 6), on top of about 16 of round 2's 29. Each round of repairs has brought new ones. The condition is met.

**What splits well.** Most of what students gain does not need the runner. On today's synchronous loop a Tool, a hook and a check already run on the caller's thread, and Ctrl-C already stops them.

| | First epic, for v0.8.0 | Second epic, the async core |
|---|---|---|
| Holds | Python 3.12 and `outlines` (A); reading a reply, the format rule, `MLXChatModel` (B); the prompt assembler and the conversation layout, `def` only; validated values and `max_retries` (H); `allow_tool`, `def` only; pages and guide | the background loop, `arun()`, `async def` Tools, hooks, seams and `_dispatch_tool`, turns of models |
| Shows | a local model that uses a Tool and answers; a check before each Tool; an own prompt | a bot that answers several people at once |
| Tickets | about 6 | about 4 or 5, after a stage 1 of its own |
| Faults known | attack P1 2 to 5; P1 1, 6 and 7 need `async` and fall away | attack P1 6 to 10; rules 1 to 6 and `runner4.py` are its starting point |
| Adding the second later | `async def assemble` and `async def allow_tool` widen what is allowed | `_dispatch_tool` becomes `async def`: old overrides break there, not in v0.8.0 |

**What it costs.** Two releases with breaking changes instead of one. Bots wait for the second. The rows of the first epic have been through two rounds, but its `def`-only forms and `allow_tool` have not; it needs a short spec of its own, cut from this one, and a review of it.

**For one epic.** The user wanted the whole; one release breaks old code once. The runner's repairs are known one by one, and four of the attack's five are gaps of the prototype or of one sentence, not of the idea.

## 5. What the attack found (open)

P1, by the numbers of the report: 1 a `def` that returns a coroutine passes the check of `super()`; 2 `class Careful(Agent, Mixin)` never calls the mixin's `allow_tool`; 3 arguments can change after the check, or be used up by it; 4 what the check receives after a `pre_hook` that returns no dict, or leaves out a default; 5 rule 8 has no rows and no criterion;
6 under `arun()` a swallowed cancel lets the run go on; 7 `sys.exit()` in synchronous code under `arun()` becomes an observation; 8 a run that did nothing wrong gets another's `SystemExit`; 9 rule 4 and `run_in_executor`; 10 the runner's own locks can stay taken on 3.14. The 23 P2 are in the report. Whatever epic takes a rule takes its findings with it.
