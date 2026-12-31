# T-0048 stage 6: findings and dispositions

Two `harness-reviewer` invocations, one per axis, read the diff `76aec0f..03366d9` on 2026-12-23. No finding
was high. Standards: 4 medium, 13 low. Spec: 2 medium, 6 low, 1 for information. Fixes are in `4ab01ff` unless
another commit is named. "User" marks what the user has to decide.

## Standards

| # | Finding | Severity | Disposition |
|---|---|---|---|
| S1 | The ticket calls `CONTRIBUTING*.md` double-quoted; its four commands use single quotes, as does `notebooks/README.md:23` | med | ticket corrected; changing the commands: user (it widens the approved page list) |
| S2 | The mutation record does not keep the failing assertion | med | fixed: `mutations.py` prints it |
| S3 | No test compares the extras the page's prose names as existing (`ollama`, `omlx`, `providers`) with `pyproject.toml` | med | user: approved row 4 is the table only. Both reviewers found the prose true |
| S4 | `tests/test_install_hints.py:500` has its own regex for the same rule | med | dropped: that test guards the package, not pages, and is outside this ticket's files |
| S5 | The docstring says a continued command is not seen; inside a fence it is | low | fixed |
| S6 | "always part of a command" is not true of comments and output | low | fixed |
| S7 | Two docstrings promise more than the check does | low | fixed |
| S8 | A sentence with `pip install` and a Markdown link would be reported | low | recorded in the docstring; no page has one |
| S9 | A version after a space is not seen | low | fixed |
| S10 | `;`, `&`, the other version operators and quoted commands in a fence are untested | low | fixed: cases, and two more mutations |
| S11 | Three of the pages in the coverage test are hand-written in both lists | low | dropped: row 7 asks for every page the ticket fixes; the 14 found by listing are the ones that can go missing |
| S12 | The module has a third subject its docstring does not name | low | docstring fixed; not split, D30 put both in this ticket and file |
| S13 | `mutations.py`: heading, "by" and one test name inexact | low | fixed |
| S14 | `red-green.txt`: heading, row 3 and version inexact | low | fixed |
| S15 | "All three adapters" does not say which | low | fixed |
| S16 | The English channel line reads badly; `pip` form only | low | fixed, see Spec S-1 |
| S17 | Small duplications (locales, line numbers, two hint cases) | low | dropped: each is one line, and joining them would touch the name rule |

## Spec

| # | Finding | Severity | Disposition |
|---|---|---|---|
| S-1 | The channel pages follow the desktop quickstart, whose uv environment has no `pip`, but say `pip install` | med | fixed: `uv pip install` on all eight |
| S-2 | Same as S1 | med | as S1 |
| S-3 | `notebooks/README.md:23` | low | as S1 |
| S-4 | The desktop quickstart never creates an environment; without one `uv pip install` stops | low | measured: exit 2, "No virtual environment found". Older than this ticket; the ticket's sentence is corrected, the page is the user's call as a follow-up |
| S-5 | Same as S15 | low | fixed |
| S-6 | Same as S3 | low | as S3 |
| S-7 | Outside a fence `uvx --from` is not seen; version after a space; Markdown link | low | second fixed, the others recorded in the docstring |
| S-8 | Two tests do not check line and text; `;` and `&` untested | low | fixed |
| S-9 | Line 8 of the 0.7.1 guide has a bare pin the ticket does not mention | info | ticket names it |

Row 9 (P): both reviewers judged the channel line and the extras statement true in both languages; their wording
points are S15, S16 and S-1.

## Delta reviews

Each is one `harness-reviewer` invocation on the fix diff alone, asked for both axes, because the fixes answer
findings of both.

**First, `03366d9..4ab01ff`:** 1 medium, 8 low; fixes in `af06487`.

| # | Finding | Severity | Disposition |
|---|---|---|---|
| S-1 | The Google Chat page does not follow the desktop quickstart, so `uv pip` alone has no ground there | med | fixed: both forms, both languages |
| S-2 | The ticket blamed the approved plan for the CONTRIBUTING error; the error was in the ticket | low | fixed |
| S-3 | The open question about extras named in prose was not in the ticket | low | fixed |
| S-4 | Stage 8 must cover the changed commands | low | done: rerun after the fix |
| D-1 to D-4 | Docstrings and a comment still differ from the regexes | low | fixed |
| D-5 | No mutation for a version after a space | low | fixed: added, caught |

**Second, `4ab01ff..af06487`:** 6 low; fixes in `f5cdb74`.

| # | Finding | Severity | Disposition |
|---|---|---|---|
| S1, S2 | Two docstring phrases ("is bare", "is not checked") are inexact | low | fixed |
| S3 | A ticket line is not wrapped | low | fixed |
| S4 | The zh-tw Google Chat phrase differs from the other pages | low | fixed |
| P1 | A ticket cell contradicts itself | low | fixed |
| P2 | "stage 6 checked" had no record yet | low | this file |

**Third, `af06487..f5cdb74`:** no finding.
