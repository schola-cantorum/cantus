# T-0074 test plan

Ticket: `.proj.tickets/0000-maintenance/T-0074-quickstart-environment-first.md` (lightweight path).
Status: **not approved by the user as a table before the tests were written.** The task from the
coordinating session (2026-12-27) named the test: no quickstart shows `uv pip install` before an
environment exists. Row 3 was added when the first typing of the page showed the second fault. The PR puts
the table before the user.

Seam: the text of the quickstart pages. All tests are in `tests/docs/test_quickstart_environment.py`.

| # | Kind | Test intent | Acceptance criterion | Boundary conditions |
|---|---|---|---|---|
| 1 | G | The pages that install with `uv` are found, so rows 2 and 3 are not empty | 1, 2 | the site in both languages and `docs/quickstart-desktop.md` |
| 2 | R | `uv venv` and the three activation lines come, once and in this order, before the first install | 1 | shell blocks only: the prose names `uv pip install` earlier |
| 3 | R | cantus is installed before the first Python block that imports it | 2 | every page of row 1 |

# Coverage report

| Seam | Tests | Measured coverage | Acceptance criterion | Uncovered, and why |
|---|---|---|---|---|
| quickstart pages | 15 | on the pages before the change 6 fail (4 of row 2, 2 of row 3), 9 pass; after it all pass. Mutations, each caught by one failing test, control clean: no `uv venv`; no macOS activation; no `activate.bat`; an install before `uv venv`; no install before the first import; another package installed first, cantus only after the import | 1, 2 | whether the commands work: stage 8, typed by hand; other pages that install (channels, TUI, READMEs): not quickstarts |
