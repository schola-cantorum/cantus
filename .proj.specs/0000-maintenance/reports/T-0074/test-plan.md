# T-0074 test plan

Ticket: `.proj.tickets/0000-maintenance/T-0074-quickstart-environment-first.md` (lightweight path).
Status: **all four rows approved by the user on 2026-12-27, after the tests were written:** rows 1 to 3
with 「核准測試計畫」; all four with 「核准並合入」, to the question 「要核准這份測試計畫，並在 CI 全綠後把 PR 127（版本 `c1665ad`）以
squash 合入 main 嗎？」 below a list that named the four checks (relayed by the coordinating session; corrected here with T-0070). The task from the
coordinating session (2026-12-27) named the test: no quickstart shows `uv pip install` before an
environment exists. Row 3 was added when the first typing of the page showed the second fault. The PR shows
the table. Row 4 came with the desktop step, which the coordinating session added later.

Seam: the text of the quickstart pages. All tests are in `tests/docs/test_quickstart_environment.py`.

| # | Kind | Test intent | Acceptance criterion | Boundary conditions |
|---|---|---|---|---|
| 1 | G | The pages that install with `uv` are found, so rows 2 and 3 are not empty | 1, 2 | the site in both languages and `docs/quickstart-desktop.md` |
| 2 | R | `uv venv` and the three activation lines come, once and in this order, before the first install | 1 | shell blocks only: the prose names `uv pip install` earlier |
| 3 | R | cantus is installed before the first Python block that imports it | 2 | every page of row 1 |
| 4 | R | The module and the name that `--registry-import` names are in one Python block before the command | 3 | the three copies of the desktop quickstart |

# Coverage report

| Seam | Tests | Measured coverage | Acceptance criterion | Uncovered, and why |
|---|---|---|---|---|
| quickstart pages | 18 | on the pages before the change 6 fail (4 of row 2, 2 of row 3), 9 pass; on the desktop pages before their change the 3 of row 4 fail; after it all pass. Mutations, each caught by one failing test, control clean: no `uv venv`; no macOS activation; no `activate.bat`; an install before `uv venv`; no install before the first import; another package installed first, cantus only after the import; the server's file after its command; its `registry` renamed | 1, 2, 3 | whether the commands work: stage 8, typed by hand; other pages that install (channels, TUI, READMEs): not quickstarts |
