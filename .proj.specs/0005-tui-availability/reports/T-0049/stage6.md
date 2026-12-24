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
