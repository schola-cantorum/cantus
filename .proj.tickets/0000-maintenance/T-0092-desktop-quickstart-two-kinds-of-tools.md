---
id: T-0092
title: Say on the desktop quickstart that an agent's tools do not need provider function calling
epic: 0000-maintenance
status: todo
blocked_by: [T-0072, T-0081]
lightweight_reason: Documentation only; no change to cantus/ runtime behaviour or public API.
---

## Context

T-0018 FB-01 (medium), triaged by T-0032; also on the "Known, not changed" lists of T-0018 (`:127`,
`:150`, `:172`) and T-0020 (`:149`, `:168`), which T-0033 works through. The desktop quickstart mixes
two things that are both called `tools`:

- `chat(messages, tools=[…])` takes the provider's JSON tool specs (`cantus/model/chat.py`) and needs
  a model with native function calling (`supports_tool_use`).
- `Agent(model, tools=[add])` takes cantus Tools. The agent writes them into the prompt and parses JSON
  from the reply; `ChatModelAsHandle.generate` never passes `tools` (`cantus/model/bridge.py:40-46`).
  So `supports_tool_use` has no effect on an agent, and `quickstart-providers.md` runs one on MLX.

It waits for T-0072 and T-0081, which change the same pages.

## Deliverable

On `docs/site/quickstart-desktop.md`, its zh-tw mirror and `docs/quickstart-desktop.md` (line numbers
of `7246102`):

- the Ollama note (site `:208`, "Verify with a small `@tool`"): a `@tool` does not test function
  calling. The root page already has the right sentence (`:201`);
- the MLX note (site `:231`, root `:223`): "No tool use in this release" is about `chat(tools=…)`; an
  agent with tools still works through the prompt;
- the omlx note (site `:253`, root `:244`): `tools=` there takes JSON specs, not cantus Tools.

## Acceptance criteria

- The three notes name which `tools=` they mean, in all three files.
- Nothing on the pages says or implies that an agent needs `supports_tool_use`.
- The page runner, the parity test and the documentation build pass.

## 給使用者（zh-TW）

桌面版 quickstart 把兩種 `tools=` 混在一起：一種是模型 API 自己的 function calling，另一種是交給 agent 的 tool。學生會以為 MLX 不能跑有 tool 的 agent，其實可以。把三段說明寫清楚，中英文一起改。等 T-0072 和 T-0081 改完同一頁再動手。

## Comments
