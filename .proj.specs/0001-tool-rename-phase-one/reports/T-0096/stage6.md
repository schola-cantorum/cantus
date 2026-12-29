# T-0096: stage 6, findings and dispositions

2026-12-29. Reviewed `edd0104` against `origin/main` `816ff15`, one `harness-reviewer` for both axes; the stage-7 candidate pass ran beside it
(`review/security-T-0096.md`). No high finding. The four texts are fixed word for word by the committee, so a finding about them is reported to the
coordinating session and not reworded here.

| Finding | Severity | Disposition |
|---|---|---|
| S1: "Does not edit or delete the original turn": on a full `ShortTermMemory` the original can be gone after the call | medium | reported. Known to the committee (row 6). The tool issues no deletion; the backend drops its oldest turn, as for every new one. The next words say "can still be" |
| S2: with `MarkdownMemory` the number holds no turn without the query | low | reported; the sentence says "can" |
| S3: "each one" could be read as each stored turn, but lookups are limited (`top_k`) | low | reported |
| S4: adapter `delete` without "on request"; a bare number as "the result says so" | low | reported |
| S5: the CHANGELOG sends the reader to steps that leave data elsewhere | medium | fixed: the adapters page, both languages, names the EventStream, saved files, Git history, backups, and a new `AutoMemory` and `Agent` |
| S6: `view`'s text was handed to OQ-009 only in the plan | medium | fixed: OQ-009 has it |
| S7: wording of the CHANGELOG | low | fixed |
| S8: pages say less than the new texts | low | dropped: nothing false; the adapters page names the one case that matters for personal data |
| S9: the adapter's schema texts | low | dropped: the committee kept them |
| S10: mutation 5d stops at the call, since `Turn` refuses a blank turn | low | accepted as it is, and 5e added: a refused copy that is counted fails at the assertion |
| S11, S12: no mutation of its own for the number, and for the adapter's second text | low | added: 5f, 3b |
| S13: mutation 6 changes the test | low | added: 6b changes the buffer in the code |
| S14: BM25 and embeddings by reading only; `title` not compared | low | dropped: the packages are not in the development environment or CI; the plan says so |
| D1: an objection set aside (O15) goes to the user before any test | medium | named: the committee left it out too, and the coordinating session undertook to tell the user. No answer of the user is recorded here |
| D2: what the author's brief held | low | fixed in the plan |
| D3: no provisional coverage table | low | it is in the ticket now |
| D4: "delete deletes nothing" | low | fixed; "full CRUD access" stays, a test and the page quote it |
| D5: a long line | low | fixed |

## Delta review of the fixes (one `harness-reviewer`, which also filtered the stage-7 candidates)

| Finding | Severity | Disposition |
|---|---|---|
| F1: "check yourself" without a way; a search in the file misses Chinese text | medium | fixed, both pages. Run: a turn with 「電話」 is not found in the file as text, and `recall` finds it |
| F2: a bot may have said that something is deleted already | low | fixed |
| F3: tools of one's own keep the old Memory | low | fixed, both pages |
| F4: the chat platform's history | low | fixed, both pages |
| F5: the adapter's texts are other ones | low | fixed |
| F6: "no rows" of what | low | fixed |

## Second delta review (one `harness-reviewer`)

| Finding | Severity | Disposition |
|---|---|---|
| 1: `recall` gives back at most the 10 oldest matches | medium | fixed, both pages |
| 2: the page shows the check for `MarkdownMemory` only | low | fixed in the CHANGELOG |
| 3: "that use it" | low | fixed |
| 4: why the assistant's Chinese is readable in the file | low | dropped: true as it stands |

Not reviewed again: the added limit is the reviewer's own sentence, read at `memory_markdown.py:203-208`.
