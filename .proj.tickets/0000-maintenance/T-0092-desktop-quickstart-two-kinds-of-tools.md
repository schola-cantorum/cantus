---
id: T-0092
title: Say on the desktop quickstart that an agent's tools do not need provider function calling
epic: 0000-maintenance
status: done
blocked_by: []
lightweight_reason: Documentation only; no change to cantus/ runtime behaviour or public API.
---

## Context

T-0018 FB-01 (medium), triaged by T-0032. The same sentences are on the "Known, not changed" lists
(`T-0018-remaining-site-pages.md:189-190`, `T-0020-root-docs-notebooks-and-sweep.md:284-285`); T-0033
works through those lists and leaves these sentences to this ticket. The desktop quickstart mixes two
things that are both called `tools`:

- `chat(messages, tools=[…])` takes the provider's JSON tool specs (`cantus/model/chat.py`) and needs
  a model with native function calling (`supports_tool_use`).
- `Agent(model, tools=[add])` takes cantus Tools. The agent writes them into the prompt, calls
  `generate(prompt)` (`cantus/core/agent.py:222-224`) and parses JSON from the reply. It never looks at
  `supports_tool_use`. Whether a model answers in that JSON shape is another matter, and has to be tried.

**When to start:** after T-0081 (PR 135) has landed, which changes the same pages. It is not in
`blocked_by`, because its ticket file is not on `main` yet. T-0072 changes the install steps of the same
pages; the later of the two rebases.

## Deliverable

On `docs/site/quickstart-desktop.md`, its zh-tw mirror and `docs/quickstart-desktop.md` (line numbers
of `7246102`):

- the Ollama note (site `:208`, "Verify with a small `@tool`"): a `@tool` does not test function
  calling. The root page already has the right sentence (`:201`);
- the MLX note (site `:231`, root `:223`): "No tool use in this release" is about `chat(tools=…)`. An
  agent does not need it; whether the chosen model follows the JSON shape has to be tried;
- the omlx note (site `:253`, root `:244`): `tools=` there takes JSON specs, not cantus Tools.

`model-providers.md:22` already tells the two apart and can be a model for the wording, except where it says
that the loop asks for JSON: the default prompt does not state the shape (OQ-015).

Added on 2026-12-29 by the coordinating session: the English `docs/site/channels/google-chat.md` said that
`gcloud pubsub subscriptions pull` shows whether "the topic" has messages. It reads the subscription, as
the zh-tw page says.

## Acceptance criteria

- The three notes name which `tools=` they mean, in all three files.
- Nothing on the pages says or implies that an agent needs `supports_tool_use`, or that every model
  follows the agent's JSON shape.
- The English Google Chat page names the subscription, not the topic.
- The page runner, the parity test and the documentation build pass.

## 給使用者（zh-TW）

桌面版 quickstart 把兩種 `tools=` 混在一起：一種是模型 API 自己的 function calling，另一種是交給 agent 的 tool。學生會以為 MLX 不能跑有 tool 的 agent；其實 agent 不需要這項功能，但模型能不能照格式回答，要自己試過才知道。把三段說明寫清楚，中英文一起改。等 T-0081 合入後再動手，因為它也在改同一頁。

另外修正 Google Chat 英文頁的一個錯字：檢查訊息的指令讀的是 subscription，不是 topic；中文頁原本就正確。

## Comments

- **Started 2026-12-29** from `main` at `4f7b95c`, after PR 135, 138 and 139. No test changes, so there is no
  test plan.
- **Checked against the code:** `chat(tools=…)` takes `list[dict]` (`cantus/model/chat.py:84-89`);
  `MLXChatModel` refuses a non-empty `tools`; `Agent.step` calls `generate(prompt)` and nothing in
  `cantus/core/` reads `supports_tool_use`; the prompt states no JSON shape (OQ-015), so each note says
  where to try the model in an agent. No real model was called.
- **Stage 6:** `.proj.specs/0000-maintenance/reports/T-0092/stage6.md`.
- **Checks (Python 3.13, macOS):** `tests/docs`, `npm run docs:build`, ruff, mypy, the dev-path guard and
  `verify-project.py` pass. The three link targets exist as ids in the built pages, both languages.
- **Found on the way, not fixed here:** an `Agent` on an Anthropic model stops with `TypeError` for want of
  `max_tokens`. Reported to the coordinating session with the questions of T-0091.
