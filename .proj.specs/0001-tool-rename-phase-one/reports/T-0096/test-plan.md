# T-0096 test plan

Ticket: `.proj.tickets/0001-tool-rename-phase-one/T-0096-memory-tools-tell-the-truth.md`.
Status: **draft, 2026-12-29.** Not settled, and no test is written. Two answers come first: the user's, whether the ticket may go
without a spec, and the settlement of this plan.

All rows run offline with the existing `ScriptedModel`, which keeps the prompts it was given.

| # | Kind | Seam | Test intent | Scope | Criterion | Boundary conditions |
|---|---|---|---|---|---|---|
| 1 | R | the prompt of `Agent(model, tools=AutoMemory(backend).tools)` | `delete`'s description, read from the JSON in the prompt, says "Nothing is removed" and holds neither "deleted" nor "mark" | `tests/test_memory_auto.py`, new test | 1 | read from the prompt, not from the class, so that a lost description fails too |
| 2 | R | the same | `str_replace`'s description says that the original turns are not removed | the same test module, new test | 1 | - |
| 3 | R | `expose_as_anthropic_memory_tool` | the dict's texts for the two commands equal those of the tools | `tests/adapters/test_anthropic_memory.py`, new test | 2 | a `Memory` and an `AutoMemory` as argument |
| 4 | G | the tools in an agent run | after `delete` and `str_replace` every earlier turn is still returned, and the results are as before | existing: `test_auto_memory_tools_drive_backend_through_agent` | 3, 4 | mutations: `delete` empties the buffer; `str_replace` drops the original. Each must fail at the assertion on `recall` |
| 5 | G | `spec_for_llm()` of the four tools | names and argument schemas are unchanged | existing: the shape test at `tests/test_memory_auto.py:43`, with one new assertion on the names of the arguments | 4 | mutation: rename `query` in `delete` |
| 6 | P | wording | the two texts are true for all four shipped backends and clear to a small model | stage 6 | 1 | `ShortTermMemory` ignores the query, so no text speaks of "matching" turns |

**Not tested:** what a real model then says to a person. No row can show it offline; stage 8 names it as not covered.

**Stage 8 surface:** the Python API in a script against the built wheel: one agent run with `MarkdownMemory`, the prompt and the file on disk read back.

**Questions for the settlement**

1. Should `delete`'s text also tell the model what to say ("Do not tell the user that something was deleted")? Recommended: no. It is an
   instruction, not a description, and "Nothing is removed" carries it.
2. `view`'s text speaks of turns that contain the query "as a case-insensitive substring", which holds for `MarkdownMemory` only.
   Recommended: leave it and name it; it promises too much about the search, not that something is gone.
