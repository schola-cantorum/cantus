# T-0100 test plan

Ticket: `.proj.tickets/0000-maintenance/T-0100-words-on-the-accepted-risks.md`.
Status: **settled on 2026-12-30 by the committee that the user named (five models, 5 to 0), with changes, all taken in below. The user has not read this plan.**
Record: `.proj.specs/_reports/committee-2026-12-30-t-0100/`. The delegation is that of `workflow.md`, "The committee" (the user's words of 2026-12-29, T-0079). This ticket's session wrote the plan;
the coordinating session, which wrote the ticket's brief, collected the answers and did not vote. The brief named the six risks, what each page has to say, and that the text tests are extended.

Seam: the text of the pages, the CHANGELOG and the guide, as `tests/docs` reads it today. No new helper, no new file.
The sentences were drafted before this plan. Red is shown by running the new tests on `main`, where the sentences are missing.

| # | Kind | Seam | Test intent | Scope | Criterion | Boundary conditions |
|---|---|---|---|---|---|---|
| 1 | R | `test_tui_page.py`, `_OVER_HTTP` and a list of its own for the nested item | N1: a line "When the class ends" says to quit before the server stops, that the address can go to another computer, and names the alias. N2: the item on `ssh -L` says nobody else, ends by itself, `down`. N4: "on purpose" in the sentence on Windows | TUI page, both languages | 1, 3 | each word in the line that begins as named, not anywhere on the page |
| 2 | R | `test_channel_pages.py` | N3 and the Tools: step 4 says to quit `cantus tui` before a restart; "Next steps" has the sentence on a stranger; on LINE and Telegram step 8 says: on a computer that others use, close the tunnel before each restart, open it when the bot is ready, repeat step 7; on one's own it may stay open for a quick restart, with the risk named (Telegram: the `secret_token` too); close it when the bot does not start again or at the end of work; try a change in another terminal, with the variables of steps 2 and 4 | three pages, both languages | 1, 3 | Discord has no tunnel: that no page tells it to close one is asserted; the step number is that of the webhook step |
| 3 | R | `test_serve_reference.py` | Every `ssh … -L` command on a page, in the guide and in the CHANGELOG has `-o ExitOnForwardFailure=yes` and begins the forward with `127.0.0.1:` | all of `docs/site`, guide 0.7.3, CHANGELOG `[Unreleased]` or `[0.7.3]` | 1, 3 | at least one command found per TUI and serve page, and in the guide and the CHANGELOG, so that an empty search fails; prose that names `ssh -L` alone is not a command |
| 4 | R | `test_release_records.py`, `RISKS_0_7_3` | N1 to N4 stand among the risks of both records | CHANGELOG, guide | 1, 3 | in the part on risks, as for the others |
| 5 | P | wording | short sentences, the same in both languages, nothing promised | all | 1 | stage 6 |

Mutations: none are needed for R rows; for row 2's assertion on Discord (a guard) the tunnel sentence is put on the Discord page, and it must fail.

## Changes by the committee

1. Row 2: the tunnel is closed at every restart on a shared computer only (as drafted: always). The user had accepted the wider sentence without being told that a new tunnel has a new URL, so **the user confirms this at the merge**.
2. Row 3: the guide has at least one command too. 3. Row 4: N3 as well.
4. "The same address is another computer" became "can be". 5. The item on `ssh -L`: leave at once, and set a new token when unsure.

## Coverage

| Seam | Tests | Measured | Criterion | Uncovered, and why |
|---|---|---|---|---|
| row 1, TUI page | `test_the_page_explains_a_token_over_http` | red on `main`, green here | 1, 3 | a sentence turned into its opposite with the same words: stage 6 |
| row 2, bot pages | `test_the_page_says_what_to_leave_before_a_restart`, `test_the_page_says_which_tools_the_agent_of_a_bot_gets` | red on `main`; the guard on Discord by its mutation | 1, 3 | as above |
| row 3, commands | `test_every_command_that_forwards_a_port_is_the_safe_form` | red on `main` | 1 to 3 | a command without backquotes |
| row 4, records | `test_the_record_names_every_risk_that_stays` | red on `main` | 1, 3 | as row 1 |

Output: `red-and-mutation.txt`. Lines of `cantus/` are not covered by these tests; none changed.
