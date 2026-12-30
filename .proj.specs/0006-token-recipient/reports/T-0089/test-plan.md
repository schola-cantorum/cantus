# T-0089 test plan (settled by the committee)

Ticket: `.proj.tickets/0006-token-recipient/T-0089-changelog-guide-and-full-run.md`. Base: `main` with T-0088 (#155) in it; no release text and no test before that. Rules: `../../ticket-rules.md`. The objections of the challenger and the answers: `challenger.md`. Beside this file: `contract-items.md` (what goes where) and `risks.md`.

**Who settles it:** the committee. Question: 「要核准合入 PR 134（`ae76df9`），並且九題都照建議嗎？」, row 3 below it 「之後才開的票，測試計畫也由委員會審定，到 epic 0003 開始為止」; answer 「核准合入，九題都照建議」 (2026-12-29, relayed by the coordinating session; T-0079). What the brief to the author held: the order of work, seven small points collected from other tickets (below), "breaking changes first", two or three sentences for teachers, and the full run; no row of this plan. **The user has not read it.** The user answers for the risks (`risks.md`), not the committee.

**Settled 2026-12-30 at `9da6391`:** approved with changes, 3 (Astra, Sol, Sonnet) to 2 (approved: Neon, Opus). Record: `.proj.specs/_reports/committee-2026-12-30-t-0089/`. The changes are in the text below: row 4, the new row 18, and the question in `risks.md`. **Row 18 was approved by the user,** 2026-12-30, with the merge of #155; question and answer are in `risks.md`.

## What is made

1. **`CHANGELOG.md`, `[Unreleased]`,** through `/tw-emoji-release-note`: an introduction, then breaking changes first. The introduction has the sentences for teachers: 0.7.3 is the last version for Python 3.10 and 3.11; who watches a class server over `http://` with a token adds `--allow-token-over-http`, `https://` is better.
2. **`docs/migrations/MIGRATION_v0.7.2_to_v0.7.3.md`,** in English as all guides, in the format of the last one. Entries C1 to C8, N1 to N4, A1, A2, S1 to S4, M1, I1, I2. Each of the eleven items of the matrix, section 4, has an entry of its own (V2-17).
3. **Lists:** both READMEs and `docs/README.md` ("Most recent").
4. **Pages, both languages:** the `curl` paragraph of the serve page says that a token over `http://` to another computer can be read on the way; the desktop quickstarts, `docs/quickstart-desktop.md` too, say from which version on the TUI masks the token; the TUI page names the new guide beside the old one. All files of TR-71 are read as a whole.
5. **`OPEN-QUESTIONS.md`:** OQ-027 resolved, with the table of `risks.md` and the user's words; OQ-026 (K5) and OQ-028 (J6, J7, J9) read again.
6. **ADR-0020:** the line `enforcement: manual` goes, the section names the tests, and the docstring of `tests/tui/test_no_token_over_http.py` cites `ADR-0020` (`docs/agents/domain.md`).
   **Epic 0005:** the introduction to `stage8.txt` and the ticket's Comments say that its AC-14, TR-56, section 2.4 and TR-83 no longer hold where they speak of Textual's traceback. Its frozen files stay.
7. **The full run** (AC-15), and the records of T-0086 about Windows (AC-16).

**The version stays 0.7.2** in every version marker, and the section stays `[Unreleased]`. The guide's name and text, the introduction and the pages say 0.7.3. The release ticket raises the version, dates the section and turns the link of the TUI page from `main` to the tag.

**No product code.** `cantus/` is not touched, so the build of the full run is the product of `main`.

## The seven points of the brief

| Point | Where |
|---|---|
| 1. Google Chat and badly written proxy addresses | the CHANGELOG bullet: here. The comment and the docstring in `googlechat.py` are T-0076's: the close-out ticket (below), so that `cantus/` stays untouched here |
| 2. T-0086 on Windows: 2.02 s before the pull request was opened, 2.03 and 2.05 s in its CI; TR-06 failed on the old code there (run 52484415501) | here: AC-16 is a criterion of this epic. T-0086's ticket gets a dated line, its plan and `ticket-rules.md` a dated correction beside the old words |
| 3. T-0093's two records, and the signoff list | close-out ticket. By "one branch, one ticket" a record of another ticket does not travel here |
| 4. T-0098 to `done` | close-out ticket, for the same reason |
| 5. `curl` over `http://`; the desktop quickstarts | here, AC-10 |
| 6. `[b]`-like text of the student's own CSS is missing in a report | not repaired: it is product code in a ticket about texts, the tags are taken out where the mask is applied, and the token stays hidden. Dropped with the reason in `contract-items.md`, half a sentence in C8, named to the user with the merge |
| 7. Sentences for teachers | here, in the introduction of the CHANGELOG and at the top of the guide |

## The close-out

`docs/agents/workflow.md` puts the comparison of pull requests and tickets, the chain analysis, the evidence report and the retrospective **after** the last ticket of the epic is on `main`. So they are not in this pull request. They go on a lightweight ticket of their own, T-0099, whose file this branch opens. It also takes points 3, 4 and the comment of point 1.

## Rows

G2 is the new `tests/docs/test_migration_guide_0_7_3.py`, RR is `tests/docs/test_release_records.py`, TP is `tests/docs/test_tui_page.py`.

| # | Kind | Test intent | Where | AC, TR, finding | Boundary conditions, mutation |
|---|---|---|---|---|---|
| 1 | R | The READMEs and `docs/README.md` name the new guide, and "Most recent" is this one | RR, exists | AC-14 | red as soon as the guide exists and the lists do not |
| 2 | R | One CHANGELOG section links the 0.7.3 guide; its links reach headings that exist, `[C1]` that of C1 | RR, a third case | AC-14 | the cases of 0.7.1 and 0.7.2 stay as they are. Mutations: a wrong anchor; a second section with the link |
| 3 | R | Each of the eleven items has a heading of its own in the guide and its ID in the CHANGELOG, with words of its own; item 1 has the exact command in both | RR, a table of item, entry and words for each record | AC-14, TR-31, TR-72; V2-17 | the table maps M1 to M11 to the IDs of `contract-items.md`; no two items share a heading. The words are looked for inside the entry, not in the whole file. Mutations: each item's sentence or entry out, one by one; the flag missing in the command; the words in a comment only |
| 4 | R | The records name what else a reader needs: the other entries (A1, A2, N4, S1 to S4, M1, I1), with their IDs in the CHANGELOG; what `ticket-rules.md`, section 1, lists as the least; what was not verified; the notice on Python; how to stay on 0.7.2 and what that costs. **The risks of TR-70 and what was not verified stand in the CHANGELOG and in the guide,** each checked by itself; the TUI page does not replace them. Every other risk of `risks.md` stands in the guide or on the TUI page | RR, the same table; the TUI page for the last | AC-14, TR-70, TR-72; O2, O8; the committee | the least: the own address in the network, `ssh -L`, the line in place of a report, a number that is masked, the time on Windows, the log. The risks of TR-70: K4; `[::1]` with `localhost`, for each client anew; another program on `127.0.0.1` when the server listens elsewhere; the flag; a mistyped login; a login without a token. Mutation: each out, one by one, in each record by itself |
| 5 | R | The guide has the format; which entries have a series, an exempt block or prose is fixed by ID | G2 | AC-14 | a series: N1, N3, C2, C3, through the client (tried on 0.7.2 from PyPI and on T-0088's build). An exempt block: C1, C4, C6, N2, A1, S3, which need a server, a terminal or a connection. Prose: the others. A change of this list goes into `stage6.md`. Mutation: an entry changes its kind |
| 6 | R | Every block with a series prints what the guide says | G2 | AC-14 | status, stdout and the last line of stderr separately. Runs while the version is 0.7.2 or 0.7.3, is skipped later. No block opens a connection. Mutations: a changed line of a before and of an after block; an after block that ends with status 1 |
| 7 | R | The command in C1 goes through the parser of `cantus tui` and is the one of the TUI page | G2 | V2-17 | Mutation: a wrong option |
| 8 | R | The serve page says, beside its `curl` calls, that a token over `http://` to another computer can be read on the way; the three desktop quickstarts name the version in the sentence on the token that the TUI can show | TP | AC-10, TR-71; R2-1 | both languages. Mutation: the version out; the sentence out |
| 9 | G | No released section of the CHANGELOG changes, and no bullet of another ticket is lost | by script, against the base | - | released sections byte for byte. The bullets under `[Unreleased]` are compared one by one; the one of Google Chat, added pull request numbers and the notice on Python are the listed exceptions. [Added on 2026-12-30: stage 6 asked for three more, so the script allows five changed bullets. Gemini: when its SDK still runs functions (N-4). Google Chat's `TransportError`: a key that cannot sign (N-7). Programs of one's own: the subject said by itself, because bullets were put in front of it (F-2).] Mutation: a bullet out |
| 10 | G | ADR-0020 and the test that enforces it name each other | `tests/test_guardrail_config.py`, exists | TR-73 | Mutation: the name of the test file is wrong |
| 11 | by hand | Each before block and after block on 0.7.2 from PyPI and on the ticket build | `guide_blocks.py`, as T-0057 had it | AC-14 | Python 3.10 and 3.13. Both builds may call themselves 0.7.2, so each run records the hash of the wheel and `cantus.__file__`. What an exempt block does is run by hand against a server on loopback |
| 12 | by hand | **Changes that no list names** | a fresh reader gets the diff `v0.7.2..main` of `cantus/` and `pyproject.toml` and the finished records, not `contract-items.md`, and names what is missing | AC-14 | each finding goes into a record or gets a reason |
| 13 | P | The records are true, and whoever knows 0.7.2 understands them | stage 6 | AC-14 | the sentences for teachers have no developer's words |
| 14 | P | The pages of TR-71 as a whole, both languages: would somebody on 0.7.2 who follows them lose a token? | stage 6, a reader for each language | AC-10; R2-1, C2-4, C2-11, C2-12, K2-8, R2-4, R2-5, R2-6, R2-8 | TR-45, 47, 50 to 52, 70, 71, 76; the two languages say the same |
| 15 | P | `OPEN-QUESTIONS.md` has each risk with the user's words and when it reopens | stage 6 | TR-73 | no risk stands as accepted that was not named to the user |
| 17 | P | The record of the epic says what no longer holds of epic 0005: AC-14, TR-56, section 2.4, TR-83 | stage 6 | the ticket; K2-7 | the frozen files of epic 0005 are unchanged (`git diff`) |
| 16 | stage 8 | the full run, below | `reports/probe/probe.py` | AC-15, TR-74 | below |

Mutations run on a copy, each with an unmutated control that passes.

## Row 18: five gaps in the tests of T-0088 (approved by the user, 2026-12-30)

Tests only, asked for by the coordinating session's check of #155. The code is taken to be right in all five; each test passes on it when it is written (kind G), so its proof is the mutation. **When one finds the code wrong, the work stops and the coordinating session is told;** `cantus/` does not change here. The sixth point, stopping or skipping in the list of CSS mistakes, gets no test (4:1).

| # | Test intent | Where | AC, TR | Mutation |
|---|---|---|---|---|
| 18a | A token with a backslash and a single quote, without a double quote, in a message made with `repr`, is masked | `tests/tui/test_masked.py` | AC-08, TR-46 | `doubled` is not among the forms of `Mask` |
| 18b | The message of a CSS mistake is masked before its tags are taken out as well: a token such as `tok[b]0123456789abc` | `tests/tui/test_crash_report.py` | AC-08, TR-46; reading 11 | `_TAGS.sub("", message)` without the first masking |
| 18c | The place in a CSS message is masked, then cut at 500: the token lies across character 500 | the same | AC-08, TR-46; reading 11 | two: no mask; no limit |
| 18f | The host that is looked up, not `url.host`, decides whom the client connects to. With an `idna` that reads `xn--127-.0.0.1` as `127.0.0.1` (replaced, as in T-0088's test), also with the flag and with `https://`: the connection is looked at, with a listener on `127.0.0.1` and a proxy that is the way for another computer | `tests/tui/test_no_token_over_http.py` | AC-01, AC-03, TR-18 | the rule for this computer reads `url.host` |

## The full run

**Build:** a ticket build (ADR-0018) of this branch, with `main` merged in; recorded (V2-11) are the commit, the hash of the wheel, `cantus.__file__`, and that `cantus/` and `pyproject.toml` are those of `main`.

| Environment | Python | Packages |
|---|---|---|
| macOS, oldest | 3.10 | the lowest of the `tui` extra |
| macOS, newest | **3.15** | the newest that the extra allows |
| macOS, as the tickets before | 3.13 | the newest |
| Linux container without a network, as root | 3.12 | the newest |

- **3.15 is new here.** The matrix wants the newest Python in `test.yml` "on that day"; that is 3.15 since T-0072. T-0085 to T-0088 ran 3.13. Tried before this plan, on 3.15.3: T-0088's build passes all 56 cases that macOS can run, and the wheel of `2580608` fails exactly the cases that it fails on 3.13. When the control on 3.15 differs from that, the environment is not verified. When a case fails there and not on 3.13, AC-15 is not met; to accept that is a departure from the spec and the user's.
- **Every case,** `control` and `real-server` included. Allowed skips: ticket-rules, section 3; on Linux none. `BROKEN` is no pass.
- **Control:** the same harness, as it is after T-0088, in the same four environments on a wheel of `2580608`. It has to fail exactly the cases that `baseline.txt` lists, and `k7-crash-long-message`, which T-0088 added. The list for 3.15 is added to `baseline.txt`.
- **Time:** `k7-costly-answer` and `k7-crash-long-message` count below a load of 8, in turn with the control. A run at a higher load is recorded and not judged. When one fails below that load, it runs three times more, alone; all four results are recorded, and it counts as passed only when these three pass.
- **The whole suite** on the same commit: macOS with Python 3.13, in independent parts; the rest of the Pythons and systems is CI's. Then `ruff`, `mypy cantus`, `check_no_dev_paths.sh`, `verify-project.py`, `npm run docs:build`; the changed pages and the changelog page are looked at in a browser, both languages.
- **What the harness is** (K2-4, a departure from ADR-0018), said in the record: the servers are its own; every case but `real-server` starts the program through `cantus.cli.main()`, some with a function replaced.
- **Not covered, and said so in the records:** the command on Windows; Linux x86_64; a real proxy product, a second computer, the real proxy settings of a system; the rows of the matrix that are stage 5 only (ticket-rules, section 3); whatever reaches `main` after this commit. The release has its own checks (ADR-0013).

## What waits for somebody

- **The user** answered on 2026-12-30: all accepted (`risks.md`).
- **The coordinating session** gave its word on 2026-12-30: T-0088 is on `main` as `508adf4`.
- If the answer is not there when everything else is done, OQ-027 stays open and says what is missing, the ticket says so, and the pull request is not called finished.
