# Epic 0003: rules for its tickets

Every ticket of this epic reads this file first. Section 2 changes the frozen spec and wins over it. **Status 2026-12-31: proposal. The user has not yet confirmed section 1 or the cut in section 3, and no reviewer has read section 2.**

## 1. What the user still decides

| # | Point | In the spec | State |
|---|---|---|---|
| Q1 | A model that does not say `in_process = False` answers one call at a time; remote ones side by side | yes | to be confirmed |
| Q2 | No cooperative stop for Hugging Face generation | yes | to be confirmed |
| Q3 | Synchronous hooks, seam methods and the model call run like Tools, not on the loop | yes | to be confirmed |
| Q4 | What may stand around the JSON object of a reply (N+; the committee: 5 to 0) | yes, with a list of consequences that rule 11 corrects | asked by the coordinating session |
| Q5 | A central place for a student's check, `allow_tool` (the committee: 3 to 2 for a central place) | no: rule 8 | asked by the coordinating session |
| Q6 | After `pre_hook` only changed values are validated | yes | to be confirmed |
| Q7 | The Charter's sentences on Gemma and Colab are marked as deferred, by a ticket | K9 | to be confirmed, with the way (rule 19) |
| Q8 | Download of Qwen3 1.7B, about 1 GB, kept until the epic's last check | AC-14 | asked by the coordinating session |
| Q9 | 29 P1 after round 2, threshold 5: keep one epic? | `review/round-2.md` | to be asked |

## 2. Changes to the frozen spec

1. **Over (I19, "A run is over").** A run ends what it started only when it was interrupted, cancelled or failed. After a normal return, work that a Tool started goes on and may ask agents; its synchronous code then gets threads, because the caller is gone. A call that is still queued when its own run is over does not begin.
2. **Context variables (W10, B12).** What synchronous code sets is seen by the following steps of the run and, under `run()`, by the caller afterwards, as in 0.7.3. B12 falls away. A `Token` cannot be reset in another step; the guide says so.
3. **While `run()` waits (I1, I4, B16).** Any exception that is raised in the caller's thread, by a handler of SIGINT, SIGALRM or SIGTERM too, cancels the run, gives asynchronous code its 2 s and then leaves `run()` as it is. So a handler that calls `sys.exit()` ends in `SystemExit`; only a handler that returns ends in `KeyboardInterrupt`. While a synchronous Tool runs, an
   `Exception` from a handler is that Tool's error, as in 0.7.3. A handler that a Tool installs during the run stays installed. The wait for the clean-up comes in pieces of 0.1 s; one piece made Windows on Python 3.12 miss a second Ctrl-C (`reports/ctrl-c-probe/`). `sys.exit()` in one run cancels the others on the same loop; they have the same 2 s and get T2.
4. **A subclass's own `arun` (O6).** When it calls `run()` of the same object, `run()` raises `RuntimeError`: `<Class>.arun calls run(), which calls arun() again. Call "await super().arun(...)" instead.` New line of the breaking changes.
5. **In-process models (W1, W3, W5, W7, W11, R11).** The columns "under `arun()`" hold for an `arun()` that is not inside a `run()` on the loop; inside one, R11 decides: the caller. Locks and threads belong to the identity of the model object, never to `==` or `hash`: the loader's `ModelHandle` has no hash. They are not stored on it, so `deepcopy` of an agent goes on working.
   An object that cannot be watched keeps its lock until the process ends. A call from inside a generation of the same object does not use the kept thread, and its right to pass ends with that generation. The lock is held by a `with` statement or an equal that leaves no gap for an interrupt. Known limits: two handles around one `.model`; two models that ask each other
   from two threads wait for ever. T9 ends with: `If this model is on a server, set in_process = False on it.` "Once per wait" is what cantus issues; Python's filter may show it once.
6. **Ctrl-C under `arun()` (new rows).** In `asyncio.run(agent.arun(...))`: `KeyboardInterrupt` at once, a synchronous Tool goes on until the process ends. In a Jupyter cell with `await`: the numbers are in `reports/prototype-loop/results-kernel.txt`, last part; the page gives what the finished code shows. R12 holds where the thread has no running loop; in a notebook a Tool uses `other.run()`.
7. **After `pre_hook` (V4, V5, V8).** A Tool whose class overrides `validate_args`, an imported one included, gets the whole dict through that method again; only the default validates value by value. An argument with a default that the hook leaves out gets the default unconverted. The rule for values is one: the body receives the attribute of the validated model. For a type in neither V1 nor V2,
   and for one with a serializer, that can differ from 0.7.3 (B2). A returned instance stays an instance in the stream (B13).
8. **A central check, if the user wants it (Q5).** `Agent.allow_tool(self, tool_name: str, args: dict) -> bool`, `def` or `async def`, called for each Tool call after validation and `pre_hook`, before the Tool; the default returns `True`. It is synchronous code in the sense of the terms. `True`: the Tool runs. `False`: `ToolErrorObservation`, `not allowed`, not counted. An `Exception`: `ToolErrorObservation`, as from
   `pre_hook`. Anything else: `TypeError` out of `run()`. T5 and B5 then name it in place of `pre_hook`. Limits: not over HTTP, not for a direct call, not in an overridden `_dispatch_tool` without `super()`, not for an agent inside a Tool. ADR-0015's permission seam can call it as its default. **If the user does not want it,** T5, B5 and the guide say instead: a `pre_hook` belongs on every Tool, must
   return the arguments, and cannot be put on an imported Tool.
9. **T10 (O7, O8).** It is raised for a result that, once awaited if it can be, is no `Observation`. A `def` that was set later and returns an `Observation` or the coroutine of `super()` works.
10. **Rows 5 and 8 of section 4.** The text is `"\\n".join(repr(x).splitlines())`, so that no object can open a new line. The trust boundary "with line breaks escaped" holds with that. Fixture: an object whose `repr` has four lines.
11. **What becomes a call (P4, trust boundaries).** Every reply that holds nothing but the page's object, with thinking, a fence or stray brackets around it, is a call; 0.7.3 took only the bare object. The two shapes that the spec names are not the only ones, and the likeliest is the fence. The pages say that reading a reply is no check of permission.
12. **Where MLX replies end (3.5a, P4).** `MLXChatModel` stops at the model's end tokens, `chat` and `stream` alike, and cuts no text; the ticket finds out how `mlx-lm` takes them. A marker as text inside an answer stays. New line of the breaking changes.
13. **Breaking changes that the table lacks:** what `validate_args` returns; rules 4 and 12; `StopIteration` of a model (I17); replies in P8, `bytes` among them; async callables in `cantus.workflows` (A7); a warning on `fork` after the first `run()`. B9: not "in a row" but "without a success of that Tool in between". The page on Tools says first that `async def` needs 0.8.0: 0.7.3 reports success and never runs it.
14. **Criteria.** Times count from the moment the signal is sent; the limits are those of `reports/ctrl-c-probe/` plus 0.5 s. "Grows by at most one" holds for I1 to I5, I18 to I20, watched for ten steps. I20: 500 tries, of which at least 100 must end in `KeyboardInterrupt`. A thread is told by its object, kept alive, not by its number. T9 is watched for 11 s. A model's thread is gone 1 s after its object. `step()` is
   tested for R3, W1, W3, I1, I2, M4 and T1. AC-08's first half allows 1.5 s. Its control and that of AC-04 are scripts of `reports/ctrl-c-probe/`, not changes of the runner. "Equal streams": the types' names and the fields, for a failed validation without the type. The other gaps of round 2, F13 to F27 of axis 2, are listed in the test plan of the ticket that meets them.
   The trial on Linux and Windows is done.
15. **AC-14 (b).** The twelve questions of `reports/prompt-trial/loop.py`, and four for two Tools in a row: "Add 12 and 30, then add 8 to the result." (50); "Find the shelf of Emma, then the shelf of Dune." (B-09, C-12); "How warm is it in Kaohsiung, and how warm in Hualien?" (27, 20); "加 5 和 6，再把結果加 9。" (20). As wanted: a final answer that holds the facts, after
   the Tools were used as often as needed. Limit: at least 9 of the 12 and 2 of the 4; 0.7.3 must stay at 2 or fewer of the 16. If the trial before the tickets misses it, the user hears that before any ticket starts.
16. **Real surfaces (AC-21).** (c) the cell without an interrupt runs on for 3 s; `interrupt_kernel` counts as sent when it returns. (d) 0.7.3 answers the same request with an error. (e) the question is the first of `loop.py`, three tries, two must hold "27". uvicorn's handler is not part of I4. A7 for MCP is tested with a stand-in for the SDK. AC-19 searches for `3.10` and `3.11` in the files of K1 and lists each hit that stays, with its reason.
17. **Pages.** Before a page is written, the ticket's test plan lists its sentences; the reviewer judges against that list. "Its code runs in CI" holds for pages that are in the CI list today and for the new one; ADR-0003's skips stay. Also to change: `core/agent.md:58` and `:74`, `cookbook/errors.md:216`, `:236-246` and `:254`, `README.md:61`, `quickstart-agent.md:9`, `protocols/tool.md:7`, `protocols/workflows.md:113` and `:215`, the table in `protocols/serve.md`.
   3.12 is the minimum, 3.13 stays the recommendation (ADR-0019). The advice `max_iterations=12` leaves the docstring and its test (OQ-015). The dashboards name both new observations with their Tool.
18. **Small rules.** T8 covers any async callable in `cantus.workflows`. D4: system messages of the assembler that do not stand first stay where they are. `Message` with a `content` that is no `str`, or an unknown role: T6. An `async def assemble` in a subclass calls `super().assemble(context)` without `await`; the page shows it.
19. **Records.** ADR-0017 gets a note that the Gemma epic of its list has no trigger while Colab is deferred. The Charter is changed through `/grill-with-docs`; the user's words of 2026-12-27 are the content (Q7). OQ-010's resolution points to rule 7, OQ-022 is closed. Pages and errors say "event loop" for the one of asyncio. The difference to Pydantic AI (it raises when retries are used up, cantus ends the run) and that
   roles are dropped for `generate(str)` only for now stand in the guide. ADR-0016 says that no seed is set on MLX's thread.

## 3. Proposed cut (stage 4, not approved)

Names, order and what each shows. Ids from T-0104 on are given when the user has approved.

| | Ticket | Shows | Rows and rules | After |
|---|---|---|---|---|
| A | Python 3.12, `outlines` apart, `0.8.0.dev0` | the wheel installs on 3.12 to 3.14 with `pip`; CI is green | K1 to K4, K7, K8 | |
| B | The loop behind `run()` and `arun()` | Ctrl-C, notebook, nested agents, one Tool with `sqlite3` | R, W1, W4, W7 to W13, I; rules 1 to 4, 6, 14 | A |
| C | Models: turns, threads, messages | two agents on one MLX model; a server with a remote one | W3, W5, W6, W11, W12, W15, D; rules 5, 12 | B |
| D | `async def` Tools and hooks, the check | an async Tool in an agent, over HTTP, refused by an adapter | A, O1, O2, O5 to O8; rules 8, 9, 18 | B |
| E | Validated values, `max_retries` | a `Book` in a Tool; a run that ends after four mistakes | V, N; rule 7 | B |
| F | The prompt assembler, the default prompt, reading a reply | **a local model answers with a Tool, for the first time** | M, O3, O4, P, section 4; rules 10, 11, 15 | C |
| G | Ctrl-C and Jupyter on real systems | the finished wheel on Linux, macOS, Windows, in a kernel | AC-21 a to d; rule 16 | D, E, F |
| H | Pages, guide, CHANGELOG, records, the whole run | the epic's last check | K5, K6, K9; rules 13, 17, 19; AC-21 e | G |

Eight tickets, at the limit of "about 8". B is the largest and holds what the others stand on.
