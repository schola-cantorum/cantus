# Open questions

Architecture-level decisions that are deferred. Distinct from a ticket with `status: pending`: those
exist and are paused, these are not yet tickets because something upstream has to settle first.

Each entry records why it was deferred, the evidence behind that call, what it blocks, and the
condition that should bring it back. Number them `OQ-001`, `OQ-002`, … and keep resolved ones in
place with their resolution, so the reasoning survives.

Entries follow this shape:

---

## OQ-NNN — <the question, as a question>

**Deferred on:** YYYY-MM-DD
**Status:** open | resolved

**Reason.** Why this cannot be decided yet. Name what has to happen first.

**Evidence.** What is already known, with `path:line`, command output, or an external source for
each claim. Say which claims are verified and which are inferred.

**Blocks.** What downstream decisions or pipeline stages wait on this. List the candidate options
already ruled in or out.

**Not blocked.** What is already settled despite this question being open, so the deferral does not
stall more than it has to.

**Revisit when.** The condition that should bring this back — not a date, a state.

---

## OQ-001 — Which harness verifies stage 8 for cantus's non-browser surfaces?

**Deferred on:** 2026-11-10
**Status:** open

**Reason.** Stage 8 requires verification against the surface that runs the behaviour, and
`docs/agents/workflow.md` asks for the non-browser harness choice to become an ADR. cantus has three
such surfaces: the `cantus` CLI, the `cantus serve` daemon with its channel gateways, and the
Textual TUI. No post-migration epic has needed stage 8 yet, so no choice has been tested in practice.

**Evidence.** Candidates already exist in the test suite (verified by listing): `tests/cli/` runs the
real CLI in a subprocess, `tests/serve/` drives the FastAPI app, and the TUI tests use Textual's pilot.
Whether these count as "the real surface" for stage 8, as opposed to integration tests, is inferred,
not decided.

**Blocks.** Stage 8 of the first epic that changes CLI, serve or TUI behaviour. Ruled in: the
existing subprocess/app/pilot harnesses. Ruled out: `agent-browser` alone, because it reaches only
browser surfaces (the VitePress docs site).

**Not blocked.** Lightweight-path tickets that only touch documentation verify against the built docs
site; release smoke stays the three-OS install matrix.

**Revisit when.** An epic with a channel-gateway criterion against a real chat platform reaches
stage 2. Superseded condition (until 2026-12-05): the first epic touching the CLI, `cantus serve`, a
channel gateway or the TUI reaches stage 8.

**Note (2026-11-12).** ADR-0016 adds a fourth surface: notebooks (Jupyter and Colab). Its tests drive
a real kernel through nbclient, and its stage 8 checks Colab and Windows interrupts by hand.

**Note (2026-11-17).** [ADR-0018](../docs/adr/0018-stage-8-runs-the-real-process.md) (proposed,
written by T-0006) records the harness epic 0001 uses for five surfaces: a script in a subprocess, a
notebook kernel and Colab, a real `cantus serve` process, `cantus tui` against it, and a dependent
package in a fresh environment, each on an installed build. Once accepted it replaces "Ruled in"
above: the in-process app and pilot tests stay CI tests and are not stage-8 evidence (and
`tests/cli/` runs mostly in-process, not in a subprocess as the Evidence paragraph says). The epic's close-out
decides whether the ADR becomes the general rule. This question stays open until then, and for
channel gateways against a real chat platform (see OQ-011).

**Note (2026-12-05, recorded by T-0031).** ADR-0018 is accepted as the general stage-8 rule for the
script, notebook, `cantus serve`, `cantus tui` and dependent-package surfaces, with an amendment that
lets a CI job on the target operating system count under stated conditions. It replaces "Ruled in"
above, the Reason's sentences about `docs/agents/workflow.md` and about no epic having needed stage 8,
and the Blocks line about CLI, serve and TUI. This question now covers only channel gateways against a real chat platform (see OQ-011).

---

## OQ-002 — What common shape do student-overridable seams take, and how does the Charter change to allow them?

**Deferred on:** 2026-11-11
**Status:** resolved (2026-11-12)

**Resolution.** Settled in a `/grill-with-docs` session on 2026-11-11 and 2026-11-12 (T-0005).
The Charter now states the seam principle instead of listing protocol kinds, adds the small-model
constraint, and states that channel gateways never run an agent, with the wiring written by
students (`AGENTS.md`, "What it must do" items 2 and 3). The seam shape is a `Protocol` plus a default class passed to `Agent(...)`,
with subclassing allowed; hooks observe or intercept, seams replace strategies. The seven seams and
the lifecycle event list are in ADR-0015; the async core with a synchronous `run()` on one
persistent background loop is ADR-0016, with evidence in
`docs/research/2026-11-12-sync-run-wrapper.md`; the Skill to Tool rename and the epic order are
ADR-0017. All three ADRs are `proposed`. The epic order in ADR-0017 is a delivery order; the order
in which students learn these concepts is decided separately by the tutorial.

**Reason.** The user's direction (conversation of 2026-11-11) is that cantus stays a lightweight,
teaching-first agent framework whose defaults align with mainstream agent harnesses, while students
override behaviour in code: the framework supplies a seam and a default implementation, the student
designs the replacement, in the spirit of FastAPI. OQ-003 to OQ-009 each add such a seam. Before any
of them is specified, three upstream decisions must settle, and the first is a Charter change that
goes through `/grill-with-docs`.

1. The Charter limits the public API to "two protocol kinds (Skill, Memory)" (`AGENTS.md:50` at
   `99dd06b`, before T-0005 rewrote it).
   New seams for context, permissions, sessions and subagents contradict that wording.
2. One seam shape for all of them — strategy objects injected into `Agent(...)`, `Protocol`
   classes, or hook functions — so the API does not grow a different mechanism per feature.
3. The order of epics, which should follow the order in which students learn these concepts.

**Evidence.**
- Verified: `Agent` has three fields, `model`, `registry`, `soul` (`cantus/core/agent.py:79-81`);
  the loop hard-codes build prompt → generate → parse → dispatch in one method with no extension
  point (`cantus/core/agent.py:133-163`). Every seam below needs this loop split into replaceable
  stages first.
- Verified: `Agent.run` is synchronous, while channel `send` is `async`
  (`cantus/serve/channels/telegram.py:121`). Students wiring a channel plugin, and parallel subagents,
  both meet this boundary.
- Verified: serve and channels deliberately do not call `Agent.run`; channels only enqueue events
  (`cantus/serve/channels/telegram.py:105`). The user confirmed this is intended: wiring a channel
  to an agent is a student exercise, a plugin, not a framework gap.
- External: the industry framing is "Agent = Model + Harness", the harness being the prompt, tools
  and middleware around the model loop
  ([LangChain overview](https://docs.langchain.com/oss/python/langchain/overview)); component
  taxonomies vary between sources ([Atlan](https://atlan.com/know/what-is-an-agent-harness/),
  [arXiv 2608.01918](https://arxiv.org/pdf/2608.01918)).

**Blocks.** OQ-003 to OQ-009; any spec that adds a seam to `Agent`.

**Not blocked.** Lightweight-path maintenance; documentation of the current API; the serve/channel
plugin stance.

**Revisit when.** The user starts the Charter revision through `/grill-with-docs`.

---

## OQ-003 — How does cantus adopt Anthropic Agent Skills while letting students redesign skill loading?

**Deferred on:** 2026-11-11
**Status:** open

**Reason.** The user intends "Skill" to mean the Agent Skills open standard (a `SKILL.md` folder,
loaded progressively), not a callable tool. Decided direction: default to the standard format; which
skills are loaded, and whether at all, is decided by student code; how skills are read, used and what
they may contain is something students design by overriding the default. Not yet decided: the rename
of today's tool-style `Skill`, and the loading mechanism.

**Evidence.**
- Verified: today's `Skill` is a callable tool registered into the process-wide registry
  (`cantus/protocols/skill.py:35-65`, `cantus/protocols/skill.py:107-116`).
- External: Agent Skills was published by Anthropic in December 2025 and is read by Codex CLI
  (`.agents/skills/`) and Gemini CLI; tools load only name and description up front and the body on
  demand ([portable SKILL.md](https://codex.danielvaughan.com/2026/05/05/agent-skills-open-standard-portable-skills-codex-cli-cross-agent/),
  [progressive disclosure](https://www.newsletter.swirlai.com/p/agent-skills-progressive-disclosure)).
  These are secondary sources; adoption counts differ between them and are not relied on.
- Inferred: skills often ship scripts that assume file-system and code-execution tools, which cantus
  does not provide; this raises a safety question for students (see OQ-008).

**Blocks.** Choices still open:
- Rename the tool-style `Skill` (for example to `Tool`). This is a breaking change to contract
  surface: ADR, CHANGELOG entry, migration guide, a deprecation alias period, and every executable
  tutorial and notebook updated (ADR-0003).
- Progressive-disclosure mechanism: a built-in "load skill" tool, or injection into the system prompt.
  Skill descriptions consume context, which ties this to OQ-006.
- Whether cantus ships file-system or script-execution tools at all.

**Not blocked.** The direction itself (default to the standard, student-overridable loading).

**Partly settled on 2026-11-12.** The callable is renamed **Tool** in two releases: v0.7.0 adds `Tool`,
`@tool` and `register_tool` with deprecated `Skill` aliases; a later minor release removes the
aliases and `Skill` names an Agent Skill. `@tool` does not register globally; tools are passed as
`Agent(tools=[...])`; during the alias period an `Agent` without `tools=` still falls back to the
global registry with a `DeprecationWarning`. ludus keeps working through the aliases, pins
`cantus<0.8`, and migrates before the aliases are removed, using an internal migration document
(ADR-0017). Agent Skill loading is a seam whose default reads `SKILL.md` folders with progressive
disclosure (ADR-0015). Still open: the disclosure mechanism, and whether cantus ships file-system or
script-execution tools; both belong to the Agent Skill epic.

**Amended on 2026-11-12 (Tool rename epic, stage 1).** ludus does not pin `cantus<0.8`; it migrates
once v0.7.0 is published, because the async-core epic is expected to ship as v0.8.0 with the aliases
still present (ADR-0017).

**Revisit when.** The Agent Skill loading epic (seventh in ADR-0017's order) reaches stage 1.

---

## OQ-004 — How does a native function-calling path sit beside the text-JSON path?

**Deferred on:** 2026-11-11
**Status:** open

**Reason.** The text-JSON action protocol exists so small local models can run the loop; the user
wants it kept and a second path added that uses native tool calling like mainstream harnesses. The
two must coexist without forking the loop.

**Evidence.**
- Verified: the agent asks for `{"thought", "action"}` JSON in plain text and parses it
  (`cantus/core/agent.py:201-224`); a constrained-decoding grammar exists in `cantus/grammar/tool_call.py`.
- Verified: `ChatModel.chat` already accepts `tools` (`cantus/model/chat.py:84-89`), but
  `ChatModelAsHandle.generate` never passes them (`cantus/model/bridge.py:40-46`).
- Verified: the bridge was designed so that "Agent code stays unaware that Tier 2 even exists"
  (`cantus/model/bridge.py:9-12`); a native path breaks that premise.
- Verified: the MLX adapter reports `supports_tool_use = False` (`cantus/model/providers/mlx.py:47`).

**Blocks.** Choices still open: which path is the default; automatic fallback on
`supports_tool_use`; one EventStream representation for both paths; how `action_parse` feedback maps
onto native tool-call errors; parallel tool calls.

**Not blocked.** The text-JSON path stays.

**Partly settled on 2026-11-12.** Tool calling is a seam; its default uses native function calling when
the model reports `supports_tool_use` and the text-JSON protocol otherwise (ADR-0015). The other
choices listed under Blocks stay open for the tool-calling epic.

**Revisit when.** The tool-calling epic (third in ADR-0017's order) reaches stage 1.

---

## OQ-005 — Which lifecycle hook events does cantus expose?

**Deferred on:** 2026-11-11
**Status:** open — the event list is settled (ADR-0015); hook implementation is a future item by the
user's decision

**Reason.** The user wants lifecycle hooks but not urgently. The list of event points should still be
fixed early: OQ-006, OQ-007 and OQ-008 each need an interception point (before compaction, subagent
start/stop, permission request). If those are built as one-off seams, hooks would later re-cut them.

**Evidence.**
- Verified: hooks today are per-skill `pre_hook` / `post_hook` only (`cantus/core/agent.py:371-395`);
  there is no global or lifecycle event.
- External: the Claude Agent SDK fires events when a tool is about to run (`PreToolUse`), returns
  (`PostToolUse`), a subagent starts or stops, the agent is idle, or execution finishes
  ([Agent SDK hooks](https://code.claude.com/docs/en/agent-sdk/hooks)). Third-party guides also list
  `PreCompact`, `PermissionRequest` and `UserPromptSubmit`; the full list was not verified against
  the official reference.

**Blocks.** The shape of OQ-006, OQ-007 and OQ-008 seams.

**Not blocked.** Implementing hooks can wait; existing per-skill hooks keep working.

**Partly settled on 2026-11-12.** The event list is fixed in ADR-0015: twelve events, of which only
`PreToolUse` and `PermissionRequest` can intercept; per-tool (today per-skill) `pre_hook` and
`post_hook` stay. Hook
implementation remains a future item (ninth in ADR-0017's order).

**Revisit when.** The hook implementation epic reaches stage 1, or a seam epic needs an event the
list lacks.

---

## OQ-006 — What is the context-management seam, and what is its default?

**Deferred on:** 2026-11-11
**Status:** open

**Reason.** The user ranks context management as very important and wants students to write the
management policy; the framework must supply the seam and a default.

**Evidence.**
- Verified: every turn re-serialises the entire EventStream into the prompt with no budget
  (`cantus/core/agent.py:188-199`). The EventStream is both the full record and what the model
  sees, so compaction would erase trace evidence unless the two are separated.
- External: Anthropic reports that compaction alone was not enough for long tasks and used context
  resets with a structured hand-off artifact
  ([harness design](https://anthropic.com/engineering/harness-design-long-running-apps),
  [long-running agents](https://anthropic.com/engineering/effective-harnesses-for-long-running-agents)).

**Blocks.** Choices still open: separating "record" from "view sent to the model"; token budgeting
across providers whose tokenizers differ; the boundary with Memory (long-term store versus working
set); a default that works on small context windows (Gemma E2B, Colab T4).

**Not blocked.** Inspector and persistence keep reading the full stream.

**Partly settled on 2026-11-12.** Context management is a seam with a sliding window under a token budget
as its default, and `PreCompact` is its lifecycle event (ADR-0015). The choices under Blocks stay
open for the context epic.

**Revisit when.** The context epic (fourth in ADR-0017's order) reaches stage 1.

---

## OQ-007 — How do subagents work when the skill registry is process-wide?

**Deferred on:** 2026-11-11
**Status:** open

**Reason.** The user wants subagents managed by student code, with the framework supplying the
mechanism. A structural obstacle comes first.

**Evidence.**
- Verified: the default registry is a module-level singleton (`cantus/core/registry.py:78-83`) and
  `@skill` always registers into it (`cantus/protocols/skill.py:107-116`), so two agents in one
  process cannot see different tool sets through decorators.
- Verified: `Soul` has a `Handoffs` section that only becomes prompt text
  (`cantus/identity/soul.py:14`); there is no handoff mechanism.
- External: subagents are a default component in LangChain Deep Agents
  ([LangChain overview](https://docs.langchain.com/oss/python/langchain/overview)) and hook-visible in
  the Claude Agent SDK ([Agent SDK hooks](https://code.claude.com/docs/en/agent-sdk/hooks)).

**Blocks.** Choices still open: per-agent registries; nested traces; iteration budget passed down;
a Soul per subagent; whether a subagent is exposed to its parent as a tool.

**Not blocked.** Single-agent work.

**Partly settled on 2026-11-12.** The registry obstacle is removed by the rename: `@tool` no longer
registers globally and tools are passed as `Agent(tools=[...])` (ADR-0017). Subagents are a seam
whose default exposes a child agent to its parent as a Tool, with `SubagentStart` and
`SubagentStop` events (ADR-0015). The other choices under Blocks stay open.

**Revisit when.** The subagent epic (eighth in ADR-0017's order) reaches stage 1.

---

## OQ-008 — What is the tool-permission seam?

**Deferred on:** 2026-11-11
**Status:** open

**Reason.** The user wants permission policy written by students, on a framework-supplied seam.
Three mechanisms could overlap: `pre_hook`, a future `PreToolUse` (OQ-005), and a permission policy.

**Evidence.**
- Verified: a `pre_hook` that raises already blocks a call and becomes a tool error
  (`cantus/core/agent.py:371-395`).
- Verified: the "permissions" surfaced by serve and the TUI are an auth-configuration snapshot, not
  tool permissions (`cantus/serve/introspection.py:8`, `cantus/serve/introspection.py:241`).
- External: Claude Code keeps permission rules separate from hooks
  ([Agent SDK hooks](https://code.claude.com/docs/en/agent-sdk/hooks)).

**Blocks.** Choices still open: allow / deny / ask decisions; how "ask" reaches a human on CLI, Colab
and a channel plugin (ties to the sync/async point in OQ-002); safety of skill scripts (OQ-003).

**Not blocked.** Students can already block calls with `pre_hook`.

**Partly settled on 2026-11-12.** Tool permissions are a seam whose default allows every call and records
it. The seam owns the policy; a `PermissionRequest` hook answers only when the seam defers with
"ask", and `PreToolUse` is the only other intercepting event (ADR-0015). How "ask" reaches a human stays open for the permission
epic.

**Revisit when.** The permission epic (fifth in ADR-0017's order) reaches stage 1.

---

## OQ-009 — How are multi-turn sessions stored and scoped?

**Deferred on:** 2026-11-11
**Status:** open

**Reason.** The user wants session handling written by students, on a framework-supplied seam.

**Evidence.**
- Verified: each `Agent.run` builds a fresh `AgentState` (`cantus/core/agent.py:68-72`,
  `cantus/core/agent.py:130`); there is no conversation carried across runs.
- Verified: `JsonLinesPersistence` already persists an EventStream
  (`cantus/core/event_stream_persistence.py:29`); whether it can serve as the session store is inferred.
- External: the OpenAI Agents SDK lists sessions with automatic history persistence among its core
  primitives ([OpenAI Agents SDK](https://openai.github.io/openai-agents-python)).

**Blocks.** Choices still open: the session-store seam; session identity when a channel plugin keys
sessions per platform user, and where that stops short of the multi-tenant serving the Charter puts
out of scope; interaction with context management (OQ-006).

**Not blocked.** Single-query runs.

**Partly settled on 2026-11-12.** Sessions are a seam whose default is an in-memory store, replaceable with
JSON Lines persistence (ADR-0015). Session identity for channel wiring stays open for the session
epic.

**Also for this epic** (T-0091, 2026-12-29): whether a Memory can remove a turn. `AutoMemory`'s `delete` removes nothing today (OQ-029). And what `view` tells the model (T-0096): it promises a
case-insensitive substring match, which holds for `MarkdownMemory` only; the other three backends ignore the query or rank by it.
Nor does a model learn that a lookup can miss turns (`top_k`), or that copies can push other turns out of a full `ShortTermMemory`.

**Revisit when.** The session epic (sixth in ADR-0017's order) reaches stage 1.

---

## OQ-010 — What do `max_retries` and a `pre_hook` promise once the loop is split into stages?

**Deferred on:** 2026-11-17
**Status:** resolved (2026-12-05)

**Resolution.** Settled at stage 1 of epic `0003-async-core` (`.proj.specs/0003-async-core/requirement.md`, "Dispatch and validation" and "`max_retries`"). `max_retries` is enforced, counted per Tool name and reset by that Tool's success; `validate_args` failures and `post_hook` `Result(ok=False)` count, parse failures and exceptions raised by `pre_hook` or the body do not; `max_retries=0` ends the run at the first counted failure; exhaustion ends the run with a terminal observation. Bodies receive validated Pydantic instances; `pre_hook(**args)` keeps its signature and its dict-replaces-arguments contract, and the arguments are validated again after it. The schema always comes from the Tool. Carried by epic `0007-loop-that-works` since the split of 2026-12-31 (ADR-0017). Its stage 1 confirms how far "validated again" goes: the drafts of 0003 found that validating every value converts some of them twice.

**Reason.** Both are behaviour of the agent loop that the async-core epic rewrites when it splits the
loop into stages (ADR-0015, ADR-0016). `max_retries` is a public parameter and the hook call is
contract surface, so neither can change on the lightweight path, and fixing them in today's loop
would be redone by that epic.

**Evidence.**
- Verified by running a scripted model on `7590e84`: `Agent.run(max_retries=0)` and
  `max_retries=3` both use all `max_iterations`. Both `ValidationErrorObservation` branches
  `continue` whether or not the budget is spent (`cantus/core/agent.py:139-144`,
  `cantus/core/agent.py:156-163`).
- Verified: arguments are validated against the tool's own signature, then the hook is called as
  `pre_hook(**args)` (`cantus/core/agent.py:359-376`). A hook whose parameter names differ, or one
  that is meant to change an argument's type, fails at dispatch.
- Verified: a parameter annotated with a Pydantic model reaches the body as a `dict`, because
  `validate_args` returns `model_dump()` (`cantus/protocols/skill.py:75-77`).
- The manual states today's behaviour for both (`docs/site/core/agent.md:58`, T-0022;
  `docs/site/protocols/analyzer.md`, T-0023).

**Blocks.** The async-core epic's spec. Choices still open: enforce `max_retries` (and what the loop
does when it is spent) or deprecate the parameter; whether a pre_hook may change the type the model
is asked for, which needs the schema to come from the hook; whether the body receives validated
model instances or dumped dicts.

**Not blocked.** Epic 1 (Tool rename): its AC-01 keeps today's hook semantics, and it changes the
same files only to rename.

**Revisit when.** The async-core epic (second in ADR-0017's order) reaches stage 1.

---

## OQ-011 — How does a student's worker run in the `cantus serve` process, and do the shipped channel gateways work end to end?

**Deferred on:** 2026-11-17
**Status:** open

**Reason.** The channel cookbooks cannot be made correct by editing prose: the fix needs a decision
on how student code is started beside the server, which is public surface, and runtime fixes in two
gateways. The user decided (2026-11-17) that this is its own epic, placed after the async-core epic
because the worker is where students call `await agent.arun()`.

**Evidence.**
- Verified: each channel's queue is an in-process `deque` (`cantus/serve/channels/line.py:60`), and
  `send()` raises unless `mount(app)` ran in the same process (`cantus/serve/channels/line.py:100`).
  The LINE, Telegram and Discord cookbooks start the worker with `python scripts/worker.py` in
  another shell (`docs/site/channels/line.md:123`, `docs/site/channels/discord.md:151`), so it
  never sees an event.
- Verified: the `serve()` lifespan starts only `RealtimeChannel.connect()`
  (`cantus/serve/app.py:118-119`); there is no entry for student code in the server process.
- Verified: the Discord interactions handler enqueues the raw payload
  (`cantus/serve/channels/discord.py:283`); the cookbook reads `event["interaction"]`
  (`docs/site/channels/discord.md:127`), a key that is never present.
- Inferred from the Discord API, not checked against Discord: the handler has already answered with
  type 5, so the cookbook's later POST to `/callback` would be refused, and `send()` would need the
  follow-up webhook instead.
- Added on 2026-12-29 (T-0081): the two points above hold for interactions over HTTP only. By Discord's documentation they
  arrive over the gateway, as `INTERACTION_CREATE`, when the application has no Interactions Endpoint URL. That event reaches
  the queue, and `send({"interaction": event["d"], "data": ...})` answers it: run with the 0.7.2 wheel against a fake gateway, not
  against Discord. The channel pages were rewritten by the same ticket, so the lines cited in this entry are those before it:
  LINE, Telegram and Discord run the student's loop in one process with the server, as an interim form.
- Verified: `GoogleChatPubSubChannel._app` is read (`cantus/serve/channels/googlechat.py:190`) and
  never assigned; the channel is not a `WebhookChannel`, so `serve()` never calls `mount`. `send()`
  therefore always raises under `cantus serve`.
- Verified: the send URL prefixes `spaces/` (`cantus/serve/channels/googlechat.py:197`) while the
  cookbook sets the space to `spaces/YOUR_SPACE_ID` (`docs/site/channels/google-chat.md:100`).
- Verified: `googlechat.py` makes no logging call; the cookbook quotes a `connected` log line
  (`docs/site/channels/google-chat.md:116`).

**Blocks.** A new epic, "channel gateways work end to end". Choices still open: the entry point for
a student worker (a hook on `serve()`, a student-written script that builds the app and starts the
worker, or something else), within the Charter rule that a gateway never runs an agent; whether the
Google Chat space setting accepts the bare id, the `spaces/` form, or both. When that epic reaches
stage 1, ADR-0017's delivery order gains it, and the sentence in ADR-0016 that gives the cookbook
worker update to the async-core epic moves with it. Its stage 8 needs the real platforms (OQ-001).

**Note (2026-12-06, recorded by T-0031).** The delivery order gained this epic before its stage 1:
the 2026-12-05 stage 1 of epics 0002 and 0003 placed it after `0004-async-surfaces` (ADR-0017,
Amendment). The ADR-0016 sentence about the cookbook worker moves with ADR-0016's amendment on branch
`specs/0003-async-core`; until that branch lands, ADR-0016 on `main` still reads the old way.

**Not blocked.** The gateways' inbound side (signature checks, queueing) and the async-core epic's
other work.

**Revisit when.** The async-core epic closes, or earlier if the user wants the Discord and Google
Chat runtime fixes ahead of it.

---

## OQ-012 — Which epics carry the install-hint fix and the `Args:` descriptions?

**Deferred on:** 2026-11-17
**Status:** open

**Reason.** Both change what `cantus/` emits at run time, so they are outside the lightweight path
(ADR-0012), and both sit in files that epic 1 is about to rename. The user decided (2026-11-17) to
attach each to a later epic instead of reopening epic 1's reviewed spec.

**Evidence.**
- Verified: `ImportError` hints name `pip install cantus[...]` (`cantus/model/factory.py:87`,
  `cantus/serve/__init__.py:18`, `cantus/config.py:26`, `cantus/model/loader.py:131`,
  `cantus/model/providers/mlx.py:26`, `cantus/protocols/memory.py:116`, and the five adapters under
  `cantus/adapters/`), while the distribution is `cantus-agent` (`pyproject.toml:6`) and the CLI
  already says so (`cantus/cli.py:268`). Tests assert the old substring in 21 places, and
  `cantus/__init__.py:110` documents it as the serve gate's message.
- Verified by running: the `Args:` block is parsed into `_args_descriptions`
  (`cantus/protocols/skill.py:122`, `cantus/protocols/skill.py:132`) and nothing reads it, so
  `spec_for_llm()` carries no per-argument description (`cantus/protocols/skill.py:67-73`).
- Epic 1's spec puts "any change to how the prompt instructs the model" out of scope
  (`.proj.specs/0001-tool-rename-phase-one/spec.en.md`, Out of Scope).

**Blocks.** Nothing until the carrying epics start. Install hints: one ticket in the async-core
epic, with a test that every hint names `cantus-agent`. `Args:` descriptions: the tool-calling epic
(third in ADR-0017's order), where the argument schema is also sent through native function
calling.

**Not blocked.** Epic 1.

**Progress (2026-12-05).** The install-hint fix is carried by epic `0002-serve-hardening` (`.proj.specs/0002-serve-hardening/requirement.md`), with a test that every hint names `cantus-agent`. The `Args:` descriptions stay with the tool-calling epic.

**Revisit when.** The async-core epic reaches stage 1 (install hints); the tool-calling epic reaches
stage 1 (`Args:` descriptions).

---

## OQ-013 — How does the split loop keep a student's private dispatch override from being skipped silently?

**Deferred on:** 2026-11-18
**Status:** resolved (2026-12-05)

**Resolution.** Settled at stage 1 of epic `0003-async-core` (`.proj.specs/0003-async-core/requirement.md`). `_dispatch_tool(self, action)` keeps its signature, becomes `async def` and stays the supported override point until the permissions epic; a sync override raises `TypeError` at class definition with the async form in its message. The `_dispatch_skill` guard stays and its message is updated in the same change. **Since the split of 2026-12-31 (ADR-0017) this happens in `0003-async-core`, planned as v0.9.0; in v0.8.0 `_dispatch_tool` stays a `def` and overrides go on working.**

**Reason.** Epic 1 renames the private method `Agent._dispatch_skill` to `_dispatch_tool` with no
shim (X8). A subclass that still defines the old method would lose its override silently, and
that override may be a student's only permission check, so T-0009 added a guard: defining such a
subclass raises `TypeError` (finding R2-3, approved by the user on 2026-11-18). The guard covers
this one rename. The async-core epic splits the loop into replaceable stages (ADR-0015) and makes
`arun` the only implementation (ADR-0016), so `_dispatch_tool` itself may be renamed, split or
made async there, and the same silent skip can return before the permission seam (OQ-008) exists.

**Evidence.**
- Verified: the guard is `Agent.__init_subclass__` (`cantus/core/agent.py:135`); its tests are in
  `tests/legacy/test_dispatch_override_guard.py`. It does not cover a method assigned or
  monkeypatched after the class exists, an attribute set on the instance, or a subclass below an
  intermediate class whose own `__init_subclass__` does not call `super()`.
- Not verified: whether course material or a teacher's package teaches overriding the dispatch
  method (the user could not confirm it on 2026-11-18).
- The guard's message tells the student to override `_dispatch_tool`; that advice goes stale if
  the method changes.

**Blocks.** Nothing in epic 1.

**Not blocked.** Epic 1.

**Revisit when.** The async-core epic reaches stage 1: decide what happens to an override of
`_dispatch_tool` (and of `_dispatch_skill`, while the guard exists) when the loop is split, and
update or replace the guard's message in the same change.

---

## OQ-014 — Should cantus ship a codemod that rewrites v0.6 code to the Tool API, and in what form?

**Deferred on:** 2026-11-20
**Status:** open

**Reason.** Epic 1 gives users warnings and a migration guide, and nothing that edits their code.
The user raised a codemod on 2026-11-20 and wants it considered before the async-core epic. It
cannot be decided inside epic 1: T-0020 is the epic's last ticket and its evidence is frozen, and
the form decides the pipeline. A `cantus migrate` subcommand is contract surface (Charter item 2)
and needs a spec; a script or an agent prompt may fit the lightweight path (ADR-0012).

**Evidence.**
- Verified: the CLI has two subcommands, `serve` and `tui` (`cantus/cli.py:46`, `:115`). `scripts/`
  holds no rewriting tool, and `docs/migrations/MIGRATION_v0.6.0_to_v0.7.0.md` gives before-and-after
  code for a person to apply, with no command to run.
- Verified: the only automated aid is the agent prompt in this epic's ludus migration document
  (spec user story 14, AC-39), written for one repository.
- Verified: the legacy names keep working in v0.7 with `CantusDeprecationWarning` (W1–W18); the
  changes without an alias (the guide's "Changes without an alias" section, X1 onwards) give no
  warning. ADR-0017 removes the aliases in the seventh epic, at least one release after epic 1.
- Verified: the wheel is pure Python (`cantus_agent-0.6.0-py3-none-any.whl`, T-0020 stage 8).
- Researched on 2026-11-20 (five researchers on primary sources, each checked by a second agent; LibCST
  behaviour was read from its source and not executed; raw output in the local, untracked
  `.scratch/codemod-research/`):
  - Classification of the guide's 70 index rows (`docs/migrations/MIGRATION_v0.6.0_to_v0.7.0.md:2120-2189`):
    13 can be rewritten safely once the name resolves to cantus, 11 can be rewritten but need a choice,
    22 can only be reported, 10 are not Python source (HTTP clients, proxies, pickles), 14 describe
    behaviour only. This replaces the earlier guess that most of W1–W18 are plain renames.
  - `@skill` to `@tool` alone does not preserve behaviour: `@skill` registers globally
    (`cantus/protocols/skill.py:80-91`), `@tool` does not (`cantus/protocols/tool.py:176-182`), and
    `Agent(model)` warns only when the global registry is not empty (`cantus/core/agent.py:97-104`). A
    half-migrated program has an agent with no tools and no warning (the guide, `:866-871`), usually
    across files. W2, W3, W8, W11 and W12 move together or not at all.
  - A W17b override that calls `super().update_skills(...)` recurses forever if only the `def` is
    renamed (inferred from the code, not run).
  - W13 (a `"skill_name"` key in a string) stays invisible even with warnings raised to errors, so a
    static report is the only signal before the run.
  - LibCST 1.9.0 (2026-07-29) is itself a Rust extension built with PyO3. Its wheels cover macOS arm64,
    Linux x86_64/aarch64 and Windows amd64/arm64 for CPython 3.9–3.15; 1.9.0 dropped the Intel macOS
    wheels that 1.8.6 had, and there is no 32-bit Windows wheel, so those machines build the sdist with
    a Rust toolchain (https://pypi.org/pypi/libcst/1.9.0/json, https://pypi.org/pypi/libcst/1.8.6/json).
    On Python 3.13 it depends on `pyyaml-ft` instead of `pyyaml`; the test matrix and pip-audit stop at
    3.12 (`.github/workflows/test.yml`, `supply-chain.yml:42-45`).
  - `python -m libcst.tool` looks upwards from the working directory for `.libcst.codemod.yaml`, imports
    the modules listed there and runs the formatter command it names; LibCST's own file handling follows
    symlinks, does not skip `.venv` and overwrites in place with no backup (LibCST `libcst/tool.py`,
    `libcst/codemod/_cli.py`, read on `main`). Parsing itself does not import or run the target code.
    LibCST has no published security advisory (https://github.com/Instagram/LibCST/security/advisories).
  - Built-in `RenameCommand` takes one name pair per run, emits no warning and can drop an `as` alias
    (LibCST `libcst/codemod/commands/rename.py`).
  - The repository already ships one subcommand whose dependency is an extra: `cantus tui` with `[tui]`,
    probing the import and printing the install hint (`cantus/cli.py:321-330`).
  - Prior art: pydantic shipped a separate LibCST package (bump-pydantic, archived after the migration
    period); LangChain v1 ships no codemod and embeds instructions for a coding agent in its migration
    page; Ruff has no third-party rule plugins.
  - The name `cantus` on PyPI belongs to another project (https://pypi.org/pypi/cantus/json); see OQ-012
    for the install hints that still say `pip install cantus[...]`.
- Not verified: how much student and teacher code exists outside this repository and ludus.

**Blocks.** Nothing yet. Choices still open:
- Whether to build it at all, given the alias period and the guide.
- Form: a `cantus migrate` subcommand with its dependency in an extra (contract surface, full pipeline,
  usable only after the release that carries it); a standalone script in the repository that pins its
  own dependency (may fit the lightweight path and can precede the async-core epic); a separate PyPI
  package; or a general agent prompt like the ludus one. The prompt is useful whatever is chosen: a
  codemod cannot reach the HTTP, string and behaviour items.
- Scope. The research supports "rewrite and report" as one tool: rewrite only names resolved to cantus
  through imports, leave strings and comments alone, and report the rest with `file:line` and the guide
  section. Open: whether the global-registry group (W2, W3, W8, W11, W12) is ever rewritten or only
  reported in a first version.
- Notebooks: whether `.ipynb` cells are rewritten. A Colab notebook lives in Drive or the browser, and
  cells with `!pip` or `%magic` lines are not valid Python, so the value is lower than it looks; without
  notebook support, Colab's install experience stops mattering for the packaging choice.
- Library: LibCST, or the standard library's `ast` and `tokenize` (no dependency; keeping the layout and
  resolving aliases is then our code; not prototyped). Ruled out by the user on 2026-11-20: a Rust
  extension of our own through PyO3, because it would end the pure-Python wheel and add per-platform
  builds. LibCST moves that cost to its maintainers without removing it (the Intel macOS wheel above).
- If LibCST: it is not a core dependency (core is `pydantic` only, `pyproject.toml:28-30`); the range
  follows the repository's habit, for example `>=1.8.6,<2`; Intel macOS is documented as unsupported for
  the codemod; and someone decides who covers Python 3.13's `pyyaml-ft` in CI and in pip-audit.
- Requirements a spec would have to state, whatever the form: preview by default and write only on
  request; call the library API and never `libcst.tool`; read no configuration from the target tree; run
  no subprocess (Git included) on the target; do not follow symlinks; a fixed exclusion list; keep
  encoding, BOM and newlines; write through a temporary file; skip and report a file that fails to parse;
  rules as a static table that imports neither the user's code nor cantus's legacy names, so a later
  cantus without the aliases can still carry the 0.6 rules; install hints that name `cantus-agent`.
- Timing: before the async-core epic (the user's preference), with the v0.7.0 release, or with
  alias removal in the seventh epic, when unmigrated code stops working.
- Whether later epics that rename public names add their own rules to the same tool.

**Not blocked.** Epic 1 and its close-out; the v0.7.0 release (the guide and the warnings are
complete without a codemod); the async-core epic's requirement, which its stage 1 converges together
with this question.

**Revisit when.** The alias-removal epic starts stage 1. Decided on 2026-12-05 at stage 1 of epic `0003-async-core` (`.proj.specs/0003-async-core/requirement.md`): no codemod is built before the async-core work, because the aliases keep v0.6 code working through v0.8 and later epics may add rename rules.

---

## OQ-015 — How does the default prompt path make 4-bit Gemma E2B on Colab answer at all?

**Deferred on:** 2026-11-20
**Status:** open

**Reason.** The Charter requires each seam's default to run the full agent loop with 4-bit Gemma
E2B on a Colab T4 (ADR-0015, still `proposed`, says the same). Two Colab runs in epic 1, one on an
L4 and one on a T4, show the loop producing nothing, on v0.6.0 and on the Tool-rename build alike;
inferred from that: the rename did not cause it. Where the fix belongs is not settled: likely the
prompt-assembly seam, which ADR-0015 assigns to the async-core epic and describes as having no open
question, or the model handle. It cannot be decided in epic 1: the epic's last ticket has landed,
and the fix changes what the model receives, which is runtime behaviour and needs a spec.

**Evidence.**
- Verified, T4 (2026-11-20, the user by hand, E2B): 60 turns on `cantus-agent==0.6.0` and 60 on the
  build of `fdf6359`, five queries of twelve turns each. Every one of the 120 model outputs is the
  empty string, every turn is an `action_parse` error of type `json_syntax`, with no tool call and no
  final answer, and every query ends in `MaxIterationsObservation`
  (`.proj.specs/0001-tool-rename-phase-one/reports/T-0020-colab/`; T-0020, "Stage 8, Colab").
- Verified, L4 (2026-11-18, E2B): 60 turns on `cantus-agent==0.6.0` and 60 on the build of `c7a4888`,
  all 120 outputs empty in the same way (T-0010, "Stage 8, part B"; `reports/T-0010-colab/`).
- Verified, same T4 run: the model and the loader work outside the agent loop. The load-and-generate
  smoke and the noise probe both returned text. The probe's prompt is a bare string, without the
  chat template, that states the output wanted (`reports/T-0020-colab/t0020_colab.py:27`).
- Verified, L4 only, one prompt (query 0 of the `c7a4888` build), transcribed by the agent from the
  cell output (`reports/T-0010-colab/diagnostic-empty-output.json` and that folder's README):
  - With cantus's prompt as it is, the first token is the end-of-turn token with probability 0.94,
    so greedy decoding returns nothing; five generations with the model's default sampling settings
    returned nothing either.
  - Wrapped in the tokenizer's chat template, the same prompt gets an answer: a JSON object with a
    `tool_calls` list whose items use `tool_name` and `parameters`, which is not the shape cantus
    parses.
  - With one instruction line appended to the bare prompt and no chat template, greedy decoding
    produced a JSON object beginning with a `thought` key. The line and the full output were not
    transcribed.
- Verified in the code: `Agent._build_prompt` returns one bare string holding the tool catalog, the
  query and the events as JSON, with no instruction about the output format unless a `Soul` supplies
  one; its comment says real implementations will call the chat template
  (`cantus/core/agent.py:312-328`). `ModelHandle.generate` tokenizes that string as it is and decodes
  with special tokens skipped (`cantus/model/loader.py:51-59`). In `cantus/`, only the MLX provider
  calls `apply_chat_template` (`cantus/model/providers/mlx.py:69`).
- Verified: `notebooks/task_template.ipynb`, the notebook students start from, loads the model with
  `mount_drive_and_load` and defaults to the **E4B** variant; `notebooks/README.md:17` calls E2B
  experimental. It installs `transformers` unpinned.
- Not verified: the notebook's default path. Every run above used E2B; E4B was never run, so what a
  student sees with the defaults is unknown.
- Not verified: the cause on a T4. No diagnostic was made there (T-0020, D6); the T4 result is
  consistent with the L4 diagnostic and nothing more. The T4 run forced greedy decoding; default
  sampling was not tried on a T4.
- Not verified: whether the student notebook ever produced a tool call on Colab with an earlier
  package set. Both runs used transformers 5.22.1 and torch 2.14.1; no older set was tried.
- Inferred, not verified: Ollama and OpenAI-compatible servers apply the model's template on the
  server side. They were not run for this question.

**Blocks.** Epic 1's AC-40 stays unverified for this reason: with no output, the comparison cannot
see the rename (T-0020, D5b leaves closing the epic to the user).

Decided on 2026-11-28 (epic 1 retrospective, decision 15):
- v0.7.0 does not wait for a fix. It ships with this stated as a known limitation, written into the
  user-facing documents before the release by the `0000-maintenance` ticket T-0028 (planned).
- A known residual is left for the fix: the `Agent.run` docstring advises E2B users to pass
  `max_iterations=12` (`cantus/core/agent.py:236-237`), and `tests/test_failure_handling.py:282-286`
  asserts the advice. Both runs above used twelve turns per query and got no output.
- Two more for the fix (T-0091, 2026-12-29): `docs/site/model-providers.md:22` and its zh-tw mirror say that
  the agent loop "asks the model for JSON in plain text", but the default prompt holds no format instruction
  (`Agent._build_prompt`); a comment in `Agent._parse_action` says that a grammar enforces the
  non-empty answer at decode time.

Decided on 2026-12-27 by the user, relayed by the coordinating session:
- Work on Colab is postponed: 「Colab 的延緩做，並先在文件中標注暫時不支援最新版本，要給他就版本的使用，並且把線上文件中的順序移到後面」.
  T-0073 does this in the documents: Colab users stay on `cantus-agent==0.7.1`, which is not expected
  to answer there either.
- v0.8.0 no longer waits for Colab. Question: 「0.8.0 要照建議改成不等 Colab 嗎？」 Answer:
  「照建議，不等 Colab」. They had been told that v0.8.0 can go out once the async core is done, and that the
  Charter's line about Gemma on Colab stays and is marked as deferred. This replaces the earlier rule
  that v0.8.0 waits for a working loop on Colab.

Planned by the committee on 2026-12-29 (`.proj.specs/_reports/committee-2026-12-29-before-0003/README.md`, D9, D11);
the release itself is the user's: 0.7.3 is to go out before the code of epic 0003 lands, as the last version for Python 3.10 and 3.11; the first step of epic
0003 is to compare its requirement with `main` as it then is.

Arranged by the coordinating session, not in the user's words: the edits to the Charter and to epic
0003's files are made when epic 0003 is taken up again, and this question stays open with no epic or
release bound to it.

Choices still open:
- The fix. Candidates: add an output-format instruction to the bare prompt and keep the text-JSON
  path (the L4 diagnostic got a JSON object with a `thought` key this way); apply the chat template,
  in `ModelHandle.generate` or in the prompt-assembly seam; or both.
- Order. With the chat template alone the model answers in its own tool-call shape, which the
  parser rejects, and that shape is OQ-004's subject, for the tool-calling epic (third in ADR-0017's
  order, after async core). An async-core criterion "runs the full loop on a T4" may therefore not
  be reachable inside that epic unless the instruction route is taken.
- Whether "runs the full agent loop on Colab" becomes an acceptance criterion with a recorded Colab
  run, for which variant (E2B, E4B or both), and what counts as passing.
- Whether ADR-0015's sentence that prompt assembly has no open question is amended.
- Whether `notebooks/task_template.ipynb` stops offering `main` as a version, or `main` works on Colab again (T-0079).

**Not blocked.** The Tool rename itself: both builds behave alike on empty output, and the W2 warning
was shown on Colab. Work on local providers is not held up by this question, which is not a claim
that they were verified. The codemod question (OQ-014).

**Progress (2026-12-05), replaced in part.** Stage 1 of epic `0003-async-core` decided that the default of the
prompt-assembler seam follows a Colab probe, and that "runs the full loop on Colab" gates v0.8.0. Both fell away on 2026-12-27
(above); on 2026-12-31 the user decided that the default prompt states the answer format, tried with models on a computer
(`.proj.specs/0003-async-core/requirement.md`, "Changes since 2026-12-05"). Epic `0007-loop-that-works` carries that prompt since the split of 2026-12-31. What stays: ADR-0015's "no open question" sentence is amended.

**Revisit when.** The user takes up Colab again. (Until 2026-12-27: the async-core epic reaches stage 1.
The alternative trigger, a ticket for a fix before the v0.7.0 release, fell away on 2026-11-28 with
decision 15.)

---

## OQ-016 — Which of epic 1's retrospective decisions does the next epic take up, and how?

**Deferred on:** 2026-11-28
**Status:** resolved (2026-12-06)

**Resolution.** Settled at the 2026-12-05 stage 1 of epics 0002 and 0003, and recorded at T-0031's
stage-5 gate on 2026-12-06, where the user accepted the
retrospective's suggested option for each numbered decision except 11 (options a and c) and 17
(moved to a later stage 1). The outcome of each item indexed below, as recorded in the
retrospective's `Decision:` lines:
- Decisions 1 and 3: ADR-0018 and ADR-0017 accepted with Amendments (T-0031).
- Decisions 6, 7, 8, 10, 11, 12: rules in `docs/agents/workflow.md`, `runtime.md`,
  `claude-orchestration.md` and `review.md` (T-0031); for #71, T-0021 is annotated (T-0031).
- Decision 4: T-0032. Decision 5, option (b): T-0033. Decision 13, option (a): T-0034.
- Decision 17 (OQ-014): deferred again, to the alias-removal epic's stage 1; no codemod is built
  before the async-core work. OQ-014's new revisit condition is recorded on branch
  `specs/0003-async-core` and reaches `main` with that branch; until then OQ-014 on `main` still
  shows the earlier condition.
- C2's exception: taken up by epic 0002 (branch `specs/0002-serve-hardening`, its requirement and
  `reports/c2-browser-probe/`).
- Observations: 1 → decision 11's rules; 2 → the stage-2 probe and vacuity rule; 3 → ADR-0018 and the
  stage-8 harness procedure (its committed drivers are in OQ-025); 5 → the executor-brief rules in
  `claude-orchestration.md`; 9 (1) → the pre-push rerun in `workflow.md` stage 9, 9 (2)-(3) →
  decision 8, 9 (4) → "One branch, one ticket" in `workflow.md`; 15 → `0.8.0.dev0` with 0003's first
  merge (branch `specs/0003-async-core`); 16 → the stage-2 trust-boundary rule. Observations 1
  (per-ticket record of carried P1/P2), 7 (push-gate disposition), 8 (readings re-check), 11
  (making the challenger and fact-check practice the documented default), 12, 13 (local 3.10–3.12
  page runner), 14 (committed documentation harness) and 16 (dispositions for "pre-existing, not
  covered" security notes) are in OQ-025.
- The four candidates at the end of this entry: OQ-021 to OQ-024.

**Reason.** (Line numbers below in this entry are as of 2026-11-28.) At epic 1's close-out the user answered decisions 2 and 16, which closing the epic needs,
decision 15, which the release needs, and part of decision 9. The user deferred the other twelve to
the next epic's stage 1; by ADR-0017's order that epic is async core. They are process and record
decisions about how the next epic runs, not architecture-level ones, so they are settled best when
that epic's requirement converges. `docs/agents/workflow.md:215-216` sends retrospective questions
that are not yet answerable here; this entry follows it by analogy, as an index, so the next stage 1
finds them. Each decision's options, evidence and suggestion stay in the retrospective and are not
repeated here.

**Evidence.** As of 2026-11-28; line numbers and the quoted `Decision:` wording are from that date.
All in `.proj.specs/0001-tool-rename-phase-one/review/retrospective.md`, "Decisions for
the user". Verified: each `Decision:` line below reads "deferred by the user on 2026-11-28 to the next
epic's stage 1".
- 1: ADR-0018 as the general stage-8 rule. Verified: ADR-0018:60-61 names epic 1's close-out
  retrospective as the place to decide it, and it is still `status: proposed`.
- 3: the status of ADR-0015, ADR-0016 and ADR-0017. Verified: accepting any of them as written fails
  `tests/test_guardrail_config.py:750-778` unless the ADR gains `enforcement: manual` with an
  `## Enforcement` section, or a control that cites it.
- 4: review items left unanswered at push in T-0014 to T-0019.
- 5: who owns the "Known, not changed" lists (T-0018 R14, T-0020). Two exceptions follow from the
  user's decisions of 2026-11-28: T-0027 (planned) adds the missing `PYTHONPATH=.` on the commands it
  rewrites, and T-0028 (planned, decision 15) corrects the grammar claims it touches.
- 6: committing test plan tables and stage-6 dispositions.
- 7: re-review of fixes made after stage 6 and 7.
- 8: what Auto-fix may change on a ticket PR, and the #71 workflow edit. Inferred: the v0.7.0 release
  security review covers `v0.6.0..` the release commit, so it includes that edit.
- 10: handoff practice.
- 11: epic size.
- 12: R/G/P marking of test plan rows.
- 13: CI coverage of declared lower bounds. Inferred: its option (b) changes dependency bounds that
  ship in the wheel metadata, so choosing (b) after v0.7.0 means a later release.
- 17: the codemod, which is OQ-014.

Also for that stage 1, from the same close-out:
- C2's exception (`review/chain-analysis.md`, "Decisions on the tickets"). The next epic that touches
  `cantus serve` (expected: async core) decides at its stage 1 whether C2 is in its spec, and at the
  latest its stage 4 opens C2's ticket, `status: pending` if it is not. Before that spec is written,
  C2's browser leg is run once in a real browser.
- Proposals with no numbered decision: observations 2, 5, 11, 12 and 16 in full; parts of others:
  observation 3's committed stage-8 drivers, observation 7's push-gate disposition rule (decision 4
  covers only the items already accumulated), observation 8's readings re-check step, observation 9's
  items (1) and (4), observation 13's root cause of the local 3.10–3.12 page-runner failure,
  observation 14's committed documentation harness, and observation 15's question of an earlier
  version bump. The main proposals of observations 1 and 15 are covered by decisions 11 and 9.
- The retrospective's two open-question candidates (reviewer-context isolation; phase-two inputs
  that have no owner), its correction to carry (a pointer from T-0013 to T-0020's D19), and the
  candidate rule on an exception clause for `docs/agents/review.md`'s chain rule.

**Blocks.** Nothing in epic 1 or in the v0.7.0 release. The candidate options are in the
retrospective, decision by decision, and are not ruled in or out here.

**Not blocked.** Closing epic 1, T-0027, T-0028 and the v0.7.0 release.

**Revisit when.** The next epic (expected: async core) starts stage 1.

---

## OQ-017 — Should `cantus serve` warn or refuse when it binds a non-loopback host with auth `none`?

**Deferred on:** 2026-11-29
**Status:** resolved (2026-12-05)

**Resolution.** Settled at stage 1 of epic `0002-serve-hardening` (`.proj.specs/0002-serve-hardening/requirement.md`): option (b). `cantus serve` refuses to start on a non-loopback host with auth `none` unless an explicit opt-out flag (and matching setting) is given; the message names the flag and the auth options.

**Reason.** Either answer changes what `cantus serve` does at startup: a new warning text, or a
refusal with an opt-out flag (inferred from the options under Blocks). Runtime behaviour and CLI flags
may not change on the lightweight path (verified: `docs/agents/workflow.md:175-176`), so this needs an
epic with a spec; what has to happen first is that the next epic touching `cantus serve` takes it up.
T-0027 changes the documented commands only (verified: no file under `cantus/` changes in T-0027).
Recorded by T-0027 from epic 0001's close-out (chain C1; `.proj.specs/0001-tool-rename-phase-one/review/chain-analysis.md`,
"Tickets this analysis asks for", item 3, assigned to T-0027 in "Decisions on the tickets", item 1).

**Evidence.**
- Verified: the default host is `127.0.0.1` and the default auth mode is `none`
  (`cantus/config.py:59`, `cantus/config.py:76`).
- Verified: a default start prints two warnings, and neither condition reads the host.
  - `serve()` warns that `/introspection` is open when introspection is enabled and auth is off: the
    warning sits inside `if effective_settings.introspection:` (`cantus/serve/app.py:191`) and fires
    when `apply_auth` is false (`cantus/serve/app.py:198-206`), where
    `apply_auth = effective_settings.auth_mode != AuthMode.NONE` (`cantus/serve/app.py:153`).
  - The CLI warns when auth is `none` and the dashboard is on (`cantus/cli.py:307-313`).
- Verified: the comment above `serve()`'s warning gives its design reason as keeping "the legitimate
  local-teaching use of an open server" working (`cantus/serve/app.py:194-196`). T-0027's pages no
  longer present auth `none` as fit for teaching, so that reason no longer matches the documents.
- Inferred from the two conditions above: both warnings fire the same way for `127.0.0.1` and
  `0.0.0.0`. Not verified by starting the server on `0.0.0.0`.
- Verified: before T-0027 the desktop quickstart taught `--host 0.0.0.0` with no auth flag
  (`docs/site/quickstart-desktop.md:78` on `2425c0a`; SEC-T0020-6). T-0027 removes it from the
  documents. Inferred: nothing in the code stops a student from typing it.

**Blocks.** The next epic that touches `cantus serve` (expected: async core), at its stage 1. Options
kept open: (a) warn on a non-loopback host with auth `none`; (b) refuse to start, with an explicit
opt-out flag. Not ruled in or out here.

**Not blocked.** T-0027 and the v0.7.0 release: after T-0027 no command block in `docs/site/` or
`docs/quickstart-desktop.md` binds `0.0.0.0` (verified by T-0027's inventory, in its ticket file).

**Revisit when.** The next epic that touches `cantus serve` starts stage 1.

---

## OQ-018 — Should `/docs`, `/openapi.json` and `/redoc` come under the auth dependency when auth is on?

**Deferred on:** 2026-11-29
**Status:** resolved (2026-12-05)

**Resolution.** Settled at stage 1 of epic `0002-serve-hardening` (`.proj.specs/0002-serve-hardening/requirement.md`): when auth is on, the three routes sit behind the same auth dependency as `/tools`; the documented opt-out stays. The routes are also covered by C2's `Host` and `Origin` checks.

**Reason.** Putting the three routes behind auth changes HTTP behaviour for every server that runs
with `bearer` or `api-key` and keeps the routes on (inferred from the constructor arguments cited
below). HTTP endpoints may not change on the lightweight path (verified:
`docs/agents/workflow.md:175-176`), so what has to happen first is that the next epic touching
`cantus serve` takes it up. Recorded by T-0027 from epic 0001's close-out (chain C5;
`.proj.specs/0001-tool-rename-phase-one/review/chain-analysis.md`,
"Tickets this analysis asks for", item 3, assigned to T-0027 in "Decisions on the tickets", item 1).

**Evidence.**
- Verified: FastAPI creates the routes from `Settings.docs_url`, `openapi_url` and `redoc_url`
  (`cantus/serve/app.py:137-143`, `cantus/config.py:71-73`). No auth dependency is passed for them.
- Verified on an installed build: `/openapi.json`, `/docs` and `/redoc` each answer 200 without
  credentials under bearer auth, while `POST /tools/<name>` answers 401. Recorded in T-0027's ticket
  file, stage 8 of 2026-11-29 (`.proj.tickets/0000-maintenance/T-0027-serve-exposure-docs.md`); an
  earlier in-process check of 2026-11-28 is in
  `.proj.specs/0001-tool-rename-phase-one/review/chain-analysis.md`, C2's interim mitigation.
- Verified: each tool route's OpenAPI entry carries the tool's name, description and argument schema
  (`cantus/serve/app.py:235-238`, `cantus/serve/app.py:269-285`).
- Inferred, not verified: a web page using DNS rebinding could read these routes from a loopback
  server, because `cantus serve` does not check `Host`
  (`.proj.specs/0001-tool-rename-phase-one/review/chain-analysis.md`, C2).
- Verified: T-0027 documents how to switch the routes off, with `Settings(... = None)` or, in bash,
  empty `CANTUS_SERVE_*_URL` variables (`docs/site/protocols/serve.md`, "Documentation routes stay
  public"). Its stage 8 saw 404 on all three routes with the empty variables; the `Settings(... = None)`
  form was not run.

**Blocks.** The next epic that touches `cantus serve`. Options kept open: put the routes behind the
same dependency as `/tools`; switch them off by default when auth is on; leave them public and keep
the documented opt-out.

**Not blocked.** T-0027 and the v0.7.0 release: the pages now say the routes stay public and how to
switch them off (verified: T-0027's diff).

**Revisit when.** The next epic that touches `cantus serve` starts stage 1.

---

## OQ-019 — Should HTTP dispatch (`POST /tools/{name}`) run `validate_args` and the tool's hooks?

**Deferred on:** 2026-11-29
**Status:** resolved (2026-12-05)

**Resolution.** Settled at stage 1 of epic `0003-async-core` (`.proj.specs/0003-async-core/requirement.md`, "Epic map"): HTTP dispatch goes through the same dispatch loop step as the agent (validate, `pre_hook`, run, `post_hook`); a validation failure answers 422, and the spec of epic `0004-async-surfaces`, which carries it, states the status of every other failure. `tests/serve/test_app.py:294` is inverted there. A student's `_dispatch_tool` override does not apply on the HTTP path (`serve()` takes a Registry, not an Agent); the serve page says so.

**Reason.** This is the R2-5 family. Running validation or hooks over HTTP changes what a served tool
does (verified: see Evidence). The hook-call contract itself is open in OQ-010, which waits for the
async-core epic to split the loop (verified: OQ-010's "Reason", "Blocks" and "Revisit when"). Inferred:
deciding HTTP dispatch before that would be redone. Recorded by T-0027 from epic 0001's close-out
(`.proj.specs/0001-tool-rename-phase-one/review/chain-analysis.md`,
"Tickets this analysis asks for", item 3, assigned to T-0027 in "Decisions on the tickets", item 1).

**Evidence.**
- Verified: the HTTP endpoint calls `tool_instance.run(**body)` directly (`cantus/serve/app.py:240-249`).
  The agent path validates arguments and calls `pre_hook` first (`cantus/core/agent.py:475-508`).
- Verified: a test pins today's behaviour, that hooks do not run over HTTP
  (`tests/serve/test_app.py:294`).
- Verified: round 2 of epic 0001's review graded it P2, intended, wider surface: a tool set with a
  self-check gate served over HTTP bypasses the gate
  (`.proj.specs/0001-tool-rename-phase-one/review/round-2.md:133`).
- Verified: OQ-010 (in this file) records what `pre_hook` and validation promise in the loop; that
  evidence is not repeated here.

**Blocks.** The async-core epic's spec, alongside OQ-010. Options kept open: run validation and hooks
on HTTP calls; run validation only; keep today's behaviour and document it on the serve page.

**Not blocked.** T-0027 and the v0.7.0 release, which do not change HTTP dispatch (verified: no file
under `cantus/` changes in T-0027). Bearer auth does not settle this question: it limits who can
call the endpoint, but a caller holding the token still skips validation and hooks, which is the
R2-5 risk itself (verified by reading: the auth dependency runs before the endpoint, and the endpoint
calls `run` directly, `cantus/serve/app.py:240-249`).

**Revisit when.** The async-core epic (second in ADR-0017's order) reaches stage 1.

---

## OQ-020 — How should `cantus tui` render strings that come from the server or its clients?

**Deferred on:** 2026-11-29
**Status:** resolved (2026-12-05)

**Resolution.** Settled at stage 1 of epic `0002-serve-hardening` (`.proj.specs/0002-serve-hardening/requirement.md`): every sink in `cantus/tui/` receives rich `Text` / Textual `Content` objects instead of markup-parsed strings, tested with this entry's two keys and with SEC-T0013-1's tool names and descriptions.

**Reason.** The fix changes how the TUI renders every pane (escape markup, or pass `Content`/`Text`
instead of `str`), which is runtime behaviour of `cantus/tui/` and may not take the lightweight path
(verified: `docs/agents/workflow.md:175-176`). What has to happen first: the next epic that touches
the TUI or `cantus serve` takes it up at stage 1. The user decided on 2026-11-29, at the v0.7.0
release gate, that v0.7.0 ships with it as a known item (T-0030).

**Evidence.**
- Verified by reading `0427e97`: `POST /tools/{name}` stores the request body unchanged as
  `CallToolAction(args=body)` on both the success and the error path (`cantus/serve/app.py:245-264`);
  the workflow trace summary prints `arg_keys={sorted(event.args)}` (`cantus/serve/introspection.py:372`);
  the TUI joins those summaries into a string and passes it to `Static.update`
  (`cantus/tui/widgets.py:50-56`, `:110-112`, `:252-253`); nothing under `cantus/tui/` escapes markup.
- Verified by reading Textual 8.2.7's source (the version in the development environment): a
  `Static` parses markup from a `str`, and an unmatched closing tag raises `MarkupError`. An argument
  key that starts with `]` escapes the list repr's quote, so `"]x[/]"` raises `MarkupError` and
  `"][@click=app.quit]x"` forms a clickable action. Inferred, not run: the TUI exits on the next poll,
  and again on each restart while the run stays in the session list.
- Verified: the same shape existed in v0.6.0 (`CallSkillAction` with the same summary and the same
  Inspector); this release only renamed it and added the `/skills/{name}` alias, the same handler.
- Related: SEC-T0013-1 (`.proj.specs/0001-tool-rename-phase-one/review/security-T-0013.md`) found the
  same sink for tool names and descriptions from a malicious server in the Tools tab's `DataTable`,
  and suggested one ticket for every pane; that ticket was never opened. This entry takes it over.
- Found by the v0.7.0 release security review
  (`.proj.specs/_reports/release-v0.7.0-security.md`, candidate serve-01 / cross-ticket-2).

**Blocks.** The next epic that touches the TUI or `cantus serve`. Options kept open: escape at every
sink in `cantus/tui/`; pass rich `Text`/Textual `Content` objects instead of strings; also restrict
the characters of argument keys in the server's summary. Not ruled in or out here.

**Not blocked.** The v0.7.0 release, which states it as a known, unfixed item in the CHANGELOG with
bearer auth as the mitigation (inferred: bearer auth limits who can call a tool route, so who can
plant such a key).

**Revisit when.** The next epic that touches `cantus/tui/` or `cantus serve` starts stage 1.

---

## OQ-021 — Is the host's injection of project instructions and memory into fresh reviewers acceptable under hard rule 3?

**Deferred on:** 2026-12-06
**Status:** open

**Reason.** Hard rule 3 asks for fresh contexts; the host still loads CLAUDE.md, AGENTS.md and the
memory index into a new reviewer. Whether that needs a control depends on whether the next stage 3
shows an effect, and a control (an option to omit automatic loading, a reviewer run outside the
project) is a host capability to check first. Recorded by T-0031 from epic 0001's retrospective.

**Evidence.**
- Verified: round 2 of epic 0001 recorded two exposures, a grep that returned round-1 lines and the
  memory index loaded by the host (`.proj.specs/0001-tool-rename-phase-one/review/round-2.md:153-155`).
- Verified: `docs/agents/review.md:44-47` says fresh conversation context does not isolate project
  instructions or external memory services; `docs/agents/runtime.md:131` (Codex section) says
  freshness does not disable external memory services.
- Inferred: no stage 3 since then has measured whether the injected text changed a finding.

**Blocks.** Nothing now. Options kept open: accept and disclose per round; supply rules explicitly
with automatic loading off, where the host allows it; run reviewers from a checkout without memory.

**Not blocked.** Stage 3 of epics 0002 and 0003 runs under the current rules and discloses exposures.

**Revisit when.** A stage-3 round records an exposure that changed a finding, or the host offers a
documented way to start a reviewer without project instructions or memory.

---

## OQ-022 — Does `cantus/core` keep importing the grammar module's private `_action_name`?

**Deferred on:** 2026-12-06
**Status:** open

**Reason.** The import follows from a decision approved in epic 0001 (one rule for `tool_name` and
`skill_name` in both parsers), so changing it means changing where that rule lives, which is runtime
code and needs an epic. Recorded by T-0031 from the retrospective's candidate "phase-two inputs that
have no owner"; the other half of that candidate, hooks and `validate_args` over HTTP, is OQ-019.

**Evidence.**
- Verified: `cantus/core/agent.py:36` imports `_action_name` from `cantus/grammar/tool_call.py:37`,
  and `cantus/core/agent.py:393` calls it.
- Verified: SEC-T0010-01 (`.proj.specs/0001-tool-rename-phase-one/review/security-T-0010.md:20`)
  judged the shared precedence rule not a defect; SEC-T0019-7 (`security-T-0019.md:31`) notes that an
  external filter that reads only `skill_name` is bypassed once `tool_name` takes precedence.
- Inferred: the stage-6 finding that raised the import in T-0011 is recorded only in an archived
  handoff, which is why this entry exists.

**Blocks.** Nothing now. Options: make the function public in the grammar module; move the rule into
the dispatch loop step of 0003; leave it.

**Not blocked.** Epics 0002 and 0003.

**Note, 2026-12-31.** The drafts of `0003-async-core` leave the function where it is and private. Not decided by the user; since the split, epic `0007-loop-that-works` is the first that touches the parser.

**Revisit when.** The epic that introduces the dispatch loop step (`0003-async-core`) starts stage 2,
or the alias-removal epic removes `skill_name`.

---

## OQ-023 — Does T-0013 get a pointer to the correction of its AC-42 record?

**Deferred on:** 2026-12-06
**Status:** resolved (2026-12-23), confirmed by the user the same day

**Resolution.** The user sent this question to epic 0002's close-out on 2026-12-22
(`.proj.specs/0002-serve-hardening/reports/T-0042/test-plan.md:20-26`), and the close-out added the pointer to T-0013's Comments (#106).
The user confirmed it on 2026-12-23: the coordinating session asked 「OQ-023 的三行更正指標要不要保留。」 among four points, with keeping it as its suggestion, and the user
answered 「照建議處理」 (relayed to T-0059). At the time of #106 that approval was not on record; the pointer had been added on the coordinating
session's word. It went on the epic's `specs/` branch, although `docs/agents/workflow.md` (stage 9, "One branch, one ticket") puts another ticket's
note on a lightweight ticket of its own. The text below is as deferred.

**Reason.** The rule that a correction is written into the ticket holding the vacuous record is new
(`docs/agents/workflow.md`, stage 8, harness procedure) and applies to work not yet past stage 8, so
it does not reach T-0013 by itself. Editing a `done` ticket of a closed epic is a records decision
for the user. Recorded by T-0031 from the retrospective's "correction to carry".

**Evidence.**
- Verified: T-0020 D19 says T-0013's recorded AC-42 rounds were vacuous and T-0020's re-run supersedes
  them (`.proj.tickets/0001-tool-rename-phase-one/T-0020-root-docs-notebooks-and-sweep.md:114-116`).
- Verified: T-0013 still reads "AC-42 is met on the ticket build"
  (`.proj.tickets/0001-tool-rename-phase-one/T-0013-tui-tools-tab.md:217`).

**Blocks.** Nothing.

**Not blocked.** Everything; AC-42 is met by T-0020's re-run.

**Revisit when.** The user decides it (raised at T-0031's landing gate). The pointer would go on its
own lightweight ticket (`docs/agents/workflow.md`, stage 9, "One branch, one ticket").

---

## OQ-024 — Does `docs/agents/review.md`'s chain rule get a written exception clause?

**Deferred on:** 2026-12-06
**Status:** resolved (2026-12-27)

**Resolution.** Yes: `docs/agents/review.md`, "Epic close-out: chain analysis", since T-0071 (proposal P-14, adopted by the user on 2026-12-27). The user accepts the chain by name, and this file records what the user was told, what holds, where a reader of the product learns of it and what reopens it.

**Reason.** C2's exception at epic 0001's close-out was a one-off with no clause behind it. A clause
(who approves, what the record states, the revisit condition) is better written from more than one
case; epic 0002 now carries C2. Recorded by T-0031 from the retrospective's candidate rule change.

**Evidence.**
- Verified: the rule, "A chain that crosses a trust boundary opens a ticket before the epic is called
  done" (`docs/agents/review.md:155-156`).
- Verified: the one-off exception and its terms
  (`.proj.specs/0001-tool-rename-phase-one/review/chain-analysis.md:213-229`).
- Added on 2026-12-23: the second case has come, and both conditions of "Revisit when" are met. Epic 0002 closes on sixteen exceptions (OQ-026, twelve; OQ-027,
  four). The user approved fifteen of them in two answers, **not case by case as "Blocks" below asks**, and of the last, K1's remainder, form (a) together with two other points in a third, forms (b) and (c) by themselves in a fourth, and the senders that had been left out by themselves in a fifth; and nothing but a person rereads their conditions. A clause is proposal P-14 of
  `.proj.specs/0002-serve-hardening/review/retrospective.md`, which the user had not decided then. (Decided on 2026-12-27; see Resolution.)

**Blocks.** Nothing.

**Not blocked.** Epic 0002's handling of C2.

**Revisit when.** A second chain-analysis exception is proposed, or epic 0002's close-out. (Both happened on 2026-12-23; the user decided P-14 on 2026-12-27.)

---

## OQ-025 — Which of epic 0001's remaining retrospective proposals become rules or tickets?

**Deferred on:** 2026-12-06
**Status:** resolved (2026-12-27)

**Resolution**, by T-0071, from the table of `.proj.specs/0005-tui-availability/review/retrospective.md` that the user adopted on 2026-12-27:
- 1: a rule, `docs/agents/workflow.md`, stage 4 (P2 findings by id).
- 7: closed with 1. Stage 6's rule on dispositions was there before; for other suggestions of stage 7 and of the push gate there is still no rule, and epic 0005 gave them one each without it.
- 3: done for the TUI (T-0051); no general rule, decided per epic at stage 4.
- 8: a rule, `workflow.md`, stage 8: evidence names its commit, later commits are listed, and the record says why a check is not run again.
- 12: the note is dropped; the status is compared at the close-out.
- 13: closed as not reproducible; reopened when it returns.
- 14: closed; the documentation harness exists and grew (`tests/docs/`).
- 16: a rule, `docs/agents/review.md`, stage 7: a note that a defect is "pre-existing" gets a disposition before the PR opens. With it, `workflow.md`, stage 6: an accepted cost names its unit and rate, also when it is "as before".

- 11: the challenger gate exists. Of the rest the user adopted one point on 2026-12-27: a throwaway prototype comes first when a design depends on how a library behaves (`workflow.md`, stage 5). Fact checks before the stage-5 gate, a page-facts axis, scaling by ticket size and "the smallest change that meets the criterion" are not adopted (questions C1 to C5 of `.proj.specs/0000-maintenance/reports/T-0071/rules.md`).

**Reason.** At the stage-5 gate of T-0031 (2026-12-06) the user deferred the proposals below, which
no numbered decision covered: each needs either a tool that does not exist yet or experience from
the next epic to be sized. Items marked (stage 6) were found unowned by T-0031's stage-6 review and
placed here by the 2026-12-06 rule that observations left without a rule go to an open question;
the user confirms them at T-0031's landing gate. Recorded by T-0031 so they keep an owner after OQ-016 closed.

**Evidence.** All verified by reading `.proj.specs/0001-tool-rename-phase-one/review/retrospective.md`
(the "Proposed change" line of each observation, line numbers as of 2026-12-06), unless marked
inferred:
- Observation 1 (stage 6), :42: record the P2 findings each ticket carries at `/to-tickets` (P1
  already travels with its ticket, `docs/agents/review.md`, Grading).
- Observation 3, :58: promote the reusable stage-8 drivers out of `.scratch/` into a committed harness.
- Observation 7, :88: every "not changed" review item gets a disposition (fix, ticket, dropped) at the
  push gate. Inferred: the stage-6 disposition rule in `docs/agents/workflow.md` covers stage-6
  findings; this proposal also covers stage-7 and push-gate suggestions.
- Observation 8, :95: a "readings re-check" step before stage 6.
- Observation 12, :125: a recorded "what moved" note when `main` changes files in an open epic's scope, and
  a check that a merged ticket file ends at `status: done`.
- Observation 13, :133: the root cause of the local Python 3.10–3.12 page-runner failure.
- Observation 14, :140: a committed documentation harness (snippet runner on two builds, mutation check,
  browser pass).
- Observation 11 (stage 6), :118: make fact checks before the stage-5 gate, "smallest change that
  meets the AC, wider options labelled", prototypes in the recommended form, a page-facts axis for
  documentation tickets and scaling by ticket size the documented default. Verified: the challenger
  gate before the test plan is already in `docs/agents/claude-orchestration.md` (metacognition gates).
- Observation 16 (stage 6), :161: give every "pre-existing, not covered" note in a security report a
  disposition at the push gate.

**Blocks.** Nothing now.

**Not blocked.** Epics 0002 and 0003; each proposal can still be taken up by a ticket that needs it.

**Revisit when.** Nothing left to revisit.

---

## OQ-026 — Which chains of epic 0002 stand as accepted risks, and what reopens each one?

**Deferred on:** 2026-12-23
**Status:** resolved (2026-12-23): accepted by the user; the terms below stay in force.

**Resolution.** Five answers of the user, all on 2026-12-23, and a sixth the same day on how K9 and K10 are read (below the table). The first two were relayed to T-0059 by the coordinating session; the others were given to T-0059's session itself:

1. That session listed four points, the third being 「K5、K8–K12、K15、K16、K17、K22、K23 要不要照條件接受」, and asked 「這四項要照我的建議處理嗎（保留指標、
   K2/K3/K4/K7 記為例外、其餘照條件接受、h11 列入已知問題）？」. The user: 「照建議處理」. The analysis had conditions for the first eight only.
2. For the last three it then asked: 「K17、K22、K23：接受，serve 頁不再寫明這些風險時重新檢視。」, one of three points under 「三項都照建議嗎？」. The user:
   「三項都照建議」.

3. T-0059's session put three points: accept what is left of K1; confirm the reading of K8's condition; the epic can be closed. It asked 「這三點都同意，並在 PR #112 合入後關閉 epic 0002 嗎？」. The user:
   「三點都同意」. Of K1's remainder the user had then been told only the middleware that sends the request to a Tool.
   #112 was merged without this answer; #113 carried it (the analysis, "Epic 0002 is closed").
4. The session then described the other two forms, said that authentication does not stop them, gave the condition of the first row below for all three, and asked 「K1 剩下的另外兩種情形，也比照接受嗎？」. The user: 「也接受」. The coordinating session asked
   the same with the condition in the question; the user: 「比照接受」.
5. The senders that the third and fourth questions had left out: 「比照接受」 (below the table, "The wider group of senders").

The full texts of 1 to 4 are in T-0059; 5 and the coordinating session's own question under 4 are in T-0063. In English: the user agreed to accept eleven chains on conditions, for K17, K22 and K23 on the condition that the serve page names the risk, then K1's remainder and the reading of
K8. The eleven were approved together, unlike C2 of epic 0001, which was approved by itself.

**Reason.** `docs/agents/review.md` wants a ticket for every chain that crosses a trust boundary before an epic is called done.
It has no clause for exceptions; that is OQ-024. (Since 2026-12-27 it has one, T-0071.) For these twelve the user decided on an exception all the same. This entry holds the terms, so that they are not only in the
close-out's analysis. What each chain does, and its evidence: `.proj.specs/0002-serve-hardening/review/chain-analysis.md`.

| Chain | Accepted risk, in one line | Reopens when |
|---|---|---|
| K1, what is left (T-0060's S3; low) | a route under `/channels/` and code of the student's own let a request reach another route unchecked; the three forms are below the table, with a fourth, accepted on 2026-12-30, that has a condition of its own | the serve page no longer says so ("Middleware you add"); how to check, below the table |
| K5 (P2) | `cantus tui` sends the credential of your own server to whatever server `--url` names | the way the client gets its credential changes (OQ-027), or a page recommends watching several servers |
| K8 (P2) | with auth on and `dashboard_requires_auth=False`, `/events` needs no credential and returns stored values as they are | `/events`, persistence or what the dashboard flag opens changes, or a page shows persistence and the flag together; how to check, below |
| K9 (P1) | auth `none` behind a relay that adds no header: a remote client runs Tools | cantus documents another relay as supported (reading below), or a relay of this kind is measured to carry a usable mark |
| K10 (P2) | with auth on, a student's route without `require_auth` answers remote requests | cantus offers a way to run a student's agent or worker in the server, other than the script on T-0081's pages (accepted 2026-12-29, below), at the latest when OQ-011's epic starts; or a page shows a student's route behind a tunnel (reading below) |
| K11 (P1) | opt-out and a non-loopback address: a rebinding page runs every Tool | the opt-out changes, or a page tells people to run cantus in a container |
| K12 (P2) | on a `0.0.0.0` server, a rebinding page that guesses a weak token runs Tools too, not only a client that reaches the port | rate limiting or token generation is worked on, or a placeholder token is seen in real use; how to check, below |
| K15 (P2) | an operator who adds a stranger's name from a refusal record lets a rebinding page in | the wording of the refusal records or the allow lists change |
| K16 (P2) | a cross-site `GET` runs a student's `GET` route | cantus adds a `GET` route that changes state, or a page shows a student's `GET` route that does |
| K17 (P2) | with auth `none`, a page can frame `/docs` and trick a click that runs a Tool | the serve page no longer says so (the note "The `auth_mode=none` config cliff") |
| K22 (P2) | with auth `none`, a student's page that repeats its input unescaped lets any web page run Tools | the serve page no longer says so ("Own origins") |
| K23 (P2) | `include_router` with the router of the served app drops every check, once the outer application starts | the serve page no longer says so ("An application of your own") |

**K1's remainder**, each form with a route declared under `/channels/` (`.proj.specs/0000-maintenance/reports/T-0063/s3.txt`):

- (a) middleware that sends that path to a Tool: with auth `none` the Tool runs.
- (b) middleware that sends it to another route of the student's, or changes the method (run) or a header (read, `security-T-0060.md` S3) so that another route answers: that route runs, with auth `none` and `bearer`.
- (c) a route class (run), or a router class nested in the router (read, `cantus/serve/_guard.py`), whose `matches()` declines a request that a wider route of the same included router, such as `/{a}/{b}`, then serves: that
  route runs, with auth `none` and `bearer`. On FastAPI versions that copy an included router's routes this does not happen (read).

**A fourth form, (d), added on 2026-12-30 with T-0090.** It was refused before T-0090, by accident of the old rule, and comes with 0.7.3. All of this has to be true: a FastAPI before 0.170, which a new installation on Python 3.10 still gets; a wide route of the
student's that stands before the channel and does not take `GET`; its class has a `handle()` of its own that ignores the method; and the channel has a `GET` route of its own (LINE, Telegram and Discord have only `POST` routes). Then a foreign `HEAD` on the channel's path
runs that wide route. Run in process on FastAPI 0.115.2, with a foreign `Host`, a foreign `Origin` and a relay's header: it runs with auth `none`, and with `bearer` unless the route lists `require_auth`, which then answers 401. The migration guide to 0.7.3 says so (S5).

**(d) accepted by the user on 2026-12-30.** Shown to the user: 「2. 一種很少見的自訂寫法，外來的 `HEAD` 請求以前幾乎都會被擋下，修補後會執行那條路由。（條件：FastAPI 是 0.170 以前的版本；自己寫的 channel 有 `GET` 路由；它前面有一條範圍較廣、不收 `GET` 的路由，而且自訂的 `handle()` 不檢查方法。）如果開了 `bearer`，而且那條路由有列出 `require_auth`，仍然會擋下。」 The first of four points was 「接受上面第 1 項和第 2 項。」, the question 「這四項都同意嗎？」. The user: 「四項都同意」. Relayed by the coordinating session.

(d) reopens when the migration guide to 0.7.3 (S5) no longer names these conditions, or when cantus ships a channel with a `GET` route of its own. This condition is the record's; the user has not been asked about it.

What is skipped is the guard's own checks: remote gate, `Host`, `Origin`, JSON only. The credential check that a route carries itself still runs. So with auth `bearer` a Tool, or a target that lists `require_auth`, answers 401
to a request without the token.

Who gets through that would be refused at the target's own path:

| Sender | auth `none` | auth `bearer`, target without `require_auth` | auth `bearer`, a Tool or a target with `require_auth` |
|---|---|---|---|
| a web page without the token (cross-site or DNS rebinding) | yes | yes | no |
| a DNS rebinding page that has the valid token | yes | yes | yes (at its own path 400, or 403 if the page adds `X-Forwarded-For`) |
| a caller through a tunnel, without the token | yes | yes, unless `allowed_hosts` names the tunnel (then the route answers directly as well: K10) | no |
| a caller from the LAN, without the token | yes, if the server can be reached there | no: the route answers it directly as well | no |

`cantus serve` does not start on a non-loopback address with auth `none` unless the opt-out is set, and with the opt-out the remote gate is open anyway (read). So the LAN cell under `none` needs a server that the student starts
on such an address while `Settings.host` still says loopback. Nothing stops `uvicorn.run(app, host="0.0.0.0")`, which a student who adds such middleware may well write.

A plain cross-site page cannot send the token as long as its preflight is refused: 405 without a CORS header in the one shape of (a) that was run for this. It can where the student's code answers the
preflight: their CORS middleware (K1's analysis), or a channel route that answers `OPTIONS` with CORS headers while the middleware rewrites `POST` only (run: the `POST` with the token then runs the Tool). And where the target of
(b) accepts `OPTIONS`, the preflight itself runs it, with auth `none` and `bearer` (run).

WebSocket: (b) was run, (c) was not. The page and the tunnel read the student's socket, with auth `none` and `bearer`; under `bearer` a LAN caller reads it directly as well. `require_auth` is no way out there:
`Depends(require_auth)` on a WebSocket route ends every handshake in a `TypeError` (run). `api-key` behaves as `bearer` where it was run: (a), and (b) with and without `require_auth`, for a cross-site page and a tunnel.

Every row was run in process with a test client, on the FastAPI version in the first line of `s3.txt`. None was run in a browser, over a socket, through a real tunnel or from a real LAN: the LAN is an address and the tunnel is
headers.

**The wider group of senders.** When accepting the forms, the user was told of web pages, and that authentication does not stop (b) and (c). That `require_auth` does stop them makes the accepted risk narrower. The callers through a
tunnel and from the LAN, the page with the token, and WebSocket routes make it wider. The user was told of the first two after #113 was merged, was asked to say so if it changed their decision, and answered 「做更正 PR」, which is not
recorded as an acceptance. The last two were new to them with T-0063's pull request.

**Accepted by the user on 2026-12-23, in a fifth answer.** T-0059's session described the four kinds of sender with their limits (quoted in T-0063), offered a ticket as the other way, and asked 「K1 漏講的四種來源要比照接受，並讓 epic 0002 維持關閉嗎？」. The user:
「比照接受」. The condition is the same: the serve page no longer says so. So the epic stays closed on the user's word, given with all of this known. Still not measured, as the user was told: (c) for a WebSocket, and anything
in a real browser, tunnel or LAN.

How to check the condition, which reads 「serve 頁不再寫明這些風險時，就重新檢視」 as the user saw it and governs: it is met when the page loses the sense of either of these two statements. Both are at `docs/site/protocols/serve.md:221` on `5363667`, and in the
zh-tw mirror: "if a middleware of yours changes them afterwards, the request can end up at another route, where the checks would have refused it", and "a route or router class that overrides `matches()` can also lead to an unchecked
route". The user has not been asked about this way of checking.

The sentences in the last column for K5 to K16 are those of the analysis, which the user could read when answering. For K8 and K12 they were too loose to check, so
two lists say what to look at at least. **The sentence governs.** The lists were written after the first answer, by T-0059 with the coordinating session; the user has
not been asked about them.

**K8.** Compare with `d89843b`, other settings at their defaults, cantus's own routes only. It has changed at least when:

1. with `dashboard_requires_auth=False`, `/tools` with its v0.6 alias `/skills`, `/health` or `/events` returns a kind of data it did not return, or another route answers without a credential;
2. cantus sets `app.state.event_persistence` itself or writes to it;
3. `JsonLinesPersistence` stores a kind of data it did not store.

**How "shows together" is read, confirmed by the user on 2026-12-23** (third answer): a page that *recommends doing both*. By the letter the condition was met when the user first accepted it and still
is: the serve page tells how to turn the flag off in one section ("Whether the dashboard requires auth") and how to attach a store in another (`GET /events`), and there warns that a request then
needs no credential to read the events; the 0.7.1 guide names both in a warning. The user was told that by the letter it is met now, because the serve
page teaches both steps, and that the reading is narrower than the sentence; the rest of this paragraph is the record's.

**K9 and K10, readings confirmed by the user on 2026-12-23**, when release 0.7.1 was prepared (T-0064). Gate 1 found that K9's condition was met by the letter when the user accepted it: the Discord page's last section
suggests "front cantus with your own reverse proxy" (`docs/site/channels/discord.md:182` on `fae26b7`, zh-tw `:180`). `conditions.py` does not search for "reverse proxy", so T-0059 missed it. The coordinating session's
check added that K10's was arguably met too, by the 0.7.1 guide's own channel (`:885-995` on `fae26b7`). It put both among twelve questions, each with a recommendation, and asked 「12 題（含以上三點，以及讓我啟動 OrbStack 並下載
`python:3.12-slim`）都照建議嗎？」. The user: 「全都照建議」. The recommendations, as that session worded them:

- K9 reopens when a page recommends another relay **without** authentication. It stays accepted. The Discord sentence now says to keep bearer on. `docs/site/protocols/serve.md:13` leaves HTTPS to "an upstream reverse proxy or tunnel" without naming authentication there; `:141` and `:214` of the page require it.
- K10's condition is not met by that example, because its route checks its own secret. It stays accepted.

`docs/migrations/MIGRATION_v0.4.3_to_v0.4.4.md:82` mentions deployments that "accept the unsafe default (e.g. behind a reverse-proxy that does the auth)" and says they can suppress the new warning "at the wrapper level". It is the
closest any page comes to K9's reading. T-0064's session reads it as saying who sees a warning in 0.4.4, not as a recommendation, and left it. The user agreed on 2026-12-23: the coordinating
session's table said 「不算 K9 要重新檢視的情況：它說的是由代理負責驗證，也沒有建議這樣部署」 and it asked 「a 到 d 都照建議嗎？」; the answer: 「都照建議」.

**K9, read again for release 0.7.2 (2026-12-27, T-0075).** T-0070 added sentences that name a tunnel or reverse proxy as the way to `https://` (the TUI page, the 0.7.2 guide, the CHANGELOG). T-0075 added to each that the server behind it keeps authentication on. By the reading above K9 does not reopen. The other rows, and those of OQ-028: no condition holds by the recorded readings.

**K10, accepted again on 2026-12-29.** T-0081's LINE and Telegram pages (on its branch then) show how to run the student's worker in one process with the server, so the first half of the condition is read as met. The user has seen the risk again: a route that a student adds without `require_auth` can be reached from outside. Row of a table: 「bot 程式和 server 一起執行的風險（K10），重新看過後繼續接受」; answer 「核准合入，九題都照建議」 (relayed by the coordinating session; the question is in T-0079). Readers learn of it on those two pages. That half opens again when cantus offers another way, at the latest when OQ-011's epic starts; the second half stays as it was. The wording of the condition is the record's.

**Read again for release 0.7.3** (2026-12-30, T-0101), every row, by a fresh reviewer that only read, and ran nothing.

- **K9:** 0.7.3 advises `ssh -L`, a relay that adds no header, on the TUI page, in the guide, in the CHANGELOG and on the serve page, and none of the four said that the server keeps authentication on. T-0101 added it to each. By the reading above K9 does not reopen.
- **K10:** the Discord page has the same `bot.py` since T-0081. It tells nobody to open a tunnel, so the second half does not hold.
- **K5:** met and read again already, below. K8: by the letter only, as confirmed on 2026-12-23. The other rows: no condition holds. That no issue reports a placeholder token (K12) was not looked up.

**K12.** It has happened at least when:

1. a ticket or a change makes `serve()` or `cantus serve` limit failed credentials or generate a token;
2. an issue in this repository, or the user, reports a server that ran with a placeholder token.

**K5, the reading for the command, 2026-12-27** (close-out of epic 0005). Since T-0052 the client reads the token at every request, so by the letter "the way the client gets its credential changes" holds. Question: 「Epic 0005 的八項收尾決定都照建議嗎？」, below a table of the eight with a recommendation, a reason and what happens without a decision. Answer: 「都照建議」 (2026-12-27, in the close-out's session). The row said: 「K5 的重新檢視條件照字面已成立，怎麼讀」, recommendation 「維持接受」, reason 「指令的行為沒變」. So for `cantus tui` K5 stays accepted, and the first half of the sentence is read, in the wording of the analysis, as: the place the client gets
its credential from changes, or it is meant to send it anywhere but to `--url`. The second half, "or a page recommends watching several servers", stays as it is and does not hold. **Python code with two clients in one process** is worse off in 0.7.2 than in 0.7.1: a second server's token also goes to the first. The first question did not say so. Told of it, the user accepted that as well on 2026-12-27: 「其餘未決的也都照建議接受」 (decision D of
`.proj.specs/0005-tui-availability/review/chain-analysis.md`). It rests on the 0.7.2 guide (N5) and the CHANGELOG, which say it and name the way around it; it reopens when they no longer do. It can join the work of OQ-027.
The other rows were checked on `2e2979f` the same day: no condition holds, for K8, K9 and K10 by the readings above.

**Evidence.** On `cd95d55` (2026-12-23) no condition holds; for K8, K9 and K10 that rests on the readings above, and the file did not see the Discord page: `.proj.specs/0000-maintenance/reports/T-0059/conditions.md`, which says per chain what was run and what was
read, and for K1's remainder the two statements quoted above (on `5363667`). Where a reader of 0.7.1 can learn of each: the analysis, decision 4. K8, K12 and K15 are on the pages but not in the CHANGELOG, K15 there only for `allowed_origins`; K1's remainder is on the serve page only.

**K5, read again with epic 0006** (2026-12-30, T-0089): its condition "the way the client gets its credential changes" is met. A client reads the token once, when it is made, so two clients in one program no longer share it. What the row accepts stays: the
command sends the credential of your own server to whatever `--url` names; over `http://` to another computer only with the flag, over `https://` as before. No page recommends watching several servers. K12 is not touched; a weak token now also shows by its mask (OQ-027, risk 14).

**Blocks.** Nothing.

**Not blocked.** Closing epic 0002, as far as these chains go.

**Revisit when.** A condition above is true; the chain then needs a ticket or the user's word again. The session that prepares a release reads this table by hand,
from 0.7.1 on. No document reminds it. The analysis the user read said that every line "is read again at the next release's security review (ADR-0013, item 1)"; that was wrong, because that
review covers the diff since the last tag and does not mention open questions.

---

## OQ-027 — Where does the work on who receives the credential of `cantus tui` go (K2, K3, K4, K7)?

**Deferred on:** 2026-12-23
**Status:** resolved (2026-12-30) by epic `0006-token-recipient`; the 23 risks below were accepted by the user, and the terms below stay in force. 18 to 23 are the six chains found at the close-out (N1 to N6, `.proj.specs/0006-token-recipient/review/chain-analysis.md`).

**Resolution.** K2 and J1 ended, J2 while the server is up, K3 and K7 for the greatest part (what is left: risks 2, 3, 5 and 6), J3 but for the flag, K5 in Python for clients. K4 stands as a risk. From 0.7.3 on:

- a server on this computer is asked directly, never through a proxy (K2, J1);
- `localhost` is `127.0.0.1`, and `[::1]` only while every attempt of that client was refused (K3, J2);
- a token goes over `http://` to another computer only when the user allows it (J3; ADR-0020);
- a client keeps the token that it was made with (K5 in Python);
- the token is masked where a server sends it back, and a crash report has no variables (K7).

**The risks that stay.** The words of the user, with question and date, and what the user was shown: `.proj.specs/0006-token-recipient/reports/T-0089/risks.md` (1 to 17 have the same numbers there; for 18 to 23 see below the table) and
`ticket-rules.md`, section 1. The last ten points were put to the user in a shortened table on 2026-12-30: 「要核准合入 PR 155（head `b437046`）並接受它的兩項風險、把五個測試缺口交給 T-0089，同時接受上表 10 項風險嗎？」. Answer: 「核准合入並全部接受」.
**The column "Reopens when" is the project's condition.** The user was not shown it for these ten points, nor that Textual 8.2.8 does not print variables.

| # | Risk | Accepted | Reopens when |
|---|---|---|---|
| 1 | Whoever takes the port of a server that stopped gets the token (K4) | 2026-12-29 (#136), 「都照建議並核准合入」, and 「B 不會」 | a server can be recognised, or a class uses computers with several people logged in |
| 2 | With `localhost`, a program on `[::1]` gets it as long as `127.0.0.1` refused every attempt, for each client anew | the same answer. Windows also refuses when the server's queue is full: point 1, 2026-12-30 | as 1, or a page recommends `localhost` |
| 3 | The server listens on `[::1]` or the network's address only, and another program is on `127.0.0.1`: that one gets it. On macOS also beside a server on `0.0.0.0` | the macOS half was told with the question about #153, 「核准合入並全部接受」. The first half: point 1, 2026-12-30 | as 1 |
| 4 | With the flag, everyone on the way reads the token and can run every tool; nothing on the screen says that the flag is on | 2026-12-29 (#136), 「都照建議並核准合入」; that the screen does not say so was told with the question about #153, 「核准合入並全部接受」. The tools: point 2, 2026-12-30 | a page recommends the flag outside a network that the teacher controls, or `cantus serve` gets `https` |
| 5 | A token that is short, split, shortened or encoded is shown; `FetchResult.data`, widgets and clients of one's own mask nothing | the token: 2026-12-29 (#136), 「都照建議並核准合入」. `FetchResult.data`, widgets and clients of one's own: 2026-12-30 (#156), 「核准合入並全部接受」 | what is masked, or the shortest length, changes |
| 6 | A library shortens a text before the mask sees it, and a part of the token stands in a report; needs code of the student's own | 2026-12-30 (#155) | as 5 |
| 7 | `panic()` and `exit(message=…)` mask nothing; a report has limits | #153, 「核准合入並全部接受」, one of the five things (T-0088's test plan) | what a report shows changes |
| 8 | Textual's log and its development tools, and `INFO` logging of `httpx`, write messages, a URL and a run id unmasked; with `DEBUG` of `httpcore` the login of a SOCKS proxy | the ten points, 2026-12-30 | the TUI or a page switches one on |
| 9 | A login without `@host`, with the flag, goes to a computer with the user's name; the same mistake in a proxy's address; a login without a token goes over `http://` as before, to a proxy too, and so does that of `http://user:12345`, where `@` and the host were forgotten. (C-08 of `security-T-0086.md`, a URL without a host sends its login to a proxy, did not reproduce on 2026-12-30: the proxy gets a connection without a byte; `.proj.specs/0006-token-recipient/reports/T-0089/login_without_host.txt`) | the ten points, 2026-12-30 | a page shows a login in `--url`, or how a URL is read changes |
| 10 | A connection made in the moment in which its request is cancelled goes unnoticed, so a later refusal can lead to `[::1]` | the ten points, 2026-12-30 | requests are cancelled more often, or that rule changes |
| 11 | A server on `[::1]` only is not reached with `localhost` where `127.0.0.1` answers nothing | the rule was confirmed (reading 1, 2026-12-29), this result: point 10, 2026-12-30 | somebody reports it |
| 12 | Two `CantusTUI(url=…)` in one program use the token of the moment they run | the ten points, 2026-12-30 | a page shows two dashboards in one program |
| 13 | `localhost` in a proxy's address: a program on `[::1]` can take the proxy's place | the ten points, 2026-12-30 | a page shows a proxy's address |
| 14 | A word that turns into `***` tells what the token is | the ten points, 2026-12-30 | a placeholder token is seen in real use (K12) |
| 15 | A later Textual 8.x could hand a report of its own with variables to `panic()` or `exit(message=…)`, or print it through another console, a callback or a thread; cantus would let it through. 8.2.8 does the first already when its keyboard thread fails, without variables. 0.7.3 is the last release for Python 3.10 and 3.11. The committee: named, not built, 3 to 2 | point 8, 2026-12-30 | a new Textual 8.x, by the weekly test |
| 16 | A tool that prints the variables of a Python frame can show the password of `http://user:12345` | point 4, 2026-12-30 | as 9 |
| 17 | A report with hundreds of exceptions takes seconds; a circle of causes in a worker never ends, in Textual itself | 2026-12-30 (#155) | the number of exceptions gets a limit |
| 18 | N1: the address of a class server, or its name, belongs to another computer later; a program there with the same port gets the token from a dashboard that is still open, or started with the old address | 2026-12-30 (T-0100) | as 1, or as 4 |
| 19 | N2: `ssh -L`. On a computer that others use as well, whoever holds the port at the far end gets the token; when `ssh` ends, whoever takes the port on this computer | 2026-12-30 (T-0100) | a class reaches a computer that several people use by `ssh`, or a page recommends `ssh -L` for one |
| 20 | N3: while a bot restarts its port is free, and a program that takes it gets the token from an open dashboard | 2026-12-30 (T-0100) | as 1, or a page shows a bot that restarts by itself |
| 21 | N4: on Windows somebody can keep a server busy on purpose, so that it refuses; then risk 2 | 2026-12-30 (T-0100) | as 2 |
| 22 | N5: a proxy that opens `https://`, whose certificate cantus was made to trust, reads the token | 2026-12-30 (T-0100) | the pages no longer say so, or a page tells how to make cantus trust such a certificate |
| 23 | N6: lines of source in a crash report are not masked, so a token written into the student's own program is in it | 2026-12-30 (T-0100) | as 7, or the page no longer says to read a report before sharing it |

**18 to 23.** The coordinating session asked on 2026-12-30, among other points: 「接受六種剩下的風險，其中四種開 T-0100 寫進頁面。」, with 「都照建議嗎？」 at the end. Answer: 「都照建議」. The six were described to the user in the zh-TW part of the chain analysis; the column "Reopens when" was not shown.
The user was also asked whether anybody in a class reaches a shared computer by `ssh`, and told that silence is taken as no. They did not speak of it, so 19 rests on that reading. T-0100 wrote 18, 19 and 21 into the TUI page, the guide and the CHANGELOG, and 20 into the guide, the CHANGELOG and the bot pages; the TUI page had the general case of 20 already. 22 and 23 stood on the TUI page and in the guide already.

**The tunnel at a restart: the rule was confirmed on 2026-12-30, with the merge of T-0100 (#158).** Question: 「合入 PR 158（head `3b18be7`）。合入也等於確認：電腦也有別人在用時，才需要每次重啟 bot 前關掉通道。」, one of three points, with 「三項都照建議嗎？」 at the end. Answer: 「都照建議」. While a bot restarts with its tunnel open, a program that takes the port gets the messages to the bot, and on Telegram the `secret_token`. The LINE and Telegram pages say to close the tunnel at every restart on a computer that others use, and leave it to the student on a computer of their own, with the risk named.
The task had said to close it every time; the committee narrowed it, 5 to 0 (`.proj.specs/_reports/committee-2026-12-30-t-0100/`), because a new tunnel has a new URL. Reopens when a page shows a bot that restarts by itself, or a class shares computers. The question did not name what such a program receives, and did not show when this reopens; the pull request's text named the first. Both are the record's.

**Read again for release 0.7.3** (2026-12-30, T-0101): no condition holds but 9 and 16, by the letter, as the next paragraph says. For 2 and 21, "a page recommends `localhost`" is read as: for `cantus tui`; the READMEs use it for a `curl` without a token, the serve page and the server's log for a browser. The user has not been asked about this reading. 15 is looked up again on the day: the newest Textual was 8.2.8.

**Read at the writing of the 0.7.3 guide** (2026-12-30, T-0089, stage 7): its entry C3 shows `http://student:secret@127.0.0.1:8765` as Python code that is refused, and allows a login with `api-key` when something in front of the server needs it. By the letter that meets "a page shows a login in `--url`" (9, 16). Looked at again: nothing about the two risks changed, because no address of that kind is recommended and what is sent is what was accepted. The user was told with the merge of T-0089 (#156, 2026-12-30): 「要接受這三件事，並核准在 CI 全綠後合入 PR 156（head `2f62c43`）嗎？」, the second of the three being that an example of a login in the address now stands in the guide and that the acceptance
stays. Answer: 「核准合入並全部接受」. The first of the three was the second half of risk 5. The user was also told that point 5 of the ten had said too much (risk 9). No page shows a proxy's address (13). Now risk 22: a proxy whose certificate cantus was made to trust (`SSL_CERT_FILE`, `SSL_CERT_DIR`) reads the token over `https://` as well; the spec's table of secrets has it, and the pages, the guide and the CHANGELOG say it.

A reader learns of them on the TUI page, in the guide for 0.7.3 ("What stays a risk") and, those of TR-70, in the CHANGELOG. Not verified: the command on Windows, Linux x86_64, a real proxy product, a second real computer, the real proxy settings of a system.

**Reason.** The four chains need new behaviour in the client: no proxy for a loopback server (K2); no credential to another listener behind `localhost` (K3)
or to a program that takes the port of a stopped server (K4); hiding the known credential in text that a server sends back (K7). Epic 0005's frozen spec
protects the token but does not cover where the client sends it (`.proj.specs/0005-tui-availability/spec.en.md:309-314`), so it cannot take them in as it stands. K6, the crash
screen, is not part of this: it is T-0054's.

**The exception.** Both answers of the user are from 2026-12-23 and were relayed to T-0059 by the coordinating session.

- It asked 「K2、K3、K4、K7 的程式修正放哪裡（建議現在記為例外，之後另開 epic）」 among four points; the user answered 「照建議處理」.
- It asked for the end of the exception: 「K2、K3、K4、K7 的例外：最遲由 0.7.1 之後第一個進入 stage 1 或 stage 4 的 epic 開票或決定歸屬。」; the user answered 「三項都照建議」.

So the work is to get an epic of its own later, and **the first epic that enters stage 1 or stage 4 after 0.7.1 opens the ticket, or decides where the work goes**, at the latest. That is
most likely `0003-async-core` at its stage 4 (inferred: its stage 1 is over by ADR-0017, and epic 0005 is past its stage 4). If 0003 reaches stage 4 before 0.7.1 is out, the duty moves to the next
epic. No document reminds either stage of this entry.

**Evidence.**

- Verified, by running it on `main` and on 0.7.0: `.proj.specs/0002-serve-hardening/reports/close-out/` and `.proj.specs/0000-maintenance/reports/T-0061/measurements.txt`. K2, K3 and K4 are the
  same in both. K7 is in both for the version field, a trace summary and the list of gated paths; through the reason of a `401` it is new in 0.7.1.
- Verified, by reading: what a reader of 0.7.1 is told. K2, K3 and K4 are in the CHANGELOG's known issues and in the warning "Tokens are credentials" of `docs/site/tui.md`, with ways to
  avoid them. K7 was on the TUI page only ("On the screen") when this entry was written; since T-0064 it is a known issue of its own in the CHANGELOG, with more places than are named above.
- Not verified: Windows, Linux, separate user accounts, a real system proxy.

**Directions chosen by the user on 2026-12-25; the question stays open.** T-0054 of epic 0005 put the choices with measurements to the user, through the coordinating session. Question: 「兩項都照建議嗎？也就是 T-0054 不改 proxy 與 `localhost`，只記下方向留給之後的 epic，並採用上面的訊息和遮蔽方式。」
Answer: 「兩項都照建議」. The second of the two is about T-0054's messages. For the epic that takes this work:

- K2: an address on this machine is always asked directly, without a proxy. Any other address goes on using the proxy of the environment.
- K3: `localhost` tries `127.0.0.1` first and then `[::1]`.
- K4 and K7 were not asked about.

What was measured (`.proj.specs/0005-tui-availability/reports/T-0054/probes/receivers.txt`): today a proxy gets the token for an `http://` address on this machine, and `NO_PROXY` helps only when it names the host as `--url` does; with no proxy at all, a server behind one cannot be reached;
writing `127.0.0.1` for `localhost` would lose a server that listens on `[::1]` only, and trying both does not. Not measured: Windows, Linux, separate user accounts, the proxy settings of a system, a real proxy or tunnel, and the order of K3 with `https`.

**Added on 2026-12-27, at the close-out of epic 0005.** 0.7.2 reads the settings and connects again at every request, so K2 and K3 are wider than in 0.7.1, and a third way is new here
(`.proj.specs/0005-tui-availability/review/chain-analysis.md`, J1 to J3; run on `main` and on 0.7.1):

- K2: a proxy of the system that is switched on while the TUI runs gets the token.
- K3: a program that takes `[::1]` while the TUI runs gets the token. In 0.7.1 it needed a pause, a slow Tool or a longer interval.
- **J3, new:** when the name in an `http://` `--url` leads to another address while the TUI runs, that address gets the token. No direction is chosen for it.

The user extended the exception to all three and chose where the work goes: a small epic of its own after 0.7.2. The deadline above stays: the first epic that enters stage 1 or stage 4 opens the tickets or decides. Question: 「Epic 0005 的八項收尾決定都照建議嗎？」, below a table of the eight with a recommendation, a reason and what happens without a decision. Answer: 「都照建議」 (2026-12-27, in the close-out's session). The row said: 「OQ-027 的例外是否包含變寬的 J1、J2 與新的 J3」, recommendation 「包含，0.7.2 之後開一個小 epic」.
J3 is among the known issues of 0.7.2 since T-0070 (decision 6).

**Directions chosen by the committee on 2026-12-29** (`.proj.specs/_reports/committee-2026-12-29-before-0003/README.md`, D5 to D8, with the votes and minority opinions). The work is epic `0006-token-recipient`. The user confirms them at that epic's gates.

- K4: documented only. What is left is a risk that only the user can accept, by name, at one of those gates. Members named as a reason to look again: a computer that several people are logged in to.
- J3: over `http://` to an address that is not this machine the client sends no token unless a flag allows it. The message names the flag and what it costs. A connection without a token is not affected. So a teacher who watches a class server over `http://` in the local network needs the flag. From 0.7.3 on.
- K7: where a text holds the whole known token, and the token has at least 8 characters, the TUI masks all of it, before it cuts or escapes the text. The run ID used for requests stays as it is.
- K5 (OQ-026), in Python: `IntrospectionClient` reads its token once, when it is created, and keeps it. 0.7.2 keeps the token off the client on purpose, because Textual's crash report prints variables; the work has to show that the token does not get into that report.
- J3 and K5 change a public interface: CHANGELOG and migration guide.
- Two points of T-0077 join: an `auth_mode` that does not exist, and a login in `--url`.

**Blocks.** Nothing now.

**Not blocked.** 0.7.1; 0.7.2; closing epic 0002, as far as these chains go; epic 0005, whose scope this does not change. K5 (OQ-026) can join the same work.

**Revisit when.** A condition in the table above is true. The session that prepares a release reads that table by hand, with those of OQ-026 and OQ-028.

---

## OQ-028 — Which chains of epic 0005 stand as accepted risks, and what reopens each one?

**Deferred on:** 2026-12-27
**Status:** resolved (2026-12-27): accepted by the user in two answers; the terms below stay in force.

**Reason.** `docs/agents/review.md` wants a ticket for every chain that crosses a trust boundary and has no clause for exceptions (OQ-024). For these five the user decided on an exception, as in OQ-026. What each does, and its evidence:
`.proj.specs/0005-tui-availability/review/chain-analysis.md`.

**The answer.** Question: 「Epic 0005 的八項收尾決定都照建議嗎？」, below a table of the eight with a recommendation, a reason and what happens without a decision. Answer: 「都照建議」 (2026-12-27, in the close-out's session). The row said: 「是否接受 J6、J7、J9、J11、J15」, recommendation 「接受，附重新檢視條件」, reason 「影響小」. The question described J6, J7 and J9 in a few words and referred to the analysis for J11 and J15; the conditions stood in the analysis only.

| Chain | Accepted in the first answer, as it was told | Accepted in the second answer | Reopens when |
|---|---|---|---|
| J6 (P2) | a login in `--url` without `@host`: a crash report shows the password | the token goes to a machine with the user's name; a secret in the path or query is shown too | a page shows a login in `--url`, or a ticket changes how a URL or a proxy's address is read, masked or used |
| J7 (P2) | a server that sends the token back as a run id: the report of a crash during a trace request shows it | - | what a crash report shows changes, or the page no longer says to read it first |
| J9 (P2) | a caller of a Tool can make the steps of its own run too large to show | with 500 characters it hides its other argument names; it can draw a line that reads like a step | the 1 MiB limit, the 500 characters, or what a trace says changes |
| J11 (P2) | a caller of Tools can push runs out of the server's list, and a body that cannot be read stays as a run that seems to be running | calls that go on can keep the Inspector at `(loading…)` (inferred) | the length of the list, what it notes for such a body, what the cursor does, or when a request for steps is cancelled changes |
| J15 (P2) | what the mouse has marked can be changed by the server before `Ctrl+C` | several lines of Dataflow, each beginning with the server's text | a page advises copying from the dashboard, or how it selects or copies changes |

**The second answer.** What came to light after the first, the third column, was put to the user with a recommendation for each point (decisions B and C of the analysis). Answer: 「其餘未決的也都照建議接受」 (2026-12-27, in the close-out's session). The question described the wider forms; the conditions in the last column, wider than those of
the first answer, stood in this table at `ff8c821`, and the question said that they grow.

**Where a reader learns of them** (T-0075, both languages of the TUI page). J6, J7: "When `cantus tui` does not start" and the warning about tokens. J9, J11: in part, in the paragraph on what a step shows; the page also says that steps can be too large and that `(loading…)` can stay, not that a caller can cause it. J15: the same paragraph.

**In the same answer,** without a chain of their own: E, on Python 3.10.0 to 3.10.6 one number of 1 MiB holds the TUI for about 10 s, accepted until v0.8.0; G, what is left of J13 after T-0069: accepted on 2026-12-27 as described then; the conditions and the size are kept in T-0069; F, three readings of criteria. D is in OQ-026.

**Blocks.** Nothing. Epic 0005 closes with T-0070's landing and the comparison that the coordinating session makes then (the analysis, "The closing").

**Read again with T-0070** (2026-12-27): the condition of J9, "what a trace says", is not met. The steps say what they said; the TUI asks for them less often, and has two new lines for steps that it does not have. J11's "when a request for steps is cancelled" did not change either. J7: what a crash report shows is unchanged, and the pages still say to read it first. J6: the pages and the CHANGELOG now say what goes wrong with a login in `--url` that lacks `@` and the host; they show no such address and recommend none, so "a page shows a login in `--url`" is read as not met. How a URL is read, masked or used is unchanged.

**Read again for release 0.7.3** (2026-12-30, T-0101): J11 and J15 do not hold, E does not either (v0.8.0 needs 3.12). J6, J7 and J9 are met as said next; what stays of J6 and J7 the user accepted as risks 5, 6, 9 and 16 of OQ-027, and of J9 nothing changed. The TUI page and the guide also print `http://user:12345`, as an example of what goes wrong.

**Read again with epic 0006** (2026-12-30, T-0089). Three conditions are met:

- J6, "how a URL is used": over `http://` the token goes to a machine with the user's name only with the flag, and a login beside a bearer token is refused. A crash report shows no variables, so the password is not in it from there. What stays is risk 9 and 16 of OQ-027.
- J7, "what a crash report shows": it has no variables and the token is masked in messages. The page still says to read it first. What stays is risk 5 and 6 of OQ-027.
- J9, "what a trace says": only that a masked token is `***` there. The 1 MiB and the 500 characters did not change, so what J9 accepts stays.

**Not blocked.** Nothing waits for it.

**Revisit when.** A condition above is true; for E, when v0.8.0 keeps a Python below 3.12. The session that prepares a release reads this table by hand, with that of OQ-026.

## OQ-029 — What does epic `0004-async-surfaces` do with `expose_as_anthropic_memory_tool`, and what follows for memory?

**Deferred on:** 2026-12-29
**Status:** open: direction chosen by the committee, 5 to 0; the user confirms it at the gates of epic `0004-async-surfaces`.

**Reason.** The function returns a dict that is not the tool entry that Anthropic documents, so its use as described is not expected to work. Deprecating it changes
contract surface, which needs an epic. The decision is recorded here because this is where that epic's stage 1 looks.

**Evidence.** `.proj.specs/_reports/committee-2026-12-29-t-0091/README.md` (Q1, Q2) and `questions.md` beside it. No call to the API was made: that it refuses
the dict is inferred from the documentation and the SDK's type.

**Chosen.**
- Direction chosen by the committee; the user confirms it at that epic's gates, because it changes contract surface: epic 0004 deprecates the function, with a warning that names `Agent(model, tools=AutoMemory(backend).tools)`; it goes with the other aliases. Until then
  T-0091 has made the page and the docstrings say what the dict is.
- What `delete` and `str_replace` tell the model is to be corrected in 0.7.3 (T-0096). A real deletion is for the session epic (OQ-009) to weigh.

**Also for epic 0004.** Names, descriptions and results of remote tools come from the MCP server and enter the prompt; the pages say so for the schema only
(SEC-T0017-3, T-0032). It matters once the MCP adapters work; the adapters page and the docstring of `cantus.adapters` then lose their notes about the failure.

**Blocks.** Nothing.

**Revisit when.** Epic `0004-async-surfaces` starts stage 1.
