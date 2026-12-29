---
id: T-0091
title: Correct the statements on the adapters and Memory pages and in docstrings that the code contradicts
epic: 0000-maintenance
status: todo
blocked_by: []
lightweight_reason: Documentation and docstrings only; no change to cantus/ runtime behaviour or public API.
---

## Context

T-0032 triaged the review items that T-0014 to T-0019 left unanswered. These are the ones that
still mislead a reader on `main` at `7246102`. Line numbers are of that commit; search by content.

## Deliverable

English page and zh-tw mirror alike:

1. `docs/site/protocols/adapters.md:28` "Feed it straight to the Anthropic API" (T-0017 F-21). The
   function returns `{"type": "memory", "name": "memory", "description": …, "commands": …}`
   (`cantus/adapters/anthropic_memory.py:99-104`). Anthropic's memory tool page (read 2026-12-29,
   <https://platform.claude.com/docs/en/agents-and-tools/tool-use/memory-tool>) gives
   `{"type": "memory_20250818", "name": "memory"}` as the entire configuration, and Claude's commands
   work on paths under `/memories`, not on `query`, `user` and `assistant`. The page says that this
   dict is not what the API documents and shows no call that is expected to fail.
   The module's docstring makes the same promise and is corrected with it.
2. `adapters.md:95` (T-0017 F-04): only `export_as_mcp_server` passes `args_schema` through. The
   Anthropic function uses four fixed schemas (`anthropic_memory.py:30-66`).
3. zh-tw `adapters.md:331` (T-0017 F-13): 「不繞過中間的 Pydantic 層」 says the opposite of the English
   "without routing through"; it should say 「不經過」.
4. `memory.md:145` (T-0017 F-18): the two languages give different advice. English says to wait for a
   later release, and none is planned; zh-tw says to use a real database.
5. `memory.md:133-139` (T-0017 F-19): the expected output leaves out the line that
   `print(backend.recall("q"))` prints.
6. `memory.md` and the docstring of `AutoMemory.tools` (SEC-T0014-1): "refusing anything that looks
   like a password" describes a check for the word `password` only. A test runs the docstring's code
   block: `tests/test_memory_auto.py`.

Docstrings and comments under `cantus/`:

7. `cantus/protocols/validator.py:3-5` (T-0014 S-05): validators do not run "between" tool calls and
   there is no `ValidationError`; a validator is a tool's `post_hook`, and `Result.failure` becomes a
   `ValidationErrorObservation`.
8. `cantus/protocols/memory_auto.py:6-7` (T-0014 S-06): the backend is an instance attribute, not a
   "private closure".
9. `memory_auto.py:144-146` (T-0014 S-07): the `delete` tool deletes nothing, it counts matches
   (`:105-106`). The text `LLM has full CRUD access` is quoted on the Memory page; keep the two alike.
10. `cantus/core/agent.py:7-10` and `cantus/core/observation.py:5-6`: errors of `model.generate` do
    leave `run` (`agent.py:223`, `:263`). T-0033 corrects the same claim on the pages.
11. `cantus/protocols/_common.py:4` and `cantus/core/result.py:15` still say "skill" (T-0020 D1).

And one question for `.proj.specs/OPEN-QUESTIONS.md`: is `expose_as_anthropic_memory_tool` repaired to
the documented shape, or deprecated? Either changes a public function's behaviour, so it needs an
epic.

## Acceptance criteria

- Each of the eleven points is corrected in every place it names, or its Comments entry says why not.
- Each corrected sentence is checked against the code or by running it.
- The `description` strings that `AutoMemory`'s tools send to a model are unchanged.
- The page runner, the parity test, the documentation build and `docs/api` generation pass.

## 給使用者（zh-TW）

把 T-0032 分類後仍會誤導人的敘述改正：adapters 頁叫學生把一份 dict「直接餵給 Anthropic API」，但它不是 Anthropic 文件規定的格式；adapters 頁和 Memory 頁另有五處說法與程式不符或中英文不一致；還有幾段 docstring。只改文字，不改程式行為。那個 adapter 要修好還是棄用，另外記成一題待決問題。

## Comments
