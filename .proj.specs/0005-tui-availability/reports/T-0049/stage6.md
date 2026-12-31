# T-0049: stage 6 findings and dispositions

2026-12-24. Two fresh `harness-reviewer` invocations (`claude-opus-5-6`), one per axis, on `b164a83` against `5340198`; stage 7 ran at the same time (`review/security-T-0049.md`). They read and ran nothing. The dispositions are the session's, under the user's delegation. All
fixes are in the commit after `b164a83` that names them.

## Standards axis: no P0, no P1, eleven P2

| Id | Finding (shortened) | Disposition |
|---|---|---|
| S-1 | a request that was replaced and has not ended is not waited for before the client is closed | fixed: the app waits for all workers of the two groups, with a test; the spec axis found it too (4) |
| S-2 | the reason for setting the id before the worker is not true | right, a mutation agreed: the comment is gone |
| S-3 | the comment on cancelling the wait is not right for every version | rewritten to what holds for all |
| S-4 | two public handlers are no longer coroutines | they are again (spec axis: 2) |
| S-5 | names and docstrings | fixed |
| S-6 | a test counts its calls too late for some cases | fixed (spec axis: 5); cases that could show nothing are gone |
| S-7 to S-9 | unused parts of the helper, two tests with one scenario, small things | fixed |
| S-10 | the new sentences of the pages have no version | fixed (spec axis: 8) |
| S-11 | the ticket has no contract list yet | written |

## Spec axis: no P0, one P1, seven P2

| Id | Finding (shortened) | Severity | Disposition |
|---|---|---|---|
| 1 | row 15 has no trace that is cancelled before it began | P1 | a test and a mutation |
| 2, 3 | two changes for subclasses and injected clients that the contract list does not name | P2 | the handlers are coroutines again; that a client can be asked for two things at once is in the list |
| 6 | boundaries weaker than the plan: all panes before the first answer, a tick after a failure, a late `/health`, a row that is no object, the traceback, the very exception | P2 | all added |
| 7 | "about a second" on the pages is a number that nobody promised | P2 | taken out |

## The mutations

The first run (`b164a83`): 33 mutations, two of which lived. "The id is set after the worker" changes nothing that could be seen (S-2). **"Not cancelled by the app" showed that the app need not cancel at all:** Textual cancels the workers in both ways of leaving, before `on_unmount` or while it waits. The app only waits
now, which is less code and spares an injected client a second cancellation. This departs from the plan's design ("`on_unmount` cancels a worker only when nobody has"); the results that the plan asks for in row 16 are the same, and its tests hold them.

## The review of what changed after stages 6 and 7

One fresh `harness-reviewer` (`claude-opus-5-6`) on `b164a83..e9dbbb6`, both axes and security; it read and ran nothing. No P0, one P1, nine P2, no new security finding. The fixes are in `c231b2a`.

| Id | Finding (shortened) | Severity | Disposition |
|---|---|---|---|
| F1 | a `q` that is handled between a crash and the end of the app sets the return code back to 0 | P1 | fixed, red first in three cases, with a mutation |
| F2 | the test with "leaving" in its name never leaves | P2 | renamed for what it shows; F1's test does leave |
| F3 | a client that raises a `BaseException` which is no `Exception` stops the refreshes without a word | P2 | in the contract list; Textual's workers do not handle one either, and the shipped client has no such path |
| F4 | an exception of `aclose` still comes out | P2 | as before this ticket, and not what the user was asked: named in the contract list |
| F5 | the shipped client drops an exception that meets a cancellation | P2 | in the contract list |
| F6 | "This" on the pages can be read as the delay | P2 | fixed in both languages |
| F7 | two boundaries of the plan were dropped without a word | P2 | explained in the plan (see D5) |
| F8 | two sentences of the contract list are not complete | P2 | fixed |
| F9 | no test keeps the id of a run out of the worker's description | P2 | a check and a mutation |
| F10 | the docstring says that only the client's exceptions are dropped | P2 | fixed |

## The review of those fixes

Another fresh `harness-reviewer` (`claude-opus-5-6`) on `e9dbbb6..c231b2a`, both axes and security; it read and ran nothing. No P0, one P1, six P2, no new security finding.

| Id | Finding (shortened) | Severity | Disposition |
|---|---|---|---|
| D1 | F1's first fix ignored `q` after a crash: when Textual itself fails while it deals with the crash, the app goes on and can no longer be left | P1 | confirmed by a red test through `app.run()` (an exception without a `repr`; the program never ended); `exit()` always leaves now, and only the return code is kept; a mutation |
| D2 | result, code and message of an `exit()` after a crash were dropped | P2 | kept |
| D3 | the docstring speaks of every crash, the mark is set for requests only | P2 | fixed |
| D4 | no test shows that the program ends by itself after a crash | P2 | a test through `app.run()` in a process of its own, with the traceback |
| D5 | the ticks sent while leaving are dropped by Textual and show nothing | P2 | taken out; the plan says so |
| D6, D7 | two sentences of the contract list are not exact | P2 | fixed |

A third fresh `harness-reviewer` (`claude-opus-5-6`) read `c231b2a..58940e9`: no P0, no P1, five P2, no security finding; the user can always leave, and the signature fits every caller in Textual.

| Id | Finding (shortened) | Severity | Disposition |
|---|---|---|---|
| E1 | an exception without a `repr` that comes while leaving still gives return code 1, because the line for the log asks for it | P2 | fixed, red first in 20 cases: the log gets the name of the class only, which also keeps a credential in the text out of this line |
| E2, E4, E5 | the contract list: a message after a crash is not shown; an exception without a `repr`; `CancelledError` | P2 | fixed |
| E3 | no test gives `exit()` a result, a code or a message after a crash | P2 | a case and a mutation |

A fourth one read `e6a5dd8`, the change of that one line: the line is right; no P0, no P1, three P2, all in tests and words, all fixed: the log is checked for the text of the exception, the message given to `exit()` is checked, and the contract list says where a message goes. No product file changed after it.

## The check from outside

The coordinating session had PR #118 checked at `a20cd4c` by two agents, who ran it: 2,415 combinations of leaving and crashing, none hung for good; the Inspector never showed another run in 19 attack runs. No P0, one P1. Their reports are local (`.scratch/pr118/` of the worktree `nifty-jones-d24def`).

| Finding (shortened) | Severity | Disposition |
|---|---|---|
| an exception whose `repr` raises no longer ends the app (AC-14); #110 did end it | P1 | fixed, red first |
| after `exit()` a handler that goes on lets a worker send again; `aclose` skipped when the wait is cancelled; return code 0 after a crash that is not a request's | P2 | fixed, red first in five cases |
| four rules without a test: no `await` between the panes and the trace request, the timer apart from the action, the 0.5 s, other tables | P2 | tests and mutations |
| contract list: a held key at a slow server, private methods; most red tests only hang | P2 | written into the ticket |
| leaving by cancelling `run_async()` | P2 | as before this ticket; in the contract list |

The fix is the reviewer's simpler design, not another patch: `_crashed` is gone, `exit()` keeps the public `return_code`. D1's and F1's cases stay in the tests; with E2 and E4 the sentences about an exception without a `repr` are out of date.

A fresh `harness-reviewer` (`claude-opus-5-6`) read that change (`ddd1f33..e9bb5e3`): no P0, one P1 about the records, four P2, no security finding.

| Id | Finding (shortened) | Severity | Disposition |
|---|---|---|---|
| F1, F4 | the wheel that was measured, the scenarios, the mutations and the counts are those of an older commit | P1, P2 | all run again on the last wheel, see the ticket |
| F2 | with `try`/`finally` around the wait, Ctrl+C right after a crash loses the traceback; the outside reviewer's design keeps it | P2 | right: their form is taken as it was; red first, with a mutation |
| F3 | a handler that asks for a refresh after `exit()`, or `q` and `r` in one instant, can still begin one request | P2 | stays, as C6 of the security review: it is cancelled at once and nothing is drawn |
| F5 | the test for 0.5 s passes up to 2.5 s | P2 | stays: tighter would fail on a slow CI |
