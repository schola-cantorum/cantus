# Epic 0003 — async core: converged requirement (stage 1)

> **Later on 2026-12-31 the epic was split and paused: `README.md`.** This file is the requirement of the whole as it was before.

## Changes since 2026-12-05 (written 2026-12-31; wins over everything below)

**The user's words.** Relayed by the coordinating session on 2026-12-31. The question was shown below a table of the scope: async core with
`agent.run()` as before, Ctrl-C and Jupyter; Tools as `def` or `async`; the way the prompt is put together can be replaced; Tools receive
validated objects, not a dict, which breaks old code; `max_retries` takes effect; minimum Python 3.12 and `outlines` optional; not included:
MCP and Tools over HTTP (epic 0004), the bot interface. Question:

> 1. **預設 prompt 要不要告訴模型「請用 JSON 回答」？** 現在沒有寫，所以真的模型可能不照格式回答，agent 就跑不起來。**建議要**，並用本機模型實測；手邊有 API key 的話，也可以由你試一次。
> 2. **v0.8.0 什麼時候發佈？** 它會放棄舊版 Python，也會影響舊程式。**建議排在寒暑假**，不在學期中；做好但還沒放假，就先等。
> 3. **測試計畫要不要繼續由委員會審定？** 你先前的授權只到 epic 0003 開始為止。**建議繼續**；規格、會影響舊程式的改變、合入和發佈，仍由你決定。
> 4. **原本要在 Colab 上做的驗證怎麼辦？** Colab 已延後。**建議改在這台電腦的 Jupyter 上測**，並在說明裡寫明 Colab 沒有驗證過。
>
> 你同意後，下一步是寫規格並做對抗式審查，完成後再請你確認，那時仍然不會動程式。這幾項會一起放進同一份規格；如果拆票時超過約 8 張，我會先問你要不要分批。
> 四件事都照建議，並開始寫 epic 0003 的規格嗎？

Answer: 「都照建議，開始寫」.

**What no longer holds below**, each line compared with `main` at `6293b0a5`:

| Below | Now | Source |
|---|---|---|
| v0.8.0 waits for the default loop on Colab | It does not. It is published in a school holiday; if the work is ready earlier, it waits | user, 2026-12-27 and 2026-12-31 |
| The default prompt follows the user's Colab probe; else a Gemma epic | No probe, no Gemma epic. The default prompt states the answer format, tried with models on a computer | user, 2026-12-31 |
| "Reproduces today's prompt" as the other branch | Falls away with the probe | the same |
| Stage 8 on Colab | A real Jupyter kernel on this computer. Colab is named as not verified | user, 2026-12-31 |
| CI matrix gets 3.13 and 3.14 | 3.13 to 3.15 are there. A Windows job for Ctrl-C is still missing | `.github/workflows/test.yml:62`; T-0072 |
| (absent) | Minimum Python 3.12; `outlines` in an extra of its own with a lower bound above the release of 2024 | ADR-0019 |
| Correct `errors.md:49` ("raise `max_retries`" for `unknown_tool`) | Done: the page says `max_iterations`. What has to change now is every sentence that says `max_retries` does not bound the loop (`docs/site/core/agent.md:64`, `docs/site/quickstart.md:55`, their mirrors) | *read* |
| `max_iterations=12` docstring at `agent.py:235-240` | Unchanged in content, line 240. The advice was never seen to help (OQ-015) | *read* |
| Test plans: approved by the user | Settled by the committee, for this epic's tickets | user, 2026-12-31 |
| ADR-0016: tests on Python 3.10 to 3.14 | 3.12 to 3.15 | ADR-0019 |
| ADR-0016: `Thread.is_alive()` is wrong before 3.13 | Still true for 3.12 | *read* |

Everything else below still describes what is on `main`: the loop, `validate_args`, the hooks and the dispatch guard have not changed in
behaviour since 2026-12-05. Install hints were done by epic 0002 (OQ-012) and were never part of this file.

**What the prototypes showed** (`reports/prototype-loop/`, all *run*). They support the design of the background loop and raise a question
about one part of it, where synchronous Tools run; see that folder's README.

**Gaps found in this file.** It does not say what happens to `Agent.step`, which is public and documented as the decision function, or to a
subclass that overrides `step` or `_build_prompt`. `docs/site/protocols/identity.md:115` teaches a call of `_build_prompt`.

---

Converged in a `/grill-with-docs` session on 2026-12-05; the user confirmed shared understanding on
2026-12-05 after a `harness-challenger` gate whose objections were all taken up below. This file is
the input to `/to-spec`; it does not replace the spec. Where it says "the spec states", the spec must
turn the line into acceptance criteria and traceability rows.

Research: `docs/research/2026-11-12-sync-run-wrapper.md`, `docs/research/2026-12-05-retries-and-sync-async-seams.md`.

## Epic map decided in this session

ADR-0017's single "async core" epic is delivered as several epics, referred to by name:

1. `0002-serve-hardening` — first; its own requirement file.
2. `0003-async-core` — this file.
3. `0004-async-surfaces` — MCP adapters (ADR-0016) and HTTP dispatch through the dispatch loop step
   (OQ-019, decided: validate, `pre_hook`, run, `post_hook`; validation failure → 422). Needs its own
   stage 1 for the MCP public API (session lifetime, transport, `mcp` lower bound) and the remote
   tool-description input from `chain-analysis.md:168`.
4. A Gemma prompt epic, only if the OQ-015 Colab probe shows the prompt-assembly default of 0003
   cannot make Gemma run the loop by itself.
5. OQ-011's worker epic (channel cookbooks teach `await agent.arun()` there, not here).
6. Then tool calling and the rest in ADR-0017's order.

Epic size rule (retrospective decision 11): a soft cap of about 8 tickets checked at stage 4, plus a
high round-2 P1 count at stage 3 as a split signal.

Release: v0.8.0 is not published until the default loop runs on Colab (Charter item 2); no Charter
exception is taken. Main's version becomes `0.8.0.dev0` with this epic's first merge (retrospective
observation 15).

## Scope

### Background loop runner and `run()` (ADR-0016)

`Agent.arun` is the only implementation; `run()` submits to one process-wide, lazily started
background loop thread. The spec covers every item of ADR-0016's "Required behaviour":
`contextvars.copy_context()`, polling wait, cancel-then-bounded-wait on any `BaseException`, SIGINT
chaining and restore, the re-entrancy error when `run()` is called from the loop thread, `to_thread`
for synchronous work, MLX on one dedicated thread that loads the model and seeds its state, avoiding
mlx 0.32.0 (a dependency-bound change, so stage 7 applies), no `nest_asyncio` dependency and working
when a notebook applied it.

Added in this session:
- A `CancelledError` the caller did not request is raised to the `run()` caller as a cantus
  `RuntimeError` subclass, chained with `raise ... from`; a caller-requested interrupt stays
  `KeyboardInterrupt`. The name is the spec's.
- One lock per model handle, so an interrupted generation still running in a worker thread does not
  overlap the next call; cooperative stop for Hugging Face generation (a stopping criterion reading a
  cancel flag), so an interrupt stops GPU work.
- Sync Tools now run off the caller's thread. A Tool holding a thread-bound object created in the
  notebook (for example a `sqlite3` connection with `check_same_thread=True`) fails; the migration
  guide says so with that example. This is a consequence of ADR-0016's design, not of `to_thread`.

### Loop steps and seam injection (ADR-0015)

The loop is split into **loop steps** (glossary term; "stage" is reserved for the delivery pipeline).
Seams are a `Protocol` plus a default class passed to `Agent(...)`; subclassing the default is
allowed.

Seam methods may be sync or async: the loop calls the method and awaits the result if it is
awaitable (OpenAI Agents SDK / ADK style), with no thread hop. Documentation states that a slow sync
seam blocks the event loop under `cantus serve`, that a subclass overriding a sync default method
keeps it sync (implement the Protocol directly for an async seam), and that seam code must not call
`run()` (re-entrancy error). `pre_hook` and `post_hook` follow the Tool rule below.

### Prompt assembler (the first seam)

- `Agent(..., prompt_assembler=...)`, Protocol `PromptAssembler`, default `DefaultPromptAssembler`.
- Input: one `PromptContext` object with fields `state`, `tools`, `soul`. Later epics add fields
  (Agent Skills, context view) without changing the signature.
- Output: `list[Message]`, reusing the provider `Message` type. Native tool schemas are not part of
  this output; they belong to the tool-calling seam.
- Delivery to the model in this epic: for a `ChatModelAsHandle` model the messages are passed
  through with their roles; for `generate(str)` they are joined in order and roles are dropped,
  documented as temporary until a later epic changes `ModelHandle`.
- The default's content follows the OQ-015 Colab probe (`.scratch/probes/oq015_colab_probe.py`,
  run by the user): if an output-format instruction makes Gemma run the loop, the default adds it and
  places the Soul in a system message; otherwise the default reproduces today's prompt and the Gemma
  epic carries the fix. "Reproduces" means: for the same event stream, the same string, checked
  against a fixture, not a whole-run comparison.
- The `Agent.run` docstring advice `max_iterations=12` for E2B (`cantus/core/agent.py:235-240`) and
  its test stay as they are in this epic unless the probe result changes the default.

### Tools

Tools may be `def` or `async def`. Sync Tools run through `asyncio.to_thread`; async Tools are
awaited. `pre_hook` and `post_hook` follow the same rule.

### Dispatch and validation (OQ-010, OQ-013)

- Tool bodies receive validated values: a parameter annotated with a Pydantic model receives the
  model instance, not `model_dump()` (breaking; CHANGELOG and migration guide). `validate_args`'s
  return changes accordingly.
- `pre_hook(**args)` keeps its signature and receives the validated values. Its existing contract
  stays: a `dict` return replaces the arguments, a non-dict return is passed as the single
  positional argument. After `pre_hook` returns a `dict`, the arguments are **validated again**, so
  the body always receives instances. The schema always comes from the Tool.
- `_dispatch_tool(self, action)` keeps its signature and becomes `async def`; it stays the supported
  override point until the permissions epic. A subclass defining a sync `_dispatch_tool` raises
  `TypeError` at class definition, with a message showing
  `async def _dispatch_tool(self, action): obs = await super()._dispatch_tool(action)`. The existing
  guard against `_dispatch_skill` stays; its message is updated in the same change.

### `max_retries` (OQ-010)

| Failure | Observation | Counted against `max_retries`? |
|---|---|---|
| `validate_args` fails (before or after `pre_hook`) | spec decides; today `ToolErrorObservation` (`agent.py:497-501`) | yes |
| `post_hook` returns `Result(ok=False)` | `ValidationErrorObservation` | yes |
| Model output does not parse (`json_syntax`, `missing_field`, `unknown_tool`, empty final answer) | `ValidationErrorObservation` (`action_parse`) | no; bounded by `max_iterations` only |
| `pre_hook` raises | `ToolErrorObservation` | no |
| Tool body raises | `ToolErrorObservation` | no |

- Counted per Tool name; a success of that Tool resets its count (Pydantic AI semantics).
- `max_retries=0` ends the run at the first counted failure.
- On exhaustion the run ends with a new terminal observation, like `MaxIterationsObservation`, not
  an exception. This knowingly differs from Pydantic AI, which raises; the spec says so.
- ADR-0015's `RunEnd` row gains this end condition.
- `docs/site/cookbook/errors.md:49` (advice to raise `max_retries` for `unknown_tool`) is corrected.

### Verification surfaces (stage 8, ADR-0018 as amended by T-0031)

- Colab (by the user): `run()` in a notebook with a scripted model, interrupt, with `nest_asyncio`
  applied; one real-model load-and-generate through `arun`; plus the prompt-assembler default per the
  probe result.
- Windows Ctrl-C: a `windows-latest` CI job installing the built wheel and interrupting a real
  subprocess, which counts as stage-8 evidence under T-0031's amendment of ADR-0018. Feasibility
  probe on 2026-12-05: both delivery methods interrupted a `run()`-shaped child in about 1 s on
  Python 3.10 and 3.13, and the no-signal control timed out (run 47506953655; evidence in
  `reports/windows-ctrl-c-probe/`). Manual Windows
  verification is not done.
- macOS and Linux: the installed build in a real process, per ADR-0018.
- CI matrix extension to Python 3.13 and 3.14 and to Windows is in scope (workflow change, stage 7).

### Trust boundaries (retrospective observation 16)

The spec lists them: student Tool and seam code running on the background loop thread; notebook
state shared with that thread. HTTP and MCP boundaries belong to 0002 and 0004.

## Out of scope

- Codemod (OQ-014): decided at the alias-removal epic's stage 1.
- Channel cookbooks (moved to OQ-011's worker epic; ADR-0016 amended).
- Async model-provider interface: providers stay sync behind `to_thread`.
- Serve hardening (0002), MCP and HTTP dispatch (0004).

## 給使用者（zh-TW）

這份是 0003-async-core 在 stage 1（2026-12-05）收斂出來的需求，給 `/to-spec` 當輸入，正文以英文為準。重點：`arun` 是唯一實作，`run()` 透過一條背景 event loop 執行緒包裝它，ADR-0016 的每一項要求都要進 spec；loop 拆成 loop steps，第一個 seam 是 `PromptAssembler`（輸入 `PromptContext`、輸出 `list[Message]`）；tool 和 seam 都可以是 sync 或 async；tool body 改收驗證後的 Pydantic instance，pre_hook 回傳 dict 後會再驗證一次；`_dispatch_tool` 改成只能用 `async def` override；`max_retries` 依上表計數，用盡時以終止 observation 結束 run。預設 prompt 要不要加輸出格式指示，等你在 Colab 跑完探測再定；Colab 跑不起完整 loop 就不發 v0.8.0。
