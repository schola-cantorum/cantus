# T-0073 test plan

Ticket: `.proj.tickets/0000-maintenance/T-0073-colab-later-manual-off-site.md` (lightweight path).
Status: **not approved by the user as a table before the tests were written.** The task from the
coordinating session (2026-12-27) named what tests may protect: the order, the note with its pinned
version, and no `/interactive/` in the site. The rows stay within that. The PR puts the table before
the user.

Seam: the text of the documents and of the site configuration. All tests are in
`tests/docs/test_colab_paused.py`.

| # | Kind | Test intent | Acceptance criterion | Boundary conditions |
|---|---|---|---|---|
| 1 | R | Colab is the last entry of "Getting Started" | 2 | one builder serves both languages; at least six entries must be found |
| 2 | R | The navigation's "Quickstart" opens the model API page | 2 | exactly one such entry |
| 3 | R | The first home button is the model API page; no button is Colab | 2 | both languages |
| 4 | R | The site does not call itself Colab-first | 2 | configuration and both home pages |
| 5 | R | Each start page says, before any code, that Colab is paused and which version to use | 1 | six files; exactly one such line; it also names the unsupported range, "after 0.7.1" |
| 5a | R | The Colab section of each README opens with the same note (added after stage 6) | 1, 3 | both languages |
| 6 | R | The known limitation stands next to the note | 1 | both languages |
| 7 | R | The READMEs put Colab behind installation, the desktop, serving and the model APIs | 2 | no Colab link before that section |
| 8 | G | Every Colab link opens the version the note names | 3 | mutations: move the link in each of the four files |
| 9 | G | The student notebook installs that version | 3 | mutation: move `cantus_version` |
| 10 | R | Nothing puts the manual on the site | 4 | configuration, every page, `package.json`, `public/`; the changelog pages only include `CHANGELOG.md` |
| 11 | P | The notes are true today and after 0.7.2, claim nothing beyond OQ-015, and say the same in both languages | 1 | judged at stage 6 |

# Coverage report

Produced after stage 6, later than `workflow.md` asks. All in `tests/docs/test_colab_paused.py`, 25 tests.

| Seam | Tests | Measured coverage | Acceptance criterion | Uncovered, and why |
|---|---|---|---|---|
| order (1-4, 7) | 9 | fail on the tree before the change; one mutation caught (an entry after Colab) | 2 | – |
| notes (5, 5a, 6) | 10 | fail on the tree before the change; four mutations caught | 1, 3 | whether the prose is true: row 11, stage 6 |
| Colab links and the notebook (8, 9) | 5 | hold before the change; five mutations caught | 3 | the smoke notebooks, which open no Colab link |
| the manual (10) | 1 | fails on the tree before the change; one mutation caught | 4 | the built site: checked by hand, `/interactive/` answers 404 |

On the tree of `main` before the change: 20 fail, 5 pass (rows 8 and 9). Mutations: `mutations.txt`; the
unmutated control passes before and after.
