# T-0095 test plan

Ticket: `.proj.tickets/0000-maintenance/T-0095-provider-requests-are-accepted.md`. It changes runtime behaviour: not on the lightweight path; **stage 7 runs**. Stages 2 and 3
fall away: the user agreed on 2026-12-29 (the words are in the ticket's Comments). They were told a default of 4096.
Status: **settled on 2026-12-29 by the committee that the user named; the user has not read it.** All five approved it (`5baf791`) with changes, worked in and marked "settlement". Record:
`.proj.specs/_reports/committee-2026-12-29-t-0095/`. The brief to its author held the committee's decision (default 4096; everything into `config`;
the shape of the tests) and four inferences to check first.

## Checked before the plan

`probe.py`: today's code, the real SDKs, a server on loopback. `probe.txt` has every result, on the lowest and the newest version that the extras allow
(`anthropic` 0.40.0 and 0.125.0, `google-genai` 0.3.0 and 0.8.0). Pages read on 2026-12-29.

| Inference of the committee | Result |
|---|---|
| `None` in real answers breaks the reader | **True for Gemini, twice.** No `candidatesTokenCount`, as when the limit is reached while thinking: `int(None)`. A part that is neither text nor call: `None["name"]`. Anthropic's reader is sound, also with a thinking block on 0.40.0 |
| The lowest SDK cannot build a client with a new httpx | **Not so.** `anthropic` 0.40.0 works with httpx 0.29.0; `google-genai` below 1 uses requests. No bound needs to move for this |
| Gemini's role `function` | The API reference: "Must be either 'user' or 'model'". The SDK sends `function` on unchanged. Whether the API refuses it was not tried |
| Gemini's `finish_reason` on a call | The reference has no `TOOL_CALL`. With `STOP` and a call, cantus says `end_turn`; only `tool_calls` shows the call |
| What a reader sees when an answer is cut off | Anthropic says `max_tokens`, the bridge drops it, and `Agent` reports `json_syntax` until its turns are used up. If the limit is reached while thinking, the text is empty |

Found on the way:

- **The reason for 4096 has gone.** It was the output limit of Claude 3. Those models are retired; every model that Anthropic serves takes at least 64K. See below.
- A Gemini part marked `thought` goes into the text and breaks the JSON. It only comes when the caller asks for thoughts.
- `gemini-2.0-flash` (READMEs) was shut down on 2026-06-01; `gemini-2.5-flash` (provider quickstart) has been answered by `gemini-3.5-flash-lite` since 2026-12-01. See below.
- Merging `config` through `GenerateContentConfig` works alike on 0.3.0 and 0.8.0: dict, camelCase names, object, Python functions as tools; the caller's object stays as it was; an unknown
  name is a `ValidationError` that shows the value too (changed at stage 7: a `TypeError` with the name only).

## Rows

New file `tests/providers/test_real_sdks.py`: real SDK, real client, `http.server` on 127.0.0.1 with a port from the system, reached through `base_url` / `http_options`. No proxy or key
of the shell reaches it. The SDKs are imported at the top, so a missing one is an error. The server's answers have the shape of the API reference.

| # | Kind | Seam | Test intent | Criterion | Boundary conditions |
|---|---|---|---|---|---|
| 1 | R | README's way, Anthropic | `Agent.run` gives the server's final answer. *Settlement:* the server answers `{"action": {"final_answer": "ok"}}`, and the first request already gives the `FinalAnswerAction` `ok` | 1, 2 | with and without `system`; red today: `TypeError` |
| 2 | R | `AnthropicChatModel` | The default is in the request | 2 | `chat()` and `stream()`; the caller's 64 is sent as 64; an answer with a thinking block; the default passes the SDK's own check (`ValueError` above 21,333 without streaming) |
| 3 | R | README's way, Gemini | as row 1 | 1, 3 | red today with `system`; without it a guard |
| 4 | R | `GoogleChatModel` | System text and tools arrive as `systemInstruction` and `tools`, `temperature` in `generationConfig` | 3 | `chat()` and `stream()`; each alone and together; nothing given sends none of them |
| 5 | R | the same | The caller's `config` is merged | 3 | *settlement:* all of it in `chat()` and `stream()`. dict, camelCase dict, object; the object is unchanged afterwards. Who wins: the messages' system text, `tools=` and named arguments over `config`; what they do not name stays |
| 6 | R | `chat()` on Gemini's answers | No crash, and the right values | 4 | no parts and no output tokens: `max_tokens`, text empty, 0 tokens; a code part between texts; no candidates (guard); `finishReason` `STOP` with a call: `tool_use`; a thought part is not in the text. *Settlement:* the shape of Gemini 3, `thoughtSignature` on text and call, `thoughtsTokenCount`, is read by both SDKs (tried before the first test: it is) |
| 6b | R | `stream()` on Gemini's answers | *Settlement:* only the answer comes out | 4 | a piece with a thought, one with a call, a last one without parts |
| 7 | R | a tool result to Gemini | The turn has the role `user` | 3 | the call before it has `model`; `test_translate.py` expects `function` today and changes |
| 8 | R | `ChatModelAsHandle.generate` | A cut-off answer warns | 5 | text, empty text; the text is returned as before; no warning with another reason; an `Agent` that is cut off on every turn prints it once with Python's default filter |
| 9 | G | tools and tool results on Anthropic, `stream()` on both | What works today still does | 2, 3 | as in `probe.txt` |
| 10 | P | docstrings of both adapters and `to_google_messages`, `model-providers.md` and its mirror, CHANGELOG | They say what is so: the default and how to change it, the merge, the warning; nobody promises an answer of a real model | – | stage 6 |

**Changed tests:** `test_google_adapter.py`: the test that fixes the top-level place is deleted, rows 4 and 5 replace it, and the ones about `tools` look into `config`; `test_translate.py`: the role, and `TOOL_CALL` as a reason.
The fakes stay for the key and the lazy import only.

**Mutations** for rows 5, 6, 8 and 9, with a control: the default left out in `stream()`; the default over the caller's value; `config` replaced instead of merged; the caller's object changed; one `None` guard after the other;
the warning at every reason.

**Versions.** The new file and the two changed ones run with 0.40.0 and 0.3.0 on Python 3.10, and with 0.125.0 and 0.8.0 on 3.13; red on `68e8193` in both. CI installs the newest; a lasting job for the lowest is T-0034.

**Stage 7:** the system text, tool data and key go to the same address as before; does the warning or an error show content or a key.
**Stage 8:** the wheel in a fresh environment outside the checkout, both extras, the README's blocks as printed except for the address, against the loopback server, with the same answer as in row 1; and the same on 0.7.2 from PyPI, which must fail.

## Decided by the committee

1. **The default is 16,000** (3 to 2; the other two: 8192). 4096 rested on Claude 3's limit, and those models are retired. Thinking counts toward `max_tokens`; Anthropic's page: it "can use all of `max_tokens`
   before the answer starts"; the quickstart's `claude-sonnet-5-5` thinks by default. The SDK takes up to 21,333 without streaming. The cost: a run that is at the limit in all eight turns has about
   $1.28 of output instead of $0.33, at $10 per million tokens. The user was told 4096 when they agreed; the coordinating session tells them the new number.
2. **The pages name `gemini-3.6-flash`** (5 to 0), Google's successor of 2.0-flash, in the two READMEs and the provider quickstart with its mirror, after T-0091 and T-0072. That it answers the 0.x SDK was not tried (no key).
   `notebooks/multi_provider_smoke_batch2.ipynb` keeps its retired model: notebooks are pinned to 0.7.1.
3. **The warning, for every provider** (5 to 0): "The model's answer was cut off at the output limit (stop_reason: max_tokens). It may be incomplete or empty. Try a smaller task, or ask for a shorter answer."
   The page adds that thinking counts, the default, the worst cost, and how to change the number in `chat()`.

## Not in this ticket

- **Bounds.** The newest are `anthropic` 2.25.0 and `google-genai` 3.12.0; the extras end below 1. An answer with a `finishReason` that the SDK does not know is refused by the SDK (`ValidationError`), with cantus 0.7.2 as well: by google-genai 0.3 to 0.5 on every Python tried, and by all of 0.3 to 0.8 on Python 3.10 (`versions.txt`). From 0.6 on, with Python 3.11 or later, it is read, and cantus says `error`. Nothing is changed here.
- **Tools over several turns with Gemini 3.** The API can end with `MISSING_THOUGHT_SIGNATURE`; cantus drops the signature, and I found no field for it in the 0.x SDK. `Agent` does not use the providers' own tools, so the README is not concerned.
- MLX always reports `end_turn`, so it never warns. The fakes of OpenAI, Groq, dspy, langchain and openhands take every keyword as well: no fault known, not looked for.
- A refusal of Claude comes as `error` with empty text, and `Agent` calls it `json_syntax`.

# Coverage report

| Seam | Tests | Measured coverage | Criterion | Uncovered, and why |
|---|---|---|---|---|
| README's way, both providers (1, 3) | 4 | red on `68e8193` (`versions.txt`), except Gemini without a system text, a guard. One request, the final answer `ok`, the whole Anthropic body and Gemini's address compared | 1, 2, 3 | a real model |
| `AnthropicChatModel` (2, 9) | 4 | default in `chat()` and `stream()`, the caller's value and other arguments, tools and their results | 2 | – |
| `GoogleChatModel`, the request (4, 5, 7) | 19 | each argument alone and together; three forms of `config`, in both calls; the caller's object and dict unchanged; `model=`, `contents=`; the role `user` | 3 | `http_options` inside `config`: 0.3.0 has no such field |
| added at stage 7 | 7 | an unknown name is refused without its value; a function in `tools=` is not run, and the SDK logs no warning; it is run when the caller's `config` asks for it, or holds the function itself | 3 | a value inside the caller's `config`, see the security report |
| Gemini's answers (6, 6b) | 17 | nine shapes, three finish reasons that the SDK does not know (`error`), a blocked prompt, a stream with thoughts, a call and pieces without parts | 4 | where the SDK refuses such a reason, cantus never sees the answer |
| `ChatModelAsHandle` (8) | 8 | the text, the place, once for an `Agent` that is cut off in all eight turns, none for another reason | 5 | – |
| pages, docstrings, CHANGELOG (10) | – | read by four reviewers | – | – |

`mutations.txt`: 32 mutations, each fails the test named for it, and the control passes. `versions.txt`: the three test files with the lowest and the newest SDKs, 99 passed each on this branch (criterion 6); `tests/providers` on Python 3.10, 3.11 and 3.13 with both, 174 passed each. Without an SDK
the new file ends in an error, because it imports both at the top; not run.

**Departures from the plan.** All tests on the fake SDKs that looked at requests are deleted, those of Anthropic too: `test_real_sdks.py` covers each. Added: the two points of stage 7, and a missing `finish_reason`.

**Whole suite** without `tests/tui`, macOS, Python 3.13.14, `b9fcd70`: 3672 passed, 4 skipped, none failed; after it came a docstring, pages, and `7f77cdd`, the finish reason (`tests/providers` run again, 174 passed). Linux and `tests/tui`: CI on the pull request.

**Stage 7:** `.proj.specs/0000-maintenance/review/security-T-0095.md`, no high or medium finding.

**Stage 8**, `stage8.txt`, macOS arm64, Python 3.13.14: the wheel in a fresh environment outside the checkout and the two blocks of the README, taken from the file. Both print `ok` after one request, against a server on
the same computer. The same blocks on 0.7.2 from PyPI fail with the two errors of the ticket and send nothing. Anthropic's address came from `ANTHROPIC_BASE_URL`; for Gemini `http_options` was added to the call, because the SDK has no such variable.

**A request that left the computer.** While `try_with_a_key.py` was tried with a key that ends in a line break, the address of the local server was missing for Google, so one request went to the real Gemini API. It held the text
`PLACEHOLDER-KEY` as the key and the README's question; the API answered "API key not valid". No real key was used. The brief had ruled out any call to a provider.

**For the user:** `try_with_a_key.py` runs the README's example with a key of one's own; its first lines have the two commands.

**Seen, not of this ticket:** `anthropic` 0.40.0 has no thinking blocks, and pydantic prints a warning about them when cantus reads such an answer; the answer is right. The same before this change.
