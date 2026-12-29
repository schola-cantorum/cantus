---
id: T-0091
title: Correct the statements on the adapters and Memory pages, in docstrings and about the system prompt that are not true
epic: 0000-maintenance
status: todo
blocked_by: []
lightweight_reason: Documentation and docstrings only; no change to cantus/ runtime behaviour or public API.
---

## Context

T-0032 triaged the review items that T-0014 to T-0019 left unanswered. Points 1 to 9 are the ones
that still mislead a reader on `main` at `7246102`; points 10 and 11 were found while checking them.
Line numbers are of that commit; search by content. The user approves the added points with T-0032's
merge.

## Deliverable

English page and zh-tw mirror alike:

1. **The Anthropic memory adapter (T-0017 F-21).** `docs/site/protocols/adapters.md:28` says "Feed it
   straight to the Anthropic API". The function returns `{"type": "memory", "name": "memory",
   "description": …, "commands": …}` (`cantus/adapters/anthropic_memory.py:99-104`). Anthropic's memory
   tool page (read 2026-12-29,
   <https://platform.claude.com/docs/en/agents-and-tools/tool-use/memory-tool>) gives
   `{"type": "memory_20250818", "name": "memory"}` as the entire configuration; the installed SDK (0.125.0)
   has the same type; and Claude's commands work on paths under `/memories`, not on `query`, `user` and
   `assistant`. No call to the API was made. The page says that this dict is not what the API documents
   and shows no call that is expected to fail. The same claim stands in:
   - `adapters.md:37` and the section at `:104-118` ("Claude sees the four actions in
     `tool_dict["commands"]`", `memory.remove(query=...)`, which no cantus class has);
   - `memory.md:63` ("aligned with the Anthropic Memory tool spec");
   - docstrings: `cantus/adapters/anthropic_memory.py:3-22` and `:70`, `cantus/adapters/__init__.py:14-15`,
     `cantus/protocols/memory_auto.py:5-6`.
2. `adapters.md:95` (T-0017 F-04): only `export_as_mcp_server` passes `args_schema` through. The
   Anthropic function uses four fixed schemas (`anthropic_memory.py:30-66`).
3. zh-tw `adapters.md:331` (T-0017 F-13): 「不繞過中間的 Pydantic 層」 says the opposite of the English
   "without routing through"; it should say 「不經過」.
4. `memory.md:145` (T-0017 F-18): the two languages give different advice. English says to wait for a
   later release; zh-tw says to use a real database, which a reader can do now.
5. `memory.md:133-139` (T-0017 F-19): the expected output leaves out the line that
   `print(backend.recall("q"))` prints.
6. `memory.md` and the docstring of `AutoMemory.tools` (SEC-T0014-1): "refusing anything that looks
   like a password" describes a check for the word `password` only. `tests/test_memory_auto.py:142` runs
   the docstring's code block.
7. `cantus/protocols/validator.py:3-5` (T-0014 S-05): validators do not run "between" tool calls and
   there is no `ValidationError`; a validator is a tool's `post_hook`, and `Result.failure` becomes a
   `ValidationErrorObservation`.
8. `cantus/protocols/memory_auto.py:6-7` (T-0014 S-06): the backend is an instance attribute, not a
   "private closure". `:144-146` (T-0014 S-07): the `delete` tool deletes nothing, it counts matches
   (`:105-106`). The text `LLM has full CRUD access` is quoted at `memory.md:80` and asserted at
   `tests/test_memory_auto.py:81`: it stays, and the text around it says what `delete` does.
9. **"System prompt" (T-0017 F-01, medium).** The text that cantus builds is one string, which
   `ChatModelAsHandle` sends as a user message (`cantus/model/bridge.py:40-45`); only its `system=`
   makes a system message. Say "prompt" at `tool.md:7`, `analyzer.md:100`, `validator.md:81`,
   `core/agent.md:12`, `cookbook/errors.md:49`, `identity.md:5`, `:82-101`, and in the docstrings
   `cantus/core/agent.py:171`, `cantus/core/registry.py:190`, `cantus/identity/__init__.py:5`,
   `cantus/identity/soul.py:1`. Soul's page says how the two differ. `errors.md:49` also advises raising
   `max_retries`, which changes nothing today (`core/agent.md:64`); that advice goes. Epic
   `0003-async-core` may later put the Soul in a system message and then updates the identity page.
10. **The MCP examples do not work.** With `cantus-agent[mcp]` 0.7.2 and `mcp` 1.30.0 (run 2026-12-29, Python
    3.13, macOS), `import_mcp_server` stops with `mcp_handshake_failed … mcp SDK missing
    mcp.client.list_tools`, and `run()` of an exported server with `'Server' object has no attribute
    'tool'`. ADR-0016 names the fault; the adapters page (`:39-91`) does not. The page says so before the
    examples.
11. `cantus/core/agent.py:7-10` and `cantus/core/observation.py:5-6`: errors of `model.generate` do
    leave `run` (`agent.py:223`, `:263`). T-0033 corrects the same claim on the pages.

Beside point 6, one sentence on the Memory page: text that `view` reads back is as untrusted as what
was stored (SEC-T0014-2, which T-0017 left for the retrospective and decision 4 did not list).

And one question for `.proj.specs/OPEN-QUESTIONS.md`, because each answer changes what a public function
does or sends to a model, which needs an epic: is `expose_as_anthropic_memory_tool` repaired to the
documented shape, or deprecated? With it: the `delete` tool tells the model that it marks turns as
deleted (`memory_auto.py:98-103`) and only counts them, so a model can tell a student that something
is gone when it is not.

## Acceptance criteria

- Each point is corrected in every place it names and in any other place with the same claim, or
  its Comments entry says why not.
- Each corrected sentence is checked against the code or by running it.
- The `description` strings that `AutoMemory`'s tools send to a model are unchanged.
- The page runner, the parity test, `tests/test_memory_auto.py`, the documentation build and `docs/api`
  generation pass.

## 給使用者（zh-TW）

把 T-0032 分類後仍會誤導人的敘述改正，只改文字，不改程式行為：

- adapters 頁叫學生把一份 dict「直接餵給 Anthropic API」，但它不是 Anthropic 文件規定的格式。
- adapters 頁的 MCP 範例在 0.7.2 實測會失敗，頁面要先講明。
- 多頁把 cantus 組出的 prompt 叫做 system prompt，其實它是以使用者訊息送出的。
- adapters 頁、Memory 頁和幾段 docstring 裡，還有幾處與程式不符，或中英文說法不同。

那個 Anthropic adapter 要修好還是棄用，以及 `delete` 這個 tool 對模型說「已標記刪除」但其實只計數，會另外記成待決問題。

## Comments
