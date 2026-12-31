---
id: T-0033
title: Fix the factual errors in the 'Known, not changed' lists of T-0018 and T-0020
epic: 0000-maintenance
status: done
blocked_by: []
lightweight_reason: Documentation only; no change to cantus/ runtime behaviour or public API.
---

## Context

Retrospective decision 5, option (b) (`.proj.specs/0001-tool-rename-phase-one/review/retrospective.md`), accepted by the user on 2026-12-05 (opened by T-0031):
the pre-existing inaccuracies recorded as "Known, not changed" in T-0018 (R14,
`.proj.tickets/0001-tool-rename-phase-one/T-0018-remaining-site-pages.md:181-195`) and T-0020
(`:275-287`) are split. Factual errors are fixed now; claims about the action grammar or the prompt
wait for the epic that resolves OQ-015. T-0027 and T-0028 already handled two items (decision 5's
note); they are not repeated.

## Deliverable

Each factual error on the two lists corrected on its page and its zh-tw mirror, with the page
runner and the documentation build passing.

## Acceptance criteria

- Every list item is marked in Comments as fixed here, already fixed (T-0027/T-0028), or deferred to
  the OQ-015 epic as a grammar/prompt claim.

## 給使用者（zh-TW）

T-0018、T-0020 記為「已知、未改」的既有錯誤，事實性錯誤現在就修（含 zh-tw 鏡像頁）；跟 action 文法或 prompt 有關的說法等修 OQ-015 的 epic 再處理。

## Comments

- **Marks (2026-12-29), each item checked on `main` at `7246102`.** "Fixed" names the sentence that replaced
  it and what it was checked against; zh-tw mirrors are changed the same way. "Run" means a scripted
  model on Python 3.13. T-0091 and T-0092 are opened by T-0032.

  T-0018's list (R14):

  | Item, with its old line | Mark |
  |---|---|
  | `errors.md:258-262`, replay comment | **Fixed:** four lines in the format `[i] Kind :: Class :: repr`, the tool's observation right after its call, and the string that the page's `search_book` returns. Run: `replay()` of the same sequence |
  | `errors.md:238`, "same `validator_name`" in the grammar layer | Already fixed (T-0028): "without this `validator_name`" |
  | `errors.md:234`, the agent decodes under a grammar | Already fixed (T-0028) |
  | `errors.md:71`, schema comment | **Fixed:** the comment has the `title` keys and `required`. Run: `spec_for_llm()["args_schema"]` |
  | `errors.md:254`, E4B as the way out | Already fixed (T-0028) |
  | `errors.md:188`, "Last action:" prints the last event | **Fixed:** "Last event:". Run: the summary was a `ToolObservation` |
  | `core/agent.md:74`, "none of them escapes" | **Fixed:** an exception of `model.generate` leaves `run`, and there is no `AgentState`. Run: `ConnectionError` came out of `run`; `agent.py:223`, `:263` |
  | `core/agent.md:70-71`, an unknown name with no tools | **Fixed** in both table rows. Run: `ToolErrorObservation`, "tool 'nope' not registered"; `agent.py:431-432`, `:483-489` |
  | `quickstart-desktop.md:74`, `mytools.app:registry` not defined | Already fixed (T-0074) |
  | `quickstart-desktop.md:104`, the summary names an exception type | Already fixed (T-0061): the page now lists tool names, argument key names and result type names |
  | `quickstart-desktop.md:127`, `:150`, `:172`, provider function calling mixed up with the agent's tools | Still there. Moved to T-0092: T-0072 and T-0081 are changing the page |
  | `quickstart-desktop.md:180`, `serve` takes a Registry | Already fixed (T-0061): "offer your tools over HTTP; `serve()` runs no agent" |
  | `overview.md:54`, `:62`, "serve an agent" | Still there. Corrected by T-0081 (PR 135), so not touched here |
  | `overview.md:71`, "under 800 lines" | **Fixed:** the count is gone (`cantus/core` has 1168 lines); `pydantic` as the only dependency is true (`pyproject.toml:28-30`) |
  | `index.md:29`, the loop runs over Memory too | **Fixed:** the loop runs over your tools, your own code reads and writes Memory. `Agent` has no memory field (`agent.py:131-134`) |
  | `tips.md:28`, "raises" | **Fixed:** the LLM gets a `ToolErrorObservation`; only an agent checks. Run: `"3"` became `3`, `"abc"` gave the observation, and a direct call ran with `"abc"` |
  | `tips.md:32`, `Args:` descriptions | **Fixed:** not part of the args schema yet. Run: the schema above; `tool.py:138` is the only use |
  | `event-stream.md:39`, promised replay lines missing | **Fixed:** the expected output has them, and the page runner now checks them |
  | `event-stream.md:73`, the same trace a week later | **Fixed:** the stream is in memory only, and a tool's result that is changed later shows changed. Run: a tool that returns one list twice; `agent.py:552`, `event_stream.py:44-47` |
  | `quickstart-agent.md:248`, the replay shows an older run | **Fixed:** `state = agent.run(…)` before the replay. `chat` keeps its `state` local |
  | `quickstart-agent.md:63`, `Args:` lines the model does not see | **Fixed:** one sentence says so |
  | zh-tw `channels/line.md:3`, `:9`, `:147`, `:152`; `channels/google-chat.md:125` | Channel pages, not touched here. T-0081 (PR 135) rewrote the `line.md` lines. The `google-chat.md` line is right in zh-tw (the command reads the subscription); the English page says "topic" and still does in PR 135: reported to the coordinating session |

  T-0020's list:

  | Item, with its old line | Mark |
  |---|---|
  | `llms.txt:7-9`, v0.5.0 lines | Already fixed at the releases |
  | `llms.txt:123`, five Memory implementations | **Fixed:** four and a wrapper. `AutoMemory` is no `Memory` subclass (`memory_auto.py:109-124`) |
  | `llms.txt:152`, the prompt asks for one JSON object | Already fixed (T-0028) |
  | `llms.txt:214`, `@debug` output without `thought=` | **Fixed.** Run: `[debug] search_book thought='' args=[]/{"topic": "a"} result=…` |
  | `cantus/protocols/debug.py:47` prints "registered" | Not changed: runtime output, which `debug.md:33` explains; dropped by T-0032 (T-0018 FA-05) |
  | `cantus/core/agent.py:408-409`, comment about decoding under a grammar | Deferred to the OQ-015 epic |
  | `README.md:175`, Memory is "registered and dispatched" | **Fixed:** your own code reads and writes it. `Registry.KINDS` is `("tool",)` |
  | `README.md:182-183`, Analyzer and Validator run around the agent loop | **Fixed:** a tool's `pre_hook` and `post_hook`. `agent.py:503-550` |
  | `README.zhTW.md:180`, 「工具」 for tooling | **Fixed** with the line above |
  | `notebooks/README.md:17`, `:22`, `:27`, grammar claim | Already fixed (T-0028) |
  | `admin_setup.ipynb:13` | Already fixed (T-0028) |
  | `task_template.ipynb` note, item 2 ("spec-defined") | Already fixed (T-0028) |
  | `multi_provider_smoke.ipynb` installs 0.6.0, its last cell needs `tool` | Gone: PyPI has had `tool` since 0.7.0 |
  | root `quickstart-desktop.md:18`, `:64`, hedged, not verified with a real model | Not an error: the page still hedges |
  | the same page `:72`, `--host 0.0.0.0` without auth; missing `PYTHONPATH=.` | Already fixed (T-0027) |
  | the same page `:129` | Already fixed (T-0020): "An agent's `@tool` tools do not use provider function calling" |
  | the same page `:149`, `:168` | Moved to T-0092 |
  | `CONTRIBUTING.zhTW.md:29` and the missing pre-commit section | **Fixed:** both follow the English page. `pyproject.toml` has `[tool.ruff.lint]` and no black |
  | banner image shows "Skill" | Not changed: a picture, which needs new artwork. It also shows "Workflow" and two "Validator" |
  | install smoke imports the source tree | Already fixed before 0.7.0 (T-0029) |
  | the D1 lines ("skill" in two docstrings under `cantus/` and one in a test fixture) | Not changed: T-0020's D1 decided that they stay, and the retrospective calls that settled |

- **Sibling corrected with `core/agent.md:74`:** `overview.md:67` made the same promise ("an exception never
  escapes the loop"). The docstrings of `agent.py` and `observation.py` make it too: T-0091.
  `docs/README.md:27` listed "persistence" for the EventStream page, which has none.
- **Known and left:** `errors.md:49` advises raising `max_retries`, which changes nothing today
  (`core/agent.md:64`). It is on neither list: T-0091, point 9.
- **Departure from the acceptance criterion.** It knows three marks. Some items were fixed by other tickets,
  are gone, are not errors, or stand on pages that the coordinating session closed to this ticket
  (desktop quickstart, channel, TUI and serve pages: T-0072, T-0076, T-0080, T-0081 and epic 0006 are changing
  them). Those have marks of their own, with the reason. The pull request names this for the user.
- **Order:** T-0032's pull request (138) lands first, because it brings T-0091 and T-0092.
- **Stage 6:** `.proj.specs/0000-maintenance/reports/T-0033/stage6.md`.
- **Tests:** no test file changes, so there is no test plan. The page runner executes the
  corrected blocks and compares the two lines added to the EventStream page's expected output.
- **Checks (2026-12-29, Python 3.13, macOS):** `tests/docs` 708 passed, 1 skipped; `npm run docs:build` passes;
  `docs/api/` equals its generator's output. The full suite is left to CI. Stage 8 surface: the pages' Python
  blocks run by the page runner with a scripted model, and the built site; no real model was called.
