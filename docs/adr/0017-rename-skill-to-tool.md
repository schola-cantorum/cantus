---
status: accepted
enforcement: manual
date: 2026-11-12
---

# Skill becomes Tool, and Skill is freed for Agent Skills

In cantus a `Skill` is a callable the model can invoke (`cantus/protocols/skill.py:35-65`). Since
December 2025 the Agent Skills open standard uses "skill" for a `SKILL.md` folder of instructions
that an agent loads on demand, and Claude Code, Codex CLI and Gemini CLI read that format. cantus
wants to adopt Agent Skills, and students who move on to those tools should meet the same words.

We decided to rename the callable to **Tool** and to give the name **Skill** to Agent Skills, in two
releases:

1. **v0.7.0** adds `Tool`, `@tool` and `register_tool`. `Skill`, `@skill` and `register_skill`
   remain as aliases that emit `DeprecationWarning`.
2. **A later minor release** removes the aliases, and `Skill` then names an Agent Skill.

`@tool` returns a Tool without registering it; tools reach an agent explicitly through
`Agent(tools=[...])`, as in mainstream SDKs. During the alias period `@skill` keeps its current
behaviour of registering into the process-wide registry (`cantus/protocols/skill.py:107-116`), and
an `Agent` created without `tools=` still falls back to that registry
(`cantus/core/agent.py:80`), emitting a `DeprecationWarning`; both behaviours end with the aliases.
Removing the implicit registry is also what lets subagents hold different tool sets (OQ-007).

## Scope of the rename

The rename covers the public API, its docstrings and error messages, `docs/site/**` with its
`zh-tw/**` mirror, the live pages elsewhere under `docs/` (such as `docs/quickstart-desktop.md` and
`docs/llms-txt.md`), both READMEs, `notebooks/`, `docs/api/`, `CONTEXT.md`, the CHANGELOG and a
migration guide, and the tutorial's practice world with its fixture (ADR-0004). The epic's spec
lists every file a search for the old names finds; ADRs, research notes, past migration guides,
redirect stubs, superseded snapshots and generated data are left as they are. ludus imports `cantus.protocols.skill.register_skill`
(`ludus/skills/ludus_skill/skill.py:109` in the sibling repository), so ludus keeps working on v0.7 through the aliases. ludus migrates to the new API once v0.7.0
is published, rather than pinning `cantus<0.8`: the async-core epic is expected to ship as v0.8.0
with the aliases still present, and such a pin would hold ludus back for no reason. It must have
migrated before the release that removes the aliases. How `cantus serve` is affected, namely its
`/skills` HTTP paths, how it discovers tools once `@tool` stops registering globally, and the
related event names, and in which phase each is renamed or kept, is decided by the rename epic's
spec. The rename epic writes an internal migration document with an agent prompt for that
work in its spec folder, in English with a Traditional Chinese summary.

## Enforcement

The delivery order is a planning decision; no file can check it. At each epic's stage 1 the main
session reads the order in the Amendment below and names the epic's place in it, and the user confirms it at that stage's
gate. Phase one's behaviour is covered by the alias tests under `tests/legacy/`.

## Considered options

- **Rename in one release.** Rejected: code written for v0.6 would silently get a different
  `Skill`, and students would face errors that do not name the cause.
- **Name the new concept `AgentSkill` and keep `Skill` for tools.** Rejected: it avoids the clash
  but leaves students with words that differ from the tools they will use next.
- **Keep `@tool` registering globally.** Rejected: the rename is already breaking, so aligning the
  semantics now costs one break instead of two, and passing tools to the agent makes visible which
  tools it can call.

## Consequences

- Delivery order: (1) Tool rename, phase one; (2) async core, loop stages, seam injection and the
  prompt-assembly seam (ADR-0015, ADR-0016); (3) tool calling; (4) context; (5) permissions; (6) session;
  (7) Agent Skill loading together with alias removal, at least one release after (1); (8)
  subagents; (9) lifecycle hook implementation. The order students learn these in is decided by the
  tutorial, not by this list.
  The Amendment below restates this order by epic.
- ADR-0004's six practice-world actions keep their names and parameters; only the way they are
  registered changes. The capstone swap becomes "change only the tools passed to the agent", and
  ADR-0004 and the glossary say so.

## Amendment (2026-12-05, T-0031)

Phase one (the rename with aliases) landed in v0.7.0; phase two, alias removal together with Agent
Skill loading, is still pending. Epic 0001's retrospective (decision 3) moved this ADR to accepted on
that basis, and the user decided it at the 2026-12-05 stage 1 of epics 0002 and 0003. ADR-0015 and
ADR-0016 stay proposed until `0003-async-core` lands.

The same stage 1 restated the delivery order with named epics, adding `0002-serve-hardening`,
`0004-async-surfaces`, a conditional Gemma epic and OQ-011's worker epic. The order is now:

1. `0001-tool-rename-phase-one` (done).
2. `0002-serve-hardening`.
3. `0003-async-core`: the background-loop runner, loop steps, seam injection and the
   prompt-assembly seam (ADR-0015, ADR-0016).
4. `0004-async-surfaces`: MCP adapters and HTTP dispatch through the dispatch loop step.
5. A Gemma prompt epic, only if the prompt-assembly default of `0003-async-core` cannot make Gemma
   run the loop (OQ-015).
6. OQ-011's worker epic.
7. Then tool calling, context, permissions, session, Agent Skill loading together with alias removal
   (at least one release after phase one), subagents, and lifecycle hook implementation.

The async-core work is still expected to ship as v0.8.0. ADR-0016 still gives the MCP adapters fix
and the cookbook worker update to the async-core epic until its own amendment (on branch
`specs/0003-async-core`) lands. Records written before this amendment refer to epics by their position in the original list under Consequences ("third in
ADR-0017's order" is tool calling, "seventh" is Agent Skill loading with alias removal); read those
positions against that list, not this one.

## Amendment (2026-12-31): the async core is split

After the stage 3 of `0003-async-core` the user decided to split it (「拆」, `.proj.specs/0003-async-core/reports/user-questions.md`). The order from item 3 on is now:

3. `0007-loop-that-works`, planned as v0.8.0: Python 3.12, the default prompt and how a reply is read, the prompt-assembly seam, validated objects for Tools, `max_retries`, a central check before each Tool. All on the synchronous loop.
4. `0003-async-core`, planned as v0.9.0: the background loop, `arun()`, `async def` Tools, hooks and seam methods (ADR-0016).
5. `0004-async-surfaces`, as before.

The Gemma prompt epic (item 5 of the list above) has no trigger while Colab is deferred (OQ-015). What follows it keeps its order. ADR-0015 can be accepted when `0007-loop-that-works` lands its first seam; ADR-0016 waits for
`0003-async-core`. Where this ADR says that the async core ships as v0.8.0, read v0.9.0; what it says about ludus and the aliases holds for both.
