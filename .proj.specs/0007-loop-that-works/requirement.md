# Epic 0007, the loop that works: requirement

Cut from epic `0003-async-core` when the user split it on 2026-12-31 (ADR-0017, amendment of that day). Epic 0003's own files are on branch `specs/0003-async-core`, commit `681f49c9`; what this epic needs of its evidence is copied to `reports/`. This file holds the decisions; it does not replace the spec.

**The epic in one sentence.** The synchronous loop of 0.7.3, on which a local model works, with a replaceable prompt, a `max_retries` that takes effect and one check before each Tool.

## Decided by the user

Questions and answers word for word: `reports/user-questions.md`.

| Decision | When |
|---|---|
| The default prompt tells the model to answer in JSON | 2026-12-31 |
| v0.8.0 is published in a school holiday; if it is ready earlier, it waits | 2026-12-31 |
| A real Jupyter kernel on this computer takes the place of Colab, which is named as not verified | 2026-12-31 |
| The committee settles test plans; the spec, breaking changes, merges and releases stay with the user | 2026-12-31, for epic 0003; whether it covers this epic is asked |
| How a reply is read: the rule N+ (`traceability.md`, 3.2) | 2026-12-31, on a list of consequences that was too short: U10 |
| A central check, `allow_tool(tool_name, args)`: only `True` runs the Tool, `False` tells the model "not allowed", a forgotten `return` is an error | 2026-12-31, on a question with one false sentence, so it is asked again |
| Old overrides of `step` and `_build_prompt` raise when the class is defined | 2026-12-31, for a version whose loop calls neither |
| **Tools go on receiving a dict; no objects in v0.8.0.** Replaces the yes to objects of 2026-12-05 and of earlier on 2026-12-31 | 2026-12-31, 「維持 dict」, after a committee (5:0) |
| `max_retries` counts per Tool and ends the run with an observation | stage 1 of epic 0003, 2026-12-05 |
| Python 3.12 is the minimum, `outlines` an extra of its own | 2026-12-26, ADR-0019 |
| The split, and the order 0007, 0003, 0004 | 2026-12-31 |

## Where the spec departs from a decision, for the user to confirm

| # | Decided | Now proposed | Why |
|---|---|---|---|
| U1 | "Nothing can change the arguments after the check" | the sentence of the spec, section "The check" | the old one was false |
| U2 | an override of `step` raises | it goes on working in 0.8.0; the guide says that it ends with 0.9.0 | the reason was that the loop would no longer call it. This loop does |
| U3 | after a `pre_hook` the arguments are validated again (2026-12-05) | they are not, as in 0.7.3 | with dicts it has no purpose any more, and it converted some values twice |
| U4 | not decided | an `async def` Tool or hook is an error that the model and the student can read | in 0.7.3 it reports success and never runs. 0.9.0 is to run it, so nothing breaks twice |
| U5 | not decided | `MLXChatModel` allows 1,024 new tokens, and `max_tokens=` changes that | with 256 the thinking of Qwen was cut in 21 of 65 replies, without a word |
| U6 | the mark for two Tools in a row, 2 of 4 questions, was missed: 1 | the mark is not lowered: it is measured again, and the pages say that small models often do not manage it. It does not stop the release | the wording was not tuned on these questions, and is not to be. More tokens did not help |
| U7 | not decided | an exception inside `allow_tool` ends the run | the model cannot repair the student's check, and its text is not to go to a provider |
| U8 | the published guide of 0.7.3: no later repair for Python 3.10 and 3.11 | nothing now; when there is a security finding, the user decides whether a 0.7.4 goes beyond that promise | `main` needs 3.12 and waits for a holiday; the way is written down |
| U9 | the reading rule N+, "and the model's end marker" | the marker as text is refused; `MLXChatModel` ends the reply there instead | the committee asked for the token instead of the text; the trial used this form |
| U10 | "two more cases" become calls | every reply that holds nothing but one object, with closed thinking, a fence or stray brackets around it, whoever wrote it: "show me the JSON on that page" runs the Tool | otherwise a model that thinks first cannot use Tools at all; `allow_tool` is the answer to it |

## Still to be answered by the user

- Does the committee settle the test plans of this epic too? The words of 2026-12-31 name epic 0003.
- In which holiday is v0.8.0 published, and what is left out first if time is short?
- Is the epic split again, with 25 P1 after round 2 against a threshold of 5 (`review/round-2.md`)?

## Out of scope

The background loop, `arun()`, running `async def` Tools, turns of models (epic `0003-async-core`, v0.9.0); MCP adapters and Tools over HTTP (epic `0004-async-surfaces`); the permission seam of ADR-0015; native tool calling (OQ-004); a longer limit or a warning for the Hugging Face loader.
