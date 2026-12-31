# T-0048 test plan

Ticket: `.proj.tickets/0000-maintenance/T-0048-quote-install-commands-in-docs.md` (lightweight path).
Status: approved by the user on 2026-12-23, as relayed by the coordinating session: 「核准並照建議」, in answer to
「要核准 T-0048 的測試計畫，並照建議回答三個問題（quickstart 改用 `uv pip install`、README 改雙引號、歷史文件不改）嗎？」.
The rows below are as approved.

Seam **page**: the text of a documentation page. Seam **checker**: `install_quote_problems(text, name=)`,
a new function in `tests/docs/test_install_pin.py` next to `install_name_problems`, which stays as it is.
It reads every line of a page, not only shell fences, and reports a line for either of two shapes:

- **command**: from an installer (`pip install`, `pip3 install`, `uv add`, `uv tool install`, `pipx install`; `uv pip install`
  is covered by the first) to the end of the line, a backtick, or `|`, `;`, `&`, a `[` outside double quotes;
- **requirement**: `cantus-agent[` not directly after a double quote, when a version operator follows the
  bracket, or anywhere in a shell fence (this catches `uvx --from cantus-agent[tui]`).

Double quotes are required, as D30 of T-0036 decided and as `tests/test_install_hints.py` requires inside
`cantus/`; its pattern is not reused because it knows neither `uv add`, `.[dev]` nor a version without a command.

Pages checked: every `.md` under `docs/site/` found by listing the folder (both locales, so a new page is
covered without an edit), plus `docs/quickstart-desktop.md`, `README.md`, `README.zhTW.md`. The two
`changelog.md` pages only include `CHANGELOG.md`; the test reads the include line, not the included text, and the
docstring says so. `IN_SCOPE_PAGES`, `runner.py` and the skip baseline are not touched.

| # | Kind | Seam | Test intent | Scope | Acceptance criterion | Boundary conditions |
|---|---|---|---|---|---|---|
| 1 | R | page | No checked page holds an install command with an extras bracket outside double quotes | fail first: quickstart-desktop ×3, adapters ×2, README ×2 | 2 | shell fence; table cell; inline code; single quotes |
| 2 | R | page | No checked page holds `cantus-agent[...]` with a version outside double quotes | fail first: channel pages ×8 | 2 | inline code, no installer in front |
| 3 | R | page | An extra that `model-providers.md` says does not exist is not declared in `pyproject.toml` | both locales | 4 | the sentence must be found and must name `nvidia`, so that a reworded page cannot pass empty; needs `tomllib`, skipped on Python 3.10 |
| 4 | G | page | Every extra in that page's "Extra to install" column is declared | both locales | 4 | eight rows must be found. Mutation: rename one extra in the table |
| 5 | G | checker | Each wrong form is reported once, with its line | synthetic pages | 3 | fence, comment, table cell, inline code; each of the five installers and `uv pip install`; `uvx --from`; a flag before the name; `-e .[dev]`; two extras; a version; single quotes. Mutations: drop each installer in turn; drop each half of the requirement rule; read shell fences only |
| 6 | G | checker | Correct forms, and text that is not a command, are accepted | synthetic pages | 3 | double quotes, with and without a version; an extra's name alone in prose; `list[str]` in the next table cell or after the closing backtick. Mutations: do not stop at a backtick; do not stop at a vertical bar; ignore double quotes |
| 7 | G | page | The list of checked pages holds every page this ticket fixes | page list | 3 | mutation: list only the English pages |
| 8 | G | page | A bare command put back on a real page is caught | a shell fence, a table cell, a channel page, a zh-tw page, a README | 3 | mutation on the page file itself; control: the unmutated page |
| 9 | P | page | The channel prerequisite and the extras statement read well and are true in both languages, the alias description included | 10 files | 1, 4 | judged at stage 6 |

Also in the same file, with no change of behaviour: the module docstring (it says prose is not scanned, which
stays true only for the name rule), and the accepted examples of
`test_the_check_accepts_the_real_distribution_name`, which show the bare form and get double quotes.

## Not covered by a test

- A command split over two lines with a backslash; no page has one.
- `\[` escapes are reported although both shells accept them: the project's form is quotes.
- A `requirements.txt` example with `cantus-agent[serve]>=0.7.0`, which needs no quotes, would be reported; no
  checked page has one.
- `CHANGELOG.md` as printed by the site; notebooks; migration guides.
- The real shells and the built site are stage 8 (see the ticket).

Questions 1 to 3 (ticket) were answered as recommended, so both READMEs stay in row 1 and in the page list.
