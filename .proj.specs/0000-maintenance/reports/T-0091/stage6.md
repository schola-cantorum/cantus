# T-0091: stage 6, findings and dispositions

2026-12-29, base `68e8193`. Two `harness-reviewer` runs (Spec, Standards), without a shell. No high finding. "Both" means the
English page and its zh-tw mirror.

## Spec

| Finding | Severity | Disposition |
|---|---|---|
| M1: `cantus/hooks/__init__.py` shows an analyzer whose parameter does not fit the tool | medium | fixed |
| M2: two docstrings still say that the loop retries the last action | medium | fixed |
| M3: a comment in `_build_prompt` names a system message | medium | fixed |
| M4: "counts the turns that match" is not true for three of four backends | medium | fixed, both, in the Memory and adapters pages, `llms.txt` and the docstring: it returns how many turns `recall(query)` finds. Goes into T-0096's text for the model too |
| M5: refusing short queries does not limit `str_replace` | medium | fixed, both: limit the number of copies |
| M6: the v0.3.2 migration guide shows the same call | medium | a dated note on top; the body stays, it is history |
| M7: the module docstring of `agent.py` claims more than the page | medium | fixed |
| L1: "always replayable" in two more places | low | fixed, both |
| L2: replay "while your program is running" | low | fixed, both: after a run, until the program ends |
| L3: "remove it yourself" without a way | low | fixed, both |
| L4: the page's title still names Anthropic Memory | low | fixed, both, and in the package docstring; the v0.3.3 section is marked as a snapshot and stays |
| L5: MCP examples without their own note | low | fixed, both: at the head of each section, and at the error example |
| L6: line numbers in OQ-015 | low | fixed: the new entry names the function; the older ones were written against older commits |
| L7: the output holds for the first run only | low | fixed, both |
| L8: "becomes the bottleneck" was not measured | low | fixed, both: "can become" |
| L9: "next to" the new one | low | fixed, both |
| L10, L11: interactive manual, codegraph | low | left; the reason is in the ticket |
| L12: "the same care" | low | fixed, both |
| L13: "the Claude API" in the schema section | low | fixed, both |
| L14: `replay()` "prints" | low | fixed |

## Standards

| Finding | Severity | Disposition |
|---|---|---|
| M1: the open question was not recorded | medium | it waited for the committee; now OQ-029, with the answer |
| M2, M3: siblings | medium | as Spec M3 and M6; `tests/test_agent.py:1` left |
| M4: "a number of thousands of digits" | medium | fixed, both |
| M5: instructions right after "does not work yet" | medium | as Spec L5 |
| L1: the branch carries T-0032's correction and an OQ-015 note | low | accepted: points 15 and 16 make them this ticket's deliverable, at the coordinating session's request; the pull request names it |
| L2: the zh-TW section lacked the added points | low | fixed |
| L3 to L7: docstrings | low | fixed |
| L8: the package docstring is silent on MCP | low | fixed |
| L9 to L14: English wording | low | fixed, except L13 in part: "in front of the prompt" is now used throughout |
| L15 to L18: zh-tw wording | low | fixed, except "model" beside "模型", which the pages mix everywhere |

## Delta review of the fixes (one `harness-reviewer`)

No high finding.

| Finding | Severity | Disposition |
|---|---|---|
| D1: the zh-tw Memory page lacked the two further fields of `Turn` | medium | fixed |
| D2: a sentence without a capital letter | low | fixed |
| D3: a full `ShortTermMemory` pushes out the oldest turn, which can be the original | low | fixed, both; T-0096's text follows |
| D4: how to make data disappear was incomplete | low | fixed, both |
| D5, D7: "nothing works", "version 1.x" were wider than the evidence | low | fixed |
| D6: an empty line lost | low | fixed, both |
| D8, D9, D10: OQ-029 said more than is known or approved; OQ-009 had no pointer | low | fixed |
| D11: the note in the migration guide linked the English page and kept the old package name | low | fixed |

## Second delta review (one `harness-reviewer`)

| Finding | Severity | Disposition |
|---|---|---|
| F1: a new file does not make the old data disappear | medium | fixed, both: delete the whole file |
| F2, F3, F4: other Memory classes, the oldest turn, "block" | low | fixed, both: the passage is shorter and covers all classes |
| F5: "ADR-0016 has the repair" | low | fixed: "a repair is planned" |
| F6, F7: OQ-029 against itself | low | fixed |
| F8: the docstring of the `str_replace` tool's class | low | fixed |

Not reviewed again: the last fix follows F1's and F2's proposals and takes claims away.
