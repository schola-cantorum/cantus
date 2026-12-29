---
id: T-0095
title: The Anthropic and Gemini adapters send a request that the SDK accepts, and read a real answer
epic: 0000-maintenance
status: done
blocked_by: []
lightweight_reason: NOT within the criteria, because it changes the runtime behaviour of cantus/. No epic covers the providers, so it stands here. The user agreed on 2026-12-29 that it goes without a spec (Comments). Test plan, code review, security review and stage 8 are kept.
---

## Context

With 0.7.2 the published examples for Anthropic and Google Gemini fail before anything is sent:

- **Anthropic:** the API needs `max_tokens`, the adapter leaves it to the caller, and `Agent` gives none. `TypeError` on every run.
- **Gemini:** the adapter passes `system_instruction` and `tools` beside `config`; the SDK takes them only inside it. `TypeError` with a system
  text (as in the README), with tools, and with any argument such as `temperature`.

The fakes in `tests/providers` take every keyword, and `test_google_adapter.py` expects the wrong place. Behind the request the answer
fails too: the Gemini reader stops on fields that a real answer leaves empty. Measured: `reports/T-0095/probe.txt`.

Decided by the committee of five models on 2026-12-29 (`.proj.specs/_reports/committee-2026-12-29-t-0091/`, Q3 and Q4; T-0091 commits it): fix both in
0.7.3, one ticket, no new public parameter, real SDKs in the tests.

## Deliverable

1. `AnthropicChatModel.chat()` and `.stream()` send a default `max_tokens` when the caller gives none.
2. `GoogleChatModel.chat()` and `.stream()` put the system text, the tools and the other generation arguments into `config`, together with the caller's own.
3. The Gemini reader takes the answers of the real SDK.
4. A reader learns that an answer was cut off at the output limit.
5. Docstrings, pages and CHANGELOG say what is so.

## Acceptance criteria

1. The README's way, `load_chat_model` → `ChatModelAsHandle` → `Agent.run`, with and without a system text, reaches a local server through the real SDK of both
   providers and gives the final answer that the server sent.
2. Anthropic: without `max_tokens` the request has the default, in `chat()` and `stream()`; a value of the caller is sent unchanged.
3. Gemini: system text, tools and arguments arrive where the API documents them, in `chat()` and `stream()`; the caller's `config`, a dict or an object, is merged and not changed.
4. A Gemini answer without output tokens, without parts, or with a part that is neither text nor a call gives a `ChatResponse`; a call has `stop_reason` `tool_use`; the model's
   thoughts are not in the text.
5. An answer that was cut off warns once and names the reason. Signatures and return values stay.
6. All this with the lowest and the newest SDK that the extras allow. The tests fail, and are not skipped, without the SDK.

Not promised: that a real model then answers in the format that `Agent` reads. The default prompt asks for none (OQ-015), and no call with a real key was made.

## 給使用者（zh-TW）

README 裡 Anthropic 和 Gemini 的範例，現在還沒連上網路就會出錯。原因是 cantus 少送一個必要的設定，或把設定放錯位置；測試用的假 SDK 什麼都接受，所以一直沒發現。這張票修好送出的請求和讀回答的部分，改用真的 SDK 連到本機的假 server 來測，不需要 API key。

修好之後，請求能正確送出去；但真的模型會不會照 cantus 要的格式回答，還沒有人用真的 key 試過。這張票會改變程式的行為，你已在 2026-12-29 同意不寫 spec；測試計畫、程式碼審查和安全審查都保留。

## Comments

- 2026-12-29: folder. `tests/test_collaboration_workflow.py` asks for a spec in every folder but this one, and for a `lightweight_reason` here. T-0080 could go into the epic whose
  code it repaired; no epic has touched the providers.
- 2026-12-29: **the user agrees that this ticket goes without a spec** (stages 2 and 3), reviews kept. Question: 「要同意 T-0095 和 T-0096 不寫 spec，並核准合入 PR 143（`4fae00d`）嗎？」, below a table
  with, for T-0095: 「Anthropic：沒有指定輸出長度時，自動用 4096。Gemini：把 `system` 放到 SDK 接受的位置。測試改用真的 SDK，不再用什麼參數都收的假物件」. Answer: 「同意並核准合入」. Relayed by the
  coordinating session. The user was told 4096: if the committee settles on another default, that session tells the user.
- Order: T-0091 (which leaves the Anthropic and Google blocks alone) and T-0072 (pull request 137, install lines of the same READMEs and quickstarts) land before this ticket.
- 2026-12-29: the plan is settled by the committee, 5 to 0 with changes; the default is 16,000, not 4096. `notebooks/multi_provider_smoke_batch2.ipynb` names `gemini-2.0-flash`, which is shut down; it stays,
  because the notebooks are pinned to 0.7.1.
- An `Agent` cannot raise the limit; `ChatModelAsHandle.generate(prompt, max_tokens=…)` passes it on.
- 2026-12-29: stages 5 to 8 are done: `.proj.specs/0000-maintenance/reports/T-0095/` (`test-plan.md` with the coverage report, `stage6.md`, `versions.txt`, `mutations.txt`, `stage8.txt`) and
  `.proj.specs/0000-maintenance/review/security-T-0095.md`. Changed at stage 7: an unknown argument is a `TypeError` with the name only, and Python functions in `tools=` are not run by Google's SDK.
- Nobody has tried it with a real key. `reports/T-0095/try_with_a_key.py` is for that, before the release.
- 2026-12-29: `main` at `816ff15` (T-0072, T-0091) is taken in; `CHANGELOG.md` keeps both sides. On the merged code: stage 8 again (`stage8.txt`), and the suite without `tests/tui` and
  `tests/serve`, 2406 passed, 4 skipped, none failed. The rest and Linux: CI on pull request 146.
