# T-0092: stage 6, findings and dispositions

2026-12-29, base `4f7b95c`. One `harness-reviewer` for both axes, then two delta reviews. No reviewer had a
shell. No high finding in any round, and no sentence that the code contradicts. "All" means the three pages.

## Stage 6

| Finding | Severity | Disposition |
|---|---|---|
| S1: the omlx note could be read as "`@tool` does not work here" | low | fixed, all |
| S2: the Ollama note did not say that the model has to follow the JSON form | low | fixed, all |
| S3: `tools=[...]` without a word on what goes in | low | fixed, all: "a JSON tool spec in the list" |
| S4: "try it" without a way to try | low | fixed, all, after the delta reviews |
| S5: "tool-use support" in the last link of `quickstart-providers.md:221` | low | dropped: it names what the linked table holds |
| Google Chat: two kinds of subscription in one line | low | fixed: "the Pub/Sub subscription" |
| T1: the ticket's zh-TW section missed the Google Chat change | low | fixed |

## First delta review

| Finding | Severity | Disposition |
|---|---|---|
| F1, F2, F3: "try that first" said not how, and the link led to a scripted model | medium, low, low | fixed, see the second delta review |
| F4: the omlx note lacked the reminder | low | fixed, all |
| F5: "And if" no longer connected | low | fixed |
| F6: the list in `tools=` was gone | low | fixed, all |

## Second delta review

| Finding | Severity | Disposition |
|---|---|---|
| F1: the linked section cannot be followed alone (`NameError`) and does not show the last event | medium | fixed, all: the notes now send the reader to the model APIs page, which has a complete example for each of the three backends |
| F2: a final answer does not show that a tool was called | low | gone with the sentence |
| F3, F4: the JSON form has no source; no word on failure | low | fixed: a small model may not manage it. The linked page has "What you should get" and links the errors page |
| F5: `chat(...)` is not a call that can be typed there | low | fixed, all: `chat.chat(...)` |

The last fix was not reviewed again: it takes claims away, and what is left stands on the linked page
(`quickstart-providers.md:56-85`, `:217`), which the reviewer had proposed as the target.
