# T-0073 stage 6

2026-12-27, one fresh `harness-reviewer` on both axes, on the uncommitted change over `50ab0c9`. No high
finding, 6 medium, 11 low. The fixes were made before the first commit.

| ID | Finding | Disposition |
|---|---|---|
| M1 | `llms.txt` states the missing answer without its limits (E2B, recorded runs) | fixed |
| M2 | `quickstart-agent.md` says the path "has produced no answer so far" | fixed: names E2B and the recorded runs |
| M3 | The note in the READMEs' Colab section and the range "after 0.7.1" had no test | fixed: row 5a, and row 5 checks the range |
| M4 | The READMEs' first mention leaves out the limitation | fixed |
| M5 | The security report did not exist yet | fixed |
| M6 | The test plan was not approved before the tests; no coverage report | coverage report added; the approval is asked for in the PR |
| L1 | Only `task_template.ipynb` installs cantus, not "the notebooks" | fixed |
| L2 | The home page says "without leaving a notebook" | fixed |
| L3 | The test for the manual misses `/interactive` and the launcher | fixed for those; theme files are not scanned, there are none |
| L4 | The README order test checks two of four sections | fixed |
| L5 | The sidebar test misses an entry with another kind of link | fixed |
| L6 | The launcher's note is hardly seen, because the page redirects at once | dropped: `docs/interactive/README.md` is the note |
| L7 | The Colab page's title does not say paused | fixed; the address is unchanged |
| L8 | Two awkward zh-TW sentences | fixed |
| L9 | The zh-TW sidebar is in English | dropped: existing practice for every entry |
| L10 | The ticket's list of what was left is incomplete | fixed |
| L11 | The in-page link of the README may not work on PyPI | dropped: the start links are absolute, the section is on the same page |

Stage 7's one low candidate, that 0.7.1 gets no later security fixes, is fixed in the same pass.

**Delta review of the fixes** (another fresh `harness-reviewer`): 6 findings, all low, all fixed: three
checks of the tests were looser than their names; the site page spoke of badges it does not have; one
zh-TW sentence said more than the English; the entry under OQ-015 did not separate the user's words from
the coordinating session's arrangements. These last fixes were not reviewed again.
