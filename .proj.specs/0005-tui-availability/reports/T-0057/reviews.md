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

## Found while this was done

The first run of `mutations.py` said that 0 of 21 were caught **and** that its control passed, although two tests were known to fail: its copy was no git repository, so every test ended with an error that the script did not count.
It stops at an error now. The record is from after the merge of T-0068: both controls pass.
