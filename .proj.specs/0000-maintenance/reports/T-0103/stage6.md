# T-0103, stage 6

A fresh `harness-reviewer` on `92879eeb..e49ea0e0`, both axes, 2026-12-31, read only: no P0, 1 P1, 13 P2. Fixed in `c3d4f113` where no other commit is named. "Red first" is *run* (`red.txt`); what is said about texts is *read*.

| Finding | Disposition |
|---|---|
| S1 (P1): one line more in the comparison passed the test | fixed, red first: the step is compared word for word. Siblings: every step of `build` (S2), the runner of both jobs (S3) |
| S4: the trial and the release could use two images | fixed, red first |
| S5: the token for the whole workflow passed | fixed, red first |
| S6: what to do when PyPI has one file of two; the place of that text | fixed: a section of its own |
| S7: which digest; a command that had not been run | fixed: a request to the registry, which was run. `docker buildx imagetools` hung here |
| S8: how to look for known faults; TestPyPI takes a version once | fixed: `pip-audit`, run on the list with no finding; `X.Y.Z.devN` on a branch that is not merged |
| T1, T2: status and reason in the ticket | fixed |
| T3: "fixed versions only" says too much | fixed: the runner, its Python and pip are named |
| T4, T5: no skip on Windows; changes without names | fixed |
| T6: records older than HEAD | made again on `3a76edcb` |

## Second round, with the rest of stage 7

A fresh `general-purpose` agent with a clone, on `c3d4f113`. No P0, no P1; 3 LOW (in the security report) and 7 P2 on texts and records (D1 to D7): all fixed in `3a76edcb`, the records after it.

## Third round

A fresh `harness-reviewer`, read only, on `3a76edcb`: 1 P1, 7 P2. The P1: the checklist said "with none" of the advisories, so old and repaired ones would have stopped every release; fixed in `4999f15c`. P2: fixed there too, two of them red first or with a counterexample; one is a note: the committee wanted the steps to raise the image in `DOCS_RELEASE_SIGNOFF.md`; they stand in `.github/release-tools.in`, beside what they change, and the checklist points there.

## Fourth round

A fresh `harness-reviewer`, read only, on `4999f15c`: no P0, no P1, 3 P2 on wording, all taken in in the commit after it. Not reviewed again.
