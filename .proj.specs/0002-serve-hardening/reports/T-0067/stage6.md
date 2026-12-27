# T-0067: stage 6 findings and dispositions

Two fresh `harness-reviewer` invocations on 2026-12-24, one per axis, on the same packet: base `ec8de4c`, head `e140c0b`, nothing pending. Neither had a shell. The checkout did not change while they read.
**No high finding; no defect in the logic.** Fixes are in `2361fb7` and `a1fa2c1`; "record" means the commit that adds this file. F = Spec axis, S and J = Standards axis (J: smells).

| Id | Finding | Sev. | Disposition |
|---|---|---|---|
| F1 | The comment on the limit speaks of memory | med | kept: the wording was agreed with the coordinating session, and it is why the limit is finite |
| F2, S10 | The CHANGELOG heading promises too much | med | fixed |
| S1, F3 | Row 5 compares raw events, against the plan | med | fixed |
| S2 | No mutation of row 5 reaches its number 726 | med | fixed: two more mutations, which give 1001 and 792 |
| S3, F12 | The name of the new test is also selected by T-0066's mutations | low | fixed: renamed |
| F4 | The line can also come when the user stops cantus at that moment, though nothing is tried again | low | dropped: one line too many, only in that moment; the old line did the same (T-0066, L5) |
| F5, F6, S11 | "A smaller event" on the page is unclear | low | fixed: a lower limit. The number is not given |
| F7 | Earlier versions stop at the 1025th disconnect, so "keep reconnecting" is not for ever | low | dropped: the point above it says so |
| F8, S6 | The ticket names two edges, the plan has three | low | fixed |
| F9, J7 | Comment and docstring are less exact than the plan | low | fixed |
| F10, F11, S7 | Coverage report: unclear sentence, no commit, no output for some counts | low | fixed; the counts have no archived output, which it now says |
| F13 | Recovery is tested after a refused RESUME only | low | dropped: that is the approved row, and both ways run the same code |
| F14 | Records are longer than needed | low | shortened; the approved text stays |
| F15, S9 | No PR reference in the CHANGELOG | low | added once the pull request exists |
| S4 | T-0066's stage 8 README does not fit the scripts any more | low | fixed: a pointer |
| S5 | Scripts of T-0066 change on this branch | low | kept: approved with the plan |
| S8 | `own_limit.py` sets the limit in a way that no longer works | low | fixed and run again |
| S12 | A test name speaks of old behaviour in one point only | low | dropped: it is about the codes 4004 and 4014 |
| J1 | `attempts += 1` stands twice | low | kept: approved with the plan, with the reason |
| J2, J3, J5 | Repeated set-up in tests; mode names in the stage 8 scripts | low | dropped: small, and local |
| J4 | Two constants with nearly the same name in `mutations.py` | low | fixed |
| J6 | A 17 MiB event is built when the tests are collected | low | fixed |

## Delta reviews of the fixes

Each by a new `harness-reviewer`, on both axes. The first two found the logic of `_realtime.py` unchanged.

**`e140c0b..2361fb7`:** one medium, five low, all fixed in `a1fa2c1`: the CHANGELOG said that only events above 16 MiB fail, though a slow connection can fail earlier; the English page lacked "above it"; a test name could be read as its opposite; the docstring said "from 17.4 on"; AC-1's edge had no condition; a wrong note in a README.

**`2361fb7..a1fa2c1`:** five low.

| Id | Finding | Disposition |
|---|---|---|
| D2-1, D2-4 | A sentence added to the plan has a number without a source | deleted |
| D2-2 | The plan says that only its approval changed since | true again without that sentence |
| D2-3 | Coverage report and mutation output are out of date | fixed in the record |
| D2-5 | Two Chinese sentences could be clearer | the ticket is fixed in the record; the CHANGELOG stays, because the page says that the bot misses events |

**After the verification of the ticket:** the check of the compression in rows 1 to 3 and shorter records. Five low findings, all about sentences in the records, all fixed; the new check is right in both versions of the library.

**The merge with `main`** (`e4c8982`): one review of the resolved conflicts and the new version number, the fourth after stage 6. Both sides are kept, nothing doubled or lost.

| Id | Finding | Sev. | Disposition |
|---|---|---|---|
| M-F1 | The public texts say more than that the bot keeps reconnecting | P1 | not changed: approved with the plan, and verified by the coordinating session; named to the user before the push |
| M-F2 | The CHANGELOG does not name the condition of a fast connection | P2 | not changed: in the ticket and the plan, told to the user |
| M-F3 | "One line" could be read as once in all | P2 | dropped: the page says that the line keeps coming back |
| M-F4 | A phrase of the zh-tw page reads badly | P2 | fixed in the commit after the merge; wording only, so not reviewed again |

P rows: row 8 (pages, comments, docstrings) and row 9 (CHANGELOG, only one line added) are met after the fixes.
