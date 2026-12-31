# T-0102, stage 6

Two fresh `harness-reviewer`s on `92879eeb..c9616fdc`, 2026-12-31, read only. No P0. Standards: 6 P1, 16 P2; Spec: 2 P1, 18 P2. Fixes: `35b9c92a` and the commits after it. What concerned only the sandbox of W-2 fell away with it. "Red first" is *run* (`red.txt`); what is said about texts is *read*.

| Finding | Disposition |
|---|---|
| S1 (P1): commit before the review, but both `implement` skills said review first | fixed in both |
| S2, F-01 (P1): the approval of a merge, stored in the ticket, changes the head it names | fixed: an exception in W-5 |
| S3 (P1), F-09: W-3 rests on P0 and P1, which reviewers of stage 6 are not asked for | fixed: defined there, and "ask for that grade" |
| S4 (P1): "mutations run again after review fixes" against `holds at` | fixed: the old sentence is gone |
| S5 (P1), F-12, F-13, F-15, F-16, S16: the sandboxed role | fell away |
| S6 (P1), F-08: what is only *read* could not be shown to the user at all | fixed: what cannot be run here is shown with the mark |
| F-02 (P1): no output for criterion 2 | fixed: `check.txt` |
| F-03: a contract list with a label only, a mutation record "to do", a row with one cell passed | fixed, red first; two siblings were found later, see below |
| F-04: some shapes of real records failed | fixed, red first: `- holds at`, a date before the label. Dropped: two rounds in one file and `git describe` names; make the record again |
| F-05, S14: the rule said more than the script checks, and not when it asks | fixed; the review of the fixes found a rest, see below |
| F-06: status 0 on another branch | fixed, red first |
| F-07: words after the commit in the first line are not judged | dropped: the script does not judge what a record says; siblings: all three records |
| S7 to S11, S13, S15, F-10, F-11, F-14, F-17: other files that repeat a rule; questions before there is a ticket | fixed |
| S12, F-11: the new role in `CLAUDE.md` | fell away |
| S17: what counts as a text | fixed: named in the rule |
| S18: rows were red in groups, not one by one | true. Each group failed for the reasons its rows name; later rows were red on code that only the earlier ones had asked for |
| S19, F-20: columns of the tables | the coverage table has the criterion; the plan stays as settled |
| S20, F-19: `role.txt` older than the code | fell away |
| S21: may the committee settle W-2? | the limits of W-2 are named to the user with the merge |
| S22: small smells | fixed |
| F-18: four cases of rows 4 and 5 were never red | true; four mutations now show them |

## Review of the fixes

A fresh `general-purpose` agent with a clone, under the new rule, on `c9616fdc..e70dbeb5`, 2026-12-31. It reported that it kept every limit; `git status` here showed no change. No P0, 2 P1, 10 P2.

| Finding | Disposition |
|---|---|
| 1 (P1): git quotes a name like `tests/測試.py`, and the change was not seen | fixed, red first. Siblings: the list of uncommitted files only prints names |
| 2 (P1): an empty contract list with a date, or with `holds at` over two lines, passed | fixed, red first |
| 3: two empty tables, a commit in backticks with `-dirty` | fixed, red first |
| 3: a base that has the change already; a made-up commit beside a good `holds at` | dropped: both need somebody who wants to deceive the check |
| 3: a row without its last bar, `## Coverage goals` before the report, an earlier list item with the same label | dropped: it stops, and says which record it did not find |
| 4 to 8: five places in the rules | fixed |
| 9 to 12: the plan, the ticket and this file | fixed |

The fixes of this table are in the commit that follows `e70dbeb5`.

## Second review of the fixes

A fresh `harness-reviewer`, read only: 1 P1, 9 P2. The P1, a step back made by the first round: an earlier colon in the label let an empty contract list pass. It and the P2 on the script and its tests (2 to 6) are fixed in `e9c25027`, red first: the script takes the form that the rule names. The four on texts (7 to 10): fixed.

## Third review of the fixes

A fresh `general-purpose` agent with a clone, on `e9c25027`; by its report about 50 shapes tried and every limit kept. 1 P1, the rest P2.

| Finding | Disposition |
|---|---|
| P1: a record added below an old one is not seen, and the rule did not say "replace" | fixed in the rule; the script is unchanged |
| `none` on the next line, `*` or `1)` as the marker, a broken `holds at` line | the rule names the form now; the script stops and names the record |
| a commit in round brackets or with a full stop in the first line | dropped: it stops, and the rule names the form |
| an empty contract list passes with a second colon and words after the commit, or when a later paragraph has an indented list | dropped: rare, and the reviewers of stage 6 read the list |
| two sentences in the rules | fixed |

## Fourth review, of those texts

A fresh `harness-reviewer`, read only: no P0, no P1, 4 P2. Three taken in (who reviews a fix, "always in a new invocation", which commit `holds at` names). One dropped: that the record in `test-plan.md` is the section `## Coverage`, which the list above that sentence says. Not reviewed again.
