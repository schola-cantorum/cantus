# Cantus

A teaching-oriented agent framework. This glossary holds vocabulary specific to
how this project talks about itself — not general programming concepts, and not
terms that already have an authoritative definition elsewhere (an epic spec or
the API reference under `docs/api/`). A second definition site is drift waiting
to happen.

## Language

### Harness vocabulary

**Tool**:
A callable the model can ask the agent to invoke, described to the model by
its name, description and argument schema.
_Avoid_: Skill (for a callable), function, action

**Registry**:
A collection of Tools that student code fills explicitly and hands to an agent
or to a server; a Tool belongs to a registry only because someone put it there.
_Avoid_: toolbox, toolkit, global registry (for the collection a student builds)

**Agent Skill**:
A folder of instructions and resources headed by a `SKILL.md` file, in the
format of the Agent Skills open standard, that an agent loads on demand.
_Avoid_: bare "Skill" while the legacy `Skill` alias still names a Tool, prompt pack, plugin

**Seam**:
A named place where the framework lets student code replace one behaviour of
the harness, shipped with a default implementation that follows mainstream
agent harnesses.
_Avoid_: extension point, plugin slot, hook (a hook observes or intercepts an
event; a seam replaces a strategy)

**Loop step**:
One of the parts the agent loop is divided into, such as assembling the
prompt, calling the model, parsing its output, validating arguments and
dispatching a Tool; the loop runs its steps in a fixed order on every turn.
_Avoid_: stage (a stage is one of the nine delivery-pipeline stages), phase

**Prompt assembler**:
The seam that turns the agent's current state, its Tools and its Soul into
the messages the model receives.
_Avoid_: prompt builder, prompt template, "the prompt" (for the component)

**Channel gateway**:
A shipped component that connects one chat platform to cantus: it queues the
platform's inbound messages and sends replies back.
_Avoid_: channel plugin, bot, connector

### Self-verification

**Claimed guardrail**:
An automated check that one of this project's own documents asserts exists.
_Avoid_: documented check, promised check

**Unimplemented guardrail**:
A claimed guardrail with no implementation. Worse than making no claim, because
a reader who believes the check is running drops the caution they would
otherwise apply.
_Avoid_: missing check, gap, unenforced rule

### Documentation as executable evidence

**Expected-output block**:
The fenced `text` block on a documentation page that follows a prose line
saying "You should see" (or "你應該看到") and states what the reader sees
after running the page's Python blocks in order. ADR-0003 defines it as the
page's acceptance test; whether a test enforces it is stated by that ADR's
status, not by this glossary.
_Avoid_: sample output, example output, "you should see" section

**Scripted model**:
A stand-in for an LLM that returns a fixed sequence of tool-call JSON replies.
Used in lessons and in documentation tests so every reader and every CI run
walks the same Agent loop. It lives in lesson text, not in the package.
_Avoid_: mock model, fake model, stub LLM

**Practice world**:
The pure-Python grid world defined inside the tutorial. It exposes the same six
actions as a ludus plot (`move_to`, `dig`, `place`, `inspect`, `get_self`,
`submit`) so a learner can swap it for the tools that ludus's
`register_ludus_skills` installs by changing only the tools passed to the agent.
_Avoid_: toy world, sandbox, simulator

**Evidence ledger**:
The per-audit table that maps each documentation claim to the source line that
supports it, the command that verified it, and the observed result. It records
one day's verification and is not versioned. Durable evidence lives only in
committed tests and fixtures; the ledger never substitutes for them.
_Avoid_: V&V report, traceability matrix, audit log
