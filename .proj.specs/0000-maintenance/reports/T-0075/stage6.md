# T-0075, stage 6 (2026-12-27)

`/code-review` on `b0365d1..26f3588`, two axes, each a fresh `harness-reviewer`. The security pass over the same diff belongs to gate 1. "Fixed" means in the commit after `26f3588`. The findings that both axes had are one row.

| Id | Finding | Impact | Disposition |
|---|---|---|---|
| SPEC-1, M2 | the ticket said that no reviewed CHANGELOG entry was changed; eight were | high | fixed: every change is listed in the Comments |
| SPEC-2, L2 | the ticket named two repairs, the diff had more | medium | fixed: Deliverable 9, the Comments, the zh-TW section |
| M1 | `status: in-progress` is no valid status | medium | fixed |
| M3 | a note for T-0070 on this branch | medium | kept: the coordinating session gave it to this ticket; the ticket says so |
| SPEC-3 | the quickstart entry promised more than was tried | medium | fixed: local models, macOS, Python 3.10 or newer |
| SPEC-4, L5 | that entry credits #127 with work of this ticket | medium | fixed: the entry names #127 and #129 |
| L1 | 「這一版」 in the Colab entry can be read as 0.7.2 | low | fixed |
| SPEC-5 | the guide lacked the limit on Python 3.10 | low | fixed |
| SPEC-6, L3 | README links to the quickstarts were relative, dead on PyPI | low | fixed for all links to the three quickstarts; the other relative links are as before |
| SPEC-7 | the README lacked the note on Windows | low | fixed |
| SPEC-8, L11 | true only after the publish | low | recorded in the ticket, as for 0.7.1 |
| SPEC-9, L7 | the 0.7.1 text says that the webhook repair comes later | low | fixed: the new entry says that 0.7.2 does not have it; the old text is history |
| SPEC-10 | an inference on Colab stated as a fact | low | fixed |
| SPEC-11 | two added clauses in the wrong place or too wide | low | fixed |
| SPEC-12, L6 | the guide contradicted its scope sentence | low | fixed |
| SPEC-13 | no record of the dependency check | low | fixed: in the Comments |
| L4 | "Common errors, section 8" at `main` | low | kept, as in T-0064; the ticket says so |
| L8 | one sentence only on the English TUI page | low | kept: it leads English readers to the English guide |
| L9 | the release type was not named | low | fixed |
| L10 | `llms.txt` installs with `pip` only | low | fixed |
| L12 | a long line in the guide | low | fixed |
| smells | version strings in many files; the same warning in several places | - | left: a reader of one page has to see it there |

**Delta review** of the fixes (`26f3588..461bfd9`, one fresh reviewer): eleven low findings, none above, all taken in: the pull request's number, which thing is started again, Colab in `SECURITY.md`, when the Google Chat channel keeps its last error, the guide's scope sentence, the two silent cases of the Discord bot,
counts and wording. Three of them change what a page says about behaviour, so they were reviewed once more, by another fresh reviewer: five low findings, taken in with the wording it proposed and not reviewed again.

**Review of the later corrections and the two gate reports** (2026-12-27, one fresh reviewer): no high; three medium in the ticket and the evidence report (how the user's decisions are quoted, open items that the user was not told of, an inference stated as a fact) and twenty-one low or info. All taken in, mostly with the wording it proposed; those last changes were not reviewed again.
