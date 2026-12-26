# T-0057: stage 6

`/code-review` on `b3697f4`..`734e830`, 2026-12-26: two fresh `harness-reviewer` (`claude-opus-5-6`), Standards and Spec. No finding is high. Fixed means: in the commit that adds this file.

## Standards

| # | Finding | Disposition |
|---|---|---|
| B1 | no record that C2 ran on 0.7.1 | fixed: `guide-blocks.txt` is from the new wheel, 30 runs on each Python |
| B2 | `mutations.txt` from before the merge of T-0068, controls not clean | fixed: run again, both controls pass |
| B3 | the mutations did not reach every item | fixed: every item loses each of its own sentences or entries |
| B4 | no coverage table and no red-green record before stage 6 | fixed late: the ticket's Comments, `red-green.txt`. The same slip as in T-0054 and T-0055 |
| B5 | tokens that another sentence also has | fixed: tokens for each record, proven by B3's mutations, which found two more |
| B6 | stderr looked at less than the text said | fixed: C1's after block too, and the docstring |
| B7 | "five blocks" and "no server" do not hold for C3, N2, A3 | fixed |
| B8 | C3's block was never run as it stands | fixed: `c3_in_a_terminal.py` takes it from the guide |
| B9, B10, B16 | records that disagree | fixed |
| B11 | the drafts would be lost with a squash | fixed: `draft-1-*.md` |
| B12 | T-0068's ticket is changed on this branch | kept: the merge note and the correction were asked for by the coordinating session, as the notes before it |
| B13 | the user has not read the plan | known, said in the plan and in the pull request |
| B14 | `run_tui()` stood among the panes | fixed |
| B15 | two words for the highlighted row | fixed: 「反白」 in the CHANGELOG and on the TUI page |
| J1 | helpers written twice | fixed as far as `tests/docs/guide.py` has them; `script()` stays, because `_check_block` there also compares |
| J2 | the probes repeat a small server | dropped: scripts of evidence, run once |
| J3 | a test for the marker of T-0068 only | fixed: removed |
| J4 | `sleep(1)`; an unclear failure; one expression for two languages | the last two fixed; `sleep(1)` stays, see `reviews.md`, 23 |
| J5 | layout of a table in a test | fixed |
| J6 | small wordings | fixed |

## Spec

| # | Finding | Disposition |
|---|---|---|
| M1 | "an answer that the client does not accept" contradicts what is said of large and compressed ones | fixed: "not proper HTTP", as on the TUI page |
| M2 | A4: a move after an own `update_sessions()` is followed at once; only one inside `prevent()` is not | fixed, and run: `guide-by-hand.txt` |
| M3 | places in `contract-items.md` that do not hold, small parts without a reason | fixed: header, `, …`, 500 characters, fixed text for the scheme, `nan`, crash cancels, `aclose()`, last drawn row are in the guide; the rest corrected in the table |
| L1 | "a wrong setting gives status 1" is too wide | fixed: the four settings are named |
| L2 | "still ends in a crash" | fixed: "can still" |
| L3 | the highlight; the first row is no change | fixed |
| L4 | a SOCKS proxy still raises | fixed |
| L5 | `run_id` can be `"?"` or `None` | fixed |
| L6 | "only the Inspector says so" | fixed |
| L7 | see B7 | fixed |
| L8 | 1000 lines and one more | fixed |
| L9 | the system's proxy settings | fixed |
| L10 | values below 0.01 that worked | fixed |
| L11 | the sentence on httpcore | fixed: only the range is named |
| L12 | `wait_for_complete()` can raise `WorkerCancelled` after a move | fixed, and run |
| L13 | `asyncio.wait_for` is said to lose a cancellation on Python 3.10 | dropped: the app drops what a cancelled call answers, so nothing wrong is drawn |
| L14, L15 | see B1, B2 | fixed |
| L16 | see B8 | fixed |
| L17 | counts; two sentences missing in the plan's list; "known issues of `cantus tui`" | fixed |

Row 12: the reviewer went through the seven lists entry by entry; the gaps were those of M3 and L10. Row 13: nothing found. Row 14: true and the same in both languages. Row 15: Standards, B15 and J6.

## Review of the fixes

One fresh `harness-reviewer` (`claude-opus-5-6`) on the diff of the shipped files, `734e830`..`ecca433`. Nothing high.

| # | Finding | Disposition |
|---|---|---|
| D1 | CHANGELOG: `run_tui()` raises `SystemExit(1)` for "a wrong setting"; a wrong interval is a `ValueError` | fixed: the settings are named |
| D2 | the TUI page still said "connect without the tunnel" first (F7) | fixed, both languages |
| D3 | a wrong token starts and shows 401 | fixed: "cannot be used" |
| D4 | that `[::1]` got wider was not said as a change | fixed in both records |
| D5 | "works only with an httpcore inside this range" is not shown | fixed: not tested outside, and why 1.0.9 |
| D6 | a sentence read as if 0.7.1 refused small values | fixed |
| D7 | `nan` could hang 0.7.1 as well | fixed |
| D8 | a URL such as `//host` never gets that far | fixed |
| D9 | the comment on tokens said more than is true | fixed; one token made longer |
| D10, D11 | records from before the merge of T-0068 | fixed: made again on the final wheel |
| D12 | the coverage table | fixed: the ticket's Comments |
| D13 | the system's proxy was read, not tried | said here and in the security report; the mechanism was found in T-0052 (C-2) |
| D14, D15 | two sentences of the guide | fixed |

These fixes are wording that the reviewer proposed, but for D4, D5 and D15; the coordinating session reads the finished texts.
