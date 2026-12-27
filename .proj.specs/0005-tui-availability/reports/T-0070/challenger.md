# T-0070: the challenger's objections to the first draft, and the answers

`harness-challenger` (fresh context), 2026-12-27, on the first draft of `test-plan.md` and the first prototype. It read files and ran nothing. Its verdict: conditional; the seven conditions are O1, O2, O5, O6, O9, the group O4, O7, O8, O11, and the list of texts.
The first draft was not kept; the objections are given here in substance. **No objection is set aside in full;** where only a part is taken, the table says which.

| Objection | Accepted | What came of it |
|---|---|---|
| **O1** Whether a run has ended is read from a row that the last good `/introspection` brought. While the server is held that answer does not come, the row stays at `running`, and each refresh asks again: the loop that this ticket is to end. All measurements made the call before the dashboards opened | yes, reproduced | Headless, the first prototype asked at each of three refreshes without a list. In a real terminal it settled, because a list came through in time. Decision 1 now has a second part, row 4b is new, and `watched.py` has a case with the dashboards open before the call |
| **O2** The cost that stays has no size, and it grows with the number of dashboards | yes | measured with 1, 3 and 10 dashboards; it is in the plan and goes into the question for the merge |
| **O3** The records of T-0074 and the line on Colab belong to other tickets (`workflow.md`, "One branch, one ticket") | recorded | the brief of the coordinating session assigns both to this pull request; the user is told in the summary of the plan |
| **O4** While kept steps are on the screen nothing says that the asking has stopped | yes | named as an exception to A3, for the user to approve. A mark in the title was not added: nobody waits for steps that are there |
| **O5** `Press Enter to try again` after `response too large` invites a try that can only fail, and that costs everybody | yes | that text names no key any more; the pages say what `Enter` does there |
| **O6** Stage 8 with a Tool of 12 s proves nothing for decision 4, its control would not fail | yes | 20 s |
| **O7** Decision 4 was argued with 5 s; it was measured at about 15 s | yes | corrected |
| **O8** Health does not always say that the server is late: it knows nothing of the requests for steps | yes | the sentence is gone, and the price says so |
| **O9** One mutation of row 5 would survive, and no row has: the steps of A are shown, B is late, and B stays at `(loading…)` | yes | another mutation, and row 5b. The prototype shows the text for B |
| **O10** Row 2 mixed what is red and what holds already | yes | row 2b, a G row with a mutation |
| **O11** Row 4 went beyond A4 with "too large"; and what an `Enter` that is late again shows was open | yes | too large replaces the steps with its text; late again leaves them |
| **O12** An app-level binding for `Enter` swallows the key from a subclass's `key_enter()`, and a subclass's own binding replaces ours | yes, tried | the action hands the key on when it has nothing to do; its method is private. The second half is in decision 3 |
| **O13** When drawing the answer fails, the asking had stopped already, and `?` would stay | yes | the flags are set after drawing |
| Evidence: `slow_tool.txt` lacked headings, the 12 s without a move had no output, the runs at the same time were not mentioned | yes | all runs again with the second prototype |
| Evidence: the existing tests use rows that say `running`, so their passing says little about ended runs | yes | said in the plan; rows 1 to 5b are about ended runs |
| Assumption: `SessionTracker` is public, so code of one's own can give another final status, or a stream that still grows | yes, in part | the price is in decision 4; another status counts as still going, as today |
| Texts: P4 and A4 of the guide, `r` on both pages, the ticket's contract list | yes | in row 14 and the ticket |
| Texts: the condition of J9 in OQ-028, "what a trace says changes" | yes | a sentence in OQ-028: what a trace says is unchanged, only when it is asked for |
| Missing: what 「核准並合入」 of T-0074 answered; the user's words on the wider scope | open | both came through the coordinating session's brief, without the questions. The records will name that source |
