# T-0033: stage 6, findings and dispositions

Reviewed: `17d8984` against `origin/main` `7246102`, 2026-12-29, by two `harness-reviewer` runs (Spec,
Standards). Neither had a shell. No high finding. "Fixed" means in the commit that adds this file; "both"
means the English page and its zh-tw mirror.

## Spec

| Finding | Severity | Disposition |
|---|---|---|
| F1: "replay prints the same trace each time" is not true when a tool's result is changed later | medium | fixed, both, with the older sentence at `event-stream.md:50`. Run: a tool that returned one list twice showed `['a', 'b']` for both calls |
| F2: marks beyond the three that the criterion knows | low | named in the ticket and in the pull request |
| F3: `docs/README.md:27` promises persistence on the EventStream page | low | fixed |
| F4: "three Memory implementations" in tips and patterns | low | dropped: both compare exactly three, and neither says that there are no more |
| F5: the home page does not think of `AutoMemory` | low | fixed, both: "by default" |
| F6: `exit()`, Ctrl-C and a `generate` that returns `None` leave `run` too | low | fixed in part, both: the sentence says "exception" (Ctrl-C was named and removed again, D-03). `None` breaks the `ModelHandle` contract |
| F7: README's Analyzer line invites a change of type | low | fixed, both |
| F8: `errors.md:49` still advises `max_retries` | low | moved to T-0091, point 9 |
| F9: Google Chat page says "topic", means the subscription | low | page closed to this ticket; reported to the coordinating session, which decides where it goes (T-0081 or T-0078) |
| F10: two marks without a source | low | fixed; the second is `d89843b` (T-0061) by `git log -S` |

## Standards

| Finding | Severity | Disposition |
|---|---|---|
| S-01: T-0091 and T-0092 are not in this checkout | medium | the order of the two pull requests is in the ticket and in both descriptions |
| S-02: two known errors without a ticket | medium | as F8 and F9 |
| S-03: 「core 安裝在執行期」 can be misread | medium | fixed |
| S-04: home page against `AutoMemory` | medium | as F5 |
| S-05 to S-11: zh-tw wording | low | fixed |
| S-12, S-13, S-14: elliptic or incomplete sentences about errors | low | fixed, both |
| S-15: "prints the same trace each time" | low | as F1 |
| S-16: no link to a ready way to save a trace | low | fixed, both: tips, section 6 |
| S-17: the replayed run is a new one | low | fixed, both |
| S-18: "Last event:" beside `last_action_summary` | low | dropped: the label is true, and the name is the API's |
| S-19: README heading repeated | low | dropped after two tries (D-06, E-01): the list below the line says it |
| S-20: long comment line | low | dropped: it is what the call prints |
| S-21: marks | low | as F2 |
| S-22: expected output is something a test compares | low | said in the ticket |
| S-23: 「工具」 beside "tool" in two zh-tw places | low | dropped by T-0032 (FB-06): no false statement |
| S-24, S-25: 參數／引數, 迴圈／loop | low | dropped: not in the changed lines |

## Delta review of the fixes (one `harness-reviewer`, 2026-12-29)

No high finding. The fixes of D-01 to D-04 and D-06 change what a page says, so they were reviewed once more, below.

| Finding | Severity | Disposition |
|---|---|---|
| D-01: "One case is not covered" is not true: `args` and `stream.events` can be changed too | medium | fixed, both: no count, "some accidental edits, not all" |
| D-02: a new outer list does not protect nested values | low | fixed, both: a copy, `copy.deepcopy` for nested ones |
| D-03, D-04: Ctrl-C and a missing query sat badly beside the `try` / `except` advice | low | fixed, both: Ctrl-C is gone, the query has a sentence of its own |
| D-05: `JsonLinesPersistence` exists | low | dropped: it cannot store event objects, and tips section 6 saves the trace as text |
| D-06: README's half sentence did not fit Memory | low | fixed, both |
| D-07, D-08: two cells of the zh-tw table | low | fixed |
| D-09: two awkward sentences | low | fixed |

## Second delta review (one `harness-reviewer`, 2026-12-29)

No high or medium finding. Its fixes are wording and records, so they were not reviewed again.

| Finding | Severity | Disposition |
|---|---|---|
| E-01: README's half sentence still does not fit Memory | low | fixed, both: removed |
| E-02: with a `post_hook` the stream holds the hook's value, not the tool's | low | dropped: the sentence speaks of the usual case |
| E-03: one zh-tw phrase | low | fixed |
| E-04, E-05, E-06: this record | low | fixed |
