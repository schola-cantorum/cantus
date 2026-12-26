# T-0057: the two reviews of the drafts, and the answers

Both were made on `e55af2d`, 2026-12-26. The coordinating session's review ran the guide's blocks and the client on both builds, and a second agent checked its findings; Codex read only.
"Yes" means that the finding is right and the texts were changed. The texts are `CHANGELOG.md` and `docs/migrations/MIGRATION_v0.7.1_to_v0.7.2.md` now; the drafts of that commit are kept beside this file as `draft-1-guide.md` and `draft-1-changelog.md`. They are superseded, and some of their sentences were found false.

## The coordinating session

| Finding | Answer |
|---|---|
| truth0: a subclass misses the event for the first run and when the selected run is gone | yes. A4 says so and has a series with `InspectorPane.show_run()`; `guide_by_hand.py` has both cases on both builds |
| truth1: a timeout that gets out ends the app | yes. A3, with the code; both ways run |
| truth2: `_client` | yes. N5 as a hint, item 60 |
| truth3, plan4: no warning beside the pin of 0.7.1 | yes. CHANGELOG, with the whole command |
| plan0: the rule of T-0068 | yes. Items 5 and 59, `blocked_by`; the texts after the merge |
| plan1: `test_discord_page.py` | yes. Row 9 |
| plan2, plan3: SOCKS in the guide, and `NO_PROXY` with it | yes. Guide, opening; CHANGELOG |
| plan5: #102 at the extra | yes |
| plan6: `uv pip install` | yes. Guide and CHANGELOG |
| plan7: `blocked_by` | yes |
| plan8: two words for the exit status | yes. 「結束代碼」, as on the page |

## Codex

| # | Answer |
|---|---|
| 1 | yes. The text says that such a script takes over the status, and how to pass it on; the comparison looks at status, stdout and stderr separately |
| 2 | yes. Only what the built-in client raises is promised, and the advice to read a report first is in the same paragraph |
| 3 | yes. "5 seconds to connect and to receive the whole answer"; parsing and closing come after (`client.py`, `_exchange`) |
| 4 | yes. C3 says what each of the three answers is for |
| 5 | yes. The header and what is refused are in both records |
| 6 | yes. N2: these errors come before the status, a redirect included |
| 7 | yes. N2 has both cases of a proxy; item 22 corrected |
| 8 | yes: "not proper HTTP", and that HTTP/2 is not accepted. In 0.7.1 the client did not offer HTTP/2 either, so an installed `h2` alone made no difference |
| 9 | yes. N3 has a table and what only the first request finds |
| 10 | yes. C1 has the three ways to call it, stderr, and the missing extra |
| 11 | yes. N4 |
| 12 | yes. C5; item 12 corrected |
| 13 | yes. C5 and the CHANGELOG, but `?` for a run without a usable id is left out: 0.7.1 shows it too |
| 14 | yes. A4 |
| 15 | yes. A3 |
| 16 | yes. A2. What the built-in client loses when it is cancelled stays out: nobody sees it (item 39) |
| 17 | yes. A table in C4 |
| 18 | yes. P1 says that a line is still cut and names the data itself |
| 19 | yes. C1 |
| 20 | yes. N1 |
| 21 | yes. N4 |
| 22 | yes. The title of N5, `aclose()`, a proxy setting that turns bad. The shared TLS context stays out: nobody can see it |
| 23 | in part. The CHANGELOG points to the guide for the Inspector, and the guide asks for a limit. The `sleep(1)` stays: 0.7.1 answers before `run_test()` lets the test go on, so nothing in the test could release an event there |
| 24 | yes. Item 16; the CHANGELOG speaks of the crash only |
| 25 | yes. I1: a conflict is possible, and `all` includes `cryptography` |
| 26 | yes |
| 27 | yes. The table, and the sentence on the twelve items |

| Rows of the plan | Answer |
|---|---|
| 1, 2, 4, 5, 6, 8, 9 | taken, see the rows |
| 3, 7 | taken: each part of an item that can be left out alone has a token, one test for each item, and mutations that take out one part and leave the rest |
| 10 | taken: `guide_by_hand.py` calls what it shows, and every output names its build |
| 11, 12 | judged by reading; the letters in `contract-items.md` say now what was run on both builds and what was read |
| 13, 14 | judged by reading, against the code |

| Wording | Answer |
|---|---|
| Taiwan Chinese | taken in the whole CHANGELOG. 「刷新」 stays in place of 「更新」, because the TUI page uses it for this throughout, and 「更新」 also means an upgrade; 「高亮」 became 「反白」, on the TUI page too |
| the guide's English | the four places are rewritten |

## The check of the pull request, at `2d5a5ca`

The coordinating session ran the guide's blocks and the command line on 0.7.1 from PyPI and on a wheel, and found them true. Its findings and those of Codex:

| Finding | Answer |
|---|---|
| Codex 1: `NO_PROXY` stands after the first command with a token | yes. Both TUI pages, before that command and in the two rows that advise to connect directly; C3; CHANGELOG |
| Codex 2: A2 prints the exception, and Textual's report is not mentioned | yes. The type is printed, the report is described, and the last line of stderr is compared for every block, on both builds |
| Codex 3, reader2 to reader4: the opening of the CHANGELOG | yes. Three short paragraphs; what a student notices comes first; the notice on Python says what to do. 「結束代碼」 stays, as on the page |
| Codex 4: the judged screens | yes, those of `loading`, `late-answer`, `real-server` and every start failure; `stage8/README.md` says what was kept |
| Codex 5, 6: links and `0.7.20` | yes, with mutations |
| Codex 7: clients of one process share the token's variable | yes. N5 and one item of the CHANGELOG |
| Codex 8: which failure keeps the list | yes |
| Codex 9: `run_tui(url, poll_interval=…)`, and what is checked first | yes. C2 |
| Codex 10: what AC-16 names and the CHANGELOG lacked | yes, four clauses with a token and a mutation each |
| Codex 11: an answer that is refused for its form | no: "not proper HTTP" stays, as on the TUI page, which the reader is sent to |
| Codex 12: `asyncio.wait_for()` on Python 3.10 and 3.11 | yes. A3. It was dropped at stage 6 (L13), because the app is not harmed; a client's own code can be |
| Codex 13: two runs with the same id | yes. A4 says that the example does not notice such a move; seen in `guide-by-hand.txt` |
| Codex 14: a token that the server refuses | yes. C1 and CHANGELOG |
| Codex 15: exceptions of C4 | yes, in the guide. The CHANGELOG speaks of lists and steps now |
| Codex 16: an empty `Content-Encoding`, upper case | yes. N2 |
| truth0: `cryptography` in `all` | yes: the sentence is gone |
| truth1: "without a word" | yes: the app shows nothing, asyncio may log it later |
| reader1: a handler that waits for the workers | yes. A1, with the way that works, run on both builds |
| reader5: a block for the Inspector | yes. A1, run on both builds |
| records0: known issues, the pin, the table, the addresses | yes: tokens, a test for the addresses, mutations. T-0066's entries are compared by hand (row 8) |
| records1: the words of the asyncio decision | yes: the ticket's Comments |

One fresh `harness-reviewer` (`claude-opus-5-6`) read the diff of these answers, `2d5a5ca`..`80ab214`: one P1, nine P2, all fixed. The P1: after a move, the loop of A1 could stop at the step of the run
before, because every run has a `[0]`. It looks for a text of the run now, and `guide-by-hand.txt` shows both. The others are wordings: the same shell for `NO_PROXY`, "as before", `auth_mode`, and the like.

## Found while this was done

The first run of `mutations.py` said that 0 of 21 were caught **and** that its control passed, although two tests were known to fail: its copy was no git repository, so every test ended with an error that the script did not count.
It stops at an error now. The record is from after the merge of T-0068: both controls pass.
