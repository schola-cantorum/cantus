# T-0095 test plan

Ticket: `.proj.tickets/0000-maintenance/T-0095-provider-requests-are-accepted.md`. It changes runtime behaviour: not on the lightweight path; **stage 7 runs**, stages 2 and 3
only fall away if the user says so (asked on 2026-12-29 by the coordinating session, no answer yet).
Status: **proposed, not settled.** No test and no product code is written. The brief to its author held the committee's decision (default 4096; everything into `config`;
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

- **The reason for 4096 has gone.** It was the output limit of Claude 3. Those models are retired; every model that Anthropic serves takes at least 64K. See question 1.
- A Gemini part marked `thought` goes into the text and breaks the JSON. It only comes when the caller asks for thoughts.
- `gemini-2.0-flash` (READMEs) was shut down on 2026-06-01; `gemini-2.5-flash` (provider quickstart) has been answered by `gemini-3.5-flash-lite` since 2026-12-01. See question 2.
- Merging `config` through `GenerateContentConfig` works alike on 0.3.0 and 0.8.0: dict, camelCase names, object, Python functions as tools; the caller's object stays as it was; an unknown
  name is a `ValidationError` that names it.

## Rows

New file `tests/providers/test_real_sdks.py`: real SDK, real client, `http.server` on 127.0.0.1 with a port from the system, reached through `base_url` / `http_options`. No proxy or key
of the shell reaches it. The SDKs are imported at the top, so a missing one is an error. The server's answers have the shape of the API reference.

| # | Kind | Seam | Test intent | Criterion | Boundary conditions |
|---|---|---|---|---|---|
| 1 | R | README's way, Anthropic | `Agent.run` gives the server's final answer | 1, 2 | with and without `system`; red today: `TypeError` |
| 2 | R | `AnthropicChatModel` | The default is in the request | 2 | `chat()` and `stream()`; the caller's 64 is sent as 64; an answer with a thinking block; the default passes the SDK's own check (`ValueError` above 21,333 without streaming) |
| 3 | R | README's way, Gemini | as row 1 | 1, 3 | red today with `system`; without it a guard |
| 4 | R | `GoogleChatModel` | System text and tools arrive as `systemInstruction` and `tools`, `temperature` in `generationConfig` | 3 | `chat()` and `stream()`; each alone and together; nothing given sends none of them |
| 5 | R | the same | The caller's `config` is merged | 3 | dict, camelCase dict, object; the object is unchanged afterwards. Who wins: the messages' system text, `tools=` and named arguments over `config`; what they do not name stays |
| 6 | R | `chat()` on Gemini's answers | No crash, and the right values | 4 | no parts and no output tokens: `max_tokens`, text empty, 0 tokens; a code part between texts; no candidates (guard); `finishReason` `STOP` with a call: `tool_use`; a thought part is not in the text |
| 7 | R | a tool result to Gemini | The turn has the role `user` | 3 | the call before it has `model`; `test_translate.py` expects `function` today and changes |
| 8 | R | `ChatModelAsHandle.generate` | A cut-off answer warns; see question 3 | 5 | text, empty text; the text is returned as before; no warning with another reason; an `Agent` that is cut off on every turn prints it once with Python's default filter |
| 9 | G | tools and tool results on Anthropic, `stream()` on both | What works today still does | 2, 3 | as in `probe.txt` |
| 10 | P | docstrings of both adapters and `to_google_messages`, `model-providers.md` and its mirror, CHANGELOG | They say what is so: the default and how to change it, the merge, the warning; nobody promises an answer of a real model | – | stage 6 |

**Changed tests:** `test_google_adapter.py`: the test that fixes the top-level place is deleted, rows 4 and 5 replace it, and the ones about `tools` look into `config`; `test_translate.py`: the role, and `TOOL_CALL` as a reason.
The fakes stay for the key and the lazy import only.

**Mutations** for rows 5, 6, 8 and 9, with a control: the default left out in `stream()`; the default over the caller's value; `config` replaced instead of merged; the caller's object changed; one `None` guard after the other;
the warning at every reason.

**Versions.** The new file and the two changed ones run with 0.40.0 and 0.3.0 on Python 3.10, and with 0.125.0 and 0.8.0 on 3.13; red on `68e8193` in both. CI installs the newest; a lasting job for the lowest is T-0034.

**Stage 7:** the system text, tool data and key go to the same address as before; does the warning or an error show content or a key.
**Stage 8:** the wheel in a fresh environment outside the checkout, both extras, the README's blocks as printed except for the address, against the loopback server; and the same on 0.7.2 from PyPI, which must fail.

## Questions for the committee

1. **The default: 4096 or 16,000?** I recommend **16,000**. The vote for 4096 rested on Claude 3's limit, from memory. Today: thinking counts toward `max_tokens`, and Anthropic's page says that it "can use all of `max_tokens`
   before the answer starts"; the quickstart's `claude-sonnet-5-5` thinks by default. Anthropic's examples use 16,000, and the SDK takes up to 21,333 without streaming. `Agent` has no way to raise
   the number. Against it: a run that goes wrong costs more. Eight turns at the limit, output only, at $10 per million tokens: about $1.28 instead of $0.33. The rows are the same with either.
2. **The Gemini names on the pages.** With the README's model the fixed adapter still gets no answer. I recommend that this ticket changes the two READMEs and the provider quickstart with its mirror to
   `gemini-3.6-flash`, which Google names as the successor of 2.0-flash. That it answers the 0.x SDK was not tried (no key). T-0091 and T-0092 edit pages too: say who goes first. The other way: leave it to T-0091.
3. **The warning.** I recommend `warnings.warn` (`UserWarning`) in the bridge, for every provider: "the answer was cut off at the output limit (stop_reason max_tokens), so it may be incomplete". It is new
   text for users and no new symbol. It cannot say "raise `max_tokens`", because neither `Agent` nor the bridge takes that.

## Not in this ticket

- **Bounds.** The newest are `anthropic` 2.25.0 and `google-genai` 3.12.0; the extras end below 1. `google-genai` 0.3.0 refuses an answer with a `finishReason` it does not know (`ValidationError`), 0.8.0 does not. Nothing is changed here.
- **Tools over several turns with Gemini 3.** The API can end with `MISSING_THOUGHT_SIGNATURE`; cantus drops the signature, and I found no field for it in the 0.x SDK. `Agent` does not use the providers' own tools, so the README is not concerned.
- MLX always reports `end_turn`, so it never warns. The fakes of OpenAI, Groq, dspy, langchain and openhands take every keyword as well: no fault known, not looked for.
- A refusal of Claude comes as `error` with empty text, and `Agent` calls it `json_syntax`.
