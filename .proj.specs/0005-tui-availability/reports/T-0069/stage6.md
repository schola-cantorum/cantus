# T-0069, stage 6: code review

Base `19ae3c0`, reviewed at `932b27a` (2026-12-27). Two fresh `harness-reviewer` runs, one axis each, reading only. No P0; two P1, found by both, in texts and records. The fixes are in the commit that adds this file.

## Standards (S) and Spec (C)

| Id | Finding | Disposition |
|---|---|---|
| S1, C1 (P1) | the ticket says that the contract items are in the CHANGELOG; they are not | fixed: three items there |
| S2, C2 (P1) | the records of the close-out point to T-0069, which does not say the conditions and the size | fixed: a section of the ticket with who, before, after, and what stays; the certificate chain is measured in `lag.txt` |
| C3 | two requests that wait for a given-up call wait one after the other, 2 s together; running requests wait too | fixed: the second counts from the moment the call was given up, so all get their answer together and later ones at once. That running requests are met too is in the guide |
| C4 | no test for it, nor for the value of 1 s | a test for "at once", which the code before fails; one with two requests at the same time, which it would pass; the value itself has none: it would measure time |
| S3, C5 | "about half of the time" is the figure of `main`, not of 0.7.1 | fixed: no share in the CHANGELOG |
| S4 | a later anyio falls back without a word | stays: settled by the coordinating session (decision 2); the docstring of `_tls.py` says it |
| S5 | `undo()` takes the fixture's settings back too | fixed |
| S6 | row 6 could pass without the two requests meeting | fixed: the first one waits until the second one is there |
| S7, C7 | `test_leaving.py`: the message does not fit the check; looser than the plan | message fixed; one run is enough in the job, as settled, and the plan says so |
| S8 | "newest Python that is tested" is not true for 3.13 | fixed in the workflow and the ticket |
| S9 | records without output, or outdated | fixed: `leaving.txt` with CI's lines, `behaviour.txt` with the first form of the prototype, `memory.txt`, README, `chain-analysis.md` |
| S10 | 占 and 佔; a condition inside a condition | fixed. The parameters of the group are made in three files; stays, because two of them have to run alone |
| C6 | no line for the certificate chain | fixed: 53 and 52 % before, 0 % after |
| C8 | A3 promises more than Windows shows | fixed in A3 |
| C9 | stage 8 cannot see that the exchange was a costly one | the control on `2e2979f` shows it; said in the README and part of the record |
| C10 | `can't start new thread` is a new text | in the contract list |
| C11 | some routes are read only | true: SOCKS (by hand in `test_client_answers.py` where `socksio` is installed), a server behind an `http://` proxy (existing tests, not for the threads) |
| both | the user has not read the plan | true, and said in the plan; the coordinating session asks for the merge |

## The fixes, reviewed

One fresh `harness-reviewer`, Spec axis, on the diff `932b27a` to `a65ba75` (reading only): the product code is clean; one P1 and six P2 in texts and records. All are taken in: the contract list says which text is in the ticket only; the CHANGELOG says that a request waits first; 27 tests; 47 % as the
lowest figure before; when Health can say `down`; what `memory.py` cancels; which test shows the difference. The commits after that change texts and records, no product code.

**After the coordinating session's check of `21d72a3`:** one more fresh reviewer, Spec axis, on the diff `21d72a3` to `87e3ad2` (reading only). No finding on the new tests; one P1 (a number left out in the ticket) and seven P2 in records, a probe and the guide, all fixed but one: the ticket's section for the user keeps its wording, as that session decided.
Of those fixes only the sentence of the guide about the wait says something about behaviour; it was reviewed once more.
That last review: the sentence is true and means what the CHANGELOG says. One low finding, dropped: it does not repeat that the wait counts towards the request's own `timeout`; the guide says under N1 that this covers the whole request.
