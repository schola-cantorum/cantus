# T-0095 stage 6

2026-12-29, on `73c3eac` against `68e8193`: two fresh `harness-reviewer` contexts, Standards and Spec. No high finding. Fixes in `bf43f64`, `b9fcd70` and `3d208fa`; the first two had a review of their own diff.
The commits named in these records are local ones; a squash joins them. The security findings (C1 to C7) are in `.proj.specs/0000-maintenance/review/security-T-0095.md`.

| Finding | Disposition |
|---|---|
| Medium: the second `Agent.run` in a notebook that is cut off warns no more | dropped: that is Python's rule for one place in the code; the plan's row 8 asks for once. The page says so. Siblings: a direct `generate` warns for each place that calls it |
| Medium: no test looks at the model's name in Gemini's address, which a deleted test did | fixed |
| Medium: "cantus sends 16,000 tokens" says the wrong thing | fixed: it sets the limit |
| Medium: no coverage report and no output of the mutations before stage 6 | true: they were still running. Written now |
| `try_with_a_key.py` shows a key that ends in a line break; `getpass` can show what is typed | fixed, and tried: see "A request that left the computer" in the test plan |
| The script says "at most three requests" | fixed: the SDK can repeat one |
| The READMEs and the Anthropic part of the quickstart do not say that no real key was tried | fixed |
| `mlx` never reports the reason, `stream()` and `chat()` do not warn | the page says so |
| `model=` and `contents=` in the call have no test | fixed: a test and a mutation |
| A missing `finish_reason` is `error` | fixed: read as `STOP`, as the code meant |
| The fakes of the Anthropic requests stay, against the plan | deleted; `test_real_sdks.py` covers each |
| `simplefilter("error")` fails on any new warning of an SDK; a proxy of the system can reach the tests | fixed |
| "the SDK refuses more than 21,333" is true of newer SDKs only. Claude Opus 4 and 4.1 have 8,192 there | docstring fixed. Those two are retired at Anthropic |
| With warnings as errors, an answer that was paid for is lost | dropped: whoever turns warnings into errors asks for that |
| A model of one's own whose answer has no `stop_reason` now fails in the bridge | dropped: `ChatResponse` requires the field |
| `tools=[]` does not replace the tools in `config` | dropped: as for Anthropic, an empty list names no tools |
| `stream()` could make pydantic warn with a `response_schema` | tried on 0.7.2 and on the wheel of `73c3eac`: no new warning |
| `deprecated_response_payload` in `http_options` has no effect any more | dropped: a field that the SDK has deprecated |
| Several tool results become several `user` turns | not of this ticket, unchanged; not tried with the API |
| `mlx` may not take `temperature` | not checked: not installed here |
| Three tests of "another reason" were red on the old code for the missing `max_tokens`, not for the warning | true; the mutation "a warning at every reason" shows what they are for |
| Merge of functions, camelCase and unknown names was tried by hand, `probe.txt` does not have it | tests have all three now |
| CHANGELOG: the role `user` is missing; a migration guide? | role added. A guide is for the release ticket to decide: no caller's code has to change |
| First delta review, medium: with `disable` alone the SDK logs a contradiction at every call with tools | fixed, red first |
| First delta review: a docstring said "only when"; the page left out `chat()`; two zh-TW sentences | fixed |
| Second delta review, two low: when the SDK runs functions, and that `mlx` never warns | fixed in the reviewer's words (`3d208fa`); no code changed |
| The coordinating session, medium, on `078d644`: a finish reason that google-genai 0.8.0 does not know is a member that is false, so `or "STOP"` made a normal end of it; 0.7.2 said `error` | fixed in `7f77cdd`, red first, with a review of its diff: no other value of an SDK is tested that way |
| The same: CHANGELOG silent about a missing reason; no test for Claude's other arguments and for functions in `config` only; `temperature` as the example; the quickstart says more than is tested | fixed |
| Third delta review, four low: three wordings on the pages; a test sends Claude a `temperature` that the API would refuse | wordings fixed; the test stays, it is about passing arguments on |
| CI on `44bb737`, Python 3.10, 6 failures: the test took the class `FinishReason` for the sign that the SDK reads an unknown reason. On Python 3.10 google-genai 0.6 to 0.8 has the class and refuses it all the same | the test asks the SDK first and expects the outcome that is due. No change to `cantus/`. The local runs had 0.8.0 on 3.13 only; now 3.10, 3.11 and 3.13 with both |
| Delta review of that, two low: the range of versions was wider than the evidence; "0.7.2" could be read as the SDK's | measured, `versions.txt`: only 0.8 on Python 3.11 and later reads such a reason, 0.6 and 0.7 refuse it everywhere. The wording was wrong and is corrected, a docstring of the test included; no code changed, so not reviewed again |
