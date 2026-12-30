# T-0097: stage 6, findings and dispositions

2026-12-29. Base of the work: `da4a6fb` (`main` `8267080` merged in); `memory_markdown.py` is the same there as at `fc4f0c5`, which the mutation runs name. Reviewed: `ea8493d` by one
`harness-reviewer` for both axes, beside the stage-7 candidate pass; the fixes (`519ab8e`) by a third one, which also filtered the candidates. No high finding.

| Finding | Severity | Disposition |
|---|---|---|
| S1: a JSON text that was cut twice comes back with a quotation mark | medium | criterion 2 says so. It stays in its field, as in 0.7.2 |
| S2: files of the new version are not safe from every rewriting either (U+2028 and the like) | low to medium | repaired in `fd1972e` by decision of the coordinating session, after the settlement (row 12 of the plan). Measured then: LF or CRLF line ends do no harm to a new file; removing the spaces at the start of lines, or breaking long lines, does. Docstring, CHANGELOG and page say that |
| S3: point 6 was not accepted by the user, and the CHANGELOG did not name it | low to medium | in the CHANGELOG and in the ticket's zh-TW section; the user was told on 2026-12-29 and did not object |
| S4, S5: `UnicodeDecodeError` stays; how to remove a made-up turn | low | in the CHANGELOG |
| S6: a `timestamp` that `json` gives up on does not skip the block | low | kept: the plan wants a `timestamp` that is no text to be None |
| S7: the docstring promised too much | low | fixed |
| S8, D11: no documentation page carries the warning | low | a section on the Memory page, both languages |
| S9: two halves of an emoji in `user` | low | in criterion 1 |
| S10, S11, S12: weak assertions, a header of one's own | low | fixed: the first turns are compared for spaces and tabs, damage costs one turn at most, a header case |
| S13: does `[` 200,000 times always make `json` give up? | low | run on 3.10, 3.13, 3.14 and 3.15 |
| T1, T2, T3: blank lines, the base, records | low | fixed, here |
| D1: the zh-TW section said that the user had accepted more than was asked | medium | fixed |
| D2, D3, D8: "one process at a time", "a `---` typed", "four spaces or a tab" | low | fixed |
| D4 to D7: the CHANGELOG narrower than the plan | low | fixed |
| D9: the plan's CHANGELOG text and list are older than the entry | low | the plan stays as it was settled; the entry in `CHANGELOG.md` is the later text and has not been before the settlers |
| D10: the header test shows the good half | low | its docstring names the condition |

The fixes up to `a405bbf` that followed are wording. Then came F1 (`fd1972e`) and the page (`851080d`), reviewed by a fourth `harness-reviewer`: nothing on the code and the test, nine points on words.

| Finding | Severity | Disposition |
|---|---|---|
| D1: 「另存新檔」 is the name of an editor's menu entry | medium | the word is gone |
| D2: "the safe way" lacked its conditions | medium | the page has code for a new file, says which version, to read it first and to keep the old one |
| D3: all line ends at the end of the file lost costs the next turn (one alone does no harm), and the measurement had printed it as right | medium | the measurement is repaired and run again; the page names it |
| D4, D9: stage 8 and counts were older than the writer | medium, low | run again on the wheel of `851080d`; records corrected |
| D5: "no harm from line ends" also covers a lone `\r` | low | LF or CRLF, everywhere |
| D6: the text for people has no effect | low | on the page |
| D7: typing `---` | low | on the page |
| D8: no measurement of a wrapped answer that makes a turn | low | run: a text wrapped at 72 characters can make a line `---` and a field line |

**A difference from the plan:** row 9 (iii) names a mutation "with (d)". With (d) alone taken back those tests stay green, because (b) keeps every text out of the fields already. (d) is proven by row 6.
**A test beyond the plan's rows:** `type` nested deep, for F5 of stage 7; it belongs to rule (d) and was red on Python 3.14.

## Verification of `fdd5e28` by Sonnet and Opus, through the coordinating session

The code is fit for the release; row 12, `type` nested deep and the CHANGELOG are approved. The page was accepted with changes. Their reports are not kept in the repository.

| Finding | Severity | Disposition |
|---|---|---|
| the advice on `dataclasses.replace`, followed to the letter, changes every turn; the block had no import | medium | Sonnet's text: the code changes one kind of turn and has its imports |
| the page did not say to stop the program, to use `memo-new.md` and to delete `memo.md` | medium | Sonnet's text |
| a second run doubles every turn; the files that stay behind did not name `memo-new.md` | low | on the page |
| Markdown formatters break new files too; one lost line end at the end does no harm, all of them do | low | on the page, in the ticket, D3 above |
| a value without quotation marks (`assistant: 42`) is now skipped in silence | low | in the CHANGELOG, the ticket and point 7 of the plan |
| the mutation "three spaces are no field" survived | low | a case in row 8; killed |
| the records named files that are not in the repository | low | marked |

The coordinating session reads the difference to `fdd5e28`; nobody else has reviewed it.


## The release texts of T-0090, T-0094 and T-0097 together, 2026-12-30

The three land as one pull request. `mutations-records.txt` is the output of `../../../0006-token-recipient/reports/T-0089/mutations_of_the_records.py` on the text of the release commit, with the entries S5 and F1 and the longer I1 of the migration guide. All mutations are caught, all controls pass. The sentences of S5 and F1 were tried on `main` `2946f602` and on this branch (FastAPI 0.170.1, Starlette 1.11.2, Python 3.13). Four of the first draft were not exact and were changed: a `HEAD` is checked, not always refused; the false turns arise when the
file is read, they are not in it; `0` and `[]` are not left out; without the name of the extra the older package stays.

One `harness-reviewer` with a fresh context read the texts (2 high, 6 medium, 3 low) and then the corrections (1 medium, 1 low). All thirteen are taken:

| Finding | Severity | Disposition |
|---|---|---|
| "read the new file" does not help: `user` in Chinese is stored as `\u` codes | high | the Memory page prints every turn, in a new session |
| the advice on Starlette named `StaticFiles` only | high | `FileResponse`, `Form`, `UploadFile`, `request.form()`; read against OSV on 2026-12-30 |
| a page on another site still makes a `GET` route run, without an `Origin` | medium | in the CHANGELOG and in S5 |
| no word to somebody whose old file has already been saved by an editor | medium | CHANGELOG, guide |
| files of the new version seemed safe to edit | medium | CHANGELOG, guide |
| commands for `pip` only | medium | `uv pip` beside them |
| no test read the paragraphs under the bullets, nor the warnings of the Memory page | medium | two new tests, `SECURITY_0_7_3` and `MEMORY_FILE_PAGES`; settled afterwards, "approve with changes" |
| `memo.md` was to be deleted although turns can be missing from the copy | medium | step 3 on the page |
| "newer versions", the adapters page, the reason for the bound | low | corrected |
| the line that prints had no import, and in the first program it would double the turns | medium | corrected |
| "these two cases" had four before it in the CHANGELOG | low | the new sentences stand at the end |

**Second verification, `a9786c42`, by two checkers with a fresh context.** No high finding. One round of corrections, on texts and tests only:

- S5: before FastAPI 0.170 more than the status can change for a route class with its own `handle()`: reproduced on FastAPI 0.115.2, a foreign `HEAD` went from 403 to 200 and the route ran. All conditions stand in S5 now; an ordinary route is not concerned.
- Memory page: run with 0.7.2 the copy script stores a false turn as a real one (reproduced). The page asks for the version first, says how to recognise a false turn, and what `UnicodeDecodeError` or an empty new file means.
- A turn can also lose only its answer; a value `{...}` is skipped too; "another route" is a route that does not take `GET`; the changelog no longer names a way to make false turns that no reader can act on.
- Tests: more sentences are held, `docs/api/protocols/memory.md` as well; a line of dashes with a space is no delimiter. T-0094's records name no path that works as an attack.
