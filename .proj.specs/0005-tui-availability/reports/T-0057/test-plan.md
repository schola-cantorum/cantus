# T-0057 test plan (settled)

**Settled on 2026-12-26 by the coordinating session** under the user's delegation, with corrections from its own review and from one by Codex. The user has not read this plan. The corrections and the answers: `reviews.md`. The rows below are as they were built; what the corrections changed is named in the row.

The first draft went to `harness-challenger`; its report and the answers are in `challenger.md`. Verdict: conditional; the conditions are met here.

Ticket: `.proj.tickets/0005-tui-availability/T-0057-changelog-and-migration-guide.md`. Spec: AC-16 (TR-61); AC-17, AC-18, AC-19 at stage 8. Base: `1d5e8e4`.

**The version is 0.7.2, decided by the user on 2026-12-26.** Question: 「1. 下一版的版號：建議 0.7.2。2. `--poll-interval` 設成負數或 `nan` 會卡死：建議先開小票 T-0068 修好，再做 T-0057。都同意的話，回「都照建議」就可以」. Answer: 「都照建議 並且把 epic 一路做到結束」.

**Who settles this plan:** the coordinating session, under the user's delegation 「可以，之後也照表」, extended by 「三項都照建議」, until the epic is complete. Departures, merges, tags and releases stay with the user.

Beside this file: `contract-items.md` (60 items, the known issues, and a place for each entry of the lists), `contract_probe.py` with its two outputs, `trio_probe.py`, `guide_blocks.py` with its output `guide-blocks.txt`.

**The notice on Python, decided by the user on 2026-12-26:** v0.8.0 is expected to need 3.12. Once in each record; question and answer are in the ticket. Rows 3 and 12 cover it.

**Asyncio, decided by the user on 2026-12-26,** reported by the coordinating session: `IntrospectionClient` stays tied to asyncio, and the guide says that it needs it. Answer: 「照建議維持 asyncio，繼續做 epic」. Item 58, entry N6.

## Decisions of this plan

1. **The files keep the state of an unreleased version.** Entries stay under `[Unreleased]`; `pyproject.toml`, `cantus.__version__` and the date belong to the release. The guide's file name and text say 0.7.2.
2. **Order in `[Unreleased]`:** an introduction, Breaking and Added go in front of the two sections that T-0066 wrote, new bullets behind its bullets, Security at the end. No line of T-0066 is changed or moved.
3. **No link to the 0.7.1 guide from `[Unreleased]`:** `test_release_records.py` finds the 0.7.1 section by being the only one that links it.
4. **The 0.7.1 guide and section are not edited.** They describe that release; the new guide corrects T2, T3 and T4.
5. **A new guide test beside the old one,** with the same helpers and the same rule for running blocks: only while `cantus.__version__` is 0.7.1 or 0.7.2. On `main` the version is 0.7.1 and the behaviour is that of 0.7.2, so the blocks run in CI from now on.
   CI cannot run a before block on the old release; `guide_blocks.py` does that by hand, against 0.7.1 from PyPI.
6. **Links to the TUI page are relative,** as in T1 of the last guide, so none is dead before the tag.
7. **`tui.md` and its mirror wait for T-0068.** The two Discord pages have the same words ("the release after 0.7.1", 「0.7.1 之後的版本」); they are T-0066's, but the version is decided now, so they change in the same commit. The ticket's Comment says "when that release is made"; the task of 2026-12-26 puts it here, now that the version is known. This departs from that Comment on purpose. Until the tag the pages name a version that is not out yet; the coordinating session has confirmed it.
8. **CHANGELOG entries come from `/tw-emoji-release-note`,** the project's copy, and go through its sanitizer again after every change.
9. **The ticket points at `contract-items.md`** in its Comments, because it asks for the reasons "here".

## Rows

| # | Kind | Seam | Test intent | Scope | Criterion | Boundary conditions |
|---|---|---|---|---|---|---|
| 1 | R | `tests/docs/test_release_records.py` | the README lists and `docs/README.md` name the new guide | existing tests; red as soon as the guide's file exists and the lists do not | TR-61 | both READMEs; "Most recent" compares numbers |
| 2 | R | the same file | the CHANGELOG section that links the 0.7.2 guide is `[Unreleased]`, later `[0.7.2]`, and is the only one; its links reach headings that exist, and a link `[N6]` reaches the heading of N6. **Added:** the text of a link to a guide shows the versions of its file name | the helper of 0.7.1 gets the version as a parameter; red before the entries | AC-16 | the 0.7.1 cases stay as they are |
| 3 | R | the same file | both records name every one of the spec's twelve items, by tokens grouped by item; comments are taken out first. **After stage 6** each record has tokens of its own, and each sentence or entry of an item has one that goes with it | S1 `TIMED_OUT`, `TOO_LARGE`, `COMPRESSED`, `timed out`; S2 `timeout`, `httpx.Timeout`; S3 `ValueError`, `1 MiB`, cookie, `__cause__`; S4 `action_refresh`, `wait_for_complete`; S5 `RowHighlighted`; S6 `(loading…)`; S7 `on_worker_state_changed`, `cancel_all`; S8 `LOADING_TEXT`, `reachable`; S9 `format_replay`, `format_dataflow`, 1000, 80; S10 `BORDER_TITLE`, hidden; S11 `SystemExit`; S12 `anyio`; also `asyncio` with Trio, and T-0068's `--poll-interval` | AC-16 | a token shows that an item is named, not that it is right: row 12. One that is prose, not code (`1 MiB`), is looked for in the whole text |
| 4 | R | new `tests/docs/test_migration_guide_0_7_2.py` | the guide follows the format; **the IDs** of the entries with a series, with an exempt fence and without code are fixed, in place of their counts; links to other pages reach headings that exist | red before the guide exists | AC-16 | 10, 3 and 7 with C2 of T-0068 |
| 5 | R | the same file | every block prints what the guide says on this build | **the exit status, all of stdout and the last line of stderr are compared separately,** by a comparison of this test's own; skipped when the version is neither 0.7.1 nor 0.7.2 | AC-16 "after" | Python 3.10 to 3.12 in CI; needs the `tui` extra, else skipped |
| 6 | G | the same file | the blocks test can fail | mutations: a changed output line of a before and of an after block; an after block that ends with status 1; output on the wrong stream; an anchor, an ID, a link to a page; two controls | hard rule 2 | on a copy, not in the checkout |
| 7 | G | `test_release_records.py` | rows 1 to 3 can fail | mutations: a README line removed, an anchor changed, for each item, each of its own sentences (CHANGELOG) or entries (guide) taken out, a token left in a comment only, a second section that links the guide | hard rule 2 | as row 6 |
| 8 | G | `git diff` of `CHANGELOG.md` | nothing of T-0066 or of a released section changed | the diff has no removed line; each released section and each bullet of T-0066 is compared as a whole with the base | the task's limit | the file has been merged with `main` before |
| 9 | R | new `tests/docs/test_version_sentences.py` | no page says "the release after 0.7.1" any more, and each place that did says 0.7.2 | `docs/site/**/*.md`, both languages: `release after 0.7.1`, `0.7.1 的下一版`, `0.7.1 之後的版本`; red on today's six sentences in each TUI page, one in each Discord page, and the one that T-0068 adds to each TUI page. `tests/docs/test_discord_page.py` holds the old words in both languages: **its expression changes in the same commit** | ticket, Comments of 2026-12-23 | the CHANGELOG is not read: its 0.7.1 section keeps 「0.7.1 之後的版本」 |
| 10 | by hand | `guide_blocks.py` | each before and after block, on 0.7.1 from PyPI and on a wheel of this branch | 30 runs, three for each series: before on both builds, after on the new one; on 3.13 and 3.10 (`guide-blocks.txt`); again on the final wheel | AC-16 "have been run" | `guide_by_hand.py`: what the exempt blocks of N2 and A3 do, and what A1 and A4 say about waiting and moves, in code of its own; `c3_in_a_terminal.py`: the block of C3 itself, in tmux. `TIMED_OUT` itself is held by `tests/tui/test_client_deadline.py`, so the example needs no server in CI |
| 11 | by hand | `contract_probe.py` | the table's P items, again on the final wheel | output compared with the one of `1d5e8e4`; its first line names the build. `trio_probe.py` as well. T-0068 has no lines here: its command side is scenario `interval`, its Python side is entry C2, both seen on both builds | AC-16 | only the first line may differ |
| 12 | P | both records, `contract-items.md` | each entry of each list, behaviour by behaviour, is in the place that the table names, is true, and its reason holds where it is in neither | reviewers of stage 6 | AC-16 | with the list of each ticket, not only the table |
| 13 | P | both records | known issues say what the user sees and how to avoid it | reviewers of stage 6 and 7 | the ticket | - |
| 14 | P | TUI pages, Discord pages | the changed sentences are true for 0.7.2, and the two languages say the same | see the list below | ticket, Comments | `parity.py` runs as well |
| 15 | P | wording | Taiwan usage; English that a student can read | reviewers of stage 6 | language.md | - |

Order: 4 and 5 with the guide, 1, 2 and 3 with the records, 9 with the pages after T-0068. Each R row is seen red first.

## Sentences on the pages

| Page | Place | Change |
|---|---|---|
| `tui.md`, zh-tw | end of "When `cantus tui` does not start" | "come with the release after 0.7.1" becomes "come with version 0.7.2" |
| the same | keys that work during a request | the same |
| the same | `(loading…)` and the highlight | the same |
| the same | "When the server refuses": limits and texts | the same |
| the same | "When a server sends a lot" | the same |
| the same | warning about tokens: "from the release after 0.7.1 on" | "from version 0.7.2 on" |
| the same | first `pip install` block | does not work in an environment that `uv venv` made: the `uv pip install` form is added as a second command. Named in the ticket's Comments |
| the same | the missing extra (only when the options are right), `nan` at `--poll-interval`, `socksio`, 「高亮」 to 「反白」 | from the reviews |
| the same | "To another program … The known issues of 0.7.1 in the changelog" | also names those that 0.7.2 keeps |
| `channels/discord.md`, zh-tw | last clause of the pitfall about 0.7.1 | the same as the first |

The sentences that tell what 0.7.1 does stay: pins and old installations exist. Of the other two remarks in the ticket's Comments, the one on a web page that runs a Tool was
corrected by T-0061, and line 3 no longer speaks of a misbehaving server. Both were read on `1d5e8e4`; nothing is left to do there. T-0068 may add a sentence of its own to the page.

One more change on the TUI pages (coordinating session, 2026-12-26): an address without `http://` or `https://` "gets no line" is too simple, because `//localhost:abc` does get it. New: without `http://` or `https://` the TUI
usually starts and shows `down (server unreachable)`. Seen on `main`: `localhost:8765`, `localhost:abc` and `htp://x:1` start, `//localhost:abc` is refused.

## Stage 8

On one wheel, built from a clean export of the last commit that changes any file outside `.proj.*` (the stricter reading of workflow.md; ADR-0018 asks for the last one that changes the package), after T-0068 is merged into the branch:

1. Python 3.13, without `socksio`: the harness without names, 47 scenarios today, with T-0068's own. If that ticket added none, this one presses keys after a start with a refused value and with a good one, by hand, and records both. `label` with `control`, because "all scenarios" includes it; ticket-rules asks for both in one command.
2. Python 3.13 with `socksio`: `socks-crash` and `control`.
3. Python 3.10: the four `quit-` scenarios and `control`.
4. `guide_blocks.py` and `contract_probe.py` on the same wheel.

The rules of ticket-rules, section 3, hold: without a good `control` the run is void and repeated whole; a press over 1 s with a good `control` is a failure and is **not** repeated until it passes. `wide-permissions` once took 1.41 s on a busy Mac, so the machine is quiet before the run, and that is written down before it starts.
The baseline is not run again, because the ticket does not ask for a comparison; the tickets of the scenarios have their records of it (`label` was never run on it). `ALONE` scenarios measure time, so nothing else runs beside them: 1 to 3 run one after the other, and the full suite before or after.
A failure that needs a change under `cantus/` stops this ticket and is reported. Not covered: other terminals, Linux, Windows, a real proxy.

## Full suite, stages 6 and 7

The suite runs in independent parts at once (`tests/tui`; `tests/serve`; `tests/docs`; the rest), because one part fails when `tests/serve` runs before `tests/cli` in one process, on `945850b` as well. Also `npm run docs:build`, `ruff`, `mypy`,
`check_no_dev_paths.sh`, `verify-project.py`. `/code-review` on both axes, then the project's `security-review`: no code changes, so it reads the advice and the known issues (row 13).

## Left for the release, not done here

- The version, the heading with its date, the install lines in the READMEs, `llms.txt` and the notebooks, `/health` examples.
- Making the title and introduction of the guide speak for the whole release: today they name the dashboard and point to the CHANGELOG for Discord.
- If the number is not 0.7.2 after all: the guide's file name, its text, the anchors, the tests and the pages change together.
- Whether the introduction in `[Unreleased]` also has to speak of T-0066, and which of the other known issues of 0.7.1 the section repeats.
