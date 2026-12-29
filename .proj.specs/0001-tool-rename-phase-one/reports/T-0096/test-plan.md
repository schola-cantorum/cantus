# T-0096 test plan

Ticket: `.proj.tickets/0001-tool-rename-phase-one/T-0096-memory-tools-tell-the-truth.md`.
Status: **settled on 2026-12-29 by the committee, 5 to 0 with changes; the user has not read it.** The changes are worked in and marked
"settlement". Record: `.proj.specs/_reports/committee-2026-12-29-t-0096/`. Version 1 went to the challenger; its objections and the
answers are below.

**Who settles it.** The user, 2026-12-29: question 「要核准合入 PR 134（`ae76df9`），並且九題都照建議嗎？」, row 3 「之後才開的票，測試計畫也由委員會審定，到 epic 0003
開始為止」, answer 「核准合入，九題都照建議」. Relayed by the coordinating session. The user has not read this plan. The brief to the author held the committee's decision on Q2 and the user's answer, and no rows of this plan. That the ticket goes without a
spec is a second answer of the user, quoted in the ticket.

## The texts

Each sentence is about this one call, so that it holds for the four shipped backends and for a backend that a student writes.

Final words (settlement: put together by the coordinating session from the five answers):

| Place | Text |
|---|---|
| `AutoMemory`, `delete` | Deletes nothing. Looks up stored turns with the query and only returns how many came back. That number can include turns that do not contain the query. Do not tell the user that anything was deleted. |
| `AutoMemory`, `str_replace` | Looks up stored turns with the query. For each one that contains `old`, stores an edited copy with `old` replaced by `new`. Stores no copy if `old` is empty or if the copy would be blank or unchanged. Does not edit or delete the original turn, so the old text can still be in the memory. Do not tell the user that the old text is gone. Returns how many copies were stored. |
| adapter, `delete` | Asks to delete the stored turns that match the query. A cantus Memory cannot delete turns; the program that runs this command decides what happens. Do not tell the user that anything was deleted unless the result says so. |
| adapter, `str_replace` | Asks to replace `old` with `new` in stored turns. A cantus Memory cannot edit or delete the original turns on request, so the old text can remain; the program that runs this command decides what happens. |

If one of them is not true for a backend or a call, the author stops and reports. The author read them against the four shipped backends before
the start and found none (BM25 and embeddings by reading only).

Run on `68e8193` before choosing the words: a full `ShortTermMemory(n=1)` loses the original when the copy comes in, so the text says "can still be", not
"is"; of two turns only the one with `old` gets a copy; `delete` with the query `zzz` answers with the number of all turns.

**The adapter's dict gets texts of its own, not the same ones.** There a host program runs the command, and a student's program may really
delete. The two schema texts ("selecting turns to delete", "to modify") fit and stay.

## Rows

All offline, with the existing `ScriptedModel`, which keeps its prompts. New tests in `tests/test_memory_auto.py` unless named.

| # | Kind | Seam | Test intent | Criterion | Boundary conditions and proof |
|---|---|---|---|---|---|
| 1 | R | the prompt of `Agent(model, tools=AutoMemory(backend).tools)` | the description of `delete`, read from the JSON in the prompt, equals the new text word for word | 1 | fails today on the old text. Equality, because a search for a phrase also passes with a wrong sentence around it |
| 2 | R | the same | the same for `str_replace` | 1 | as row 1 |
| 3 | R | `expose_as_anthropic_memory_tool` (`tests/adapters/test_anthropic_memory.py`) | the two commands carry the texts above | 2 | with a `Memory` and with an `AutoMemory` |
| 4 | G | `delete` called alone | `recall` before and after gives the same turns; the result is the number that `recall(query)` gives | 3, 4 | `ShortTermMemory` with the query `zzz` (2 of 2 come back) and `MarkdownMemory` with a query that finds nothing and one that finds a turn, the whole file compared before and after (settlement). Mutations: count, then empty the buffer; count, then remove the found turns from the file (settlement). Each must fail at the comparison after the call |
| 5 | G | `str_replace` called alone, room left | the original is still there, the copy is added, a turn without `old` gets no copy, the result is 1. No copy and 0 for an empty `old`, for `old` equal to `new`, and when both fields would be blank (settlement) | 3, 4 | mutations: drop the original; copy every turn found. Each must fail at the comparison of the turns |
| 6 | G | `str_replace` on a full `ShortTermMemory(n=1)` | the original is gone and the result is 1: the case for which the text says "can" | 3 | mutation: `n=2`. It pins the reason for the wording |
| 7 | G | `spec_for_llm()` of the four tools | names, and `properties` and `required` of each schema, are the ones of `68e8193` | 4 | mutations: rename `query`; make `new` optional |
| 8 | P | wording | true for every shipped backend, for each call; clear at the level of a student | 1 | a reviewer at stage 6 gets the texts and the backends' `recall`, not this plan |
| 9 | P | CHANGELOG, next section | says that the texts changed and that `delete` never removed anything; does not promise what a bot will say | 5 | written with the release-note skill |

The class docstrings of `_DeleteTool` ("so the LLM can acknowledge the action") and `_StrReplaceTool`, and that of `AutoMemory.tools`, change with it (settlement). The Memory page and `llms.txt` are corrected by T-0091,
which lands first; this ticket then compares them with the new texts.

**Stage 8 surface:** the Python API in a script against the built wheel: one agent run with `ShortTermMemory` and one with `MarkdownMemory`; the prompt, the
turns and the file on disk are read back.

**Not covered, and named to the user when the merge is asked for:** what a real model says to a person. The result of `delete` is still a bare number
beside the name `delete`, so a model can still answer "deleted".

## Challenger, 2026-12-29 (one `harness-challenger` on version 1)

| Objection | Answer |
|---|---|
| O1, O8, O9: the adapter is another surface; a host may really delete; two schema texts were missed | accepted: texts of its own. It stays in the ticket because the committee named it |
| O2: half of the harm stays, because the result is a bare number | accepted as a known limit, above and in row 9 |
| O3, O5, O6, O7: three sentences of version 1 are not true for some backend | accepted: new texts, run before writing |
| O4: no row for the CHANGELOG | accepted: row 9 |
| O10: the mutations of row 4 would stop at another assertion | accepted: rows 4 and 5 are separate tests |
| O11: a search for phrases passes with a wrong text | accepted: equality |
| O12: "deleted" was forbidden, although "deletes nothing" is the clearest sentence | accepted |
| O13: names of arguments are less than the schema | accepted: row 7 |
| O14: the sample held only the easy case | accepted: rows 4 to 6 |
| O15: a local model could compare the old and the new text at stage 8, not as a gate | **set aside:** this Mac has neither Ollama nor a usable local model, so it needs a download that the user has to allow; and one small model proves little |
| O16: the words that delegate the settlement were missing | accepted: above |
| `view` stays as it is, but its text colours the number | accepted: `delete`'s text says itself that the number can include other turns. `view`'s own text goes to the session epic (OQ-009) |

O15 is the only objection set aside; the committee left it out too, 5 to 0. By `docs/agents/workflow.md`, stage 5, a delegated approval does not cover
that: the coordinating session tells the user.
