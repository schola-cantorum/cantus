# Three questions for the committee (T-0091, 2026-12-29, `main` at `4f7b95c`)

All three are about shipped behaviour, so none is fixed in T-0091; T-0091 makes the pages tell the truth
meanwhile. No call to a provider was made (no key).

## Q1. `expose_as_anthropic_memory_tool`: repair, deprecate or leave?

**Checked**
- It returns `{"type": "memory", "name": "memory", "description", "commands"}` (`cantus/adapters/anthropic_memory.py:99-104`).
  Anthropic's page (read 2026-12-29, platform.claude.com, "Memory tool") calls `{"type": "memory_20250818", "name": "memory"}`
  "the entire configuration". The SDK 0.125.0 type `MemoryTool20250818Param` knows no `commands` and no `description`.
  That the API refuses the dict is inferred, not run.
- The documented tool is another thing: six commands on files under `/memories` (`path`, `file_text`, …). A cantus
  `Memory` holds turns and has `remember` and `recall`. The documented dict is a constant that needs no `memory` argument.
- The four tests fix today's shape, none meets the API. Since v0.3.2; exported from `cantus.adapters`.
- The other way exists: `AutoMemory(backend).tools` given to an `Agent`. With an Anthropic model it meets Q3.

**Options**
- A. Deprecate it, with a warning that names `Agent(model, tools=AutoMemory(backend).tools)`; remove it with the other aliases.
- B. Return the documented dict. The function then ignores its argument, and the student has to write a file store that no cantus `Memory` is.
- C. Return four ordinary client tools in Anthropic's format (`name`, `description`, `input_schema`) made from `AutoMemory`. It would
  work with turns, but the return type changes from dict to list, and the name then promises Anthropic's memory tool, which it is not.
- D. Leave it; only the page changes.

**Recommendation: A**, in epic `0004-async-surfaces`, which repairs the other adapters and has a spec anyway. Until then T-0091's text.
Why: it cannot have worked as described, B and C both keep a name that misleads. Against A: a deprecation is work for a function
that probably nobody uses; D is cheaper.

## Q2. `delete` tells the model that turns are "marked as deleted"

**Checked**
- Description: "Mark stored turns … as deleted. … Backends without hard delete return the count without removal"
  (`cantus/protocols/memory_auto.py:98-103`). `run` returns `len(recall(query))` (`:105-106`). No shipped backend has a delete.
- Run: "forget my phone", scripted model calls `delete`: result `1`, and `recall("phone")` still returns the turn.
  The result does not say that nothing was removed. That a real model then says "deleted" is likely, not shown.

**Options**
- A. Change the description only: "Count the stored turns that match. Nothing is removed." The name stays.
- B. Make it delete: an optional method on `Memory`, implemented by the shipped backends. New contract surface.
- C. Take `delete` out of `AutoMemory.tools`. Breaks code that unpacks four tools, the docstring's own example too.
- D. Leave it.

**Recommendation: A now, B for the session epic to weigh.** A changes a text that a model reads and no signature. It is runtime, so not
the lightweight path: either one small ticket with the user's leave to skip the spec, for 0.7.3, or 0003, which touches the prompt.
I would take 0.7.3: a student's bot can promise a stranger that a phone number is gone.

## Q3. NEW: an `Agent` on an Anthropic model always fails

**Checked**
- Run with `cantus-agent[anthropic]==0.7.2` from PyPI, `anthropic` 0.125.0, Python 3.13, README's own block, placeholder key:
  `agent.run(...)` ends in `TypeError: Missing required arguments; Expected either ('max_tokens', 'messages' and 'model') …`,
  before any network use. The same `chat()` call with `max_tokens=64` gets as far as the network.
- Cause: the API needs `max_tokens`, the adapter leaves it to the caller on purpose (`cantus/model/providers/anthropic.py:9-11`), and
  `Agent.step` calls `generate(prompt)` without it (`cantus/core/agent.py:222-224`, `cantus/model/bridge.py:40-45`).
  `load_chat_model(..., max_tokens=…)` fails too: it goes to the client's constructor.
- Pages that show it as working: README.md and README.zhTW.md (Anthropic block), `quickstart-providers.md:122` and its mirror, the desktop
  quickstart's sentence on `"anthropic/claude-..."`, the example in the docstring of `ChatModelAsHandle`. CI cannot see it: the page
  runner puts a scripted model in that line. `multi_provider_smoke.ipynb` has the case (bridge into an `Agent`) but is run by hand.
- The other adapters were not checked for the same fault. I found it on the way; no ticket or open question names it.

**Options**
- A. The Anthropic adapter sends a default when the caller gives none (for example 1024; the number is a choice).
- B. `ChatModelAsHandle(chat, max_tokens=…)`, or any keyword, passed to every `chat()`. New public parameter; the pages must then show it.
- C. Only the pages: say that it does not work, or show a five-line handle of one's own.
- A and B do not exclude each other.

**Recommendation: A, as a ticket of its own, in 0.7.3**, with a test that runs an `Agent` over the adapter with a fake client. It makes the
published examples true without a change for the reader, and callers who pass a value see no change. The docstring's rule "does not
silently inject a default" is reversed on purpose. It needs the user's leave to skip the spec (runtime change). Until it lands,
T-0091 can add one sentence to the provider pages and the READMEs if the release is not near; T-0072 is changing those too.

## Test plans

- **T-0092:** no test changes, so no plan.
- **T-0091:** no test changes, so no plan. Docstrings and pages only; `tests/test_memory_auto.py:81` and `:142` must pass unchanged,
  and the page runner compares the line added to the Memory page's expected output.
